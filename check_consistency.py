#!/usr/bin/env python3
"""silver-novel-skills 机械一致性校验器。

设计原则：只报可证伪的问题（每条都有文件与行号），不做审美判断。
退出码 0 = 零违规；1 = 有违规。逐项输出 P0/P1 标记。

用法：  python check_consistency.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKIP_DIRS = {".git", ".claude", "novels", "__pycache__"}
# 历史台账：必须能引用缺陷原文，不参与「已统一写法 / 引用可达」类校验
HISTORY_DIRS = {"notes"}

# AGENTS.md / CLAUDE.md 里刻意使用的不存在路径（作为反例说明），不参与可达性校验
DEAD_REF_ALLOW = {"worldbuilder.md", "database/schema.sql"}

violations: list[tuple[str, str, str, str]] = []  # (级别, 检查项, 位置, 说明)


def add(level: str, check: str, where: str, msg: str) -> None:
    violations.append((level, check, where, msg))


def md_files() -> list[Path]:
    out = []
    for p in ROOT.rglob("*.md"):
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        out.append(p)
    return sorted(out)


def is_history(p: Path) -> bool:
    return any(part in HISTORY_DIRS for part in p.relative_to(ROOT).parts)


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT)).replace("\\", "/")


# ---------------------------------------------------------------- C1 前沿信息
def check_frontmatter() -> None:
    skill = ROOT / "SKILL.md"
    if not skill.exists():
        add("P0", "frontmatter", "SKILL.md", "文件不存在")
        return
    text = skill.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        add("P0", "frontmatter", "SKILL.md", "缺少 YAML frontmatter")
        return
    fm = m.group(1)
    name = re.search(r"^name:\s*(.+)$", fm, re.M)
    desc = re.search(r"^description:\s*(.+)$", fm, re.M)
    if not name:
        add("P0", "frontmatter", "SKILL.md", "缺少 name 字段")
    elif name.group(1).strip() != ROOT.name:
        add("P1", "frontmatter", "SKILL.md", f"name={name.group(1).strip()!r} 与目录名 {ROOT.name!r} 不一致")
    if not desc:
        add("P1", "frontmatter", "SKILL.md", "缺少 description 字段")
    elif "use when" not in desc.group(1).lower() and "使用" not in desc.group(1):
        add("P2", "frontmatter", "SKILL.md", "description 未以触发条件开头（建议 Use when / 使用场景）")


# ---------------------------------------------------------------- C2 INDEX 同步
def check_index() -> None:
    dirs_with_index = {p.parent for p in ROOT.rglob("INDEX.md") if not any(d in SKIP_DIRS for d in p.relative_to(ROOT).parts)}
    # 只要求「同一目录直接容纳 ≥2 个 md」的分类目录建 INDEX；
    # 单入口目录（如 male/ 只有 guide.md）由 SKILL.md 直接路由，不需要 INDEX。
    content_dirs = set()
    for p in md_files():
        if p.parent == ROOT:
            continue  # 仓库根由 SKILL.md 做入口
        if len([f for f in p.parent.glob("*.md") if f.name != "INDEX.md"]) >= 2:
            content_dirs.add(p.parent)

    # 2a. 有内容的目录必须有 INDEX.md
    for d in sorted(content_dirs):
        if d not in dirs_with_index:
            add("P1", "index-missing", rel(d), "目录内有 ≥2 个 md 文件但没有 INDEX.md")

    # 2b. INDEX 表项数 == 磁盘文件数（排除 INDEX.md 自身）
    for d in sorted(dirs_with_index):
        idx = d / "INDEX.md"
        rows = len(re.findall(r"(?m)^\|\s*`[^`]+`", idx.read_text(encoding="utf-8")))
        disk = [f for f in d.iterdir() if f.is_file() and f.name != "INDEX.md"]
        if rows != len(disk):
            add("P1", "index-count", rel(idx), f"表项 {rows} 条，磁盘 {len(disk)} 个文件：{sorted(f.name for f in disk)}")

    # 2c. INDEX 表项里的文件必须存在
    for d in sorted(dirs_with_index):
        idx = d / "INDEX.md"
        for lineno, line in enumerate(idx.read_text(encoding="utf-8").splitlines(), 1):
            m = re.match(r"\|\s*`([^`]+)`", line)
            if m and not (d / m.group(1)).exists():
                add("P0", "index-dead", f"{rel(idx)}:{lineno}", f"列出的 {m.group(1)} 不存在")


# ---------------------------------------------------------------- C3 路径可达性
def check_refs() -> None:
    # 只校验形如 a/b.md 的带目录引用；裸文件名只在 INDEX 中校验（见 2c）
    pattern = re.compile(r"`([\w./-]+/[\w.-]+\.(?:md|sql))`")
    for p in md_files():
        if p.name in {"AGENTS.md", "CLAUDE.md"} or is_history(p):
            continue  # 规范文档与台账里刻意举的反例
        for lineno, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for target in pattern.findall(line):
                if target in DEAD_REF_ALLOW:
                    continue
                if any(tok in target for tok in ("<", ">", "*", "novels/")):
                    continue
                if not (ROOT / target).exists():
                    add("P0", "dead-ref", f"{rel(p)}:{lineno}", f"引用不存在的 {target}")


# ---------------------------------------------------------------- C4 代码围栏
def check_fences() -> None:
    for p in md_files():
        lines = p.read_text(encoding="utf-8").split("\n")
        depth = 0
        opens: list[int] = []
        for i, line in enumerate(lines, 1):
            if re.match(r"^ {0,3}```", line):  # CommonMark 允许最多 3 空格缩进
                if depth == 0:
                    opens.append(i)
                    depth = 1
                else:
                    depth = 0
        if depth != 0:
            add("P1", "fence", rel(p), f"围栏未闭合，起始于第 {opens[-1]} 行（共 {len(lines)} 行）")
        for i, line in enumerate(lines, 1):
            if line.strip() in {"markdown", "json", "sql", "text", "bash"}:
                add("P1", "fence-bare", f"{rel(p)}:{i}", f"裸语言标记 {line.strip()!r}（缺少 ``` 前缀）")


# ---------------------------------------------------------------- C5 真源唯一性
def check_schema_ref() -> None:
    bad = re.compile(r"(?<!shared/)\bdatabase/schema\.sql")
    for p in md_files():
        if p.name in {"AGENTS.md", "CLAUDE.md"} or is_history(p):
            continue
        for lineno, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if bad.search(line):
                add("P1", "schema-path", f"{rel(p)}:{lineno}", "schema 路径缺少 shared/ 前缀")


# ---------------------------------------------------------------- C6 数量声明
CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def cn2int(s: str) -> int | None:
    if s.isdigit():
        return int(s)
    if s in CN_NUM:
        return CN_NUM[s]
    if s.startswith("十") and len(s) == 1:
        return 10
    m = re.match(r"^([一二三四五六七八九])?十([一二三四五六七八九])?$", s)
    if m:
        tens = CN_NUM[m.group(1)] if m.group(1) else 1
        ones = CN_NUM[m.group(2)] if m.group(2) else 0
        return tens * 10 + ones
    return None


def check_claims() -> None:
    """INDEX 头部声明的数量（如「13 个」「4 个」）必须与表项数一致。"""
    for p in ROOT.rglob("INDEX.md"):
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        text = p.read_text(encoding="utf-8")
        head = "\n".join(text.splitlines()[:6])
        m = re.search(r"（\s*([0-9一二三四五六七八九十]+)\s*个", head)
        if not m:
            continue
        claimed = cn2int(m.group(1))
        actual = len(re.findall(r"(?m)^\|\s*`[^`]+`", text))
        if claimed is not None and claimed != actual:
            add("P1", "claim-count", rel(p), f"声明 {claimed} 个，表项 {actual} 条")


# ---------------------------------------------------------------- C7 评测契约
def check_review_contract() -> None:
    for branch in ("male", "female"):
        flow = ROOT / branch / "prompts" / "review_flow.md"
        if not flow.exists():
            add("P0", "review-flow", f"{branch}/prompts", "review_flow.md 不存在")
            continue
        text = flow.read_text(encoding="utf-8")
        # 评测顺序中被调用的维度数
        seg = text.split("## 评测顺序")[-1].split("## 评测通过")[0]
        dims = len(re.findall(r"(?m)^###\s+[\d.]+\s", seg))
        # 综合评分表行数
        if "### 综合评分" not in text:
            add("P0", "review-contract", rel(flow), "缺少「综合评分」表")
            continue
        table = text.split("### 综合评分")[1].split("\n\n")[0]
        rows = len(re.findall(r"(?m)^\|\s*[^|-]+\|\s*X/10", table))
        if dims != rows:
            add("P1", "review-contract", rel(flow), f"评测顺序 {dims} 个维度，综合评分表 {rows} 行")
        if "分数换算" not in text:
            add("P0", "review-contract", rel(flow), "缺少「分数换算」表（4 种输出契约无法归一）")


# ---------------------------------------------------------------- C8 题材可发现性
def check_genre_lists() -> None:
    """INDEX 里的每个题材，必须能在 SKILL.md 对应分支的题材清单里被用户选中。"""
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    parts = {
        "male": skill.split("### 男频创作流程")[-1].split("### 女频创作流程")[0],
        "female": skill.split("### 女频创作流程")[-1],
    }
    for branch, seg in parts.items():
        idx = ROOT / branch / "templates" / "genres" / "INDEX.md"
        if not idx.exists():
            add("P0", "genre-index", f"{branch}/templates/genres", "INDEX.md 不存在")
            continue
        names = re.findall(r"(?m)^\|\s*`[^`]+`\s*\|\s*([^|]+?)\s*\|", idx.read_text(encoding="utf-8"))
        m = re.search(r"1\. 题材（([^）]+)）", seg)
        if not m:
            add("P1", "genre-list", f"SKILL.md[{branch}]", "未找到题材清单行")
            continue
        listed = [x.strip() for x in m.group(1).split("/") if x.strip() not in {"等"}]
        for name in names:
            name = name.strip()
            if not any(it.startswith(name[:2]) or name.startswith(it[:2]) for it in listed):
                add("P1", "genre-list", f"SKILL.md[{branch}]", f"题材「{name}」在磁盘 INDEX 中但不在用户可选清单里")


def check_readme_sync() -> None:
    """README 的目录树必须覆盖实际文件，反之树里列的文件必须存在。"""
    for readme in ("README.md", "README_EN.md"):
        path = ROOT / readme
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        tree_files = set(re.findall(r"[─└├]──\s*([\w.-]+\.(?:md|sql))", text)) | set(
            re.findall(r"^\s*[─└├]──\s*([\w.-]+\.(?:md|sql))", text, re.M)
        )
        actual = {p.name for p in md_files() if not is_history(p)} | {p.name for p in ROOT.rglob("*.sql")}
        # 仓库维护文档不进技能目录树
        actual -= {"INDEX.md", "AGENTS.md", "CLAUDE.md", "README.md", "README_EN.md", "CONTRIBUTING.md"}
        for name in sorted(tree_files - actual):
            add("P1", "readme-tree", readme, f"树里列出的 {name} 不存在")
        for name in sorted(actual - tree_files):
            if name in {"INDEX.md", "check_consistency.py"}:
                continue
            add("P1", "readme-tree", readme, f"磁盘有 {name} 但树里未列出")

        # 评测 Agent 表行数必须等于磁盘上的 Agent 数（README 是最易漂移的清单）
        table_rows = len(re.findall(r"(?m)^\|\s*[A-Z][A-Za-z]+(?:Checker|Judge|Agent|Critic|Hunter|Auditor|Evaluator)\s*\|", text))
        agents = len(
            [f for d in ("shared/agents/review", "male/agents/review", "female/agents/review")
             for f in (ROOT / d).glob("*.md") if f.name != "INDEX.md"]
        )
        if table_rows and table_rows != agents:
            add("P1", "readme-agents", readme, f"评测 Agent 表 {table_rows} 行，磁盘 {agents} 个")


def check_table_columns() -> None:
    """md 里写的 `table.column` 必须真存在于 schema.sql。"""
    schema = (ROOT / "shared/database/schema.sql").read_text(encoding="utf-8")
    tables: dict[str, set[str]] = {}
    for m in re.finditer(r"CREATE TABLE IF NOT EXISTS (\w+)\s*\((.*?)\n\);", schema, re.S):
        name, body = m.group(1), m.group(2)
        cols = set()
        for line in body.splitlines():
            cm = re.match(r"\s*([a-z_][a-z0-9_]*)\s+[A-Z]", line)
            if cm:
                cols.add(cm.group(1))
        tables[name] = cols
    if not tables:
        add("P0", "schema-parse", "shared/database/schema.sql", "未能解析出任何 CREATE TABLE")
        return

    for p in md_files():
        for lineno, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for table, col in re.findall(r"`(\w+)\.(\w+)`", line):
                if table not in tables:
                    continue
                if col not in tables[table]:
                    add("P1", "schema-column", f"{rel(p)}:{lineno}", f"{table}.{col} 在 schema 中不存在")


def check_reflection_types() -> None:
    """self_reflections.reflection_type 的枚举必须与磁盘上的评测 Agent 数对得上。"""
    schema = (ROOT / "shared/database/schema.sql").read_text(encoding="utf-8")
    seg = schema.split("reflection_type 完整列表")[-1].split("6. INSERT")[0]
    types = re.findall(r"(?m)^--\s+'([a-z_]+)'", seg)
    generic = len(types) - 4  # 尾部 4 个为女频专项
    agents_generic = len([f for f in (ROOT / "shared/agents/review").glob("*.md") if f.name != "INDEX.md"])
    agents_female = len([f for f in (ROOT / "female/agents/review").glob("*.md") if f.name != "INDEX.md"])
    agents_male = len([f for f in (ROOT / "male/agents/review").glob("*.md") if f.name != "INDEX.md"])
    if generic != agents_generic:
        add("P1", "reflection-type", "shared/database/schema.sql", f"通用 reflection_type {generic} 个，通用评测 Agent {agents_generic} 个")
    if len(types) - generic != agents_female:
        add("P1", "reflection-type", "shared/database/schema.sql", f"女频 reflection_type {len(types) - generic} 个，女频评测 Agent {agents_female} 个")
    if agents_male and not re.search(r"男频专项", seg):
        add("P1", "reflection-type", "shared/database/schema.sql", f"磁盘有 {agents_male} 个男频专项 Agent，枚举未说明其 reflection_type 去向")

    # 「（N 个）」标签必须与其后紧跟的枚举条目数一致
    lines = schema.splitlines()
    for i, line in enumerate(lines):
        m = re.search(r"（\s*(\d+)\s*个）", line)
        if not m or not line.lstrip().startswith("--"):
            continue
        claimed = int(m.group(1))
        actual = 0
        for nxt in lines[i + 1:]:
            if re.match(r"^--\s+'[a-z_]+", nxt):
                actual += 1
            elif nxt.strip() == "" or nxt.lstrip().startswith("--"):
                if actual:
                    break
            else:
                break
        if actual and actual != claimed:
            add("P1", "schema-label", f"shared/database/schema.sql:{i + 1}", f"声明 {claimed} 个，实际枚举 {actual} 条")

    # feedback_type 与 reflection_type 必须是同一套键（同一批评测维度）
    fb = re.search(r"feedbacks\.feedback_type:(.*?)(?:\n\n)", schema, re.S)
    if fb and types:
        fb_keys = set(re.findall(r"[a-z][a-z_]+", fb.group(1))) - {"feedbacks", "feedback_type", "antagonist_stupid", "female_tool"}
        missing = set(types) - fb_keys
        if missing:
            add("P1", "feedback-type", "shared/database/schema.sql", f"feedback_type 缺维度键：{sorted(missing)}")


def check_romance_stage_enum() -> None:
    """凡涉及把关系阶段写进数据库的地方，必须列出全部 6 个权威值。

    曾经有三套词表并存：入库用的 6 值、叙事用的 10 值、快穿问卷用的 6 值，
    互不相通。现在后两套都必须给出到 6 值的映射，此检查兜底防回退。
    """
    canon = ["相遇", "相识", "暧昧", "确认", "磨合", "升华"]
    for p in md_files():
        if is_history(p):
            continue
        t = p.read_text(encoding="utf-8")
        if not ("relationship_stage" in t or "current_stage" in t or "恋爱进度" in t):
            continue
        miss = [c for c in canon if c not in t]
        if miss:
            add("P1", "romance-stage", rel(p), f"涉及关系阶段入库但缺权威值：{', '.join(miss)}")

        # 「入库值」列里每一格都必须是 6 个权威值之一——只查存在性挡不住写错列
        lines = t.splitlines()
        for i, line in enumerate(lines):
            if "入库值" not in line or not line.lstrip().startswith("|"):
                continue
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            idx = next((j for j, c in enumerate(cols) if "入库值" in c), None)
            if idx is None:
                continue
            for j in range(i + 1, len(lines)):
                row = lines[j].strip()
                if not row.startswith("|"):
                    break
                cells = [c.strip() for c in row.strip("|").split("|")]
                if idx >= len(cells):
                    continue
                cell = cells[idx]
                if not cell or set(cell) <= set("-:—– "):
                    continue
                if cell not in canon:
                    add("P1", "romance-stage", f"{rel(p)}:{j + 1}", f"入库值「{cell}」不在 6 个权威值内")


def check_dialogue_metric() -> None:
    """对话占比阈值必须与 description_quality_agent 同口径：字数，不是行数。

    这条曾经写错过一次（chapter_flow 写「对话行占比」，评测判「对话字数占比」），
    导致照文档自查的人量出完全不同的数字。
    """
    for p in md_files():
        if is_history(p):
            continue
        for lineno, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if "40%" not in line or "对话" not in line:
                continue
            if "对话行占比" in line:
                add("P1", "dialogue-metric", f"{rel(p)}:{lineno}",
                    "对话占比阈值写成了「行占比」，评测口径是「对话字数 ÷ 总字数」")


def check_review_coverage() -> None:
    """review_flow 必须为每个同类评测 Agent 写一步（否则输出槽位永远填不上）。

    题材专属 Agent（宇宙恐怖/DND/BL/GL）允许条件触发，但名字必须出现。
    """
    shared = {f.stem for f in (ROOT / "shared/agents/review").glob("*.md") if f.name != "INDEX.md"}
    for branch in ("male", "female"):
        flow = ROOT / branch / "prompts" / "review_flow.md"
        if not flow.exists():
            continue
        own_dir = ROOT / branch / "agents/review"
        own = {f.stem for f in own_dir.glob("*.md") if f.name != "INDEX.md"} if own_dir.exists() else set()

        text = flow.read_text(encoding="utf-8")

        def to_snake(name: str) -> str:
            s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
            return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s).lower()

        named = {to_snake(n) for n in re.findall(r"\b([A-Z][A-Za-z]*(?:Checker|Judge|Agent|Critic|Hunter|Auditor|Evaluator))\b", text)}
        named |= set(re.findall(r"\b([a-z_]+_(?:judge|checker|critic|agent|hunter|auditor|evaluator))\b", text))
        missing = sorted((shared | own) - named)
        if missing:
            add("P1", "review-coverage", rel(flow), f"这些评测 Agent 在流程里没有任何一步：{', '.join(missing)}")


def check_agent_refs() -> None:
    """review_flow 里点名的 XxxChecker/Judge/Agent 必须有对应的 .md 文件。"""
    stems = set()
    for d in ("shared/agents/review", "male/agents/review", "female/agents/review"):
        stems |= {f.stem for f in (ROOT / d).glob("*.md") if f.name != "INDEX.md"}

    def to_snake(name: str) -> str:
        return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()

    for branch in ("male", "female"):
        flow = ROOT / branch / "prompts" / "review_flow.md"
        if not flow.exists():
            continue
        for lineno, line in enumerate(flow.read_text(encoding="utf-8").splitlines(), 1):
            m = re.match(r"###\s+[\d.]+\s+([A-Za-z]+(?:Checker|Judge|Agent|Critic|Hunter|Auditor|Evaluator))\b", line)
            if not m:
                continue
            if to_snake(m.group(1)) not in stems:
                add("P0", "agent-ref", f"{rel(flow)}:{lineno}", f"点名的 {m.group(1)} 没有对应 md 文件（找 {to_snake(m.group(1))}.md）")


def check_bare_md_refs() -> None:
    """裸文件名引用（无目录的 x.md）也必须真存在于仓库某处。"""
    existing = {p.name for p in ROOT.rglob("*.md") if not any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts)}
    pattern = re.compile(r"(?<![\w/.-])([\w-]+\.md)")
    for p in md_files():
        if p.name in {"AGENTS.md", "CLAUDE.md"} or is_history(p):
            continue
        for lineno, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for name in pattern.findall(line):
                if name not in existing:
                    add("P0", "dead-bare-ref", f"{rel(p)}:{lineno}", f"引用了不存在的 {name}")


def check_control_chars() -> None:
    """md 里不能有控制字符（典型来源：shell 把反引号当转义符）。"""
    for p in md_files():
        raw = p.read_text(encoding="utf-8")
        for i, ch in enumerate(raw):
            if ord(ch) < 9 or 11 <= ord(ch) <= 31:  # \t \n \r 以外的控制字符
                lineno = raw.count("\n", 0, i) + 1
                add("P0", "control-char", f"{rel(p)}:{lineno}", f"包含控制字符 {hex(ord(ch))}")
                break


def check_column_predicates() -> None:
    """同一行的表名 + 列名（反引号列表 / col='值' / col IN）必须对得上 schema。"""
    schema = (ROOT / "shared/database/schema.sql").read_text(encoding="utf-8")
    tables: dict[str, set[str]] = {}
    for m in re.finditer(r"CREATE TABLE IF NOT EXISTS (\w+)\s*\((.*?)\n\);", schema, re.S):
        cols = set()
        for line in m.group(2).splitlines():
            cm = re.match(r"\s*([a-z_][a-z0-9_]*)\s+[A-Z]", line)
            if cm:
                cols.add(cm.group(1))
        tables[m.group(1)] = cols

    for p in md_files():
        for lineno, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            names = [n for n in re.findall(r"`(\w+)`", line) if n in tables]
            if not names:
                continue
            cols: set[str] = set()
            for n in names:  # 一行可能写 JOIN，列可能属于任一侧
                cols |= tables[n]
            candidates: set[str] = set()
            for group in re.findall(r"`([a-z_][a-z0-9_,\s]*)`", line):
                if "," in group:
                    candidates |= {c.strip() for c in group.split(",") if c.strip()}
            candidates |= set(re.findall(r"\b([a-z_][a-z0-9_]*)\s*=\s*'", line))
            candidates |= set(re.findall(r"\b([a-z_][a-z0-9_]*)\s+IN\s*\(", line, re.I))
            for col in sorted(candidates):
                if col not in cols:
                    add("P1", "schema-column", f"{rel(p)}:{lineno}", f"{names[0]}.{col} 在 schema 中不存在")


def check_scene_menus() -> None:
    """planning_flow 的类型菜单必须覆盖 genres/INDEX.md 的全部题材。"""
    for branch in ("male", "female"):
        idx = ROOT / branch / "templates" / "genres" / "INDEX.md"
        flow = ROOT / branch / "prompts" / "planning_flow.md"
        if not (idx.exists() and flow.exists()):
            continue
        names = [n.strip() for n in re.findall(r"(?m)^\|\s*`[^`]+`\s*\|\s*([^|]+?)\s*\|", idx.read_text(encoding="utf-8"))]
        text = flow.read_text(encoding="utf-8")
        seg = text.split("类型选择")[-1][:2500]
        for name in names:
            if not any(name == it or name in it or it in name for it in re.findall(r"[\u4e00-\u9fffA-Za-z()（）]+：", seg)):
                items = [it.rstrip("：") for it in re.findall(r"[\u4e00-\u9fffA-Za-z()（）]+：", seg)]
                if not any(it in name or name in it for it in items):
                    add("P1", "genre-menu", rel(flow), f"类型菜单里没有题材「{name}」（genres/INDEX.md 有）")


def check_framework_types() -> None:
    """frameworks.type 的查询字面值必须在 schema 6.2 的取值域内。"""
    schema = (ROOT / "shared/database/schema.sql").read_text(encoding="utf-8")
    seg = schema.split("6.2 frameworks")[-1].split("6.3 characters")[0]
    domain = set(re.findall(r"VALUES \(\?, '([a-z_]+)'", seg))
    if not domain:
        add("P0", "framework-type", "shared/database/schema.sql", "未能从 6.2 节解析出 type 取值域")
        return
    for p in md_files():
        for lineno, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if "frameworks" not in line:
                continue
            for lit in re.findall(r"type\s*=\s*'([a-z_]+)'", line):
                if lit not in domain:
                    add("P1", "framework-type", f"{rel(p)}:{lineno}", f"type='{lit}' 不在 6.2 取值域 {sorted(domain)}")
            for like in re.findall(r"type\s+LIKE\s+'%(\w+)%'", line, re.I):
                if not any(like in d for d in domain):
                    add("P1", "framework-type", f"{rel(p)}:{lineno}", f"type LIKE '%{like}%' 匹配不到任何取值")


def check_join_columns() -> None:
    """JOIN 语句里提到的列必须在被 JOIN 的某张表里。"""
    schema = (ROOT / "shared/database/schema.sql").read_text(encoding="utf-8")
    tables: dict[str, set[str]] = {}
    for m in re.finditer(r"CREATE TABLE IF NOT EXISTS (\w+)\s*\((.*?)\n\);", schema, re.S):
        cols = set()
        for line in m.group(2).splitlines():
            cm = re.match(r"\s*([a-z_][a-z0-9_]*)\s+[A-Z]", line)
            if cm:
                cols.add(cm.group(1))
        tables[m.group(1)] = cols

    for p in md_files():
        for lineno, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if "JOIN" not in line.upper():
                continue
            names = [n for n in re.findall(r"`(\w+)`", line) if n in tables]
            if len(names) < 2:
                continue
            union: set[str] = set()
            for n in names:
                union |= tables[n]
            for cand in re.findall(r"`([a-z_][a-z0-9_]*)`", line):
                if cand in tables:
                    continue
                if cand not in union:
                    add("P1", "join-column", f"{rel(p)}:{lineno}", f"{cand} 不在 {'/'.join(names)} 任一表中")


def check_write_templates() -> None:
    """写入时机表里要求写入的表，schema 必须有对应的 INSERT 模板。"""
    idx = ROOT / "shared/database/INDEX.md"
    schema = (ROOT / "shared/database/schema.sql").read_text(encoding="utf-8")
    if not idx.exists():
        return
    seg = idx.read_text(encoding="utf-8").split("## 三、写入时机")[-1]
    tables = set(re.findall(r"CREATE TABLE IF NOT EXISTS (\w+)", schema))
    required: set[str] = set()
    for line in seg.splitlines():
        if line.startswith("|"):
            required |= {n for n in re.findall(r"`(\w+)`", line) if n in tables}
    for table in sorted(required):
        if not re.search(rf"INSERT INTO {table}\b", schema):
            add("P1", "write-template", "shared/database/INDEX.md", f"{table} 被要求写入，但 schema 无 INSERT 模板")


def check_schema_executes() -> None:
    """schema.sql 必须能被 sqlite3 完整执行，并建出声称数量的表。"""
    import sqlite3

    path = ROOT / "shared/database/schema.sql"
    sql = path.read_text(encoding="utf-8")
    try:
        conn = sqlite3.connect(":memory:")
        conn.executescript(sql)
        rows = conn.execute(
            "select name from sqlite_master where type='table' and name not like 'sqlite_%'"
        ).fetchall()
        conn.close()
    except Exception as exc:  # noqa: BLE001 - 报告任意 SQL 错误
        add("P0", "schema-exec", "shared/database/schema.sql", f"执行失败：{exc}")
        return
    if len(rows) != 23:
        add("P1", "schema-exec", "shared/database/schema.sql", f"建出 {len(rows)} 张表，文档声称 23 张")


# 已统一过的术语 / 写法。这些是历史遗留变体，出现即说明有文件没改到。
# 每条： (禁用模式, 应为)
LEGACY_TOKENS = [
    (r"category\s*=\s*'foreshadow'", "type='foreshadow'"),
    (r"type\s+LIKE\s+'%(plot|world)%'", "type='plot_node' / 'world_structure'"),
    (r"romance_design\.md", "female/templates/romance_line.md"),
    (r"relationship_with_protagonist", "relationship_with_mc（旧列已废弃）"),
    (r"甜为主/虐为主", "甜宠主/虐恋主"),
    (r"少量允许", "有限型"),
    (r"并肩作战：", "并肩作战型："),
    (r"十五维", "13 通用 + 专项"),
    (r"通用评测（11 个）", "通用评测（13 个）"),
    (r"female_character_quality / protagonist_depth_quality", "该行已并入前一行，不应单独存在"),
]


def check_legacy_tokens() -> None:
    """已统一的写法不得以旧形式重现（防「改一处漏三处」）。"""
    for p in md_files() + [ROOT / "shared/database/schema.sql"]:
        if is_history(p):
            continue
        for lineno, line in enumerate(p.read_text(encoding="utf-8").split("\n"), 1):
            for pattern, should_be in LEGACY_TOKENS:
                if "已废弃" in line or "暂不使用" in line:
                    continue  # 废弃列/表的定义与说明行，允许出现旧名
                if re.search(pattern, line):
                    add("P1", "legacy-token", f"{rel(p)}:{lineno}", f"旧写法 {pattern!r}，应为 {should_be}")


def check_orphan_fragment() -> None:
    """上一行末尾被切出来的残片（常见于按控制字符断行后的错误修复）。"""
    for p in md_files():
        lines = p.read_text(encoding="utf-8").split("\n")
        for i in range(1, len(lines)):
            prev, cur = lines[i - 1].strip(), lines[i].strip()
            if len(cur) >= 20 and prev and cur in prev:
                add("P1", "orphan-fragment", f"{rel(p)}:{i + 1}", f"本行是上一行的尾巴：{cur[:40]!r}")


# 允许单边写入的表（女频专属 / 快穿专属），不算不对称
ONE_SIDED_OK = {"romance_lines", "system_tasks"}

# 入库区必须写到的章节字段（评测 Agent 会消费）
REQUIRED_CHAPTER_FIELDS = ("word_count", "summary", "content")


def _persist_region(path: pathlib.Path) -> str:
    text = path.read_text(encoding="utf-8")
    for marker in ("## 章节入库", "## 七、章节入库与记录字段"):
        if marker in text:
            return text.split(marker, 1)[1].split("\n## ", 1)[0]
    return ""


def check_write_symmetry() -> None:
    """男女频的入库义务必须对称（除允许的单边表），且关键字段必须写到。"""
    schema = (ROOT / "shared/database/schema.sql").read_text(encoding="utf-8")
    tables = set(re.findall(r"CREATE TABLE IF NOT EXISTS (\w+)", schema))
    regions = {
        "male": _persist_region(ROOT / "male/prompts/chapter_flow.md"),
        "female": _persist_region(ROOT / "female/prompts/female_chapter_flow.md"),
    }
    written = {k: {t for t in tables if t in v} for k, v in regions.items()}
    only_male = written["male"] - written["female"] - ONE_SIDED_OK
    only_female = written["female"] - written["male"] - ONE_SIDED_OK
    for t in sorted(only_male):
        add("P1", "write-symmetry", "female/prompts/female_chapter_flow.md", f"男频入库写了 {t}，女频没写")
    for t in sorted(only_female):
        add("P1", "write-symmetry", "male/prompts/chapter_flow.md", f"女频入库写了 {t}，男频没写")

    for branch, region in regions.items():
        if not region:
            add("P0", "persist-region", f"{branch}/prompts", "找不到入库小节")
            continue
        for field in REQUIRED_CHAPTER_FIELDS:
            if field not in region:
                add("P1", "persist-field", f"{branch}/prompts", f"入库小节没有写到 chapters.{field}")


def check_fence_heading_only() -> None:
    """围栏块里如果只有标题没有其他内容，多半是围栏错位（标题本应在围栏外）。"""
    for p in md_files():
        lines = p.read_text(encoding="utf-8").split("\n")
        start: int | None = None
        body: list[str] = []
        for i, line in enumerate(lines, 1):
            if re.match(r"^ {0,3}```", line):
                if start is None:
                    start, body = i, []
                else:
                    content = [ln for ln in body if ln.strip()]
                    if content and all(re.match(r"^#{1,6} ", ln) for ln in content):
                        add("P1", "fence-heading-only", f"{rel(p)}:{start}", f"围栏里只有标题：{content[0][:40]!r}")
                    start = None
                continue
            if start is not None:
                body.append(line)


def main() -> int:
    for fn in (check_frontmatter, check_index, check_refs, check_fences, check_schema_ref, check_claims, check_review_contract, check_genre_lists, check_readme_sync, check_table_columns, check_reflection_types, check_agent_refs, check_review_coverage, check_romance_stage_enum, check_dialogue_metric, check_bare_md_refs, check_control_chars, check_column_predicates, check_scene_menus, check_framework_types, check_join_columns, check_write_templates, check_schema_executes, check_legacy_tokens, check_orphan_fragment, check_write_symmetry, check_fence_heading_only):
        fn()

    if not violations:
        print("VIOLATIONS: 0")
        return 0

    order = {"P0": 0, "P1": 1, "P2": 2}
    violations.sort(key=lambda v: (order[v[0]], v[1], v[2]))
    for level, check, where, msg in violations:
        print(f"[{level}] {check:<16} {where:<45} {msg}")
    counts = {lv: sum(1 for v in violations if v[0] == lv) for lv in ("P0", "P1", "P2")}
    print(f"\nVIOLATIONS: {len(violations)}  (P0={counts['P0']} P1={counts['P1']} P2={counts['P2']})")
    return 1 if counts["P0"] or counts["P1"] else 0


if __name__ == "__main__":
    sys.exit(main())
