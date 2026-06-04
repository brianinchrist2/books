# 学习讨论手册 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create `v2_20_学习讨论手册.md` — a structured study guide with ~184 discussion questions organized by chapter, theme, and question type (guiding vs exploratory).

**Architecture:** Single markdown file. Each of the 19 chapter units follows a fixed template: chapter summary → core scriptures → 2-3 themed discussion sections (each with 2 guiding + 2 exploratory questions) → weekly practice challenge. Content is derived by reading each chapter's source markdown and the existing `v2_20_讨论题.md` question bank.

**Tech Stack:** Markdown only. No code, no build step.

**Spec:** `docs/superpowers/specs/2026-04-12-study-guide-design.md`

---

## File Map

| File | Action | Purpose |
|------|--------|---------|
| `v2_20_学习讨论手册.md` | Create | The complete study guide output |
| `v2_20_讨论题.md` | Read only | Existing 86 questions as source material |
| `v2_00_前言.md` ~ `v2_19_附录.md` | Read only | Chapter content for summaries, scripture extraction, question writing |
| `v2_00_目录.md` | Read only | Chapter structure reference |

---

### Task 1: Write file header and usage instructions

**Files:**
- Create: `v2_20_学习讨论手册.md`

- [ ] **Step 1:** Create `v2_20_学习讨论手册.md` with the following content:

```markdown
# 学习讨论手册

> 《家教会的本体论革命：Oikos、Koinonia、Oikonomia 的圣经蓝图》

## 使用说明

本手册为全书每一章提供结构化的讨论材料，适用于以下三种场景：

- **小组读书会**：5-12人，由一位带领者引导，每次聚会覆盖1-2章。建议按主题选取，每个主题约需15-20分钟。时间有限时可只选一个主题。
- **家教会内部研读**：在聚餐或互动式聚会中穿插使用。可以从"实践挑战"倒推，选择与当周生活最相关的主题展开。
- **个人自修**：阅读完一章后，先用引导性问题检验自己是否读懂了核心论点，再用探索性问题进行深层反思。

**问题类型说明：**

- **引导性问题** — 帮助回顾和理解本章核心论点。答案基本可以从书中找到，目的是确保"读懂了"，为后续讨论建立共同基础。
- **探索性问题** — 没有标准答案。邀请参与者将论点与自身经验对照、推演不同选择的后果、回应可能的反对意见，形成自己的判断。

**带领者提示**：每个主题包含4个问题（2引导+2探索）。若时间充裕可全部覆盖；若时间有限，建议每个主题至少讨论1个引导性问题和1个探索性问题。每章结尾的"本周实践挑战"适合作为散会前的共同承诺。

---
```

- [ ] **Step 2:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): create file with header and usage instructions"
```

---

### Task 2: Write 前言 + 导言 discussion units

**Files:**
- Modify: `v2_20_学习讨论手册.md`
- Read: `v2_00_前言.md`, `v2_02_导言.md`, `v2_20_讨论题.md`

- [ ] **Step 1:** Read `v2_00_前言.md` thoroughly. Identify core arguments, key scriptures, and compare with existing questions in `v2_20_讨论题.md` (前言 section, 3 questions).

- [ ] **Step 2:** Append the 前言 discussion unit to `v2_20_学习讨论手册.md` following this structure:

```markdown
## 前言：中国教会的处境化呼唤

### 本章概要

