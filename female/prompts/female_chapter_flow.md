# 女频小说章节创作流程

> 参考自: male/prompts/chapter_flow.md
>
> 本文档针对女频小说特点进行了适配调整，重点关注感情线推进与情感共鸣。

---

## 零、创作前准备（必须执行）

### 【新写模式 - 必要表查询】

首次创作新章节时，必须查询以下表（字段定义见 `shared/database/schema.sql`）：

- `novels`：小说基本信息
- `characters`：核心角色设定（`role_type IN ('protagonist', 'female_lead', 'antagonist')`）
- `frameworks`：世界观框架（`type='world_structure'`）
- `frameworks`：已确定的情节节点（`type='plot_node'`）
- `factions`：势力状态
- `items`（JOIN `characters`）：物品状态及持有人

### 【续写模式 - 必须执行】

从第2章开始续写时，必须查询以下表确保衔接：

- `chapters`：最近10章概要（按 `chapter_number DESC LIMIT 10`）
- `characters`：角色当前状态（`name, status, current_location, relationships`）
- `frameworks`：待回收伏笔（`type='foreshadow' AND status='pending'`）
- `romance_lines`：感情线状态
- `character_events` + `characters`：角色最近20条历史事件
- `factions`：势力状态
- `items`（JOIN `characters`）：物品状态及持有人

### 【数据库状态确认】

查询完成后，必须确认：
- [ ] 角色性格/背景/目标已明确
- [ ] 感情线当前阶段已确认
- [ ] 待回收伏笔已记录
- [ ] 与前文衔接点已标记

---

## 零点半、硬指标（评测按这些卡，写完先自查）

| 指标 | 要求 | 说明 |
|------|------|------|
| 对话行占比 | **≤40%** | 对白密集章节最容易超。超了就补动作/环境/心理，不要删对白 |
| 动作描写 | **≥3 处/千字** | 平均每 300 字至少一个可拍出来的动作 |
| 微表情 | 情感/冲突场景 **≥2 处** | 皱眉、抿唇、瞳孔、喉结、指尖这类暗示 |
| 环境描写 | 每场景 **≥1 处** | 不写"天气很好"，写具体的雨/光/墙/声响 |
| 字数 | 2000–3500 汉字 | 不含标点与元数据 |

> 这 5 条来自 `shared/agents/review/description_quality_agent.md` 的判定标准。
> 写作技法模块教的是手法，不重复这些数字——所以这里必须自查。

---

### 交付前六查（实测最常丢分的六处）

写完逐条打勾，缺一项就别交稿——这六条都是评测会直接扣分的点。

| # | 检查 | 不合格的样子 |
|---|------|--------------|
| 1 | **女主有缺陷吗** | 全程得体、情绪永远拿捏得当 → 人物塑造扣分 |
| 2 | **感情线推进了吗** | 本章关系阶段和上一章一样 → 感情线质量扣分 |
| 3 | **金手指的代价写进正文了吗** | 代价只写在章节元数据里 → 金手指使用扣到 6 分 |
| 4 | **有没有连续 5 句以上纯对话** | 一段里五轮对话无动作/环境插入 → 判「流水账对话」 |
| 5 | **男主是工具人吗** | 他的目标只有「爱女主」，没有自己的困境 → 男性角色独立性 Critical |
| 6 | **章末钩子一句话能说清吗** | 说不出来的，说明这章没有推进 |

## 一、女频章节结构原则

### 1. 感情线优先 (ROMANCE LINE PRIORITY)

- 每章应推进感情线或角色深度
- 若章节无感情进展，需说明原因（剧情推进必要）
- 即使在剧情密集的章节中，也应包含小浪漫时刻

### 2. 情感共鸣 (EMOTIONAL RESONANCE)

- 聚焦内心情感体验
- 内心独白非常有价值
- 展示事件如何影响情绪
- 而非仅仅是外部动作

### 3. 关系进展 (RELATIONSHIP PROGRESS)

- 追踪关系阶段
- 小进展也可以（一个眼神、一个触碰、一句话）
- 退步也可以如果服务于故事（误会）
- 整体保持向前推进

### 4. 视角管理 (POV MANAGEMENT)

- 双主角：使用混合模式（日常交替+重要节点轮换）
- 单主角：深度内心独白
- 群像：每章聚焦一个角色

### 5. 甜点整合 (SWEET MOMENT INTEGRATION)

- 即使在严肃章节：也包含小甜蜜时刻
- 示例：他注意到她累了，给她带了咖啡
- 示例：她记得他的偏好，做了件暖心事

---

## 二、章节模板

### TEMPLATE 1: 感情推进型

```
Opening: 承接上章悬念 or 自然过渡
Development: 事件发展
核心: 感情线推进（暧昧/误会/确认/升温）
Sweet moment: 小甜蜜时刻
Ending: 钩子 or 自然结束
字数: 2000-3000
```

### TEMPLATE 2: 剧情为主型

```
Opening: 事件/冲突引入
Development: 主线剧情推进
感情线: 副线，但有小进展
核心: 重要剧情事件
角色成长: 主角有内心变化
Ending: 剧情钩子
字数: 2500-3500
```

### TEMPLATE 3: 双视角型

```
A视角段: 主角A的视角（3-4段落）
转换: 自然过渡
B视角段: 主角B的视角（3-4段落）
核心: 双线汇聚
感情线: 双方各自有进展 or 汇聚
Ending: 各自钩子 or 双线交汇
字数: 3000-4000
```

---

## 三、双主角章节技巧

### 日常交替模式

```
Chapter X: A的日常
- A的视角和事件
- A的内心独白
- 与B的简短互动
- 结尾钩子（指向B）

Chapter X+1: B的日常
- B的视角和事件
- B的内心独白
- 与A的简短互动
- 结尾钩子（指向A）
```

