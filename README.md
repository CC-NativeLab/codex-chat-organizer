![Codex 对话收纳师。侧栏太乱？放着我扫！](/../readme-media/cover.webp)

# Codex 对话收纳师

**你的聊天，它来收。你的习惯，它会记。**

跟 Codex 说 **「帮我整理侧栏」**，它会把同一项目的聊天归到一起。遇到值得置顶的对话，会先问你要不要留在最上面。

**[↓ 下载 codex-chat-organizer.zip · 64.1 KB](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/codex-chat-organizer.zip?raw=true)**

![64.1 KB 的 Agent Skill。Codex 理解语境，Python 在本机预演和核对。](/../readme-media/stack.webp)

## 把 ZIP 发给 Codex，回「开始」

![安装步骤。发送 ZIP，回复开始，选择提醒频率。](/../readme-media/start.webp)

不用解压，直接把 ZIP 拖进 **Codex 桌面端**。首次安装时，收纳师会尝试置顶这条对话，方便你以后回来接着聊。也可以回「只安装，不置顶」。

<details>
<summary>安装画面、项目链接和旧版升级</summary>

![安装示意。侧栏置顶当前对话，Codex 询问提醒频率。](/../readme-media/welcome.webp)

也可以把下面的项目链接发给 Codex。

```text
https://github.com/CC-NativeLab/codex-chat-organizer
```

装过旧版就发新版 ZIP，说「帮我升级」。收纳师会先备份能识别的原版，保留提醒设置。自行改过的版本不会被覆盖。

安装脚本需要 Python 3.9 或更新版本。普通 ChatGPT 可以帮你准备指令，实际整理需要桌面端权限。不能移动时只给方案，不能安全置顶时保留原位。

</details>

## 按项目归类，记住你的习惯

![同一个项目，对话放一起。](/../readme-media/scene-sort.webp)

写代码时叫「花店小程序」，写文案时叫「小满鲜花」。收纳师认出是同一个项目，就把两条聊天都放进 **「小满花店」**。

![侧栏示例。购物车和新品文案已归入小满花店，仍可分别打开。](/../readme-media/plan.webp)

你可以让它记住这两个名字，也可以指定哪些项目别动。以后聊天多了，想把开发和运营分开，先看建议，**选好再搬**。

<details>
<summary>看花店的分类和拆分示例</summary>

![记住分类习惯，保护指定项目。](/../readme-media/scene-memory.webp)

说「以后这两个名字都归到小满花店」，就能在本机记住。简称容易撞名，也可以只记一条对话的归属。

![偏好示例。记住两个别名，保护甜品屋。](/../readme-media/prefs.webp)

「这次别动甜品屋」只跳过一次，「以后都别动甜品屋」会持续保护它的聊天和置顶。规则可以随时查看、忘记或解除。

![开发和运营分开更好找。](/../readme-media/scene-split.webp)

![拆分示例。商城开发和门店运营各两条，联名活动保留原位。](/../readme-media/groups.webp)

回「只把商城开发那两条移过去」，其余就不动。没有合适的项目时先建议名称，无法嵌套时建议同级放置。

</details>

## 找回旧对话，接着往下做

![忘了标题也能按内容查找。](/../readme-media/scene-search.webp)

**「之前说退钱的那条对话在哪？」** 收纳师顺着「原路退回」这句话，找到了标题叫「支付测试」的对话。

![查找示例。根据原路退款的记录找到支付测试。](/../readme-media/found.webp)

再问 **「上次做到哪了？」** 它会对照花店的几条聊天，告诉你购物车已验收，退款还差一项没测。直接回「接着测退款」就行。

<details>
<summary>看进度回顾和置顶建议</summary>

![回顾项目进度，接着往下做。](/../readme-media/scene-recap.webp)

它只在你指定的范围内查找，最多列出 3 条线索，不移动聊天。进度说不准的地方，会标明「待确认」。

![进度示例。购物车已验收，退款还要再测，配送范围待确认。](/../readme-media/status.webp)

![收纳师说明推荐理由，由你挑选置顶。](/../readme-media/scene-pin.webp)

比如退款明天就要交付，「支付测试」就值得置顶。整理前，它会从近 7 天你发过消息的对话里，优先推荐关键任务和最近聊的那条，最多 3 条。当前对话、已有置顶和只有后台更新的对话都会跳过。

![置顶建议示例。支付测试即将交付，首页配色是最近聊过的内容。](/../readme-media/pick.webp)

回编号或直接说标题即可。有推荐就等你选，也可以说「只整理，不置顶」。没有合适的推荐就按原要求归类。

</details>

## 整理前先问你，整理后可以撤销

![到点先问你，要整理侧栏吗？](/../readme-media/scene-reminder.webp)

安装时可以选 **每天、每周、每两周** 提醒，或者先不开。到点后，Codex 会在原对话里问你要不要整理。回「先预览」只看方案，不回复就不查看侧栏。

![提醒示例。每周五下午六点在原对话里询问，输入框里的回复尚未发送。](/../readme-media/reply.webp)

回 **「整理吧」**，整理完就能看到哪些聊天挪了位置。若你同意在本机保存最近一次的位置记录，还能说「撤销上次整理」。后来手动挪过的聊天不会被搬回去。

<details>
<summary>看整理报告、撤销和清理旧置顶的示例</summary>

![先看报告，再决定要不要撤销。](/../readme-media/scene-report.webp)

![报告示例。共改动三条，用户后来手动挪了一条，只恢复其余两条。](/../readme-media/result.webp)

先问「能撤销哪些？」就能预览。撤销只恢复有记录、能核实的项目归属和置顶，受保护的项目会跳过。项目名称、分类结构、聊天正文和电脑文件都不变。

![置顶挤满了？挑几条放回去。](/../readme-media/scene-stale.webp)

问「哪些置顶我很久没聊了？」才会检查。置顶和未发言都满 30 天才会推荐取消，置顶时间不明的只列给你核对。

![旧置顶示例。夏季活动的聊天已有 46 天没发言，等待本人选择。](/../readme-media/older.webp)

只有明确选中才取消置顶，对话仍在原项目里。当前对话、安装入口和受保护的聊天都会跳过。

</details>

<details>
<summary>怎么改提醒？本机会保存什么？</summary>

说「这次跳过」，下次照常提醒。也可以说「每周五下午六点问我」或「暂停整理提醒」，以 Codex 确认设置成功为准。没收到时，检查本地自动化、应用运行状态、电脑休眠和通知设置。

每条聊天仍然独立，不合并、不删除。移动可能改变后续工作的项目上下文，电脑文件留在原处。你同意保存的偏好和撤销记录按用户空间分开，只保留必要的标识、别名和位置，不存聊天正文。两类记录可分别清除。

</details>

**[↓ 下载 codex-chat-organizer.zip · 64.1 KB](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/codex-chat-organizer.zip?raw=true)**

*界面按 Codex 桌面端还原，使用虚构项目和本机试跑结果。提醒为手动试跑，实际操作取决于桌面端权限。*

用着顺手，欢迎给 [Codex 对话收纳师](https://github.com/CC-NativeLab/codex-chat-organizer) 点颗 Star。

创作者 cicilab
