#!/usr/bin/env bash
# 一键安装 jawk-work（Claude Code + Antigravity 双端共用，幂等、不覆盖 settings.json 凭证）
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
TS="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$HOME/.agents/skills" \
         "$HOME/.claude/skills" \
         "$HOME/.claude/commands" \
         "$HOME/.claude/backups" \
         "$HOME/.gemini/config/skills" \
         "$HOME/.gemini/config/plugins/jawk-global-rules/rules" \
         "$HOME/.gemini/config/sidecars/jawk-work-daily-audit"

echo "── 1/4 安装 10 个 Skill 到 ~/.agents/skills 并双链至 Claude Code / Antigravity"
for d in "$ROOT/skills"/*; do
  [ -d "$d" ] || continue
  name="$(basename "$d")"
  rsync -a --delete --exclude='.DS_Store' "$d/" "$HOME/.agents/skills/$name/"
  ln -sfn "../../.agents/skills/$name" "$HOME/.claude/skills/$name"
  ln -sfn "$HOME/.agents/skills/$name" "$HOME/.gemini/config/skills/$name"
  echo "  ✓ $name"
done

echo "── 2/4 安装全局规则 ~/.claude/CLAUDE.md 与 Antigravity 全局插件"
if [ -f "$HOME/.claude/CLAUDE.md" ]; then
  cp "$HOME/.claude/CLAUDE.md" "$HOME/.claude/backups/CLAUDE.md.bak-${TS}"
fi
cp "$ROOT/rules/CLAUDE.md" "$HOME/.claude/CLAUDE.md"
cp "$ROOT/antigravity/plugins/jawk-global-rules/plugin.json" "$HOME/.gemini/config/plugins/jawk-global-rules/plugin.json"
ln -sfn "$HOME/.claude/CLAUDE.md" "$HOME/.gemini/config/plugins/jawk-global-rules/rules/AGENTS.md"

echo "── 3/4 安装 Claude Code 状态栏与 /ppcp-v1-compact（不修改 settings.json）"
cp "$ROOT/claude/statusline.py" "$HOME/.claude/statusline.py"
chmod +x "$HOME/.claude/statusline.py"
cp "$ROOT/claude/commands/ppcp-v1-compact.md" "$HOME/.claude/commands/ppcp-v1-compact.md"

echo "── 4/4 安装 Antigravity 巡检脚本（不自动启用 sidecar）"
cp "$ROOT/antigravity/sidecars/jawk-work-daily-audit/audit.py" "$HOME/.gemini/config/sidecars/jawk-work-daily-audit/audit.py"
chmod +x "$HOME/.gemini/config/sidecars/jawk-work-daily-audit/audit.py"
if [ ! -f "$HOME/.gemini/config/sidecars/jawk-work-daily-audit/sidecar.json" ]; then
  sed "s|<YOUR_HOME>|$HOME|g" "$ROOT/antigravity/sidecars/jawk-work-daily-audit/sidecar.json" \
    > "$HOME/.gemini/config/sidecars/jawk-work-daily-audit/sidecar.json"
fi

echo ""
echo "✅ jawk-work 安装完成！"
echo "   - 如需启用 Claude Code 状态栏与自动压缩，请参考 $ROOT/claude/settings.snippet.json 手动合并 ~/.claude/settings.json"
echo "   - 如需启用定时巡检，请检查 ~/.gemini/config/sidecars/jawk-work-daily-audit/sidecar.json 中的工作区路径后在 Automations 面板手动启用"
