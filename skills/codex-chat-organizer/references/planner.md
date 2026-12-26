# 本地预演与对账

在技能目录运行，使用 Python 3.9+ 标准库。启用按日置顶需要系统 IANA 时区数据。缺少 Python 或时区库时按技能正文手动核对，不自动安装依赖。脚本只读指定的 JSON，输出到终端，不访问 Codex、网络或内部配置。

```sh
python3 scripts/plan.py before.json
python3 scripts/plan.py before.json --json
python3 scripts/plan.py before.json --after after.json
```

## 构造清单

从本次授权范围读取最少元数据，保留在临时工作区。用单行标题，过滤控制字符。标题与 ID 同样可能敏感，不提交版本库。示例为虚构数据。

```json
{
  "version": 1,
  "pinDate": "2026-06-08",
  "timezone": "Asia/Shanghai",
  "projects": [
    {"id":"p","label":"纸飞机","aliases":["纸飞","PaperJet"],"projectKind":"local","hostId":"local"}
  ],
  "threads": [
    {"id":"a","source":"codex","hostId":"local","title":"纸飞 · 推送文案","projectId":null,"sectionId":null,"userAt":["2026-06-07T16:30:00Z"]}
  ]
}
```

- `projects` 只列已存在且在范围内的项目。项目 ID 必须唯一，跨主机重复时先建立独立代号映射，再映回工具的真实 ID。`projectKind` 为 `local`、`remote` 或 `chatgpt`。本地写 `hostId: "local"`，远程写真实主机 ID，ChatGPT 省略主机。用用户给的别名补充 `aliases`。
- `threads` 以 `source + hostId + id` 唯一标识。来源为 `codex` 或 `chatgpt`。必填 `projectId`、`sectionId`，明确没有归属才填 `null`。直接置顶填 `"pinned"`，自定义分类填实际 ID，仅随项目显示的对话不填项目父分类。无法确定位置就先排除并说明。
- `locked: true` 保留原位。仅当用户已明确归属或已解决歧义时填 `targetProjectId` 指向已有项目。它不能覆盖主机或来源限制。
- 仅当用户要求按天新增置顶时填 `pinDate` 和 `timezone`。按用户本地日期换算已核实的主动发言时间 `userAt`，格式如 `2026-06-08T00:30:00+08:00`。空列表代表核实无发言，缺字段代表证据不足。忽略 `updatedAt`。要求只做置顶时不要执行归类建议。
- 规则按 Unicode 规范化、大小写和标题匹配，不使用单字符别名。英文边界避免把 Jetpack 判成 Jet。不同项目同时命中、现有归属冲突、跨主机或需授权转云时只标记复核。短别名或标题提及存在误报，写入前照常比对语境。空项目处理、改名与侧栏顺序另行核实。

## 读结果

`--json` 逐条给出原位置 `before`、建议位置 `after`、依据 `reasons` 和复核项 `review`。一条对话可能既可置顶又有待确认的归属。只执行已获授权且证据明确的那一部分。移动项目可能清除原有置顶或分类，要按建议位置恢复。

对账时用同一份原始清单和一份实际重读的清单，保留相同 ID。只比较原范围内的项目与分类位置，无关新对话不计入。返回码 0 表示预演成功或位置一致，1 表示位置有差异或缺失，2 表示输入无效。复核项、顺序、侧栏缩进和项目入口需要单独验证。不能把自己生成的预演结果当作真实回读。
