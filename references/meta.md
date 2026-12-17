# 批量预检参考文献

[preflight_refs.py](../scripts/preflight_refs.py) 用 Python 3.9 及以上版本的标准库提取题录和更新线索，供[引用核验](citation-check.md)时逐项比对。所有预检结果留在稿外。默认离线。

## 准备输入

复制[文献表](../assets/sources.tsv)填写 `sid` 和 `record`，也可用 UTF-8、制表符分隔的简表。每个 `sid` 占一行，`doi`、`pmid` 可仅设一列。下列公开标识来自 [NLM 的撤稿重发示例](https://www.nlm.nih.gov/bsd/policy/errata.html)。

```tsv
sid	doi	pmid
A	10.1056/NEJMoa1200303	23432189
B	10.1056/NEJMoa1800389	29897866
```

在 `record` 中写独立的 DOI 或 DOI 链接，用 `PMID 23432189` 或 PubMed 链接标注 PMID。避免把通告标识与原文放进同一个 `record`。脚本只认常见 DOI 字符和明确标识，不按题名猜文献。专列格式不符或一行出现多个同类标识时整行暂缓查询。罕见字符、复杂网址、带尾标点的 DOI 请比对原网页。

## 执行

以技能根目录为起点。先看离线表中 `query` 列的标识是否正确。下方命令依次演示离线整理、联网预检、同日续查。

```text
python -X utf8 scripts/preflight_refs.py 项目/sources.tsv --out 项目/标识检查
python -X utf8 scripts/preflight_refs.py 项目/sources.tsv --out 项目/预检 --online
python -X utf8 scripts/preflight_refs.py 项目/sources.tsv --out 项目/预检 --online --resume
```

- 仅在任务允许联网时使用 `--online`。请求包含 DOI 或 PMID 以及接口固定参数。脚本不提交稿件、题名、作者、备注、文献编号或论断。输出目录保存在本地，妥善保管含原始笔记的建议表。
- `--providers pubmed,crossref` 只选两个库。默认还查 `europepmc`。PubMed 按 PMID 分批，Crossref 逐 DOI 查询，Europe PMC 优先用 PMID，缺失时用 DOI。每库对相同标识去重，分别返回各个 `sid`。
- 单一标识需要补查时可加 `--follow-ids`。优先查选定的 Europe PMC，从已命中且必要题录字段齐全的记录中取另一标识，候选唯一时用于后续所选库，注明“跨库补查”。仅有 DOI 又未选 Europe PMC 时无法据此补查 PubMed。脚本不沿通告链接递归查询。
- `--batch-size 50 --timeout 15 --retries 2` 为默认值，依次是每批 PMID 数、网络读写超时秒数和失败后追加尝试次数。请求串行限速，遇暂时性异常退避重试。连续三批查询失败、拒绝访问或持续限流时暂停该库，余项单列。进度写入标准错误流。
- `--resume` 仅复用本地当日返回的完整候选题录，保留原查询时间。失败、未返回、不完整等记录在联网续查时重试。离线续查仅读缓存。重查全部状态时换新输出目录。不要同时向一个目录运行多个任务。

## 阅读结果

| 文件 | 用途 |
|---|---|
| `preflight.tsv` | 每个文献与所选渠道各一行。`origin` 说明标识来源和缓存使用，`state` 记录查询结果，`fetched_at` 是该次响应或失败时间，`link` 是可复查的接口地址。即使未访问也可生成链接。 |
| `sources.proposed.tsv` | 沿用文献表九列，已有非空值按原样保留。空题录仅在可选出候选时预填作者、题名等，否则只放标识或“待补题录”。空的身份和阅读栏分别填“待核”“未读”。更新、渠道和日期原本都为空且有渠道查询失败时，建议表记录“查询失败”、失败渠道和日期，其他渠道结果仍见明细。其余空更新栏写“未查”。人工核对后再采纳。 |
| `cache.jsonl` | 联网时逐批追加查询状态、解析后的题录及线索。未保存原始响应、摘要或全文。续查另存带序号的两份 TSV，不替换先前报表。 |

先查 `review` 的标识、题名、年份差异和 `signals` 的更新提示。再看 `detail`、出版日期、文献类型和版本。原文和通告都有可能出现“撤稿”等词，须核对实际指向。普通重发、撤稿后重发和恢复各有不同含义。对未返回、查询失败、标识不符、多条候选、字段不完整或仍有疑点的记录，分别补查并保留失败渠道。**空白的 `signals` 只表示脚本没有提取到线索**。两个库可能转录同一来源。不要凭空白、数据库个数或退出码填“已查未见”。

退出码 0 表示所选渠道都返回了候选题录，且未触发脚本提醒。1 表示有线索、差异或查询缺口，2 表示参数、输入或文件错误，130 表示手动中断。题录返回的最低字段包括匹配标识、题名、首作者或团体、刊名、年份、文献类型，卷期、页码、文章号等还需逐一核对。退出码不衡量原文支持程度。

## 字段依据

- [NCBI EFetch](https://www.ncbi.nlm.nih.gov/sites/books/NBK25499/) 的 XML 中，按 [CommentsCorrections](https://dtd.nlm.nih.gov/ncbi/pubmed/doc/out/250101/el-CommentsCorrections.html) 的 `RefType` 识别方向，另列文献类型和撤稿日期线索。
- [Crossref 更新记录](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/) 中，`updated-by` 由原文指向通告，`update-to` 由通告指回原文。保留类型、来源和可得日期。更正、关注声明等可能未收录。请求按[公开访问限制](https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication/)串行发送。
- [Europe PMC Articles REST API](https://europepmc.org/RestfulWebService) 按 `resultType=core` 取题录，提取文献类型及可得的 `commentCorrectionList`。同一 DOI 命中多个来源时须人工辨别。
