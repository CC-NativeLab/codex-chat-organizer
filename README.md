![Codex 对话收纳师，侧栏太乱？放着我扫！一句话，把聊天放回项目。](/../readme-media/cover.webp)

# Codex 对话收纳师 · 把同一项目的聊天放在一起

昨天跟 Codex 聊需求，今天开了新对话改设计。等到要找那版登录页，光翻侧栏就得翻半天。

告诉收纳师哪些聊天属于同一个项目。整理好以后，打开那个项目就能分别接着聊。**聊天记录保留原样，拿不准的先不动。**

**[↓ 下载 codex-chat-organizer.zip · 19.7 KB](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/codex-chat-organizer.zip?raw=true)**

## 把 ZIP 拖进 Codex 桌面端，发下面这句话

![使用示意。把 ZIP 拖进 Codex，发一句话安装，再选多久提醒一次。](/../readme-media/start.webp)

```plaintext
请读压缩包里的 SKILL.md，帮我安装对话收纳师。装好后问我多久提醒一次。
```

**安装时，先选多久提醒一次。** 这是 Codex 在测试环境里装好后问的原话。

> 大扫帚到岗了！多久问你一次，要不要整理 Codex 侧栏？
>
> 每天一次 · 每周一次 · 每两周一次 · 先不开

想每周收拾一次，就回「每周五下午六点问我」。等 Codex 确认设置成功就行。选「先不开」也能随时手动整理。

## 一句话，把散落的聊天放回项目

![Codex 对话收纳师。同一个项目，对话放一起。从聊需求到改设计，都在一个项目里找。](/../readme-media/sort.webp)

比如你做的应用叫「纸飞机」，有时简称「纸飞」，写代码时又叫 PaperJet。你可以这样说。

> 把「纸飞」和 PaperJet 的聊天都放进「纸飞机」项目，今天我主动聊过的置顶。先给我看看，别急着搬。

![虚构样例预演。首次打开引导和推送文案都归入纸飞机，周末骑车留在原位，联动项目等你确认。](/../readme-media/plan.webp)

*用 8 条虚构对话跑出的预览节选。*「首次打开引导」和「推送文案」放在一起，周末骑车的闲聊留在原处。联动方案涉及两个项目，等你来定。

看完可以说「按预览整理，联动那条先放着」。

## 到了约好的时间，Codex 会问你这次要不要整理

![Codex 对话收纳师。每天、每周或每两周都可以。到点先问你，你说整理吧才动手。](/../readme-media/return.webp)

假设你约了每周五下午六点。到时间，Codex 会在你设置提醒的那条对话里发来这句话。

![Codex 提醒实测原文。🧹 大扫帚来报到。要不要整理一下 Codex 侧栏？回「整理吧」「先预览」或「这次跳过」。](/../readme-media/schedule.webp)

*上图为手动运行提醒指令后，Codex 实际回复的原文排版。*

- 回 **「整理吧」**，把归属明确的散落对话放进已有项目，保持原来的置顶。
- 回 **「先预览」**，只看整理方案，等你确认。
- 回 **「这次跳过」**，这次不动，下次照常问。

**没回复就不查看侧栏，也不移动任何聊天。** 想改时间，直接说「改成每两周周三上午九点」。想停下来，就说「暂停整理提醒」。

**[↓ 下载 codex-chat-organizer.zip · 19.7 KB](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/codex-chat-organizer.zip?raw=true)**

<details>
<summary>能用普通 ChatGPT 安装吗？为什么没有收到提醒？</summary>

真正安装到电脑、查看侧栏和移动聊天，需要 Codex 桌面端提供相应权限。普通 ChatGPT 可以帮你写好安装要求，再交给桌面端。

定时提醒还需要本地自动化功能。只看到时间预览时，预约尚未完成。等 Codex 确认设置成功后，再按约定时间查看原对话。电脑休眠、应用退出或关闭通知都可能影响收到提醒。

</details>

<details>
<summary>会改电脑文件或删除聊天吗？</summary>

收纳师整理的是侧栏里对话的归属和位置。每条聊天仍然独立，磁盘上的项目文件也留在原处。没有明确要求时不会改变置顶。无需把聊天记录上传到 GitHub。

</details>

<details>
<summary>源码、示例和其他安装方式</summary>

[查看源码](https://github.com/CC-NativeLab/codex-chat-organizer/tree/main) · [虚构样例](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/examples/sidebar.json) · [MIT 许可](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/LICENSE)

不能拖入 ZIP 时，也可以把下面两行一起发给 Codex。

```text
用 $skill-installer 安装下面的「对话收纳师」。装好后读它的 SKILL.md，问我多久提醒一次，先别查看侧栏。
https://github.com/CC-NativeLab/codex-chat-organizer/tree/main/skills/codex-chat-organizer
```

</details>

创作者 Cici · [CC Native Lab](https://github.com/CC-NativeLab)
