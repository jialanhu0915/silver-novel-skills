# 评审台账（Review Ledger）

> 记录 2026-12 这轮迭代评审的全部发现与处置。判据是 **ZED**：一个全新的 AI Agent 从零按
> 这些文档执行时，不会因文档自身缺陷而失败或被误导。
>
> 只报两级：**P0** = 照文档执行会失败；**P1** = 同一事实两处不一致 / 声明与磁盘不符。
> 功能缺失、命名风格、文风措辞、需产品决策的取舍不在范围内。

---

## 一、总量

| 来源 | 条目 |
|------|------|
| 独立评审（6 次有效：evidence-auditor ×1、oracle ×5） | 53 |
| 自查 + 机械校验器首跑 | 34 |
| **合计** | **87** |

独立评审共投放 8 次，2 次技术性失败（网络超时、子 Agent 违反只读被停），6 次有效，
**零次"无发现"**。

| 独立评审轮次 | 发现 |
|---|---|
| 第 3 次（evidence-auditor） | 12 |
| 第 4 次（oracle） | 8 |
| 第 5 次（oracle） | 7 |
| 第 6 次（oracle） | 10 |
| 第 7 次（oracle） | 8 |
| 第 8 次（oracle） | 8 |

---

## 二、已修（按主题归类）

### 2.1 闭环断裂（P0 级）

| 问题 | 处置 | 提交 |
|------|------|------|
| 全仓库无一处说明数据库如何创建，而阶段二每章都要查表 | 新增 `shared/database/INDEX.md`（库位置 / 初始化 / 写入时机 / 降级） | `8ae7152` |
| 初始化命令缺 `mkdir`，sqlite3 不建父目录 → 首次建库 `unable to open database file`、退出码 1 | 命令前加 `mkdir -p`，并把「退出码 0」限定为目录就绪后 | `9cefc76` |
| 阶段一（规划）里没有任何建库 / 框架入库动作 | 两份 `planning_flow.md` 末尾补「规划完成后」小节 | `a045151` |
| 「用户已有大纲 → 跳过阶段一」的路径没有建库步骤 | SKILL.md 该分支补「先建库并写入大纲」 | `d775597` |
| 无任何产物落盘规格，章节只存在于对话 | 补 `novels/<slug>/chapters/chNNN.txt`（纯文本）规格 | `8ae7152` |
| 女频完全没有章节入库步骤 | 「七」改为「章节入库与记录字段」，补 5 步写入 | `91e8984` |
| 阶段二只追加事件、从不刷新主表 → `current_location` 永远 NULL | 两份 chapter_flow 补「回写主表」 | `91e8984` |
| 三张事件表（character/faction/item_events）要求入库却无 INSERT 模板 | 6.4/6.5/6.6 各补模板 | `be06f51` |
| 情节节点 `type LIKE '%plot%'` 无任何写入模板 → 查询恒为空 | 6.2 补 `type='plot_node'`，改为精确匹配 | `d592e61` |

### 2.2 判定不可求值

| 问题 | 处置 | 提交 |
|------|------|------|
| 19 个 Agent 有 4 套互不兼容的输出契约，综合评分表填不满 | 两份 review_flow 加「分数换算」表 | `8ae7152` |
| 换算表只覆盖理想输出；4 个 Agent 无分数栏、2 个三态、2 个 JSON 混用 `优/中/差` 与布尔 | 换算表扩为可覆盖全部 19 种输出 | `2fa3588` |
| 综合评分表漏「描写质量」「剧情结构」两个必调维度 | 两张表各补 2 行 | `8ae7152` |
| 通过标准「无 Critical 问题」无 Agent 产出 Critical 标签 | 改为引用换算表 | `8ae7152` |
| 通过标准「反派塑造/主角深度 ≥7」中两项不是维度 | 改为真实存在的三项 | `1b5acc8` |
| 「所有维度 ≥5 通过」与「5-6 一般需修改」互斥 | 门槛改 ≥6；女频补对称的核心三项 ≥7 | `d775597` |
| 核心三项含可选维度（纯男频/纯 GL 章节无法求值） | 改为「三项中适用的」 | `33d2499` |

### 2.3 生产—消费不对齐

