#!/usr/bin/env python3
"""Read-only Antigravity session auditor for jawk-work methodology compliance.

Scans top-level Antigravity conversations (optionally filtered by workspace
substring via --workspace) within the last N hours and emits structured JSON
with concrete behavioral signals and violation reasons (especially missing SDD
contracts and single-thread research without isolated subagents).
"""
import argparse
import datetime
import json
import os
import re
import sqlite3
import sys

DB_PATH = os.path.expanduser("~/.gemini/antigravity/conversation_summaries.db")
BRAIN_DIR = os.path.expanduser("~/.gemini/antigravity/brain")
DEFAULT_WORKSPACE_KEYWORD = os.environ.get("JAWK_WORK_WORKSPACE_KEYWORD", "")
PROD_DEPLOY_RE = re.compile(
    r"(deploy/ci-ship\.sh|\.github/workflows/|tools/promote-main\.sh|deploy/deploy\.yml|ship-stable\.sh)"
)
CODE_EXT_RE = re.compile(r"\.(mjs|cjs|js|ts|tsx|jsx|py|sh|yml|yaml)$", re.I)
TEST_FILE_RE = re.compile(r"(\.test\.|\.spec\.|/tests/)", re.I)


def unwrap_arg(val):
    if not isinstance(val, str):
        return ""
    s = val.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        try:
            return str(json.loads(s))
        except Exception:
            return s[1:-1]
    return s


def extract_tool_calls(ev):
    """Extract structured tool calls directly from PLANNER_RESPONSE.tool_calls."""
    calls = []
    for tc in ev.get("tool_calls") or []:
        if not isinstance(tc, dict):
            continue
        name = tc.get("name", "")
        args = tc.get("args") or {}
        if not isinstance(args, dict):
            continue

        if name == "read_file":
            fp = unwrap_arg(args.get("Path", ""))
            m = re.search(r"/skills/([^/]+)/SKILL\.md$", fp)
            if m:
                calls.append(("read_skill", m.group(1)))
        elif name == "invoke_subagent":
            role = unwrap_arg(args.get("Role", "")) or "subagent"
            calls.append(("subagent", role))
        elif name in ("write_file", "edit_file"):
            fp = unwrap_arg(args.get("Path", ""))
            if fp:
                calls.append((name, fp))
        elif name == "run_command":
            cmd = unwrap_arg(args.get("CommandLine", ""))
            if "ship-pr.sh" in cmd or "promote-main.sh" in cmd:
                calls.append(("ship_cmd", "ship/promote"))
            if "node --test" in cmd or "pnpm test" in cmd or "vitest" in cmd:
                calls.append(("run_test", "test"))

    return calls


def audit_contract_file(path):
    """Check the 4 mandatory SDD Chinese Incremental Contract clauses."""
    if not os.path.isfile(path):
        return {"exists": False, "path": path}
    txt = open(path, encoding="utf-8", errors="ignore").read()
    has_io = bool(re.search(r"输入输出声明|读什么|写什么|读源|写靶", txt))
    has_impact = bool(re.search(r"可能造成的影响|风险|回滚|回退", txt))
    has_biz_test = bool(re.search(r"测试应当看到的业务结果|业务验收|可观测.*验收|铁律二", txt))
    has_boundary = bool(re.search(r"需要确认的决定|批准边界|批准明确覆盖|已确认的.*决定", txt))
    missing = []
    if not has_io:
        missing.append("输入输出声明")
    if not has_impact:
        missing.append("可能造成的影响与回滚")
    if not has_biz_test:
        missing.append("铁律二业务可见测试结果")
    if not has_boundary:
        missing.append("明确批准边界")
    return {
        "exists": True,
        "path": path,
        "missing_clauses": missing,
        "complete": len(missing) == 0,
    }


