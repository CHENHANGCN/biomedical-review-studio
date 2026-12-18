# 六专家生物医学综述工作室

[English](README.md) · **简体中文**

**[使用指南](docs/usage/zh-CN.md)** · [离线版](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1-guide.html)

[English](USAGE.md) · [简体中文](docs/usage/zh-CN.md) · [繁體中文](docs/usage/zh-TW.md) · [日本語](docs/usage/ja.md) · [한국어](docs/usage/ko.md) · [Español](docs/usage/es.md) · [Français](docs/usage/fr.md) · [Deutsch](docs/usage/de.md) · [Português (Brasil)](docs/usage/pt-BR.md)

用于生物医学叙述性综述选题、起草、编辑、模拟审稿和修订的智能体技能。通过比较具体研究、解释不同结果和组织章节关系，帮助作者形成连贯的科学论证，并保留原有事实、限定条件与引用对应。

工作流程包含一位选题专家、一位科学编辑和四位模拟审稿人。可以按当前需要调用，从修改一个段落到完成全文的审后修订。

## 可以完成什么

| 任务 | 建议提供的材料 | 主要产物 |
| --- | --- | --- |
| 选题与提纲 | 研究方向、目标读者、候选问题和已有文献 | 选题比较、核心问题、论证提纲，以及支持或挑战该方向的研究 |
| 正文起草与重构 | 原始材料、提纲或初稿，以及本次写作范围 | 能够比较发现、解释结果差异并衔接各节的正文 |
| 润色、翻译与压缩 | 待修改文字、对应引文、语言或篇幅要求 | 保留研究发现、术语、限定和引用关系的修订文本 |
| 模拟审稿 | 固定版本的稿件、参考文献、图表与图注，以及目标读者或期刊 | 审稿报告、问题矩阵和修改优先级，支持隔离上下文时交付四份独立报告 |
| 按意见修订 | 稿件、审稿意见及相关原始文献 | 修订稿，以及重要意见的处理和复核记录 |

可以从现有材料开始，说明需要处理的章节、输出语言和交付内容。若需要细查论断或图表，请提供相应全文与图像。

## v7.1 更新

拿到宽泛的主题后，先比较不同问题会引向哪些检索方向，再寻找能区分几种解释的研究。加入新证据时，先重写最影响结论的比较。复核者先对照来源阅读新稿，再查看旧稿，检查仍然成立的关键解释有没有丢失。[查看综合判断的核对方法](references/synthesis-check.md)

## 在 Codex 中安装

[下载 v7.1 技能包](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1.zip)。解压后，将整个 `biomedical-review-studio` 文件夹放入技能目录。校验值和升级说明见[发布页](https://github.com/CHENHANGCN/biomedical-review-studio/releases/tag/v7.1)。

使用支持本地技能的 Codex 环境，并允许其读取本次需要处理的稿件。文献检索依赖宿主提供的搜索工具及原始来源访问条件，隔离审稿依赖多代理能力。

### 通过技能安装器安装

在提供 `$skill-installer` 的 Codex 环境中输入以下请求。

```text
$skill-installer 请从以下仓库安装技能
https://github.com/CHENHANGCN/biomedical-review-studio
技能位于仓库根目录，安装目录名使用 biomedical-review-studio，
完整保留 references、scripts、assets、agents 和 corpus 文件夹。
调用安装脚本时传入 --path . --name biomedical-review-studio。
```

### 通过 Git 手动安装

将整个仓库克隆到本地技能目录。以下命令采用 Codex 当前文档列出的用户级技能路径。 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills)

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

保留 `SKILL.md`、`references/`、`scripts/`、`assets/`、`agents/` 和 `corpus/` 的相对位置。已经安装该技能时，在原安装位置更新。通过 `git clone` 安装的版本，可以先检查本地改动，再在该目录中执行 `git pull --ff-only`。

在 Codex 中通过 `$biomedical-review-studio` 调用，或在所用客户端的技能选择器中选中它。新安装的技能若尚未出现，可重启客户端。 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills)

## 使用示例

默认用中文交流，修改时沿用稿件原语言，新稿未指定语言时采用英文。可以在请求中直接指定所需语言。技能说明和参考资料目前主要使用中文。

### 比较候选选题

