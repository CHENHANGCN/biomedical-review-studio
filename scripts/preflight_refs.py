"""批量预检题录与发表更新。默认离线，仅 --online 联网。所有结论由人核定。"""
import argparse
import csv
import http.client
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

SRC = "sid record study identity reading update channel date action".split()
DETAIL = ("sid provider query origin state fetched_at link doi pmid title author journal year "
          "dates volume issue pages publication_type version signals detail review").split()
SERVICES = ("pubmed", "crossref", "europepmc")
DOI = r"10\.[0-9]{4,9}/[a-zA-Z0-9._;()/:+-]{1,220}"
PMID = r"[1-9][0-9]{0,8}"
OK, PARTIAL, FAIL = "返回题录", "返回不完整", "查询失败"
EMPTY, AMBIG, MISMATCH = "未返回记录", "多条候选", "标识不符"
SEP = " | "


def clean(s):
    return " ".join(str(s or "").split())


def text(node, path):
    el = node.find(path)
    return clean("".join(el.itertext())) if el is not None else ""


def join(*parts):
    return " ".join(clean(x) for x in parts if x)


def identifiers(record, doi, pmid):
    # 只从 record 抽取独立的 DOI 和明确标注的 PMID。专列必须完整匹配。
    dois = set()
    issues = []
    record = re.sub(r";(?=PM(?:C)?ID|DOI|10\.[0-9]{4,9}/|https?://)", " ", record, flags=re.I)
    for m in re.finditer(r"(?<![\w.])" + DOI + r"(?=$|[\s,，。；：、\]）])", record, re.ASCII):
        v = m[0].lower().rstrip(".;")
        while v.endswith(")") and v.count(")") > v.count("("):
            v = v[:-1]
        if re.fullmatch(DOI, v):
            dois.add(v)
    pmids = set(re.findall(r"(?:\bpmid\s*[:：=]?\s*|pubmed\.ncbi\.nlm\.nih\.gov/)("
                           + PMID + r")(?=$|[\s.,;，。；/）)\]])", record, re.I | re.ASCII))
    for name, vals, explicit, fmt in (
        ("DOI", dois, re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi[:：]\s*)", "", doi.lower()), DOI),
        ("PMID", pmids, re.sub(r"^pmid\s*[:：]?\s*", "", pmid.lower()), PMID)
    ):
        if explicit:
            if re.fullmatch(fmt, explicit):
                vals.add(explicit)
            else:
                issues.append(name + " 专列格式异常")
        if len(vals) > 1:
            issues.append(name + " 不止一个")
    if issues:
        return "", "", SEP.join(issues) + "，整行暂不查询"
    return next(iter(dois), ""), next(iter(pmids), ""), "" if dois or pmids else "未提取到可用标识"


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", strict=True)
        cols = reader.fieldnames or []
        if len(cols) != len(set(cols)) or "sid" not in cols or not {"record", "doi", "pmid"}.intersection(cols):
            raise ValueError("表头不应重复，须有 sid 及 record、doi、pmid 中至少一列")
        seen, rows = set(), []
        for raw in reader:
            if None in raw or None in raw.values():
                raise ValueError(f"第 {reader.line_num} 行列数不符")
            if not any(v.strip() for v in raw.values()):
                continue
            sid = raw["sid"].strip()
            if not sid or sid in seen:
                raise ValueError(f"第 {reader.line_num} 行 sid 为空或重复")
            seen.add(sid)
            doi, pmid, warning = identifiers(*(raw.get(k, "").strip() for k in ("record", "doi", "pmid")))
            rows.append(dict(raw=raw, sid=sid, doi=doi, pmid=pmid, warning=warning))
        if not rows:
            raise ValueError("输入表没有文献")
        return rows


def endpoint(provider, ids):
    q = ids[0]
    if provider == "pubmed":
        return "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?" + urlencode(
            dict(db="pubmed", id=",".join(ids), retmode="xml", tool="biomedical-review-studio"))
    if provider == "crossref":
        return "https://api.crossref.org/works/" + quote(q, safe="/")
    expr = f"EXT_ID:{q} AND SRC:MED" if q.isdigit() else f'DOI:"{q}"'
    return "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urlencode(
        dict(query=expr, resultType="core", format="json", pageSize=5))


