# jawk-work

面向 AI Agent（Claude Code + Antigravity 双端共用）的工程闭环方法论套件，包含总入口路由技能 `jawk-work`、9 个通用底层工程与可视化技能、全局五铁律与路由规则、Claude Code 运行时增强、以及 Antigravity 每日定时合规巡检脚本。

> **安全边界**：本仓库**不含**任何 API Token、Key、完整 `settings.json`、SSH 私钥、个人会话记录或私有业务拓扑信息。

---

## 目录结构

| 路径 | 内容与作用 | 安装目标位置 |
|---|---|---|
| `skills/` | **10 个通用 Skill**（总入口 `jawk-work` + 8 个核心工程技能 + `show-me` 端到端闭环交互图） | 实体放 `~/.agents/skills/`，双软链至 `~/.claude/skills/` 与 `~/.gemini/config/skills/` |
| `rules/CLAUDE.md` | 全局五铁律、三条技术规范、Problem Definition Gate + L2/L3/L4 独立子智能体调研红线、SDD 合同硬门禁、`show-me` 联动与「下一步建议」规则 | `~/.claude/CLAUDE.md` |
| `antigravity/plugins/jawk-global-rules/` | Antigravity 全局规则插件，将 `rules/AGENTS.md` 软链指向 `~/.claude/CLAUDE.md`（双端单一真源） | `~/.gemini/config/plugins/jawk-global-rules/` |
| `antigravity/sidecars/jawk-work-daily-audit/` | 每天 13:00 / 22:00（`Asia/Shanghai`）定时巡检脚本 `audit.py` 与自动化模板 `sidecar.json` | `~/.gemini/config/sidecars/jawk-work-daily-audit/` |
| `claude/statusline.py` | Claude Code 底部状态栏：`[模型] worktree(分支) ±脏文件数` | `~/.claude/statusline.py` |
| `claude/commands/ppcp-v1-compact.md` | 超长会话执行坐标续跑压缩斜杠命令（`/ppcp-v1-compact`） | `~/.claude/commands/ppcp-v1-compact.md` |
| `claude/settings.snippet.json` | 非敏感设置片段（自动压缩 60%、状态栏、禁自动更新），按需手动合并 | 手动合并至 `~/.claude/settings.json` |
| `install.sh` | 一键幂等安装脚本（自动备份已有 `CLAUDE.md`，绝不覆盖你的 `settings.json` 与 Token） | 本机执行 |

---

## 10 个 Skill 一览（显式双轨）

- **总入口**：`jawk-work`（支持 `/jawk-work` 自动判阶段，或 `/jawk-work 排查|对齐|写合同|编码|清场|ship`，按阶段**必读且只读当前 1 个**底层子技能，附专业术语 + 场景化大白话双轨对照）
- **阶段 1 · 问题界定与调研**：`bounded-problem-framing`（L1 局部核查 / L2 深入研究 / L3 决策推演 / L4 实证验证；**L2/L3/L4 强制派 2–4 个独立隔离子智能体**）、`grill-me`
- **阶段 2 · 规格与合同**：`spec-driven-development`（技术 SPEC + 《中文增量合同》，含必填 I/O 声明、风险回滚、铁律二业务可见测试结果、批准边界；生产部署脚本零例外）
- **阶段 3 · 实现与测试**：`test-driven-development`（先看 RED 再 GREEN；可保留回归测试 vs 一次性 Direct Probe）、`fast-polling`（禁 `sleep` 必须快轮询）
- **阶段 4 · 迁移清场**：`direction-change-cleanup`（铁律一：持有面枚举 + 零残留 grep）
- **阶段 5 · 提交合并**：`git-ship`（兼容常规仓与带 `tools/ship-pr.sh` 的双分支流，仅显式调用，永不自动上生产）
- **可视化与通用**：`show-me`（事故现场 / 需求方案端到端闭环交互图，三态切换 + 修前 vs 修后对照）、`working-principles`

---

## 快速安装（macOS / Linux）

```bash
git clone https://github.com/hunter-cao/jawk-work.git ~/dev/jawk-work
bash ~/dev/jawk-work/install.sh
```

> **安装后手动检查 2 件事**：
> 1. 若需要 Claude Code 状态栏和 60% 自动压缩，参照 `claude/settings.snippet.json` 手动把对应字段合并进 `~/.claude/settings.json`（脚本绝不触碰你现有的 API 网关与 Token）。
> 2. 若需启用 Antigravity 每日 13:00 / 22:00 巡检，将 `~/.gemini/config/sidecars/jawk-work-daily-audit/sidecar.json` 中的 `<YOUR_WORKSPACE_PATH>` 替换为你的项目目录路径后，在 Antigravity 的 Automations 面板中手动开启 **`Jawk-Work 巡检日报（13:00 / 22:00）`**。
