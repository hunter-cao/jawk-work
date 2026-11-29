---
name: show-me
description: "事故现场 / 需求方案端到端闭环交互图生成器。当用户显式调用 `/show-me`（可视化某需求、Bug、PR、技术概念或方案链路），或在 `/jawk-work` 调研出方案、SDD 合同评审、PR/交付验收阶段需要让用户直观理解问题本质与方案合理性时使用。输出固定四段式交互图（业务出发点 + 1–5 业务/技术大白话主链 + 正常基线/修前踩坑/修后方案三态切换 + 修前 vs 修后业务可见对照），支持 Antigravity 内联 HTML（generative_ui）及纯文本环境 Mermaid 降级。"
---

# show-me：端到端闭环交互图技能

将任何**业务需求、Bug 事故现场、调研方案、SDD 合同、PR 改动或技术原词**，转化为用户一眼能看懂、可直接用于判断方案合理性与验收交付的**端到端闭环交互图**。

## 适用场景

1. **用户主动调用**：`/show-me`（可跟具体对象，如 `/show-me PR #123`、`/show-me 定时任务调度链路`、`/show-me authResolver 和 router`；无参时针对当前对话正在讨论的核心问题/方案/PR 出图）。
2. **自动联动触发**：由全局规则与 `/jawk-work` 在以下节点自动调用（纯概念一句话问答、单行小改除外）：
   - 带着需求或 Bug 调用 `/jawk-work` 完成调研、排查并输出方案时；
   - SDD / 中文增量合同评审时；
   - PR / TDD 交付验收时。

## 事实源硬纪律

- **先核查真实源码 / git / 日志再画图**：图中的文件名、行号、函数名、状态名与行为必须来自真实读取的结果，严禁凭记忆猜测编造。
- **不把文字全文抄进图里，也不把图里细节在正文重复铺一遍**：图承担「一眼看懂全链路与修前/修后对照」的主体，正文只需简洁导读与补充结论。
- **技术原词一律配大白话**：绝不隐藏底层原词（如 `resolveOauth()`、`pick()`、`cron_fires`、`cid`），也绝不裸丢黑话——每个技术环节必须讲清「大白话是什么 + 在整条链路里起什么作用」。

## 固定四段结构（标准版式）

每张交互图固定包含 4 个区域，高度控制在 **≤ 450px**（内联免滚动）：

1. **顶部「业务出发点」＋ 右上「三态切换」**
   - 左侧：标题 + 1–2 句大白话交代真实业务需求或故障痛点（为什么要做/为什么值得修）。
   - 右侧：三态切换按钮（**默认停在「修前·踩坑现场」**，切换时自动聚焦故障/修复核心节点）：
     - `正常基线`：系统平时无故障时的标准走法；
     - `修前·踩坑现场`（红框 `var(--error)` 高亮）：标出原 bug/卡点具体在哪一步爆发、为什么坏、导致什么业务后果（新需求场景标出现状在哪一步卡住）；
     - `修后·本轮方案`（绿框 `var(--success)` 高亮）：标出同一场景下方案改在哪一步、如何兜底、业务上呈现什么效果。
   - **多子链路适配**：若同一需求/PR 包含 2–3 条独立子链路（如链路 A + 链路 B），在顶部右上角增设一行轻量「子链路切换」标签，每条子链路各自具备完整三态，绝不把多条链路硬堆成超高卡片。
   - **纯机制讲解适配**：若用户仅对现有系统机制调用 `/show-me`（无修前/修后改动），三态可自然适配为「正常主路径 / 异常触发路径 / 边界兜底路径」。

2. **中段「端到端 1–5 环节主链」**（5 列横向卡片）
   - 把**业务环节**与**技术环节**串成闭环（`1·业务` / `2·技术` / `3·踩坑点` 或 `3·修复点` / … / `5·业务结果`）。
   - 卡片只放简短标签、节点名与核心原词副标（保持紧凑不换行撑高）；点击任一卡片即选中并在左下栏展开详情。

3. **左下「当前环节大白话解读」**（7/12 宽）
   - 节点标题 + 右上角真实源码定位胶囊（如 `subscription.mjs:489`）；
   - 高亮一行 **`大白话：...`**（一句说透这个技术原词是什么、在全流程中起什么作用）；
   - 1–2 句具体动作说明（当前模式下这一步真实发生了什么）。

4. **右下「修前 vs 修后 业务可见对照」**（5/12 宽）
   - 红边块：`修前：...`（原业务惨状或现状缺口）；
   - 绿边块：`修后：...`（方案落地后的业务可见效果）；
   - 底行验收线：方案阶段写「预期 TDD 验收线」，PR/交付阶段写「TDD 新增用例数 + CI 实测结果」。

