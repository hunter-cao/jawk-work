#!/usr/bin/env python3
"""Status line for Claude Code TUI: [model] worktree(branch) ±dirty"""
import json
import os
import subprocess
import sys

d = json.load(sys.stdin)
cwd = (d.get("workspace") or {}).get("current_dir") or d.get("cwd") or os.getcwd()
model = (d.get("model") or {}).get("display_name", "")


def git(*a):
    try:
        return subprocess.run(["git", *a], cwd=cwd, capture_output=True,
                              text=True, timeout=2).stdout.strip()
    except Exception:
        return ""


branch = git("rev-parse", "--abbrev-ref", "HEAD")
root = git("rev-parse", "--show-toplevel")
wt = os.path.basename(root) if root else os.path.basename(cwd)
st = git("status", "--porcelain")
dirty = len([x for x in st.split("\n") if x.strip()])
print(f"[{model}] {wt}({branch}) ±{dirty}")