[3-5 sentences summarizing the preface's core arguments in plain language]

### 核心经文

- [2-3 key scripture references cited in the preface]

### 主题一：教会形态是"圣经规范"还是"文化选择"？

**引导性问题**
1. [question]
2. [question]

**探索性问题**
1. [question — 经验对照 or 场景推演 dimension]
2. [question — 后果分析 or 立场回应 dimension]

### 主题二：中国教会的危机出在哪里？

**引导性问题**
1. [question]
2. [question]

**探索性问题**
1. [question]
2. [question]

### 本周实践挑战

> [specific, actionable challenge related to the preface themes]
```

Question writing rules:
- Guiding questions: plain language, answers findable in the chapter
- Exploratory questions: each should exercise one of the four dimensions (经验对照, 场景推演, 后果分析, 立场回应). Across the 4 exploratory questions in this unit, cover at least 3 different dimensions.
- Reuse/adapt relevant questions from `v2_20_讨论题.md` where they fit, but rewrite to match the guiding/exploratory classification.

- [ ] **Step 3:** Read `v2_02_导言.md` thoroughly. Repeat the same process to append the 导言 discussion unit with its 2 themes.

- [ ] **Step 4:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): add 前言 and 导言 discussion units"
```

---

### Task 3: Write 第一部 discussion units (第一章)

**Files:**
- Modify: `v2_20_学习讨论手册.md`
- Read: `v2_03_第一章_身份的迷失.md`, `v2_20_讨论题.md`

- [ ] **Step 1:** Read `v2_03_第一章_身份的迷失.md` thoroughly. Note: this chapter has **3 themes** (三大误解, 殿宇情结, 门徒还是观众). Identify core scriptures.

- [ ] **Step 2:** Append the 第一章 discussion unit with 3 themes × 4 questions each = 12 questions + summary + scriptures + practice challenge.

- [ ] **Step 3:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): add 第一章 discussion unit (3 themes)"
```

---

### Task 4: Write 第二部 discussion units (第二章 ~ 第五章)

**Files:**
- Modify: `v2_20_学习讨论手册.md`
- Read: `v2_04_第二章_寻找蓝图.md`, `v2_05_第三章_上帝的计划与使命.md`, `v2_06_第四章_神圣的原型.md`, `v2_07_第五章_国度社群的生态.md`, `v2_20_讨论题.md`

- [ ] **Step 1:** Read each chapter file. For each chapter:
  - Write chapter summary (3-5 sentences, plain language)
  - Extract 2-3 core scriptures
  - Write questions for each theme per the spec theme table:
    - 第二章: 2 themes (山上的样式, 描述→规范)
    - 第三章: 2 themes (教会为谁存在, Oikos原初载体)
    - 第四章: 3 themes (原始设计vs备选, 加法vs乘法, 海星的坚韧)
    - 第五章: 2 themes (Koinonia完整生态, 凡物公用)
  - Write practice challenge for each chapter

- [ ] **Step 2:** Append all four chapter units to `v2_20_学习讨论手册.md`.

- [ ] **Step 3:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): add 第二~五章 discussion units (第二部)"
```

---

### Task 5: Write 第三部 discussion units (第六章 ~ 第七章)

**Files:**
- Modify: `v2_20_学习讨论手册.md`
- Read: `v2_08_第六章_救赎史的轨迹.md`, `v2_09_第七章_动态的策略.md`, `v2_20_讨论题.md`

- [ ] **Step 1:** Read each chapter. Write discussion units:
  - 第六章: 2 themes (同在从建筑走向哪里, 圣殿被毁)
  - 第七章: 3 themes (保罗vs现代宣教, 蒲公英模式, 平信徒角色)

- [ ] **Step 2:** Append to file.

- [ ] **Step 3:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): add 第六~七章 discussion units (第三部)"
```

---

### Task 6: Write 第四部 discussion units (第八章 ~ 第十章)

**Files:**
- Modify: `v2_20_学习讨论手册.md`
- Read: `v2_10_第八章_Oikonomia_上.md`, `v2_11_第九章_Oikonomia_下.md`, `v2_12_第十章_国度的权能.md`, `v2_20_讨论题.md`

- [ ] **Step 1:** Read each chapter. Write discussion units:
  - 第八章: 2 themes (管理学vs神学, 集中vs分赐)
  - 第九章: 2 themes (学位vs生命, 契约vs盟约)
  - 第十章: 2 themes (简朴与能力的倒置, 圣灵动力核心)

- [ ] **Step 2:** Append to file.

- [ ] **Step 3:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): add 第八~十章 discussion units (第四部)"
```