| 问题 | 处置 | 提交 |
|------|------|------|
| `characters.current_location` 被续写查询读取，但表无此列 | 加列 | `1b5acc8` |
| `frameworks.status` 被伏笔查询使用，但表无此列 | 加列 + 补伏笔模板 | `1b5acc8` |
| 伏笔回收后永不改状态 → 续写反复返回已回收伏笔 | 两份入库补「回收置 `status='recovered'`」 | `33d2499` |
| `chapters.summary` 有消费无生产 | 入库明确写概要 | `91e8984` |
| `chapters.word_count` 有消费无写入 | 入库明确写字数 | `33d2499` |
| 章节 9 列（`key_events` / `characters_involved` / 女频 4 列等）有声明无写入 | 入库步骤显式映射 | `9cefc76` |
| `chapters.scene_type` 不存在，但 `plot_structure_agent` 按它查多样性 | 加列并写入 | `9cefc76` |
| `system_tasks` 全套 md 仅出现 1 次，快穿流程从不入库 | 女频入库补快穿任务 | `33d2499` |
| `chapters.status` 无取值域，而 review_flow 会写 `approved` | 补 `draft/approved/revising` | `d775597` |
| `feedbacks.severity` 无取值域 | 补 `Critical/Major/Minor` | `9cefc76` |
| 宇宙恐怖 / DND 评测要「序列等级 / 理智」，库里不存 | characters 加 `power_tier` / `sanity` | `d775597` |
| 评测调用未规定传什么；4 个 Agent 的额外输入无获取路径 | 加「调用约定」，按库内 / 模板文件 / 上下文三类取 | `fcce65b`（后修 `33d2499`） |

### 2.4 同一事实两处不一致

| 问题 | 处置 | 提交 |
|------|------|------|
| 伏笔记在 `type` 还是 `category`，三处不一致 | 统一为 `type` | `1b5acc8` / `d592e61` |
| `feedback_type` 与 `reflection_type` 同一批维度两套键名 | 统一键集 | `97b0c85` |
| `reflection_type` 标签「11 个」但列了 13 条 | 改 13，补男频专项说明 | `a045151` |
| 女频问卷 4 组选项名两套（甜宠主/甜为主、主从型/不对等型、有限型/少量允许、并肩作战型/并肩作战） | 统一 | `27d7641` |
| 甜虐比例 70/30 vs 3:1 | 统一 3:1 | `33d2499` |
| 关系阶段一处 10 阶、schema 与模板 6 阶 | 标注 10 阶仅作叙事粒度、入库只用 6 个枚举 | `1b5acc8` |
| 女频 chapters 模板漏 `content` / `summary` | 补两列 | `1b5acc8` / `d592e61` |
| 配角关系两列两套枚举（`relationship_with_mc` / `..._protagonist`） | 保留前者，后者标废弃 | `d592e61` |
| 「角色模式」三处三个含义 | 按执行层统一，关系风格移到第二轮 | `a045151` |
| 女频「最多 3 个问题」与实际 8 问不符 | 第一轮改为 4 问，与 planning_flow 对齐 | `d775597` |
| 「感情线风格」被问两遍 → 修完变成"永远不问" | 改为「第 5–8 题第二轮确认」 | `9cefc76` |

### 2.5 可达性与清单漂移

| 问题 | 处置 | 提交 |
|------|------|------|
| `charactercraft.md` 引用 `templates/…` 缺 `shared/` 前缀 | 补全 | `4e31077` |
| `romance_design.md` 不存在（实际 `romance_line.md`），写在代码块里且无反引号 | 修正 | `c1dd80a` |
| README 徽章指向不存在的 `CONTRIBUTING.md` | 新增 CONTRIBUTING.md（指回 AGENTS.md） | `c1dd80a` |
| SKILL.md 题材清单缺「宇宙恐怖」「女频仙侠」 | 补全 | `4e31077` |
| planning_flow 类型菜单缺 4 个题材 | 补全 | `1b5acc8` |
| README 评测表 12 行（实际 13）、男频专项漏 DND、树缺 `male/agents/review/` | 修正（中英双份） | `4e31077` |
| `SKILL.md` 说女频专项是「女性角色独立性」，实为**男性**角色独立性 | 修正 | `1b5acc8` |
| 两处「数据库表结构、十五维评测体系见根 SKILL.md」——根文件两者皆无 | 改指真源 | `8ae7152` |
| 跨频示例里 `romance_line.md` / `goldfinger_design.md` 是裸文件名，跨目录无法定位 | 补全路径 | `27d7641` |
| 男频 guide 缺专项评测步骤（`male/agents/review/INDEX.md` 零引用） | 补步骤 | `9cefc76` |
| 专项结论无处归档（不在评测顺序、不在评分表） | 输出格式加「专项结论」小节 | `9cefc76` |

### 2.6 文件本身损坏

| 问题 | 处置 | 提交 |
|------|------|------|
| `schema.sql` 第 6 节 50+ 条 `?` 占位符 INSERT 不可执行，建库刷屏报错、退出码 1 | 整段包入块注释 | `9a2e345` |
| `chapters` 模板 11 列 10 值 | 补占位符 | `9a2e345` |
| 代码围栏损坏：`female/review_flow`（全丢）、`female_chapter_flow`、`cosmic_horror`（13 处错位）、`male/chapter_flow`（1 处） | 逐一修复 | `9a2e345` / `8ae7152` / `9cefc76` |
| `.claude/settings.local.json` 入库、无 `.gitignore` | 新增 .gitignore、取消跟踪 | `9a2e345` |

