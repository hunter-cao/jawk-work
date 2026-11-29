---
name: git-ship
description: git 提交合并推送一条龙，仅显式调用（/git-ship）。仓库带 tools/ship-pr.sh 时，目标为默认分支走 PR＋本地 merge queue 流。
---

# git-ship：提交合并推送一条龙

> 适配说明：兼容 `origin/HEAD=main` 但 `tools/ship-pr.sh` 恒落 `dev` 的双分支流仓库。

一次调用完成：commit → merge → push → 切回工作分支。**可带参数指定合并目标分支**：`/git-ship <分支名>` 合并到该分支；无参数=默认分支（常规仓取 `origin/HEAD`；**命中 `tools/ship-pr.sh` 的双分支仓库恒以 `dev` 为日常落点，不触发生产 deploy**）。用户调用本 skill 就等于授权了本次提交与推送，过程中不要逐步请求确认；但「必须停下来」一节是硬边界——停在那里报告，不要自行绕过或补救。

## 0. 预检（只读，一组并行跑完）

```bash
git status --porcelain=v1 -b
git branch --show-current
git remote -v
git rev-parse --git-dir          # 输出以 .git/worktrees/ 结尾 → 本 session 在 worktree 里
git log --oneline -10            # 看仓库的 commit message 语言与风格
git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null || git ls-remote --symref origin HEAD   # 默认分支
test -x tools/ship-pr.sh && echo PR-QUEUE-FORM   # 命中 → 本仓库默认分支走 C 路径（PR＋本地 merge queue）
```

从中确定：当前分支、目标分支 `<target>`（= 调用参数，缺省取默认分支 `<default>`，通常 main 或 master）、改动清单、message 风格（历史用中文就写中文，用 conventional commits 就跟随）。参数分支不存在时停下报告，不要静默回落默认分支。

没有 remote：完成提交后报告「无远端，已提交未推送」并结束。

目标分支存在性校验：`git show-ref --verify refs/heads/<target>` 或远端有 `origin/<target>`；不存在→停下报告。

## 1. 提交

- 没有任何改动：跳过 commit，直接进第 2 步把已有提交合并推走。
- 有改动：默认提交全部当前工作——这就是「一条龙」的语义，不要只挑一部分。例外：
  - `.DS_Store`、`Thumbs.db` 等 OS 垃圾文件：不提交，报告里提一句。
  - 疑似密钥/凭据（`.env`、`id_rsa`、文件名或 diff 内容像 token/key/密码）：停下报告，绝不提交。
  - 单个上百 MB 的文件：停下来问。
- message 从实际 diff 提炼一句话；用户调用时给了 message 就直接用。

## 2. 合并与推送（以下 `<default>` 均读作 `<target>`）

**A. 当前就在 `<target>` 上**：没有合并可做。`git fetch origin` → 本地落后就 `git pull --ff-only`（失败说明远端分叉，停下报告）→ `git push origin <target>`。

**B. 在工作分支上**（常规仓库）：

```bash
git push -u origin <工作分支>     # 先把工作分支推上去保底，后面合并失败也有远端备份
git switch <target>
git pull --ff-only
git merge <工作分支>
git push origin <target>
git switch <工作分支>
```

**B'. 在 desktop app worktree 里**（预检判定，或 `git switch <target>` 因分支被主 checkout 占用而失败）：不要动主 checkout，改用直推完成等价的 ff 合并：

```bash
git push -u origin <工作分支>
git push origin <工作分支>:<target>   # 仅在远端可 fast-forward 时成功；被拒不绕过，停下报告
```

**C. PR＋本地门落 `dev` 流**（预检命中 `tools/ship-pr.sh`，且未传参或参数为 `dev`）：不要直推 `main`（会被 pre-push 钩子拦），第 1 步提交完成后直接：

```bash
bash tools/ship-pr.sh [<工作分支>]
```

（在 macOS 上务必通过 Homebrew `bash` 5 执行，勿用系统 `/bin/bash` 3.2）。脚本内完成：本地质量门全绿 → 推分支 → 建/复用 PR（`base=dev`）→ `gh pr merge --merge` 落 `dev`（不触发生产 `deploy.yml`）。**若命中 `tools/ship-pr.sh` 时调用参数指定了 `main` 或其他非 `dev` 分支，必须停下报告**（上生产须由人明确授权后走 `tools/promote-main.sh`），绝不静默直推或改走 B 路径。

## 必须停下来（只报告，不补救）

- detached HEAD；有进行中的 rebase/merge；不是 git 仓库。
- merge 冲突：`git merge --abort`，`git switch` 回原分支，报告冲突文件清单，停。
- 任何 push 被拒（分叉/权限/保护分支）：报告原因等用户指示。**任何情况不 force push，`--force-with-lease` 也不行。**
- C 路径脚本自身的门：CI 红、最近一次部署红、等待超时——按脚本输出的原因停下报告，不绕过、不重试压过去。
- 疑似密钥（见第 1 步）。
- 停下前把仓库恢复到进入时的分支，abort 掉进行中的操作。

## 汇报

最后一条消息给出全量结果，让用户不用翻中间输出：

- 提交：短 hash + message（多条全列）
- 合并：目标分支（点名参数给定的还是默认）+ ff / merge commit / 已在目标分支跳过 / worktree 直推 / **C 路径 PR 合并（附 PR URL）**
- 推送：分支 → remote 明细；C 路径额外注明「本地门全绿后已 PR 合并落 `dev`（不触发生产 deploy）；上生产须人明令后走 `tools/promote-main.sh` 并按 CD 铁律盯到生产活」
- 当前分支；工作分支保留未删（要删让用户明说）