def related(kind, identifier, reference):
    """PubMed 与 Europe PMC 的同一关联名称可能带不同空格或标点。"""
    tag = re.sub("[^a-z]", "", kind.lower())
    if tag in {"commentin", "commenton", "cites", "associateddataset", "associatedpublication",
               "summaryforpatientsin", "originalreportin"}:
        return ""
    if tag.endswith("in"):
        direction = "原文→通告或新版"
    elif tag.endswith(("for", "of", "from")):
        direction = "通告或新版→原文"
    else:
        direction = "关系待核"
    return join(kind or "缺关系类型", direction, identifier, reference)


def result(signals, types, **fields):
    # 外部题录按文本写入 TSV，避免表格应用将题名或作者误作公式。
    data = {k: clean(v) for k, v in fields.items()}
    data["doi"] = data.get("doi", "").lower()
    data["publication_type"] = SEP.join(clean(t) for t in types if t)
    for t in types:
        if re.search("retract|erratum|correction|concern|republish|reinstat|withdraw", t, re.I):
            signals.append("文献类型 " + t)
    if re.match(r"^(?:retract\w*|correction|erratum|corrigendum|expression of concern|"
                r"reinstatement|withdrawn)\b", data.get("title", ""), re.I):
        signals.append("题名含更新提示，核对本文角色")
    missing = [k for k in ("title", "author", "journal", "year", "publication_type")
               if not data.get(k)]
    if not re.search(r"\b[12][0-9]{3}\b", data.get("year", "")) and "year" not in missing:
        missing.append("year")
    for k, fmt in (("doi", DOI), ("pmid", PMID)):
        if data.get(k) and not re.fullmatch(fmt, data[k]):
            missing.append(k)
    data.update(state=PARTIAL if missing else OK, signals=SEP.join(x for x in signals if x),
                detail="缺失或格式异常 " + ", ".join(missing) if missing else "")
    for key, value in data.items():
        if value.startswith(("=", "+", "-", "@")):
            data[key] = "'" + value
    return data


def pubmed_item(article):
    med = article.find("MedlineCitation")
    a = med.find("Article")
    first = a.find("AuthorList/Author")
    author = "" if first is None else (text(first, "CollectiveName") or join(
        text(first, "LastName"), text(first, "Initials") or text(first, "ForeName")))
    doi = text(article, "PubmedData/ArticleIdList/ArticleId[@IdType='doi']") or text(
        a, "ELocationID[@EIdType='doi'][@ValidYN='Y']")
    issue = "Journal/JournalIssue/"
    def when(node):
        return "-".join(x for x in (text(node, k) for k in ("Year", "Month", "Day")) if x)
    pub = a.find(issue + "PubDate")
    date = (when(pub) or text(pub, "MedlineDate")) if pub is not None else ""
    dates = [join("刊期", date)] if date else []
    for d in a.findall("ArticleDate"):
        dates.append(join(d.get("DateType"), when(d)))
    signals = []
    for c in med.findall("CommentsCorrectionsList/CommentsCorrections"):
        target = text(c, "PMID")
        signals.append(related(c.get("RefType", ""), "PMID " + target if target else "", text(c, "RefSource")))
    for d in article.findall("PubmedData/History/PubMedPubDate[@PubStatus='retracted']"):
        signals.append(join("PubStatus retracted", when(d)))
    status = text(article, "PubmedData/PublicationStatus")
    if status == "retracted":
        signals.append("PublicationStatus retracted")
    types = [clean(t.text) for t in a.findall("PublicationTypeList/PublicationType")]
    return result(signals, types, pmid=text(med, "PMID"), doi=doi,
                  title=text(a, "ArticleTitle") or text(a, "VernacularTitle"), author=author,
                  journal=text(a, "Journal/Title") or text(a, "Journal/ISOAbbreviation"),
                  year=date[:4], dates=SEP.join(dates), volume=text(a, issue + "Volume"),
                  issue=text(a, issue + "Issue"), version=status,
                  pages=text(a, "Pagination/MedlinePgn") or text(a, "ELocationID[@EIdType='pii']"))