### 2.7 我自己引入的缺陷（6 次）

| 缺陷 | 怎么被发现 |
|---|---|
| PowerShell here-string 把 `` `novels` `` 吃成换行 + `ovels` | 独立评审 |
| `splitlines()` 在换页符处断行，只替换前半段留下孤儿行 | 独立评审 |
| `power_tier` / `sanity` 加到了 `chapters` 表（锚点选错） | 建库冒烟测试 |
| 调用约定写「从数据库取」，但一半输入不在库里 | 独立评审 |
| `pov_checker` 输入列表被插出重复项 | 自查（新纪律） |
| 硬指标表把对话占比写成「行占比」，评测判的是「字数占比」 | 一次直出实测（照文档量，量出了错数字） |

对策：新增 `control-char` / `orphan-fragment` / `legacy-token` 三类检查 + 「修完必须重读自己的 diff」纪律。

### 2.8 一次直出实测暴露的缺陷

前面 2.1–2.6 全部来自「读文档找矛盾」。把 AI 放进真实写作位置（只给 skill、只给一句需求、
写第一章）之后，暴露的是另一类问题：

| 缺陷 | 形态 | 为什么读文档读不出来 |
|---|---|---|
| 场景类型清单的唯一源放在 `shared/agents/review/`——写作者禁读 | 枚举对写作者不存在 | 文件本身正确，错在位置 |
| 微表情有阈值、6 个技法模块零教学 | 知道要写，不知道怎么写出 | 阈值与手法分处两地，各自都正确 |
| 感情线阶段 3 套词表（6 值 / 10 值 / 快穿 6 值） | 同一概念三套词 | 每张表内部都自洽 |
| 中英列名无映射（框架 Agent 输出中文，列名英文） | 中间缺一张桥表 | 两端都对，缺的是转换 |
| `male/review_flow` 有宇宙恐怖/DND 的输出槽，无触发步骤 | 槽位永远空着 | 槽位与分数换算行都存在 |
| `chapters.content` 声明 TEXT，实际存成 BLOB | 类型口径不一致 | 读回来内容是对的，看不出来 |

**共同点：单文件正确，跨文件断裂。** 机械校验补了 `review-coverage` 与 `dialogue-metric` 两类，
其余靠把判断改写成产物（见下）。

### 2.9 一条可复用的判断：检查项要留产物

10 份稿子里 6 份的「逻辑一致性」是全场最低分，全部是数字与规则自洽问题。
第 5 版自查已经写了「验算数字」，**仍然没防住**——因为清单问的是「检查过吗」，
模型可以自我认证「查过了」。改问「数字表填了吗」，并把表本身作为交付物之后，
是否做过这件事才可被核对。

同一条规矩套到微表情上：不是「有没有微表情」，而是「数一数，少于 2 处不合格」。


---

## 三、已沉淀的机械检查（36 个检查码）

`python check_consistency.py` 当前 `VIOLATIONS: 0`。

| 检查码 | 查什么 |
|--------|--------|
| `frontmatter` | SKILL.md 的 name/description |
| `index-missing` / `index-count` / `index-dead` | 目录是否需 INDEX、表项数与磁盘互校、列出的文件是否存在 |
| `dead-ref` / `dead-bare-ref` | 带目录路径 / 裸文件名引用是否可达 |
| `control-char` | 0x0B/0x0C 等控制字符（反引号被当转义符的痕迹） |
| `orphan-fragment` | 某行是上一行的尾巴（断行残片） |
| `fence` / `fence-bare` / `fence-heading-only` | 围栏配平（含 3 空格缩进）、裸语言标记、围栏内只有标题 |
| `schema-path` | `database/schema.sql` 缺 `shared/` 前缀 |
| `claim-count` / `schema-label` | 「（N 个）」声明与实际条目数 |
| `schema-parse` / `schema-column` / `join-column` / `schema-exec` | 表列解析、`table.column`、JOIN 行列、schema 能否真正执行并建出 23 表 |
| `framework-type` | `frameworks.type` 字面值是否在取值域内 |
| `reflection-type` / `feedback-type` | 枚举数 vs Agent 数、两套键集是否一致 |
| `agent-ref` | review_flow 点名的 Agent 是否有对应文件 |
| `review-coverage` | review_flow 是否**每一步都点到**每个同类 Agent（有输出槽位却没触发步骤） |
| `dialogue-metric` | 对话占比阈值是否用了与评测一致的口径（字数，不是行数） |
| `review-flow` / `review-contract` | 评测顺序维度数 vs 综合评分表行数、换算表是否存在 |
| `genre-index` / `genre-list` / `genre-menu` | 题材清单、INDEX、planning_flow 类型菜单三方覆盖 |
| `readme-tree` / `readme-agents` | README 目录树与评测表同步 |
| `write-template` / `write-symmetry` / `persist-region` / `persist-field` | 写入时机表 vs INSERT 模板、男女频入库对称性、入库必填字段 |
| `legacy-token` | 已统一的术语不得以旧写法重现（10 条黑名单） |