---

### Task 7: Write 第五部 discussion units (第十一章 ~ 第十三章)

**Files:**
- Modify: `v2_20_学习讨论手册.md`
- Read: `v2_13_第十一章_祭坛的转移.md`, `v2_14_第十二章_神圣爱宴.md`, `v2_15_第十三章_互动式聚会.md`, `v2_20_讨论题.md`

- [ ] **Step 1:** Read each chapter. Write discussion units:
  - 第十一章: 2 themes (维持礼拜→装备门徒, 剧场→客厅)
  - 第十二章: 2 themes (圣餐原貌, 餐桌上的面具)
  - 第十三章: 2 themes (独白vs交响乐, 慎思明辨的权柄)

- [ ] **Step 2:** Append to file.

- [ ] **Step 3:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): add 第十一~十三章 discussion units (第五部)"
```

---

### Task 8: Write 第六部 discussion units (第十四章 ~ 第十五章)

**Files:**
- Modify: `v2_20_学习讨论手册.md`
- Read: `v2_16_第十四章_从孤立到联结.md`, `v2_17_第十五章_功能的分化与协作.md`, `v2_20_讨论题.md`

- [ ] **Step 1:** Read each chapter. Write discussion units:
  - 第十四章: 2 themes (凋亡还是癌变, 使徒性网络≠NAR)
  - 第十五章: 2 themes (不是全能组织, Modality与Sodality协作)

- [ ] **Step 2:** Append to file.

- [ ] **Step 3:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): add 第十四~十五章 discussion units (第六部)"
```

---

### Task 9: Write 结语 + 附录 discussion units

**Files:**
- Modify: `v2_20_学习讨论手册.md`
- Read: `v2_18_结语.md`, `v2_19_附录_家教会启动路线图.md`, `v2_20_讨论题.md`

- [ ] **Step 1:** Read each file. Write discussion units:
  - 结语: 2 themes (主权使用≠设计认可, 回归还是创新)
  - 附录: 2 themes (四个阶段, 最常见的坑)

- [ ] **Step 2:** Append to file.

- [ ] **Step 3:** Commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): add 结语 and 附录 discussion units"
```

---

### Task 10: Final review and quality check

**Files:**
- Modify: `v2_20_学习讨论手册.md`

- [ ] **Step 1:** Read the complete `v2_20_学习讨论手册.md` and verify:
  - All 19 chapter units are present
  - Each unit has: summary + scriptures + themed questions + practice challenge
  - Total question count is approximately 184 (46 themes × 4 questions)
  - Guiding questions use plain language, answers are in the book
  - Exploratory questions cover multiple dimensions across each chapter (经验对照, 场景推演, 后果分析, 立场回应)
  - Practice challenges are specific and actionable
  - Theme names are judgment/question sentences, not neutral labels
  - No duplicate questions across chapters

- [ ] **Step 2:** Fix any issues found.

- [ ] **Step 3:** Final commit.

```bash
git add v2_20_学习讨论手册.md
git commit -m "feat(study-guide): complete review and quality pass"
```

---

## Summary

| Task | Content | Themes | Est. Questions |
|------|---------|--------|----------------|
| 1 | Header + usage instructions | — | — |
| 2 | 前言 + 导言 | 4 | 16 |
| 3 | 第一章 | 3 | 12 |
| 4 | 第二~五章 | 9 | 36 |
| 5 | 第六~七章 | 5 | 20 |
| 6 | 第八~十章 | 6 | 24 |
| 7 | 第十一~十三章 | 6 | 24 |
| 8 | 第十四~十五章 | 4 | 16 |
| 9 | 结语 + 附录 | 4 | 16 |
| 10 | Review + fixes | — | — |
| **Total** | **19 units** | **41 themes** | **~164 questions** |

Note: Chapters 1, 4, and 7 have 3 themes each (12 questions), all others have 2 themes (8 questions). Actual total: 41 × 4 = 164 base questions. Some themes may warrant an extra question during writing, targeting ~184.