def pubmed(raw, ids):
    root = ET.fromstring(raw)
    if root.tag != "PubmedArticleSet" or root.find(".//ERROR") is not None:
        raise ValueError("PubMed 响应不符")
    found = {}
    for a in root:
        q = text(a, "MedlineCitation/PMID") or text(a, "BookDocument/PMID")
        if q not in ids:
            continue
        if q in found:
            found[q] = dict(state=AMBIG)
        elif a.find("MedlineCitation/Article") is None:
            found[q] = dict(state=PARTIAL, detail="未解析该类记录")
        else:
            found[q] = pubmed_item(a)
    for q in ids:
        found.setdefault(q, dict(state=EMPTY, detail="该批中未返回指定 PMID"))
    return found


def cross_date(obj):
    return "-".join(map(str, obj.get("date-parts", [[]])[0])) if obj else ""


def crossref(raw, q):
    envelope = json.loads(raw)
    if envelope["status"] != "ok":
        raise ValueError("Crossref 响应不符")
    obj = envelope["message"]
    if not obj.get("DOI"):
        return dict(state=PARTIAL, detail="缺少 DOI")
    if obj["DOI"].lower() != q:
        return dict(state=MISMATCH, doi=obj["DOI"])
    signals = []
    for field, direction in (("updated-by", "原文→通告或新版"), ("update-to", "通告或新版→原文")):
        for item in obj.get(field, []):
            signals.append(join(field, direction, item.get("type"), item.get("label"),
                                item.get("DOI") or "缺关联 DOI", item.get("source"),
                                cross_date(item.get("updated"))))
    for field, entries in obj.get("relation", {}).items():
        if re.search("preprint|version|retract|replac|correct|update|errat|reinstat|concern", field, re.I):
            signals.extend(join(field, e.get("id")) for e in entries)
    author = (obj.get("author") or [{}])[0]
    dates = {k: cross_date(obj[k]) for k in ("published", "published-online", "published-print", "issued")
             if obj.get(k)}
    date = next((v for v in dates.values() if v), "")
    return result(signals, [obj.get("type", "")], doi=obj["DOI"],
                  title=(obj.get("title") or [""])[0],
                  author=author.get("name") or join(author.get("family"), author.get("given")),
                  journal=(obj.get("container-title") or [""])[0], year=date[:4],
                  dates=SEP.join(join(k, v) for k, v in dates.items()),
                  volume=obj.get("volume"), issue=obj.get("issue"),
                  pages=obj.get("page") or obj.get("article-number"), version=obj.get("subtype"))


