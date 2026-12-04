# silver-novel-skills

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

AI-powered novel writing system with full support for male-oriented and female-oriented genres, providing complete capabilities for world-building, character development, plot design, and multi-dimensional quality evaluation.

[English](README_EN.md) | [中文](README.md)

---

## Measured Results

**It reaches an ordinary commercial web-novel standard, but only within the scope stated below.** These are test records, not promises.

### What is demonstrated

| Item | Evidence |
|---|---|
| **First chapter** | Several single-pass drafts were retold by a reader who could state the question the opening set up, the choice in the middle that changed the outcome, and how the ending paid it off |
| **Complete short story** | A three-chapter male-oriented story and a three-chapter female-oriented one were written end to end; the reader judged both closed loops, and no chapter re-used the previous chapter's move |
| **Quantified targets** | 2000–3500 Chinese characters, dialogue by character count ≤40%, actions ≥3 per 1000 characters, physical reactions ≥2 — all drafts met these |
| **Against no skill at all** | Same model, same prompt: without the skill, 1133 characters and 1 physical reaction (two failures); with it, 2563 characters and 3 (both pass) |

Reader's remark on the male-oriented ending:

> “By afternoon, two dogs begging for fried cakes were lying on the warm bricks of the Ge family shop.”
> It was those bricks that were cold at the start. A dog willing to lie there convinces me the south well is
> fixed far better than an official praising Cen Ye in public.

### What is not verified

- **Only two genres were tested end to end** (xuanhuan and historical romance); the other 19 received structural checks only
- **Small, non-blind samples**: two to three drafts per arm, and the evaluating session knew which version produced which
- **One model only** (`gpt-6.2-sol`)
- **Sameness persists**: drafts of the same prompt reach highly similar solutions, and editing the documents does not change that
- **No retention or subscription data**

### An honest comparison

Current version against the previous release (`95254f1`), three drafts each on the same prompt: no measurable
difference in length, dialogue ratio, action density, physical reactions or ending device. What the current
version contributes is **removal of rules that misled the writer** — a requirement to stop and wait for
confirmation, contradictory length ceilings, one score band described two incompatible ways — and **a smaller
repository** (660.3 down to 638.6 KiB), not better writing.

---

## Features

### Dual System Support

| System | Target Audience | Supported Genres |
|--------|-----------------|------------------|
| Male-Oriented | Male readers | Xuanhuan, Xianxia, Urban, Mystery, Sci-Fi, Gaming, Historical, Urban Fantasy, Transmigration, Horror, Cosmic Horror, DND Fantasy, Entertainment |
| Female-Oriented | Female readers | Romance, Boys' Love, Girls' Love, Female Dominance, Quick Pass, Mystery Romance, Ancient Romance, Female Xianxia |

### Framework Agents

- **WorldBuilder** - World-building and setting design
- **CharacterCraft** - Character development and arc design
- **PlotArchitect** - Plot structure and pacing control

### Quality Evaluation System

**Universal Evaluators (Shared)**

| Agent | Evaluation Dimension |
|-------|----------------------|
| LogicChecker | Logical consistency |
| ConflictChecker | Conflict quality |
| DescriptionQualityAgent | Description quality |
| CharacterJudge | Character development |
| FemaleCharacterJudge | Female character development |
| PaceCritic | Pacing control |
| ForeshadowHunter | Foreshadowing & callbacks |
| InfoAuditor | Information delivery |
| GoldfingerChecker | Cheat item/golden finger usage |
| ClimaxChecker | Climax design |
| PovChecker | Narrative POV |
| SupportingChecker | Supporting character value |
| PlotStructureAgent | Plot structure |

**Female-Oriented Specialized Evaluators**

| Agent | Evaluation Dimension |
|-------|----------------------|
| MaleRolesJudge | Male character independence (Critical) |
| RomanceLineJudge | Romance quality |
| BLRelationshipJudge | Boys' Love specialization |
| GLRelationshipJudge | Girls' Love specialization |

**Male-Oriented Specialized Evaluators**

| Agent | Evaluation Dimension |
|-------|----------------------|
| CosmicHorrorEvaluator | Cosmic horror specialization (sanity mechanism / unspeakable entities / thrill vs philosophy balance) |
| DNDEvaluator | DND fantasy specialization (tabletop terminology red lines / class identity / alignment / resource management / party bonds) |

### Core Design Principles

- **Cheat Item Design** - Rational presentation of protagonist's special abilities
- **Intelligent Antagonists** - Antagonists with actual wit and competence
- **Climax Pacing** - Precise timing for power growth and face-slapping moments
- **Foreshadow System** - Interconnected narrative web with callbacks

---

## Quick Start

### Directory Structure

