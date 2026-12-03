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
```

## 二、初始化（阶段一·规划末尾执行一次）

```
mkdir -p novels/<slug>/chapters
sqlite3 novels/<slug>/novel.db < <skill>/shared/database/schema.sql
```

`<skill>` = 本 Skill 根目录（`SKILL.md` 所在目录）。
**必须先建目录**：sqlite3 不会创建父目录，目录不存在时会报 `unable to open database file` 并返回退出码 1。
目录就绪后，建库命令应无输出、退出码 0。

> `schema.sql` 第 6 节（INSERT 模板）已整段包在块注释内，不会被执行。需要写入时把对应模板拷出来，把 `?` 换成实际值。

校验：

```
sqlite3 novels/<slug>/novel.db ".tables"
```

应输出 23 张表。库已存在时直接复用，禁止重建覆盖。

## 三、写入时机

| 阶段 | 写入表 |
|------|--------|
| 阶段一末尾 | `novels`、`frameworks`（含 `status='pending'` 的伏笔）、`characters`、`character_relationships`、`factions`、`items` |
| 阶段二每章完成 | `chapters`（含正文与 `summary`）、`character_events`、`faction_events`、`item_events`、`relationship_events`、`frameworks`（新埋伏笔 / 回收后改 `status='recovered'`）；**并回写主表** `characters`（status / current_location）、`factions`（势力状态）、`items`（current_holder）；女频加 `romance_lines`（更新 `current_stage`），快穿加 `system_tasks` |
| 阶段三评测后 | `feedbacks`、`self_reflections` |

`materials` / `user_preference` / `genre` / `genre_subtype` / `genre_templates` / `character_role` / `novel_genres` / `novel_frameworks` 八张表无对应流程，不得写入（`novel_frameworks` 已标为暂不使用，女频金手指写 `frameworks.gold_finger_*`）。

## 四、降级（环境无 sqlite3）

改用 `novels/<slug>/novel_state.md` 以表格形式维护同名字段，并在回复中明确标注"已降级为文件状态"。
**禁止静默跳过状态记录**——跳过会导致长篇续写设定崩坏。
