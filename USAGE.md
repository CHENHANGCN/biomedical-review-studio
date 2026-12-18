# Biomedical Review Studio v7.1 · User guide

**English** · [简体中文](docs/usage/zh-CN.md) · [繁體中文](docs/usage/zh-TW.md) · [日本語](docs/usage/ja.md) · [한국어](docs/usage/ko.md) · [Español](docs/usage/es.md) · [Français](docs/usage/fr.md) · [Deutsch](docs/usage/de.md) · [Português (Brasil)](docs/usage/pt-BR.md)

[Download the skill](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1.zip) · [Installation docs](https://learn.chatgpt.com/docs/build-skills) · [Repository](README.md) · [Offline guide](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1-guide.html)

Use this skill for biomedical narrative reviews. Start at section 2 if you have a topic, section 3 if you have a draft, or section 5 if you have reviewer comments.

## 1. Install and try it

Extract the v7.1 ZIP and put the entire `biomedical-review-studio` folder in your Codex skills directory. For a user installation, check that `~/.agents/skills/biomedical-review-studio/SKILL.md` exists. On Windows, ~ means your user folder. If the skill is missing, check for a duplicated folder name in the path and restart Codex.

The default conversation language is Chinese. Edits follow the source language. New manuscripts default to English. You can specify separate languages for the manuscript and the notes. Copy any prompt below into Codex.

Try these two prompts in order in the same conversation. The numbers are fictional. You need no files or web access.

### Try a comparison

```text
$biomedical-review-studio
Using only these simulated data, write two sentences in English and keep the source
labels.
[A] In January, 12 people submitted 60 home blood pressure readings.
[B] In February, 18 people submitted 90 readings.
Compare the total and the mean number of readings per contributor.
```

> The total rose from 60 to 90. The mean was five readings per contributor in both months.

### Correct one number

```text
$biomedical-review-studio
Correction to simulated source [B]. In February, 15 people submitted the same 90
readings.
Revise the two sentences in English. Keep what still holds. Do not introduce blood
pressure values.
```

> February now averages six readings per contributor. The total remains 90. The contributors may differ between months, and the data contain no blood pressure values.

## 2. From a topic to a section

Replace the example with your topic. Compare angles first, then carry the question you select into the next prompt. Live searches depend on the tools and source access available in your session.

### Choose a question

```text
$biomedical-review-studio
Plan a narrative review in English on home blood pressure monitoring for primary care
clinicians.
Compare two questions. Who keeps recording readings? Does feedback improve blood
pressure control?
For each, propose suitable study comparisons, English search strings and a finding that
would change the argument. Stop before drafting.
```

### Search and plan

```text
$biomedical-review-studio
Search online for studies on feedback in home blood pressure monitoring. Compare recent
reviews with primary studies. Look for studies that hold the monitoring protocol
constant while varying feedback.
In English, give traceable sources, what you actually read, contrary findings and a
revised outline. If offline, provide only a search plan.
```

### Write a section

```text
$biomedical-review-studio
Use only the articles I attached. Write a section in English for primary care clinicians
comparing forms of feedback.
Distinguish recording frequency from blood pressure control. Explain how findings across
studies fit together. Cite each claim nearby. List gaps after the text.
```

## 3. Polish, translate or update

Supply the passage and its citations. Routine polishing preserves meaning, section structure and relevant limitations. For a narrower edit, ask for spelling and punctuation only.

### Polish without expanding

```text
$biomedical-review-studio
Polish the attached section 6.2 in its original language. Connect related findings and
consolidate repetitive caveats.
Keep the numbers, citations and qualifications that affect interpretation. Return only
the revised text.
```

### Translate

```text
$biomedical-review-studio
Translate the attached section into academic English. Preserve paragraphs, units,
negation, citations and uncertainty.
Explain ambiguous terms separately in English after the translation.
```

### Incorporate new evidence

```text
$biomedical-review-studio
Read the new paper alongside the draft. Keep the length unchanged. Retain informative
comparisons and withdraw explanations that no longer hold.
Check the title, abstract, captions and conclusion. Keep the manuscript language and
explain separately in English which finding changed the argument.
```

## 4. Check citations and figures

Include the manuscript, reference list and available source papers. For a visual check, include the original figure and legend. Matching a citation to a record is only part of checking a claim.

### Check a cited claim

```text
$biomedical-review-studio
Check each cited claim in the attached section 3. Verify the article’s identity,
corrections or retractions, and support for the claim separately.
In English, list each sentence, source location, assessment and suggested revision.
Distinguish abstracts, unavailable full texts and failed queries. Flag missing numbers
and citation placeholders.
```

### Review a figure

```text
$biomedical-review-studio
Check each arrow in Figure 2 against the legend and manuscript. Identify associations
depicted as causal effects.
Give the source and a concrete correction for each in English. If only the caption is
readable, state the scope of your check.
```

## 5. Simulated review and journal revisions

Share only authorized material and remove patient identifiers. Simulated review cannot replace journal peer review. For a real revision, provide the editor’s decision, original comments and a manuscript with stable locations.

### Request a simulated review

```text
$biomedical-review-studio
Have four virtual reviewers independently assess the same manuscript, figures, tables
and references.
Cover novelty, evidence and methods, mechanisms and generalizability, and argument and
prose. In English, preserve each report, disagreements and revision priorities. Leave
the draft unchanged.
If isolated contexts are unavailable, label the result a single-model preview from four
perspectives.
```

### Prepare a response letter

```text
$biomedical-review-studio
Revise the English manuscript using the attached decision letter and reviewer comments.
Verify each change and draft a separate point-by-point reply in English.
Keep the original numbering. Quote the exact revisions with locations. Use section names
and opening words if line numbers are unstable.
List unresolved items and reasons for disagreement separately for the authors in
English. Never claim a change that was not made.
```

---

Before submission, check key numbers, sources and journal requirements. Text with missing citations remains a working draft. Systematic reviews and meta-analyses require their own search, screening and synthesis methods.

---

**English** · [简体中文](docs/usage/zh-CN.md) · [繁體中文](docs/usage/zh-TW.md) · [日本語](docs/usage/ja.md) · [한국어](docs/usage/ko.md) · [Español](docs/usage/es.md) · [Français](docs/usage/fr.md) · [Deutsch](docs/usage/de.md) · [Português (Brasil)](docs/usage/pt-BR.md)
