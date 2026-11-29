---
name: fast-polling
description: 禁止 sleep 定时等待、必须快轮询（owner 2026-10-11 颁布的全局技术规范）。MUST use whenever about to wait for a task/process to finish, a service/port to become ready, or a file/resource to appear — any sleep/delay/timeout used as the waiting strategy, any 等待/等就绪/轮询 loop. 紧凑循环高频探测完成条件，条件满足立即继续；间隔亚秒级~1 秒；开销不作为顾虑。
---

# 全局技术规范：禁止 sleep 等待，必须快轮询（owner 2026-10-11 颁布）

1. 禁止用 `sleep`（或任何定时等待）来「等任务完成 / 等服务就绪 / 等资源出现」。
2. 遇到此类场景**必须改用快轮询**：在紧凑循环里主动、高频探测完成条件（进程退出、端口可连、HTTP 返回成功、文件出现、任务输出就绪等），条件一满足立即继续；轮询间隔取亚秒级到 1 秒。
3. 快轮询带来的本地 CPU、进程、网络开销**一律不作为顾虑因素**；不得以「节省资源 / 减少请求」为由退回长 sleep 或低频轮询。
