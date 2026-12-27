# 对话收纳师｜一句话，收拾你的 Codex 侧栏

**上周那版方案，藏在「改一下」「再试试」还是「最终版 3」里？**

让 Codex 按项目找回散落的对话，把今天你亲自聊过的任务放到最上面。

**[🟢 点这里试用，免登录](https://cc-nativelab.github.io/codex-chat-organizer/)**　·　[下载技能包](https://cc-nativelab.github.io/codex-chat-organizer/codex-chat-organizer.zip)　·　[查看它会做什么](skills/codex-chat-organizer/SKILL.md)

### 复制下面两行，一起发给 Codex 就能开始

```text
用 $skill-installer 安装下面的「对话收纳师」。装好后先预览我的 Codex 侧栏，别移动对话。
https://github.com/CC-NativeLab/codex-chat-organizer/tree/main/skills/codex-chat-organizer
```

看完预览，直接回 **「按这个方案整理，拿不准的先别动。」** 日常使用不需要开终端、填配置或申请额外的 API Key。

[![三个标题里的 PaperJet、纸飞和纸飞机被识别为同一个项目，三条对话都保留。点击试用。](docs/overview.png)](https://cc-nativelab.github.io/codex-chat-organizer/)

## 你怎么说，它怎么收拾

| 你遇到的麻烦 | 直接对 Codex 说 |
| --- | --- |
| 项目改过三次名，聊天散得到处都是 | 纸飞、纸飞机、PaperJet 是同一个产品，都放到「纸飞机」里。 |
| 实习文件夹混进了自己的副业 | 找出「实习」里其实在做个人作品的对话。先给我看判断依据。 |
| 今天聊过的任务被后台更新挤走了 | 置顶今天我主动发过消息的对话。原来的置顶别动。 |
| 同一组里有一条对话总比别的靠左 | 帮我看看它是不是放在文件夹外面了，能放同一层就放一起。 |
| 整理后留下空文件夹 | 检查哪些入口真的空了。能安全移除的再移除，别删文件和聊天。 |

**已有自己的分类习惯？** 加一句「保留我起的名字和顺序」。遇到「纸飞机 × 像素岛」这样的联动任务，它会把两边都列出来，让你决定。

## 先玩 8 条虚构对话

打开[中文演示](https://cc-nativelab.github.io/codex-chat-organizer/)，点「整理这 8 条对话」，试着关掉置顶或给联动任务选一个归属。也可以下载[单文件演示](https://github.com/CC-NativeLab/codex-chat-organizer/raw/refs/heads/main/docs/index.html)，离线打开。

| 演示结果 | 为什么 |
| --- | --- |
| 6 条归到 2 个项目 | 5 种中文名、英文名和简称，按项目归类 |
| 其中 2 条同时置顶 | 核对本人发言时间，排除只有助手更新的对话 |
| 1 条待确认 | 标题同时命中两个项目 |
| 1 条留在最近对话 | 周末骑车和产品无关 |

这些数字来自[内置样例](examples/sidebar.json)。网页只演示交互，不读取你的账号。

## 第一次用，记住这三点

- **找不到技能？** 新开对话，输入 `$codex-chat-organizer`。仍未出现时重启 Codex。参见 [Codex 技能安装说明](https://developers.openai.com/codex/skills/)。
- **打不开 GitHub？** 如果已经拿到 `codex-chat-organizer.zip`，把压缩包放到电脑上，告诉 Codex 文件位置，再说「请从这个本地压缩包安装对话收纳师，装好先预览」。无需自己找安装目录。
- **只出了方案？** 实际移动、置顶和核对依赖当前 Codex 客户端开放的工具。缺少权限时只展示建议。ChatGPT 对话和本地项目可能无法直接互移。看起来空的项目也可能有隐藏对话或本地代码。

## 它怎么判断

先按来源、主机和 ID 盘点，再用别名和必要的少量上下文判断归属。把「在哪个项目工作」和「显示在侧栏哪里」分开记录。移动后重新读取，核对是否还有漏项、位置变化或丢失的置顶。

技能不删除或拼接聊天，不清理磁盘目录，也不修改应用内部数据库。实际整理时，Codex 会在当前会话权限内处理必要信息。本仓库的网页只用虚构数据，Python 工具只读本地清单，没有上传功能。

<details>
<summary><b>想看实现或复现演示？展开开发者说明</b></summary>

在仓库根目录使用 Python 3.9+ 和系统时区数据。日常用技能可以跳过这一步。

```sh
python3 skills/codex-chat-organizer/scripts/plan.py examples/sidebar.json
python3 -m unittest discover -s tests -v
```

在第一条命令末尾加 `--json` 可以看到每条的原位置、建议位置、理由及待确认项。使用 `--after` 输入实际重读的清单进行对账。返回码 0 表示成功，1 表示位置差异，2 表示输入无效。

- [技能指令](skills/codex-chat-organizer/SKILL.md) 决定何时预览、操作、停止与回读。
- [桌面操作表](skills/codex-chat-organizer/references/desktop.md) 处理主机、分类、置顶和项目之间的限制。
- [清单格式与对账](skills/codex-chat-organizer/references/planner.md) 说明如何在本地复现判断。脚本本身不写入侧栏。
- [回归测试](tests/test_plan.py) 覆盖跨天、同名、跨来源、误归类和重复运行。

</details>

## 有哪种乱法还没见过？

欢迎[提一个 Issue](https://github.com/CC-NativeLab/codex-chat-organizer/issues/new)，用虚构标题描述「现在放在哪、你希望放在哪」。请别贴真实聊天记录、内部项目名或账号信息。

[MIT 开源协议](LICENSE) · 独立社区项目
