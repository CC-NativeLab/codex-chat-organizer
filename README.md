![Codex 对话收纳师，侧栏太乱？放着我扫！Cici 挥着扫帚把散落的对话扫进项目文件夹](/../readme-media/cover.webp)

# Codex 对话收纳师 · 一句话，把聊天放回对应的项目

昨天叫「纸飞机」，今天叫「纸飞」，写代码时又叫它 PaperJet。一个项目起了三个名，找段对话得搜三遍。

告诉收纳师这几个名字指的是同一个项目，它就能帮你把散落的对话放到一起。每条聊天都能单独打开，拿不准的先留在原位。

**[↓ 下载 codex-chat-organizer.zip · 19.7 KB](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/codex-chat-organizer.zip?raw=true)**

## 把 ZIP 拖进 Codex，发这一句就能装

![安装示意，先把下载的 ZIP 拖进 Codex 桌面端，发下面的安装口令，再选多久提醒一次](/../readme-media/start.webp)

```plaintext
请读压缩包里的 SKILL.md，帮我安装对话收纳师。装好后问我多久提醒一次。
```

选 **每天、每周、每两周** 或 **先不开**。安装时不会挪动聊天。以后想手动整理，直接说「用对话收纳师先预览一下我的侧栏」。

## 把同一个项目的对话放在一起

![一个项目，仨名字？收纳师把叫法不同的对话放进同一个黄色文件夹](/../readme-media/sort.webp)

试着把项目的别名和你想保留的位置一起说清楚。

> 「纸飞」和 PaperJet 都是「纸飞机」，PixelBay 是「像素岛」。今天我主动发过消息的项目对话帮我置顶。先让我看看你会怎么分。

「纸飞机 × 像素岛」同时提到两个项目，先留给你定。「周末去哪儿骑车」继续当闲聊。看完可以说「按预览整理，那条联动先别动」。

![用仓库里的虚构样例实测，8 条中建议移动 6 条，新增置顶 2 条，1 条待确认](/../readme-media/plan.webp)

*上图节选自本地脚本对 [8 条虚构对话](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/examples/sidebar.json) 的只读预演。置顶需要你明确提出，且能确认是你当天发过消息。*

## 选个时间，让它定期来问你

![到点敲门，点头才扫。收纳师抱着金色闹钟来问要不要整理侧栏](/../readme-media/return.webp)

比如说「每周五下午六点问我一次」。到点后，在收到提醒的那条 Codex 对话里回复就行。

- **整理吧**　这次只把归属明确的散落对话放进已有项目，保留原来的置顶和顺序。
- **先预览**　先看看哪些对话会搬家。
- **这次跳过**　下次照常问。没回复也不会动侧栏。

![安装脚本的实际输出和每周五下午六点的提醒预览，没有创建真实日程](/../readme-media/schedule.webp)

*图中是脚本生成的提醒预览。实际提醒需要 Codex 桌面端支持本地自动化，并由 Codex 确认设置成功。*

**[↓ 下载 codex-chat-organizer.zip · 19.7 KB](https://github.com/CC-NativeLab/codex-chat-organizer/blob/main/codex-chat-organizer.zip?raw=true)**

<details>
<summary>我只有普通 ChatGPT，能用吗？</summary>

可以把 ZIP 发给 ChatGPT，先选提醒偏好，让它写好转交给 Codex 的一句话。安装到本机和实际整理需要有相应权限的 Codex 桌面端。没有侧栏工具时只能给整理建议，没有本地自动化时仍可手动整理。电脑休眠、应用退出或关闭通知可能影响提醒。

</details>

<details>
<summary>怎么改时间或停掉提醒？</summary>

直接说「改成每两周周三上午九点半」或「暂停对话收纳师的提醒」。需要时再说「恢复提醒」。已有日程不会因为重装时选了「先不开」而被取消。

</details>

<details>
<summary>会删除聊天、移动电脑文件或把记录传到 GitHub 吗？</summary>

收纳师处理 Codex 侧栏里的归属和位置，保留每条对话和磁盘上的项目文件。到点只发问，收到本次整理或预览请求才查看侧栏。安装和预演脚本在本机运行，无需把聊天记录提交到这个仓库。实际使用 Codex 时仍适用你的账号和工作区数据设置。

</details>

<details>
<summary>无法上传 ZIP，怎么直接从源码安装？</summary>

也可以把下面两行一起发给 Codex。装好后同样可以选提醒频率。

```text
用 $skill-installer 安装下面的「对话收纳师」。装好后读它的 SKILL.md，问我多久提醒一次，先别查看侧栏。
https://github.com/CC-NativeLab/codex-chat-organizer/tree/main/skills/codex-chat-organizer
```

如需更新，告诉 Codex「帮我升级对话收纳师，保留我改过的内容」。脚本安装需要 Python 3.9 及以上，识别到自定义版本时会先停下。

</details>

创作者 Cici · [CC Native Lab](https://github.com/CC-NativeLab)