## 呈现方式（按运行环境自动择优）

### A. 支持内联交互 UI 的环境（如 Antigravity，优先）

严格遵循 `generative_ui` 规范：
1. 用 `write_file` 将自包含 `.html` 写入当前对话的 `<Artifact Directory Path>/show-me-<slug>.html`，并设置 `ArtifactMetadata: { UserFacing: true, RequestFeedback: false, Summary: "..." }`（**严禁写到 `/tmp`**）。
2. `<head>` 仅引入白名单 Tailwind：`<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>`（不引其他外链 CDN）。
3. `<body>` 采用无外框 flush inline 布局：`<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">`。
4. **仅使用语义主题 CSS 变量**（`--card`、`--card-border`、`--content`、`--foreground`、`--muted-foreground`、`--primary`、`--primary-foreground`、`--success`、`--warning`、`--error`），禁止硬编码明暗背景色、禁止覆写 `:root`，正文字号 ≥ 12px（`text-xs`）。
5. 在回复正文中使用 `<agent-embed src="file:///<Artifact Directory Path>/show-me-<slug>.html"></agent-embed>` 直接内联呈现（不要加 `height` 属性）。

#### 精简 HTML 骨架参考

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">
  <div class="py-1.5 space-y-2.5 text-xs">
    <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-[var(--card-border)]">
      <div class="min-w-0">
        <div class="font-medium text-[var(--foreground)]"><!-- 标题 --></div>
        <div class="text-[11px] text-[var(--muted-foreground)] mt-0.5"><!-- 业务出发点（1-2 句大白话） --></div>
      </div>
      <div class="flex items-center gap-1 shrink-0" id="tabs">
        <button data-mode="normal" class="tab-btn px-2 py-1 rounded border text-xs transition cursor-pointer">正常基线</button>
        <button data-mode="before" class="tab-btn px-2 py-1 rounded border text-xs transition cursor-pointer">修前·踩坑现场</button>
        <button data-mode="after" class="tab-btn px-2 py-1 rounded border text-xs transition cursor-pointer">修后·本轮方案</button>
      </div>
    </div>
    <div class="grid grid-cols-5 gap-1.5 items-stretch" id="pipeline"></div>
    <div class="grid grid-cols-12 gap-2">
      <div class="col-span-7 rounded-md border border-[var(--card-border)] bg-[var(--card)] p-2.5 space-y-1.5">
        <div class="flex items-center justify-between gap-2">
          <span class="font-medium text-[var(--foreground)]" id="detail-title"></span>
          <span class="font-mono text-[11px] px-1.5 py-0.5 rounded bg-[var(--content)] text-[var(--muted-foreground)] shrink-0" id="detail-file"></span>
        </div>
        <div class="text-[11px] text-[var(--primary)]" id="detail-plain"></div>
        <p class="text-[var(--muted-foreground)] leading-relaxed" id="detail-desc"></p>
      </div>
      <div class="col-span-5 rounded-md border border-[var(--card-border)] bg-[var(--card)] p-2.5 space-y-1.5">
        <div class="font-medium text-[var(--foreground)]">修前 vs 修后 业务可见对照</div>
        <div class="space-y-1.5 text-[11px] leading-snug">
          <div class="p-1.5 rounded bg-[var(--content)] border-l-2 border-[var(--error)]">
            <span class="font-medium text-[var(--error)]">修前：</span>
            <span class="text-[var(--muted-foreground)]" id="cmp-before"></span>
          </div>
          <div class="p-1.5 rounded bg-[var(--content)] border-l-2 border-[var(--success)]">
            <span class="font-medium text-[var(--success)]">修后：</span>
            <span class="text-[var(--muted-foreground)]" id="cmp-after"></span>
          </div>
          <div class="text-[var(--muted-foreground)] pt-0.5 flex items-center justify-between" id="verify-line"></div>
        </div>
      </div>
    </div>
  </div>
  <!-- 内联脚本：DATA = { normal, before, after }，默认 mode='before' 并自动 focus 到故障/修复环节 -->
</body>
</html>
```

### B. 纯文本 / CLI 环境（无内联 HTML 时自动降级）

等价输出以下 4 段 Markdown（严禁省掉三态对照或大白话释义）：
1. **业务出发点**（1–2 句大白话）；
2. **端到端 1–5 环节主链**（`flowchart LR` Mermaid 图，节点用引号包裹特殊字符）；
3. **各环节大白话与源码定位表**（`环节 | 原词 | 大白话与全流程作用 | 源码位置`）；
4. **三态对照表**（`正常基线 | 修前·踩坑现场 | 修后·本轮方案` + 预期/实测验收线）。