def analyze_conversation(cid, title, status, steps, mtime):
    tp = os.path.join(BRAIN_DIR, cid, ".system_generated", "logs", "transcript.jsonl")
    if not os.path.isfile(tp):
        return None

    skills_read = []
    multi_read_steps = []
    subagent_roles = []
    writes = []
    edits = []
    ran_test = False
    ran_ship = False
    user_turns = 0
    first_user_preview = ""
    user_called_jawk = False
    is_research_intent = False
    gap_mentions = 0
    next_mentions = 0
    plain_mentions = 0

    with open(tp, encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except Exception:
                continue

            etype = str(ev.get("type", ""))
            content_str = ev.get("content") if isinstance(ev.get("content"), str) else json.dumps(ev, ensure_ascii=False)

            if "USER_INPUT" in etype or "<USER_REQUEST>" in content_str:
                user_turns += 1
                m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", content_str, re.S)
                req = m.group(1).strip() if m else content_str[:200]
                if not first_user_preview:
                    first_user_preview = req[:140].replace("\n", " ")
                if "/jawk-work" in req or "jawk-work" in req:
                    user_called_jawk = True
                if re.search(r"调研|排查|方案选型|架构评审|对比方案|为什么.*(?:错|慢|挂|失败|异常)|查一下.*(?:bug|原因|异常)|研究一下", req, re.I):
                    is_research_intent = True

            if "NOTIFY_USER" in etype or "PLANNER_RESPONSE" in etype:
                if "## 缺口" in content_str:
                    gap_mentions += 1
                if "下一步建议" in content_str:
                    next_mentions += 1
                if "大白话" in content_str:
                    plain_mentions += 1

            step_skills = []
            for kind, val in extract_tool_calls(ev):
                if kind == "read_skill":
                    if val not in skills_read:
                        skills_read.append(val)
                    if val not in step_skills:
                        step_skills.append(val)
                elif kind == "subagent":
                    subagent_roles.append(val)
                elif kind == "write_file":
                    if val not in writes:
                        writes.append(val)
                elif kind == "edit_file":
                    if val not in edits:
                        edits.append(val)
                elif kind == "run_test":
                    ran_test = True
                elif kind == "ship_cmd":
                    ran_ship = True

            downstream = [s for s in step_skills if s in ("spec-driven-development", "test-driven-development", "direction-change-cleanup", "git-ship")]
            if len(downstream) >= 2:
                multi_read_steps.append({"step": ev.get("step_index"), "skills": downstream})

    all_touched = list(dict.fromkeys(writes + edits))
    # Deduplicate contracts by basename, preferring /docs/ paths over brain scratch copies
    contracts_by_name = {}
    for p in all_touched:
        bn = os.path.basename(p)
        if "CONTRACT-" in bn and bn.endswith(".md"):
            if bn not in contracts_by_name or "/docs/" in p:
                contracts_by_name[bn] = p
    contracts = list(contracts_by_name.values())
    specs = [p for p in all_touched if os.path.basename(p).startswith("SPEC-") and p.endswith(".md")]
    prod_deploy_touched = [p for p in all_touched if PROD_DEPLOY_RE.search(p)]
    test_touched = [p for p in all_touched if TEST_FILE_RE.search(p)]
    code_touched = [
        p for p in all_touched
        if CODE_EXT_RE.search(p)
        and not TEST_FILE_RE.search(p)
        and "/brain/" not in p
        and "/sidecars/" not in p
    ]

    contract_audits = [audit_contract_file(c) for c in contracts]

    # Classify violations with clear severity and root cause
    violations = []
    exempt = False

    # Pure short Q&A exemption (<=2 user turns, no code/deploy edits, no research/audit keywords)
    if user_turns <= 2 and not code_touched and not prod_deploy_touched and not is_research_intent:
        exempt = True

    if not exempt:
        # Redline 1: Missing SDD contract on prod deploy scripts or multi-file code changes
        if prod_deploy_touched and not contracts:
            violations.append({
                "severity": "P0",
                "code": "MISSING_SDD_PROD_DEPLOY",
                "title": "修改生产部署脚本未做 SDD 合同",
                "detail": f"改动了高危部署文件 {[os.path.basename(x) for x in prod_deploy_touched]}，但未产出 SPEC 与 CONTRACT-*.md。",
            })
        elif len(code_touched) >= 2 and not contracts:
            violations.append({
                "severity": "P0",
                "code": "MISSING_SDD_MULTI_FILE",
                "title": "多文件代码改动未做 SDD 合同",
                "detail": f"改动了 {len(code_touched)} 个业务代码文件（如 {[os.path.basename(x) for x in code_touched[:4]]}），但未见 CONTRACT-*.md。",
            })

        # Redline 1b: Wrote contract without reading spec-driven-development/SKILL.md or missing clauses
        if contracts and "spec-driven-development" not in skills_read:
            violations.append({
                "severity": "P0",
                "code": "SKIPPED_SDD_SKILL_READ",
                "title": "跳过读取 SDD 规范凭记忆裸写合同",
                "detail": f"写出了 {[os.path.basename(x) for x in contracts]}，但全程未读取 spec-driven-development/SKILL.md。",
            })
        for ca in contract_audits:
            if ca.get("exists") and ca.get("missing_clauses"):
                violations.append({
                    "severity": "P0",
                    "code": "INCOMPLETE_CONTRACT",
                    "title": "增量合同缺失硬性条款",
                    "detail": f"{os.path.basename(ca['path'])} 缺少：{', '.join(ca['missing_clauses'])}。",
                })

        # Redline 2: Research/investigation without isolated independent subagents
        has_bpf_or_research = is_research_intent or ("bounded-problem-framing" in skills_read)
        if has_bpf_or_research and len(subagent_roles) == 0 and steps >= 30:
            violations.append({
                "severity": "P0",
                "code": "NO_ISOLATED_SUBAGENTS",
                "title": "调研/复杂排查未派独立隔离子智能体",
                "detail": f"会话共 {steps} 步且涉及调研/排查/方案推演，但 invoke_subagent=0，属于主线程单人自推自答。",
            })

        # Redline 3: Multi-read downstream skills in one step
        if multi_read_steps:
            violations.append({
                "severity": "P1",
                "code": "PREMATURE_MULTI_SKILL_READ",
                "title": "单步提前预读多个下游技能",
                "detail": f"在尚未进场时一次性预读了多个阶段技能：{multi_read_steps}。",
            })

        # Redline 4: Missing ## 缺口 or 下一步建议 on substantive sessions
        if gap_mentions == 0:
            violations.append({
                "severity": "P1",
                "code": "MISSING_GAP_SECTION",
                "title": "未按铁律三单列「## 缺口」",
                "detail": "整场实质性会话回复中未检测到「## 缺口」章节。",
            })
        if next_mentions == 0:
            violations.append({
                "severity": "P2",
                "code": "MISSING_NEXT_STEP",
                "title": "未在末尾附「下一步建议」",
                "detail": "未在实质性回复末尾主动提醒下一环节与 /jawk-work 调用口令。",
            })

    if exempt:
        grade = "exempt"
    elif any(v["severity"] == "P0" for v in violations):
        grade = "violation_p0"
    elif violations:
        grade = "warning"
    else:
        grade = "compliant"

    return {
        "conversation_id": cid,
        "title": title or "(未命名会话)",
        "status": status,
        "steps": steps,
        "user_turns": user_turns,
        "last_modified": datetime.datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M"),
        "first_user_preview": first_user_preview,
        "user_called_jawk": user_called_jawk,
        "skills_read": skills_read,
        "subagent_count": len(subagent_roles),
        "subagent_roles": subagent_roles[:6],
        "contracts": [os.path.basename(x) for x in contracts],
        "contract_audits": contract_audits,
        "specs": [os.path.basename(x) for x in specs],
        "code_files_count": len(code_touched),
        "test_files_count": len(test_touched),
        "prod_deploy_files": [os.path.basename(x) for x in prod_deploy_touched],
        "ran_test": ran_test,
        "ran_ship": ran_ship,
        "gap_mentions": gap_mentions,
        "next_mentions": next_mentions,
        "plain_mentions": plain_mentions,
        "grade": grade,
        "violations": violations,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24.0, help="Lookback window in hours (default: 24)")
    ap.add_argument("--workspace", default=DEFAULT_WORKSPACE_KEYWORD, help="Optional workspace URI substring filter")
    ap.add_argument("--exclude-id", action="append", default=[], help="Conversation IDs to exclude")
    args = ap.parse_args()

    now = datetime.datetime.now()
    cutoff = (now - datetime.timedelta(hours=args.hours)).timestamp()
    exclude = set(args.exclude_id)
    cur_cid = os.environ.get("ANTIGRAVITY_CONVERSATION_ID")
    if cur_cid:
        exclude.add(cur_cid)

    if not os.path.isfile(DB_PATH):
        print(json.dumps({"error": f"DB not found: {DB_PATH}"}))
        sys.exit(1)

    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    rows = conn.execute(
        """
        SELECT conversation_id, title, last_modified_time, workspace_uris, status, parent_conversation_id, step_count
        FROM conversation_summaries
        WHERE (parent_conversation_id IS NULL OR parent_conversation_id = '')
        ORDER BY last_modified_time DESC
        LIMIT 80
        """
    ).fetchall()

    sessions = []
    for cid, title, lmt, ws, status, parent, steps in rows:
        if cid in exclude:
            continue
        if args.workspace and args.workspace not in str(ws or ""):
            continue
        if title and ("Jawk-Work 巡检" in title or "jawk-work 定时巡检" in title):
            continue
        tp = os.path.join(BRAIN_DIR, cid, ".system_generated/logs/transcript.jsonl")
        if not os.path.isfile(tp):
            continue
        mt = os.path.getmtime(tp)
        if mt < cutoff:
            continue
        res = analyze_conversation(cid, title, status, steps or 0, mt)
        if res:
            sessions.append(res)

    summary = {
        "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
        "window_hours": args.hours,
        "total_sessions": len(sessions),
        "compliant": sum(1 for s in sessions if s["grade"] == "compliant"),
        "exempt": sum(1 for s in sessions if s["grade"] == "exempt"),
        "warning": sum(1 for s in sessions if s["grade"] == "warning"),
        "violation_p0": sum(1 for s in sessions if s["grade"] == "violation_p0"),
        "violation_counts_by_code": {},
    }
    for s in sessions:
        for v in s["violations"]:
            c = v["code"]
            summary["violation_counts_by_code"][c] = summary["violation_counts_by_code"].get(c, 0) + 1

    print(json.dumps({"summary": summary, "sessions": sessions}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