def europepmc(raw, q):
    envelope = json.loads(raw)
    count = int(envelope["hitCount"])
    items = envelope.get("resultList", {}).get("result", [])
    if count == 0 and not items:
        return dict(state=EMPTY)
    if count > 1 or len(items) > 1:
        return dict(state=AMBIG, detail=f"检索命中 {count} 条，未自动选取")
    if count != 1 or len(items) != 1:
        return dict(state=PARTIAL, detail="命中数与实际返回条数不符")
    obj = items[0]
    pmid = obj.get("pmid") or (obj.get("id") if obj.get("source") == "MED" else "")
    doi = clean(obj.get("doi")).lower()
    if obj.get("source") == "MED" and obj.get("id") and pmid != obj["id"]:
        return dict(state=MISMATCH, detail="MED 记录号与 PMID 不一致")
    target = pmid if q.isdigit() else doi
    if not target or q != target:
        return dict(state=MISMATCH if target else PARTIAL, pmid=pmid, doi=doi,
                    detail="未返回匹配的标识")
    signals = []
    for c in obj.get("commentCorrectionList", {}).get("commentCorrection", []):
        signals.append(related(c.get("type", ""), join(c.get("source"), c.get("id")), c.get("reference")))
    for k in ("isRetracted", "isReinstated"):
        if clean(obj.get(k)).lower() in ("true", "y", "yes", "1"):
            signals.append(k)
    info = obj.get("journalInfo", {})
    types = obj.get("pubTypeList", {}).get("pubType", [])
    if not isinstance(types, list):
        raise ValueError("文献类型格式不符")
    first = (obj.get("authorList", {}).get("author") or [{}])[0]
    return result(signals, types, doi=doi, pmid=pmid, title=obj.get("title"),
                  author=first.get("fullName") or clean(obj.get("authorString")).split(",")[0],
                  journal=info.get("journal", {}).get("title") or obj.get("journalTitle"),
                  year=obj.get("pubYear"), dates=obj.get("firstPublicationDate"),
                  pages=obj.get("pageInfo"), volume=info.get("volume"), issue=info.get("issue"),
                  version=join(obj.get("source"), obj.get("id"), obj.get("versionNumber")))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def delay(header):
    if not header:
        return 0
    try:
        return int(header) if header.isdigit() else parsedate_to_datetime(header).timestamp() - time.time()
    except (ValueError, OverflowError, TypeError):
        return 0


def get_batch(provider, ids, args, opener):
    url = endpoint(provider, ids)
    request = Request(url, headers={"User-Agent": "biomedical-review-studio/1.0"})
    stop = False
    for attempt in range(args.retries + 1):
        pause = 2 ** attempt
        time.sleep(0.4 if provider == "pubmed" else 0.5)
        try:
            with opener.open(request, timeout=args.timeout) as r:
                raw = r.read(16 * 1024 * 1024 + 1)
            if len(raw) > 16 * 1024 * 1024:
                message = "响应过大，请减小批次"
                break
            if provider == "pubmed":
                return pubmed(raw, ids), False
            parser = crossref if provider == "crossref" else europepmc
            return {ids[0]: parser(raw, ids[0])}, False
        except HTTPError as exc:
            exc.close()
            message = f"HTTP {exc.code}"
            if exc.code == 404 and provider == "crossref":
                return {ids[0]: dict(state=EMPTY, detail=message)}, False
            if exc.code not in {408, 429, 500, 502, 503, 504}:
                stop = exc.code in {401, 403}
                break
            pause = max(pause, delay((exc.headers or {}).get("Retry-After")))
            if pause > 60 or (attempt == args.retries and exc.code == 429):
                stop = True
                break
        except (OSError, http.client.HTTPException) as exc:
            reason = getattr(exc, "reason", exc)
            message = "超时" if isinstance(reason, TimeoutError) else "连接异常 " + type(reason).__name__
        except (ValueError, KeyError, TypeError, IndexError, AttributeError, ET.ParseError, LookupError) as exc:
            message = "响应解析异常 " + type(exc).__name__
        if attempt < args.retries:
            time.sleep(pause)
    return {q: dict(state=FAIL, detail=message) for q in ids}, stop


def load_cache(path):
    good = {}
    if path.exists():
        with path.open("rb") as f:
            for num, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                    record, q = item["data"], item["query"]
                    provider = item["provider"]
                    if record["state"] != OK or item["schema"] != 1:
                        continue
                    key = "pmid" if q.isdigit() else "doi"
                    required = (key, "title", "author", "journal", "year", "publication_type")
                    if (record[key] != q or not all(record[k] for k in required)
                            or not all(isinstance(v, str) for v in record.values())
                            or "signals" not in record):
                        raise ValueError()
                    if datetime.fromisoformat(record["fetched_at"]).astimezone().date() == datetime.now().date():
                        good[provider, q] = record
                except (ValueError, KeyError, TypeError, AttributeError):
                    print(f"忽略缓存第 {num} 行，无法核对结构或标识", file=sys.stderr)
    return good