```text
$biomedical-review-studio
我计划撰写一篇关于流感后肺部固有免疫恢复的叙述性综述。
请根据提供的文献比较三个可能的选题范围，明确各自的核心问题，
为最可行的方向拟定论证提纲，并检索近期相近综述，说明范围上的差异。
选题评估用中文输出。
```

### 改写引言

```text
$biomedical-review-studio
请用中文重写所附引言，以提供的研究发现逐步引出科学问题，
使相邻段落形成连续论证，保留论断与引文的对应关系。
交付修改后的正文，并简要说明实质改动。
```

### 开展模拟审稿

```text
$biomedical-review-studio
请对这一版稿件开展四位专家模拟审稿。
各专家使用同一版本的正文、参考文献和图表，
交付各自报告、综合问题矩阵和按优先级排列的修改路径，
说明实际检查范围及尚未取得的来源。审稿报告用中文输出。
```

### 根据意见修订

```text
$biomedical-review-studio
请根据所附审稿意见和原始文献修订稿件，
先解决科学与结构问题，再做语言润色。
逐项检查重要意见对应的实际改文，标明未解决、已修改待复核、
已验收、待资料或保留异议。
交付英文修订稿和中文意见处理记录。
```

## 六个角色如何协作

| 角色 | 主要关注内容 |
| --- | --- |
| 选题专家 | 科学问题、范围、贡献、目标读者和论证提纲 |
| 科学编辑 | 研究比较、段落推理、章节推进、术语和表达 |
| R1 · 创新与编辑适配 | 新知识贡献、必要性、范围及读者价值 |
| R2 · 证据与方法 | 引文支撑、研究设计、数字、选材偏倚和可比性 |
| R3 · 机制与转化 | 因果推理、竞争解释、模型外推和临床相关性 |
| R4 · 论证与科学表达 | 结构、推理、图文一致性及结论强度 |

首轮审稿时，R1–R4 在各自隔离的上下文中读取同一份固定材料，报告完成后再综合，并保留分歧。并发数量有限时可以分批进行。宿主无法提供隔离上下文时，结果明确标为单模型四视角预审。选题专家和编辑专家承担规划与修订工作，首轮审稿期间不向审稿人提供意见。 [独立评审协议](references/review-protocol.md)

修订后的复核实际检查改文、原意见及其完成判据，分别记录未解决、已修改待复核、已验收、待资料和保留异议的事项。 [修订与验收](references/revision-verification.md)

## 目录与阅读入口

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
    └── … 其他写作与核查说明
```

| 文件 | 阅读目的 |
| --- | --- |
| [技能入口](SKILL.md) | 了解任务选择、共同要求和交付内容 |
| [从材料到正文](references/writing-transfer.md) | 将研究比较转化为可用段落 |
| [研究取舍与跨章推进示例](references/study-selection-example.md) | 查看从材料选择到连续正文的完整练习 |
| [综合判断的形成与核对](references/synthesis-check.md) | 形成并核对跨研究、跨模型的判断 |
| [论文内容与工作记录](references/manuscript-boundary.md) | 确定科学内容与编辑记录的适当位置 |
| [学习资料入口](references/learning-corpus.md) | 查看来源、阅读范围、访问限制和分析记录 |
| [技能效果对照](references/skill-evaluation.md) | 在明确条件下比较实际成文效果 |
| [工作底稿](assets/workbench.md) | 按需使用内部工作模板 |

起草从当前问题和研究材料出发。供按需查阅的 `corpus/` 收录了原有 140 篇综述的阅读记录、定向补读和[新增的 50 篇写作练习](corpus/practice-50/index.md)。每份练习均保留独立试写、对读和重写过程。[学习资料入口](references/learning-corpus.md)记录了阅读范围与限制。

## 适用范围与学术责任

本技能服务于叙述性综述工作和模拟学术评议。科学结论、引用及投稿要求仍需由作者核实，系统综述需要采用相应的检索、筛选与综合方法，正式同行评审和发表决定由期刊与审稿人作出。

评估深度取决于实际提供的材料和可用工具。论断应准确呈现研究对象或模型、比较条件、结局及影响解释的限制。未完成的来源核查需定位说明，含待核占位的文本按工作稿交付，可提交准备度依据已核范围作有条件判断。

## 反馈

反馈问题时，请提供涉及的文件、尝试完成的任务、实际表现，以及可以公开分享的简短示例。欢迎提出指令澄清、范例改进和 README 翻译建议。 [提交 Issue](https://github.com/CHENHANGCN/biomedical-review-studio/issues)
