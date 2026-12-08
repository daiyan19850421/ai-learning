# Cursor 与 AI 使用教程

核对日期：2026-11-25。操作以当天能打开的 [Cursor 文档](https://cursor.com/docs) 为准。快捷键可以在本机改绑，和文档不一致时以本机 Keyboard Shortcuts 为准。

简体中文文档在同一路径前加 `/cn/`，例如 [https://cursor.com/cn/docs/agent/overview](https://cursor.com/cn/docs/agent/overview)。下面链接用英文原文，便于和文档更新对照。

你的系统是 macOS，下文快捷键按 Mac 书写。帮助页明确写出的 Windows / Linux 对照只有几条：打开侧栏是 `Ctrl+I`（`Ctrl+L`、`Ctrl+K` 也会打开），模式菜单是 `Ctrl+.`，循环模式是 `Shift+Tab`，循环模型是 `Ctrl+/`，接受 Tab 补全仍是 `Tab`，逐词接受是 `Ctrl+→`。其余键位不要自行把 `Cmd` 全部换成 `Ctrl`，打开快捷键设置核对。

## 这份教程解决什么问题

学完后，你应能在 Cursor 里独立完成下面这条回路，并且说得出每一步为什么这样做：

1. 按任务性质选择 Tab、Ask、Agent、Plan 或 Debug。
2. 用可检查的任务规格发起一次对话（目标、约束、上下文、怎样算做完）。
3. 控制这次请求能看到什么：`@`、规则、新对话、上下文窗口。
4. 看 diff，接受或拒绝改动；方向错了用 checkpoint 回到改动前，再改任务说明。
5. 同一条纠正反复出现时，把它写成规则，而不是每次重新口述。

这是使用方法。模型会变，按钮名称会变，这条回路不变。

## 和已有笔记的关系

[notes/what-to-learn/0001-结构化Prompt设计.md](../../notes/what-to-learn/0001-结构化Prompt设计.md) 练的是任务规格本身：角色、任务、约束、上下文、输出格式。本教程默认你已经读过或正在读那一篇，不再重讲通用 Prompt 理论。

本教程把那套规格放进 Cursor 的具体界面里：哪种界面对应哪种任务、上下文从哪里进来、改动落在文件上之后怎样核对。

## 怎么学

一课一次。顺序是：

1. 读该课的「要建立的判断」和「操作事实」。
2. 打开该课列出的官方文档，对照本课里可能过时的句子。产品更新后，以官方页为准。
3. 做该课的实践。结果写在你自己的 [练习记录.md](./练习记录.md)（文件不预置，第一课由你创建）。
4. 该课完成标准都打勾后，再进下一课。

练习默认在本仓库 `ai-learning` 里做。会改文件的练习只允许改 `plans/cursor/练习记录.md`。教程正文不要让 Agent 改。

## 课表

| 课 | 文件 | 你要学会的判断 |
| --- | --- | --- |
| 1 | [01-认路.md](./01-认路.md) | 五种界面各自改不改文件、一次对话里消息和 diff 怎么发生 |
| 2 | [02-把任务说清楚.md](./02-把任务说清楚.md) | 先选模式，再写可检查的任务；大改走 Plan，难定位的 bug 走 Debug |
| 3 | [03-上下文与规则.md](./03-上下文与规则.md) | 这次请求能看到什么；哪些说明只说一次，哪些要写成规则 |
| 4 | [04-审查与纠偏.md](./04-审查与纠偏.md) | 看 diff、用 checkpoint、命令批准；错了改任务说明还是叠一句跟进 |
| 5 | [05-连贯练习.md](./05-连贯练习.md) | 把前四课串成一次只改练习记录的完整操作 |

## 总完成标准

- [ ] 第 1–4 课的完成标准都已勾选，证据在 `练习记录.md`
- [ ] 第 5 课的七步都做过，练习记录里有你自己写的三条默认用法
- [ ] 能不看教程回答：Ask 和 Agent 的差别、什么时候新开聊天、checkpoint 还原的是什么、规则为什么不影响 Tab

## 本教程点到但不展开

这些功能存在，日常第一轮不必配置。需要时直接读对应文档。

| 功能 | 它做什么 | 文档 |
| --- | --- | --- |
| Agents Window | 以 Agent 为中心的另一套界面，用来并行看多个 Agent。打开：命令面板搜索 `Open Agents Window` | [Agents Window](https://cursor.com/docs/agent/agents-window) |
| Cloud Agents | 在隔离虚拟机里克隆仓库、开分支、提 PR。输入框里选 Cloud。免费档和 Plus 没有 | [Cloud Agents](https://cursor.com/docs/cloud-agent) |
| Skills | 把反复使用的做法收成一份 `SKILL.md`，用 `/` 调用 | [Skills](https://cursor.com/docs/skills) |
| Hooks | 在 Agent 循环的固定阶段跑你的脚本 | [Hooks](https://cursor.com/docs/hooks) |
| MCP | 把外部工具和数据源接进 Agent | [MCP](https://cursor.com/docs/mcp) |
| Bugbot / Agent Review | PR 或本地改动的自动评审。规则文件是 `.cursor/BUGBOT.md`，不读 `.cursor/rules` | [Bugbot](https://cursor.com/docs/bugbot) |
| 用量与模型价格 | 选模型会改变速度、能力和扣费。价目以文档当天页面为准，不要记教程里的数字 | [Models & Pricing](https://cursor.com/docs/models-and-pricing) |

名称对照，避免和旧教程冲突：

- **Composer** 现在是模型名（例如 Composer 2.5），不是聊天面板的名字。
- **Background Agents** 已改名为 **Cloud Agents**。
- **Inline Edit**（旧的编辑器内 `Cmd+K` 提示条）已退役。现行行为见第 1 课。
- **Max Mode** 只存在于旧的按请求计费套餐。现行套餐没有这个开关。更大的上下文窗口仍然更占用用量。

## 技巧索引

做完五课后再用这张表回忆，不要跳过课文只背表。

| 情况 | 做法 |
| --- | --- |
| 你正在手写，只差后面几个 token | Tab。接受 `Tab`，拒绝 `Esc` 或继续打字 |
| 只想看懂，不能改文件 | Ask |
| 改动范围你已经能写清 | Agent，写清改哪里、不要动哪里、怎样算做完 |
| 多种做法、多个文件、需求还没定 | Plan。批准后再 Build |
| 能复现，但读代码看不出原因 | Debug，写清现象、步骤、期望和实际 |
| 知道相关文件 | `@` 该文件或文件夹 |
| 不知道相关文件 | 不要乱 `@`，让 Agent 自己搜 |
| 换了一件不相关的事 | 新开聊天（`Cmd+N` 或 `Cmd+R`） |
| 改动方向错了 | Restore Checkpoint，把任务写具体再跑 |
| 只错一个约束 | 一条跟进，只改那一条 |
| 同一条纠正出现第三次 | 收成项目规则或写进 `AGENTS.md` |