def collect(rows, args):
    path = args.out / "cache.jsonl"
    if path.is_symlink() or path.exists() and (path.samefile(args.sources) or path.stat().st_nlink > 1):
        raise ValueError("缓存路径不能指向输入表或使用链接")
    cached = load_cache(path) if args.resume else {}
    opener = build_opener(NoRedirect()) if args.online else None
    mapping = {"pubmed": "pmid", "crossref": "doi"}
    results = {r["sid"]: [] for r in rows}
    order = sorted(args.providers, key=lambda p: p != "europepmc") if args.follow_ids else args.providers
    for provider in order:
        queries, pending, hits = {}, {}, {}
        for row in rows:
            q = row[mapping[provider]] if provider in mapping else row["pmid"] or row["doi"]
            origin = "输入" if q else ""
            if not q and provider in mapping and args.follow_ids and not row["warning"]:
                # 只用唯一、成功且按原标识命中的题录补查另一库，无递归跟踪通告。
                vals = {x[mapping[provider]] for x in results[row["sid"]]
                        if x["state"] == OK and x.get(mapping[provider])}
                if len(vals) == 1:
                    q = vals.pop()
                    if re.fullmatch(DOI if provider == "crossref" else PMID, q):
                        origin = "跨库补查"
                    else:
                        q = ""
            queries[row["sid"]] = (q, origin)
            if (provider, q) in cached:
                hits[q] = dict(cached[provider, q], cached=True)
            elif q and args.online:
                pending[q] = None
        ids = list(pending)
        size = args.batch_size if provider == "pubmed" else 1
        failures, stop = 0, False
        print(f"{provider} 复用 {len(hits)} 个标识，本次拟查 {len(ids)} 个", file=sys.stderr)
        if ids:
            with path.open("a", encoding="utf-8", newline="\n") as log:
                if log.tell():
                    log.write("\n")  # 即使上次写入被中断，下一行仍可单独读取。
                for start in range(0, len(ids), size):
                    batch = ids[start:start + size]
                    fetched, stop = get_batch(provider, batch, args, opener)
                    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
                    for q, record in fetched.items():
                        record["fetched_at"] = stamp
                        hits[q] = record
                        log.write(json.dumps(dict(schema=1, provider=provider, query=q, data=record),
                                             ensure_ascii=False) + "\n")
                    log.flush()
                    stats = Counter(r["state"] for r in fetched.values())
                    print(f"{provider} {start + len(batch)}/{len(ids)} {dict(stats)}",
                          file=sys.stderr, flush=True)
                    failures = failures + 1 if stats[FAIL] == len(batch) else 0
                    if stop or failures >= 3:
                        print(f"{provider} 访问受限或连续失败，该库余项留待续查", file=sys.stderr)
                        break
        for sid, (q, origin) in queries.items():
            if not q:
                record = dict(state="缺可用标识")
            elif q not in hits:
                record = dict(state="暂停未查" if args.online else "离线未查")
            else:
                record = hits[q].copy()
                if record.pop("cached", False):
                    origin += "，同日缓存"
            record.update(provider=provider, sid=sid, query=q, origin=origin,
                          link=endpoint(provider, [q]) if q else "")
            results[sid].append(record)
    return results