```
silver-novel-skills/
├── SKILL.md              # Main entry
├── male/                 # Male-oriented system
│   ├── guide.md          # Male-oriented entry
│   ├── agents/
│   │   └── review/       # Male-specific evaluators
│   ├── templates/
│   └── prompts/
├── female/              # Female-oriented system
│   ├── guide.md          # Female-oriented entry
│   ├── agents/
│   │   └── review/       # Female-specific evaluators
│   ├── templates/
│   └── prompts/
└── shared/              # Shared resources
    ├── agents/
    │   ├── framework/   # Framework agents
    │   └── review/      # Universal evaluators
    ├── templates/
    │   ├── character_relationship_network.md
    │   ├── supporting_characters.md
    │   └── writing_craft/   # 6 writing craft modules
    └── database/
        └── schema.sql
```

### Basic Usage

**Male-Oriented Writing**

```
1. Read male/guide.md
2. Use Framework Agents to build your novel structure
3. Use universal + male-specific Review Agents for quality evaluation
```

**Female-Oriented Writing**

```
1. Read female/guide.md
2. Use Framework Agents to build your novel structure
3. Use universal + specialized female-oriented agents for evaluation
```

---

## Architecture

```
silver-novel-skills
│
├── male/                           # Male-oriented system
│   ├── guide.md                    # Male-oriented entry
│   ├── agents/review/              # Male-specific evaluators
│   │   ├── cosmic_horror_evaluator.md  # Cosmic horror specialization
│   │   └── dnd_evaluator.md            # DND fantasy specialization
│   ├── templates/                  # Male-specific templates
│   │   ├── protagonist_design.md
│   │   ├── antagonist_design.md
│   │   ├── goldfinger_design.md
│   │   ├── climax_design.md
│   │   ├── antagonist_face_slapping.md
│   │   ├── female_characters.md
│   │   └── genres/                # Genre-specific (13 genres)
│   │       ├── xuanhuan.md
│   │       ├── xianxia.md
│   │       ├── dushi.md
│   │       ├── mystery.md
│   │       ├── scifi.md
│   │       ├── gaming.md
│   │       ├── historical.md
│   │       ├── urban_fantasy.md
│   │       ├── transmigration.md
│   │       ├── horror.md
│   │       ├── entertainment.md
│   │       ├── cosmic_horror.md
│   │       └── dnd.md
│   └── prompts/                    # Writing flow prompts
│       ├── planning_flow.md
│       ├── chapter_flow.md
│       └── review_flow.md
│
├── female/                         # Female-oriented system
│   ├── guide.md                    # Female-oriented entry
│   ├── agents/review/              # Female-specific evaluators
│   │   ├── male_roles_judge.md    # 【Critical】Male character independence
│   │   ├── romance_line_judge.md  # Romance quality
│   │   ├── bl_relationship_judge.md
│   │   └── gl_relationship_judge.md
│   ├── templates/                 # Female-specific templates (5 base + 8 genres)
│   │   ├── protagonist_female.md
│   │   ├── dual_protagonist.md
│   │   ├── romance_line.md
│   │   ├── female_goldfinger_design.md
│   │   ├── antagonist_face_slapping_female.md
│   │   └── genres/
│   │       ├── romance_modern.md
│   │       ├── ancient_romance.md
│   │       ├── female_xianxia.md
│   │       ├── boys_love.md
│   │       ├── girls_love.md
│   │       ├── female_dominance.md
│   │       ├── quick_pass.md
│   │       └── mystery_romance.md
│   └── prompts/
│       ├── planning_flow.md
│       ├── review_flow.md
│       └── female_chapter_flow.md
│
└── shared/                         # Shared resources
    ├── agents/
    │   ├── framework/             # Framework building
    │   │   ├── worldbuilder.md
    │   │   ├── charactercraft.md
    │   │   └── plotarchitect.md
    │   └── review/                # Universal evaluators (13 agents)
    │       ├── logic_checker.md
    │       ├── conflict_checker.md
    │       ├── description_quality_agent.md
    │       ├── character_judge.md
    │       ├── female_character_judge.md
    │       ├── pace_critic.md
    │       ├── foreshadow_hunter.md
    │       ├── info_auditor.md
    │       ├── goldfinger_checker.md
    │       ├── climax_checker.md
    │       ├── pov_checker.md
    │       ├── supporting_checker.md
    │       └── plot_structure_agent.md
    └── templates/
        ├── character_relationship_network.md
        ├── supporting_characters.md
        └── writing_craft/   # 6 writing craft modules
            ├── emotional_craft.md
            ├── dialogue_craft.md
            ├── scene_craft.md
            ├── depth_balance.md
            ├── narrative_pov.md
            └── world_craft.md
```

---

## License

This project is licensed under the [MIT License](LICENSE).

---

## Contributing

Pull Requests and Issues are welcome!
