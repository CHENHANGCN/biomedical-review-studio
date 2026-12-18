# Biomedical Review Studio

**English** · [简体中文](README.zh-CN.md)

**[User guide](USAGE.md)** · [Offline guide](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1-guide.html)

[English](USAGE.md) · [简体中文](docs/usage/zh-CN.md) · [繁體中文](docs/usage/zh-TW.md) · [日本語](docs/usage/ja.md) · [한국어](docs/usage/ko.md) · [Español](docs/usage/es.md) · [Français](docs/usage/fr.md) · [Deutsch](docs/usage/de.md) · [Português (Brasil)](docs/usage/pt-BR.md)

An agent skill for planning, drafting, editing, and reviewing biomedical narrative reviews. It helps authors compare studies, develop explanations across sections, and revise manuscript text while preserving scientific meaning and citation support.

The workflow brings together a topic architect, a scientific editor, and four simulated reviewers. Choose the task you need, from improving one paragraph to revising a complete manuscript after review.

## What you can do

| Task | Useful input | Expected output |
| --- | --- | --- |
| Develop a review topic | Research area, intended readers, candidate questions, and available literature | Topic comparisons, a central question, an argument outline, and studies that support or challenge the proposed direction |
| Draft or restructure a manuscript | Source material, an outline or draft, and the requested scope | Manuscript text that compares findings, explains differing results, and connects sections |
| Edit, translate, or shorten text | The passage, its citations, and the desired language or length | Revised text preserving findings, terminology, qualifications, and citation relationships |
| Run a simulated review | A fixed manuscript version, references, figures and legends, and target readers or journal | Four reviewer reports when isolated contexts are available, an issue matrix, and a prioritized revision plan |
| Revise after review | The manuscript, reviewer comments, and supporting sources | A revised manuscript and a record of how substantive comments were addressed and checked |

Start with the materials you have. Specify the target section, output language, and desired deliverable. Include full text and figure images when you want claims or figures checked closely.

## What changed in v7.1

A broad topic can lead to several different searches. The skill compares possible questions, then looks for the observation that would distinguish their answers. When new evidence arrives, it revisits the central comparison and checks whether the revision still explains why the findings differ. A reviewer first reads the revised text against its sources, then compares it with the earlier draft. [How synthesis is checked](references/synthesis-check.md)

## Install in Codex

[Download Biomedical Review Studio v7.1](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1.zip). Extract the ZIP and place the entire `biomedical-review-studio` folder in your skills directory. See the [release notes](https://github.com/CHENHANGCN/biomedical-review-studio/releases/tag/v7.1) for the checksum and upgrade details.

Use a Codex environment with local skill support and access to your manuscript files. Literature searches require the host's search tools and access to the relevant sources. Isolated reviewer contexts require multi-agent support.

### Ask the skill installer

Paste this request into Codex where `$skill-installer` is available.

```text
$skill-installer Install the skill from
https://github.com/CHENHANGCN/biomedical-review-studio
The skill is at the repository root. Use biomedical-review-studio
as the installed folder name and include its references, scripts, assets, agents, and corpus folders.
For the installer script, pass --path . --name biomedical-review-studio.
```

### Install manually with Git

For a user-level installation, clone the complete repository into your local skills directory. The following commands use the user-level location documented by Codex. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills)

**Windows PowerShell**

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE/.agents/skills" | Out-Null
git clone https://github.com/CHENHANGCN/biomedical-review-studio.git "$env:USERPROFILE/.agents/skills/biomedical-review-studio"
```

**macOS / Linux**

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/CHENHANGCN/biomedical-review-studio.git "$HOME/.agents/skills/biomedical-review-studio"
```

Keep `SKILL.md`, `references/`, `scripts/`, `assets/`, `agents/`, and `corpus/` together. If the skill is already installed, update that installation in its existing location. For an installation created with `git clone`, run `git pull --ff-only` inside its folder after reviewing any local edits.

Invoke `$biomedical-review-studio` in Codex, or select the skill through your client's skill selector. If a newly installed skill does not appear, restart the client. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills)

## Example requests

The skill's default conversation language is Chinese. Edits follow the manuscript's language, and new manuscript writing defaults to English. State your preferred language to override these defaults. The skill instructions and reference notes are primarily Chinese.

### Compare possible topics

```text
$biomedical-review-studio
I am planning a narrative review on recovery of lung innate immunity after influenza.
Using the supplied papers, compare three possible scopes, identify the central
question for each, and propose an outline for the most feasible direction.
Search for recent closely related reviews and explain the differences in scope.
Write the topic assessment in English.
```

### Improve the introduction

