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
sqlite3 novels/<slug>/novel.db ".read <skill>/shared/database/schema.sql"
```

`<skill>` = 本 Skill 根目录（`SKILL.md` 所在目录）。

**两条环境纪律：**

1. **先 `cd` 到工作根目录**（放 `novels/` 的那一层）。上面的路径都是相对的，在别的地方执行
   会把 `novel.db` 建到当前目录去，而且不会报错。
2. **用 `".read ..."` 加载，不要用 `<` 重定向。** `sqlite3 db < schema.sql` 在 PowerShell 下
   直接失败（`<` 是保留符号，报 `The '<' operator is reserved for future use`），
   在 cmd 下也不可用。`.read` 在 bash / PowerShell / cmd 下都能跑。
3. `mkdir -p` 是 POSIX 写法；PowerShell 用 `New-Item -ItemType Directory -Path novels/<slug>/chapters -Force`。
**必须先建目录**：sqlite3 不会创建父目录，目录不存在时会报 `unable to open database file` 并返回退出码 1。
目录就绪后，建库命令应无输出、退出码 0。

> `schema.sql` 第 6 节（INSERT 模板）已整段包在块注释内，不会被执行。需要写入时把对应模板拷出来，把 `?` 换成实际值。

**正文入库要用参数绑定，不要用 `readfile()`。**
`chapters.content` 是 `TEXT`，而 sqlite3 CLI 的 `readfile()` 会把文件读成 `BLOB` 存进去。
存成 BLOB 后：`typeof(content)` 是 `blob`、`length(content)` 返回**字节数**而不是字数、
`content LIKE '%…%'` 与全文检索全部失效——而且当时看不出来，正文读回来还是对的。

正解是任何语言的参数绑定（Python 示例）：

```python
import sqlite3, pathlib, re

conn = sqlite3.connect("novels/<slug>/novel.db")
for n in (1, 2, 3):
    txt = pathlib.Path(f"novels/<slug>/chapters/ch{n:03d}.txt").read_text(encoding="utf-8")
    han = len(re.findall(r"[\u4e00-\u9fff]", txt))
    conn.execute(
        "INSERT INTO chapters (novel_id, chapter_number, title, summary, content, word_count) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (novel_id, n, title, summary, txt, han),
    )
conn.commit()

# 校验：必须是 text。若输出 blob，说明上面用错了方式
# sqlite3 novels/<slug>/novel.db "select typeof(content), length(content) from chapters;"
```

`word_count` 按**汉字数**填（`[\u4e00-\u9fff]`），不是字节数，也不是含标点的总字符数。

校验：

```
sqlite3 novels/<slug>/novel.db ".tables"
```

应输出 23 张表。库已存在时直接复用，禁止重建覆盖。

## 三、写入时机

| 阶段 | 写入表 |
|------|--------|
| 阶段一末尾 | `novels`、`frameworks`（含 `status='pending'` 的伏笔）、`characters`、`character_relationships`、`factions`、`items` |
| 阶段二每章完成 | `chapters`（含正文与 `summary`）、`character_events`、`faction_events`、`item_events`、`relationship_events`、`frameworks`（新埋伏笔 / 回收后改 `status='recovered'`）；**并回写主表** `characters`（status / current_location）、`factions`（势力状态）、`items`（current_holder）；女频加 `romance_lines`（更新 `current_stage`，只接受 相遇 / 相识 / 暧昧 / 确认 / 磨合 / 升华 这 6 个值，映射见 `female/prompts/female_chapter_flow.md` 第八节），快穿加 `system_tasks` |
| 阶段三评测后 | `feedbacks`、`self_reflections` |

`materials` / `user_preference` / `genre` / `genre_subtype` / `genre_templates` / `character_role` / `novel_genres` / `novel_frameworks` 八张表无对应流程，不得写入（`novel_frameworks` 已标为暂不使用，女频金手指写 `frameworks.gold_finger_*`）。

## 四、规划产物 → 列名映射

三个框架 Agent（worldbuilder / charactercraft / plotarchitect）用**中文标签**输出，
数据库列名是**英文**。入库时按此表转换，不要自己猜列名。

### charactercraft → `characters`

| 输出标签 | 列 | 说明 |
|----------|-----|------|
| 姓名 | `name` | |
| 性格缺陷 | `personality_flaw` | |
| 价值观底线 | `core_value` | |
| 内心恐惧 | `inner_fear` | |
| 成长弧光 | `growth_arc_type` + `arc_change` + `has_growth_arc=1` | 类型、变化描述、是否推进 |
| 背景 | `background` | |
| 目标 | `motivation` | |
| 角色类型（女频） | `personality_type` | 野心型/独立型/复杂型/成长型 |
| 独立目标（女性角色/配角） | `has_own_goal=1` + `primary_focus` | |
| 自己的选择（女性角色） | `has_own_judgment=1` | |
| 情感独立（女频） | `emotional_independence` | |
| 底线（女性角色） | `core_value` | |
| 反派类型 | `antagonist_type` | 智慧型/傲慢型/阴险型/立场型 |
| 嘲讽风格 / 实际手段 | `manipulation_style` | 合并一列，写最短的概括 |
| 反派智商 | `antagonist_intelligence_level` | 高/中/低 |
| 配角类型 | `support_type` | ally/rival/complex/functional |
| 自己的困境（配角） | `has_own_conflict=1` | |
| 与主角的关系 | `relationship_with_mc` | equals/mc_dominant/subordinate |

### worldbuilder → `frameworks`

| 输出标签 | 列 |
|----------|-----|
| 世界结构 / 地理环境 / 核心规则 | `type='world_structure'`，`content` 合并写 |
| 力量体系 | `type='power_system'`，`content` 写境界序列 |
| 主要势力 | 另写 `factions`（`name` / `faction_type` / `ideology` / `resources` / `territory`） |

### plotarchitect → `frameworks`

| 输出标签 | 列 |
|----------|-----|
| 核心主题 / 主角核心目标 / 核心阻碍 | `type='plot_node'`，`category='main'` |
| 开端 / 发展 / 高潮 / 结局（各节点） | 每个节点一行，`type='plot_node'`，`name` 写节点名 |
| 伏笔 | `type='foreshadow'`，`status='pending'` |

> 「阻碍」在 `characters` 里**没有对应列**，写进 `background` 或 `motivation` 的正文里。

---

## 五、降级（环境无 sqlite3）

改用 `novels/<slug>/novel_state.md` 以表格形式维护同名字段，并在回复中明确标注"已降级为文件状态"。
**禁止静默跳过状态记录**——跳过会导致长篇续写设定崩坏。
