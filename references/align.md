# 稿件与引文台账的结构核对

在编号调整、合并图表或冻结修订稿后，用 [check_manuscript_refs.py](../scripts/check_manuscript_refs.py) 离线比对当版数字引文、文献表和两份台账。脚本只读输入。查阅原研究、判断论断支持度和核对发表状态仍按[引用核验](citation-check.md)执行。

## 运行

在技能目录下运行。示例中的 `pack/anchored.md` 为带段落锚点的稿件，`run` 为冻结包外已有的工作目录。图注或表注单独保存时用 `--extra`，可重复传入。已在稿内的内容不再附加。

```sh
python scripts/check_manuscript_refs.py pack/anchored.md --sources run/sources.tsv --claims run/claims.tsv --extra run/legends.txt --json run/alignment.json
python scripts/check_manuscript_refs.py run/main.docx --sources run/sources.tsv --claims run/claims.tsv --refs run/library.bib --map run/map.tsv
python scripts/check_ledger.py run/sources.tsv run/claims.tsv
```

1. 稿件可用 UTF-8 Markdown、TXT 或 DOCX。文末单独一行写 `References` 或“参考文献”，条目逐条起行，常见序号写法有 `1.`、`[1]`、`(1)`。续行缩进或以 DOI、PMID、URL 起始。文后图表另起明确标题，如 `## Figure legends`。遇到自动编号缺失或不明断行请对照原稿核清。
2. 外部文献表由 `--refs` 指定，可以是带序号的文本、DOCX、BibTeX 或 RIS。内外两表并存时分别与同一批引文对照，条目总数包含两表。BibTeX 各条目另起一行，使用简单字面字段。RIS 以 `TY` 开始，`ER` 结束。宏、复杂嵌套和自定义字段可能需要人工核对。
3. 复制 [sources.tsv](../assets/sources.tsv) 和 [claims.tsv](../assets/claims.tsv) 的表头，使用 UTF-8 和制表符。核对前筛到同一稿件版本，来源表若保留检索候选，未入稿项目也会触发提醒。`record` 填本条报告的 DOI、PMID 或其他题录。通告等其他 DOI 另记，避免混在同一条身份中。

## 序号、稳定 ID 和位置

稿件序号与 `sid` 分开维护。脚本按唯一重合的 DOI 或 PMID 关联编号条目和来源。无共同标识符时用 `--map run/map.tsv` 记录人工确认的对应关系。仅有 BibTeX 或 RIS 时还需要明确稿件序号，不能由导出顺序推定。第三列 `key` 可整列省略，或填写 BibTeX 引文键、RIS 的 `ID`。没有共同标识符的导出条目须填写该键。

以下为合成的映射示例，每个编号与一个 `sid` 一一对应。稿件重排后更新此表。显式映射和可提取标识符冲突时回查原记录。

```tsv
number	sid	key
1	S03	alpha
2	S10	beta
3	S14	gamma
```

`claims.location` 优先写冻结段落锚点 `B0002` 或 `[B0002]`，其范围延续到下一锚点。也可用 `L12` 指主稿第 12 行，`legends.txt:L5` 指单独文件第 5 行。DOCX 行号按抽取文本计算，建议先冻结再定位。若只写“正文第 2 节”，脚本会提示未逐处确认。同一段内同一文献反复出现时仍需逐句复核。一个引文组支持多个独立命题时，配对数与引文次数可不等，应说明原因。

## 结果与边界

- 默认展开 `[1,3–5]`、`【1，3】`、`［1、2］` 和 `〔2〕` 等数字引文。`[B0001]` 为段首定位符。发现 `[引用待补]` 或 `[引用待补：具体命题]` 时报告原行。确认为数字引文后可加 `--superscript` 读取 Unicode 数字上标或 `<sup>1,3–5</sup>`，先排除指数、单位和脚注标记。
- 逐项查看未引文献、缺失条目、断号、重复标识符、映射冲突、位置不符、无对应配对和无法解析的内容。`--json` 输出逐处序号、位置、关联依据、候选论断与问题代码。`--json -` 将 JSON 写到标准输出。出现重复、冲突或解析失败时，关联结果只能用来回查。
- 退出码 `0` 表示指定文本范围未触发结构提醒，`1` 表示待核，`2` 表示输入或读取错误。零提醒不代表已查原文或可投稿。脚本不处理图像内文字，不解析文献管理器的隐藏域，也无法穷尽作者年份制、非标准引文和遗漏的引文。方括号数据、圆括号数字和上下标可引起误报。需结合原稿复核。
- 核对 `anchored.md` 且同目录存在 `manifest.json` 和 `anchors.tsv` 时，附查清单中的版本及该文本的 SHA-256，转列抽取警告。冻结与[段落号说明](frozen-pack.md)一并核对。整包完整性另用 `freeze_input.py --verify` 检查。报告放在冻结包外。