```text
$biomedical-review-studio
Revise the attached introduction in English. Use the supplied findings to develop
the scientific problem and connect the paragraphs. Preserve the correspondence
between claims and citations, and provide the revised text with a short explanation
of substantive changes.
```

### Review a manuscript

```text
$biomedical-review-studio
Review this manuscript version with the four simulated reviewers.
Use the same manuscript, references, and figures for every reviewer.
Provide their reports, a consolidated issue matrix, and a prioritized revision plan.
State which materials were checked and which sources remain unavailable.
Write the reports in English.
```

### Revise against comments

```text
$biomedical-review-studio
Revise the manuscript using the attached review comments and supporting papers.
Address scientific and structural issues before language editing.
Check each substantive change against the corresponding comment and report its
status as unresolved, revised and awaiting verification, verified, awaiting
material, or disputed.
Deliver the English manuscript and the comment-handling record.
```

## How the six roles work

| Role | Main focus |
| --- | --- |
| Topic architect | Scientific question, scope, contribution, readers, and outline |
| Scientific editor | Study comparisons, paragraph reasoning, section progression, terminology, and wording |
| R1 · Novelty and editorial fit | Contribution, relevance, scope, and value to the intended readers |
| R2 · Evidence and methods | Source support, study design, numbers, selection bias, and comparability |
| R3 · Mechanisms and translation | Causal reasoning, competing explanations, model extrapolation, and clinical relevance |
| R4 · Argument and expression | Structure, reasoning, figure–text consistency, and strength of conclusions |

For the initial review, R1–R4 receive the same fixed input in separate contexts. Their reports are completed before synthesis, and disagreements are retained. With limited concurrency, reviews can run in batches. When the host cannot provide isolated contexts, the output is identified as a single-model, four-perspective preview. The topic architect and editor support planning and revision outside the initial reviewer deliberations. [Review protocol](references/review-protocol.md)

After revision, verification checks the actual changed passages against the original comments and criteria. The completion record distinguishes unresolved issues, revisions awaiting verification, verified changes, missing materials, and reasoned disagreements. [Revision and verification](references/revision-verification.md)

## Repository guide

```text
biomedical-review-studio/
├── README.md
├── README.zh-CN.md
├── USAGE.md
├── docs/usage/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── assets/
│   ├── claims.tsv
│   ├── sources.tsv
│   └── workbench.md
├── corpus/
├── scripts/
└── references/
    ├── topic-architect.md
    ├── scientific-editor.md
    ├── reviewer-1.md … reviewer-4.md
    ├── review-protocol.md
    ├── revision-verification.md
    ├── writing-transfer.md
    ├── study-selection-example.md
    ├── synthesis-check.md
    ├── skill-evaluation.md
    └── … additional writing and verification guides
```

| Read this | For |
| --- | --- |
| [Skill entry point](SKILL.md) | Task routing, shared requirements, and deliverables |
| [From material to prose](references/writing-transfer.md) | Turning research comparisons into manuscript paragraphs |
| [Study selection example](references/study-selection-example.md) | A continuous worked example of selecting studies and developing sections |
| [Synthesis checks](references/synthesis-check.md) | Forming and checking judgments across studies and models |
| [Manuscript and working records](references/manuscript-boundary.md) | Deciding where scientific content and editorial records belong |
| [Learning corpus](references/learning-corpus.md) | Sources, reading scope, access limits, and analysis notes |
| [Skill evaluation](references/skill-evaluation.md) | Comparing actual writing outcomes under defined conditions |
| [Workbench](assets/workbench.md) | Optional working templates |

Drafting starts with the question and the studies at hand. The optional `corpus/` collection includes notes on 140 reviews, focused readings, and [50 additional writing exercises](corpus/practice-50/index.md). Each exercise records an independent draft, a comparison with the review, and a rewrite. See the [corpus guide](references/learning-corpus.md) for coverage and limitations.

## Scope and scientific responsibility

This skill supports narrative-review workflows and simulated academic critique. Authors remain responsible for verifying scientific claims, citations, and submission requirements. Systematic reviews require an appropriate search, screening, and synthesis methodology. Real peer review and publication decisions remain with journals and reviewers.

Assessment depth depends on the materials and tools available. Claims should retain the relevant study population or model, comparison, outcome, and limitations. Unresolved source checks are reported with their locations, and drafts containing unresolved placeholders are identified as working drafts. Readiness judgments remain conditional on the verified scope.

## Feedback

To report an issue, include the relevant file, the task you attempted, the behavior observed, and a concise example that can be shared publicly. Suggestions for clearer instructions, improved examples, and README translations are welcome. [Open an issue](https://github.com/CHENHANGCN/biomedical-review-studio/issues)