### 重要节点轮换模式

```
Chapter X: 关键事件
- 多段落描写事件
- A视角的关键决定
- 切换到B视角的反应
- B视角的关键决定
- 汇聚：事件结果
```

---

## 四、写作技巧

### 1. 内心独白 (INTERNAL MONOLOGUE)

- 不要只描述动作
- 展示思考过程
- 展示情绪反应
- "她心里想..."

### 2. 情感细节 (DETAILED EMOTIONS)

- 不仅写"她很开心"
- 写"她感觉心里像有小泡泡往上冒"（更生动）

### 3. 关系追踪 (RELATIONSHIP TRACKING)

- 记录小瞬间：眼神、语气、距离变化
- 这些累积成关系进展

### 4. 平衡动作与情感 (BALANCE ACTION AND EMOTION)

- 纯粹内心独白枯燥
- 纯粹动作冷淡
- 混合：动作触发情感，情感驱动动作

---

## 五、章节创作检查表

### 写作前

- [ ] 确认本章关系阶段目标
- [ ] 确认需要的关键情感节点
- [ ] 若为双主角：决定视角结构
- [ ] 计划甜蜜时刻

### 写作中

- [ ] 感情线是否推进？
- [ ] 角色是否在性格上行动？
- [ ] 是否有内心独白？
- [ ] 是否包含甜蜜时刻？
- [ ] **对话不超过40%**（女频易对话过多）
- [ ] **每千字≥3处动作描写**
- [ ] **情感场景≥2处微表情暗示**
- [ ] **每场景有环境描写**

### 写作后

- [ ] 章节是否在正确时刻结束？
- [ ] 是否有下章钩子？
- [ ] 关系是否进展？
- [ ] 角色是否成长？

---

## 六、章节输出格式

### 章节标题规范

女频章节标题必须反映本章核心看点：

```
✅ 合格标题（感情进展暗示型）：
- "暧昧：不经意的触碰"
- "误会：说出口的话"
- "心动的瞬间"
- "他眼中的温柔..."
- "她的眼泪"
- "靠近的一步"

✅ 合格标题（情绪暗示型）：
- "夜深人静时"
- "沉默的午后"
- "心跳的声音"
- "说不出口的话"

❌ 不合格标题（禁止）：
- "第X章"
- "继续"
- "后续发展"
- "发生了什么"
```

### 章节正文输出格式

```markdown
## 第X章 【标题必须反映核心看点】

【正文内容...】

---

### 章节元数据
- 字数：XXX
- 场景类型：[感情推进型/误会冲突型/甜蜜互动型/日常缓冲型/...]
- 关系阶段：[当前阶段]
- 本章看点：[一句话描述]

### 与前文衔接
- 承接：[上章关键点]
- 延续：[感情线/剧情线]

### 质量自检
- [ ] 标题反映核心看点 ✅/❌
- [ ] 感情线有推进 ✅/❌
- [ ] 角色一致 ✅/❌
- [ ] 甜点到位 ✅/❌
- [ ] 比例合理 ✅/❌
- [ ] 与前文衔接 ✅/❌
```

---

## 七、章节入库与记录字段

每章完成后必须写入。不回写主表的话，下一章读到的是阶段一的初始值。

1. 章节：`chapters`（含 `word_count` 字数、`summary` 一句话概要、`content` 正文、`scene_type` 场景类型、`protagonist_type` 主角模式、`relationship_stage` 关系阶段、`sweet_level` 甜度、`conflict_level` 冲突度）
2. 事件：`character_events`、`faction_events`（如有）、`item_events`（如有）、`relationship_events`（关系有变化时）
3. 感情线：`romance_lines` 的 `current_stage` / `tension_level`（本章推进了阶段才更新）
4. 回写主表：`characters`（`status` / `current_location` / `abilities` / `power_tier` / `sanity`）、`factions`（状态与地盘）、`items`（`current_holder` / `location`）
5. 伏笔：新埋的插入 `frameworks`（`type='foreshadow'`, `status='pending'`）；本章回收的把 `status` 改为 `'recovered'`
6. 快穿题材：本章任务进度 → `system_tasks`（新任务插入 / 已有任务更新 `status`）
7. 正文落盘：`novels/<slug>/chapters/chNNN.txt`

> 字段定义见 `shared/database/schema.sql`（表名：`chapters`）

核心字段：`novel_id`、`title`、`chapter_number`、`word_count`、`summary`、`content`、`protagonist_type`、`relationship_stage`、`sweet_level`、`conflict_level`

正文落盘：`novels/<slug>/chapters/chNNN.txt`（UTF-8 纯文本），内容与 `chapters.content` 一致；建库与写入规格见 `shared/database/INDEX.md`。

---

## 八、关系阶段参考

| 阶段 | 英文 | 说明 |
|------|------|------|
| 陌生人 | Stranger | 尚未相识 |
| 初识 | Acquaintance | 初次见面 |
| 好感 | Liking | 产生好感 |
| 暧昧 | Ambiguous | 暧昧期 |
| 误会 | Misunderstanding | 产生误会/冲突 |
| 澄清 | Clarification | 误会解除 |
| 确认 | Confirmed | 确认关系 |
| 升温 | Deepening | 感情升温 |
| 稳定 | Stable | 关系稳定 |
| 升华 | Transcending | 感情升华 |

> 入库时只用 `chapters.relationship_stage` / `romance_lines.current_stage` 的 6 个枚举值：相遇 / 相识 / 暧昧 / 确认 / 磨合 / 升华。上表是叙事粒度参考，不直接写入数据库。

---

*本文档为女频小说创作指南，针对感情线推进和情感共鸣进行了专门优化。*