def prepare(row, records):
    issues = [row["warning"]] if row["warning"] else []
    good = [x for x in records if x["state"] in (OK, PARTIAL)]
    for k in ("doi", "pmid"):
        vals = {r[k] for r in [row] + good if r.get(k)}
        if len(vals) > 1:
            issues.append(k.upper() + " 不一致")
    titles = {re.sub(r"\W+", "", unescape(x["title"]).casefold()) for x in good if x.get("title")}
    if len(titles) > 1:
        issues.append("题名有差异")
    if any(x["state"] in (AMBIG, MISMATCH) for x in records):
        issues.append("返回标识或候选数量有疑问")
    if len({x["year"] for x in good if x.get("year")}) > 1:
        issues.append("年份有差异，核对刊期和在线日期")
    candidate = next((x for x in good if x["state"] == OK and not issues), None)
    if any(x.get("signals") for x in records):
        issues.append("有更新或版本线索，逐项核对原文与通告")
    for item in records:
        item["review"] = SEP.join(issues)
    proposed = {k: row["raw"].get(k, "") for k in SRC}
    if not proposed["record"].strip():
        ids = join("DOI " + row["doi"] if row["doi"] else "", "PMID " + row["pmid"] if row["pmid"] else "")
        citation = ""
        if candidate:
            citation = join(candidate["author"], candidate["title"], candidate["journal"], candidate["year"],
                            candidate.get("volume"), candidate.get("pages"))
        proposed["record"] = join(citation, ids) or "待补题录"
    failures = [x for x in records if x['state'] == FAIL]
    # Keep existing audit fields intact. A failed channel is not a negative screen.
    if failures and not any(proposed[k].strip() for k in ("update","channel","date")):
        proposed["update"] = "查询失败"
        proposed["channel"] = SEP.join(x["provider"] for x in failures)
        proposed["date"] = max(x.get("fetched_at","")[:10] for x in failures)
    for key, default in (("identity", "待核"), ("reading", "未读"), ("update", "未查")):
        if not proposed[key].strip():
            proposed[key] = default
    return proposed


def write_table(path, cols, rows):
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def run(args):
    rows = read_rows(args.sources)
    args.out.mkdir(parents=True, exist_ok=True)
    if any(args.out.iterdir()) and not args.resume:
        raise ValueError("输出目录非空。请另选目录，续查时加 --resume")
    all_records = collect(rows, args)
    proposals = [prepare(r, all_records[r["sid"]]) for r in rows]
    details = [x for group in all_records.values() for x in group]
    for num in range(1, 100000):
        suffix = "" if num == 1 else f".{num}"
        report = args.out / f"preflight{suffix}.tsv"
        draft = args.out / f"sources.proposed{suffix}.tsv"
        if not report.exists() and not draft.exists():
            break
    write_table(report, DETAIL, details)
    write_table(draft, SRC, proposals)
    states = Counter(r["state"] for r in details)
    flags = sum(any(r.get("signals") for r in group) for group in all_records.values())
    print(f"{len(rows)} 份文献记录，{len(details)} 个渠道项 {dict(states)}。{flags} 份有更新或版本线索。")
    print(report, draft, sep="\n")
    print("仅供核对。题录返回、未出现关联字段均不能确认身份、更新状态或论断支持。")
    return int(any(x["state"] != OK or x["review"] for x in details))


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sources", type=Path, help="UTF-8 文献 TSV 表")
    cli.add_argument("--out", type=Path, required=True, help="独立输出目录")
    cli.add_argument("--online", action="store_true", help="允许向所选数据库提交公开 DOI、PMID")
    cli.add_argument("--providers", default=",".join(SERVICES), help="逗号分隔，默认 pubmed,crossref,europepmc")
    cli.add_argument("--resume", action="store_true", help="复用同日成功题录并另存报表")
    cli.add_argument("--follow-ids", action="store_true", help="允许用命中题录中的另一标识补查选定库")
    cli.add_argument("--batch-size", type=int, default=50, help="每批 PMID 数，1 至 100")
    cli.add_argument("--timeout", type=float, default=15, help="网络读写超时秒数")
    cli.add_argument("--retries", type=int, default=2, help="失败后追加尝试次数，0 至 4")
    args = cli.parse_args(argv)
    args.providers = list(dict.fromkeys(x.strip().lower() for x in args.providers.split(",")))
    if not set(args.providers).issubset(SERVICES):
        cli.error("未知数据库")
    if not (1 <= args.batch_size <= 100 and 0 <= args.retries <= 4 and 0 < args.timeout <= 120):
        cli.error("批次须为 1–100，重试 0–4，超时大于 0 且至多 120 秒")
    try:
        return run(args)
    except (ValueError, OSError, csv.Error) as exc:
        print("输入或文件错误", exc, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("已中断。已写入的批次可用 --resume 续查。", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