---

## 四、已知残留（未修，按级别）

| 级别 | 残留 | 为什么不修 |
|------|------|-----------|
| P2 | `cosmic_horror.md` 仍有 1 处标题在围栏内（迭代修复的残余） | 再动需重建整块围栏，收益低于风险 |
| P2 | `system_tasks.status` 默认值用中文 `'进行中'`，其余 status 列是英文 | 无跨文件矛盾，纯风格分裂 |
| P2 | `schema.sql` 第 4 节 `relationship_stage` 注释只列 3 个值 + 省略号 | 同节下文有完整枚举，不影响执行 |
| P2 | 8 张死表（`materials` / `user_preference` / `genre*` / `character_role` / `novel_genres` / `novel_frameworks`） | 已在 `shared/database/INDEX.md` 明确「不得写入」 |
| P2 | `relationship_with_protagonist` 废弃列仍在表里 | 保留列本身无成本，已标废弃 |

---

## 五、已验证与未验证（诚实声明）

### 5.1 已有证据的部分

| 项目 | 证据 |
|------|------|
| 端到端单章 | 10 份盲写（男频玄幻 6 + 男频都市 1 + 女频快穿 1 + 改前基线 2），同需求、互不知情，全部按 skill 自己的 13 维判据 `VERDICT: 通过`；核心三项（人物塑造/女性角色·男性角色/爽点·感情线）每份 ≥7 |
| 长程闭环 | 真建库连写三章：23 表建出、`chapters` 逐章增加、`characters.current_location` 随章演进、每章事件表增量写入、`PRAGMA foreign_key_check` 零违规、`frameworks.type` 七值全覆盖且无非法值 |
| 内容层断层 | 三路抽样核对出 6 类跨文件断裂（见 2.8），全部已修并各配一条机械检查或产物化改写 |
| 题材模板引用完整性 | 21 个题材模板的死表引用/死文件引用全量扫描，0 缺陷 |

### 5.2 仍无证据的部分

1. **题材模板正文仍是抽样**：21 个题材模板里只有 `xuanhuan`（男）与 `quick_pass`（女）被真实
   写过一章并评测；其余 19 个的正文从未被逐字通读，也未参与一次直出。引用的机械完整性
   已验，语义质量未验。
2. **女频长程未跑**：长程实测是男频。`romance_lines.current_stage` 的阶段推进、
   `system_tasks` 的快穿任务写入，都还没有真实执行记录。
3. **感情线阶段三套词表只发现未收敛**：`female_chapter_flow` 的 6 值、同文件下方 10 值叙事表、
   `quick_pass.md` 的 6 值问卷表，三者未合并成唯一源。当前靠一处文字注记隔离，
   未加机械检查（无法可靠地从表格判定"这是问卷还是入库值"）。
4. **校验器的启发式边界**：`readme-tree` 靠 basename 匹配，`join-column` 取列并集，
   可能漏报"列存在于错误表"这类问题。
5. **子 Agent 的独立性**：历次评审都只读了部分文件（每次都在输出里声明了未覆盖范围），
   不构成穷尽性证明。
6. **一次直出只测了"第一章"**：十章以后的套路复读、爽点循环、篇幅失控，都没有证据。

## 六、复跑方式

```bash
python check_consistency.py        # 期望 VIOLATIONS: 0
```

建库冒烟：

```bash
mkdir -p /tmp/n && cd /tmp/n
sqlite3 novels/a/novel.db ".read <skill>/shared/database/schema.sql"
sqlite3 novels/a/novel.db ".tables"   # 期望 23 张表，退出码 0
```

---

## 七、结论

- **可机械验证的部分**：36 个检查码全部归零，且每一条都做过「注入缺陷 → 确认被抓 → 还原」
  的反向验证。
- **不可机械验证的部分**：每轮独立评审仍能稳定挖出 7–12 条，且约 1/3 是上一轮修复的副作用。
  因此本台账不声称"零缺陷"，只声称"已发现的都已修、能机械化的都已固化"。
- **内容层已验证一遍**：一次直出 10 份全通过、长程三章闭环跑通。但这只覆盖 2/21 个题材、
  男频长程、以及"第一章"。第 5.2 节第 1、2、6 条是当前最主要的空白。
