# 数据库 INDEX

> 本目录文件清单。`schema.sql` 是字段定义与 INSERT 模板的唯一真相来源，其余 md 只引用、不内嵌 SQL。

| 文件 | 用途 |
|------|------|
| `schema.sql` | SQLite 表结构（23 张表），建库与字段查询的唯一依据 |

建库 / 初始化 / 写入时机 / 降级规则见下方。

## 一、库文件位置

一小说一库，与正文同放在用户项目目录，**不放本 Skill 目录内**（Skill 目录可能只读，且多本书会互相污染）：

```
novels/<slug>/novel.db      ← 数据库
novels/<slug>/chapters/     ← 正文 chNNN.txt
novels/<slug>/outline.md    ← 框架速查
```

## 二、初始化（阶段一·规划末尾执行一次）

```
sqlite3 novels/<slug>/novel.db < <skill>/shared/database/schema.sql
```

`<skill>` = 本 Skill 根目录（`SKILL.md` 所在目录）。

> **会报错，属预期：** `schema.sql` 末尾第 6 节是 `?` 占位符的 INSERT 模板（供查阅字段顺序，不是初始化数据），执行时会刷出一批 `NOT NULL constraint failed`。只要下列校验通过即初始化成功，无需处理报错。

校验：

```
sqlite3 novels/<slug>/novel.db ".tables"
```

应输出 23 张表。库已存在时直接复用，禁止重建覆盖。

## 三、写入时机

| 阶段 | 写入表 |
|------|--------|
| 阶段一末尾 | `novels`、`frameworks`、`characters`、`character_relationships`、`factions`、`items` |
| 阶段二每章完成 | `chapters`（含正文）、`character_events`、`faction_events`、`item_events`、`relationship_events`；女频加 `romance_lines`，快穿加 `system_tasks` |
| 阶段三评测后 | `feedbacks`、`self_reflections` |

`materials` / `user_preference` / `genre*` 三组无对应流程时不得写入。

## 四、降级（环境无 sqlite3）

改用 `novels/<slug>/novel_state.md` 以表格形式维护同名字段，并在回复中明确标注"已降级为文件状态"。
**禁止静默跳过状态记录**——跳过会导致长篇续写设定崩坏。
