#!/usr/bin/env python3
"""Find writing tasks in the local index. No article text or network access is needed."""
import argparse
import csv
from collections import Counter
from pathlib import Path
import re
import sys
import unicodedata

INDEX = Path(__file__).resolve().parents[1] / "corpus" / "task-index.tsv"
FIELDS = ("id", "tags", "action", "keywords_en", "card", "deep")


def load_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("索引表头与检索脚本不匹配")
        seen = set()
        for row in reader:
            if (None in row or row["deep"] is None or row["id"] in seen
                    or any(not row[k] for k in FIELDS[:-1])):
                raise ValueError(f"索引第 {reader.line_num} 行缺项、列数异常或 ID 重复")
            seen.add(row["id"])
            row["tags"] = row["tags"].split("|")
            yield row


def keywords(words, tags):
    """Separate adjacent Chinese tags. Keep unknown terms to avoid unrelated matches."""
    text = unicodedata.normalize("NFKC", " ".join(words)).casefold()
    for src, dst in (("生物标志物", "标志物"), ("联合用药", "联合治疗"),
                     ("联合给药", "联合治疗"), ("跨试验拆解", "试验 比较"),
                     ("协同效应", "协同"), ("空间转录组学", "空间转录组")):
        text = text.replace(src, dst)
    vocab = set(tags) | {"联合", "比较", "推断", "决策", "协同", "组合", "临床效用"}
    splitter = re.compile("(" + "|".join(map(re.escape, sorted(vocab, key=len, reverse=True))) + ")")
    for word in re.findall(r"[a-z0-9]+|[\u3400-\u9fff]+", text):
        if word.isascii():
            if word not in {"a", "an", "the", "and", "to", "for", "from", "of", "in", "vs"}:
                yield word
        else:
            for part in splitter.split(word):
                if part and part not in {"从", "到", "至", "的", "与", "和", "跨", "及"}:
                    yield part


def score(term, row):
    if term.isascii():
        if term == row["id"].casefold():
            return 10
        en = row["keywords_en"].split()
        return int(term in en or (term.endswith("s") and term[:-1] in en))
    hits = [tag for tag in row["tags"] if term in tag]
    return (3 if term in hits else int(bool(hits))) + int(term in row["action"])


def main():
    parser = argparse.ArgumentParser(description="按写作任务查卡。检索词与重复的标签同时满足。")
    parser.add_argument("words", nargs="*", help="中文关键词、英文关键词或单个卡片 ID")
    parser.add_argument("--list-tags", action="store_true", help="列出可用标签及卡数")
    parser.add_argument("--tag", action="append", default=[], help="精确匹配中文标签，可重复")
    parser.add_argument("-n", "--limit", type=int, default=5, help="最多显示几张卡，默认 5")
    parser.add_argument("--deep", action="store_true", help="若有对应的深读记录，另列路径")
    parser.add_argument("--deep-only", action="store_true", help="只查有深读记录的卡，另列路径")
    args = parser.parse_intermixed_args()
    if args.limit < 1:
        parser.error("--limit 须为正整数")
    if not (args.list_tags or args.tag or args.words or args.deep_only):
        parser.print_help()
        return
    try:
        rows = list(load_rows(INDEX))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(f"无法读取 {INDEX}，{exc}")
    tags = {tag for row in rows for tag in row["tags"]}
    wanted = set(args.tag)
    if wanted - tags:
        parser.error("未知标签 " + "、".join(sorted(wanted - tags)) + "，请用 --list-tags 查看")
    terms = set(keywords(args.words, tags))
    if args.words and not terms:
        parser.error("请输入可检索的关键词或卡片 ID")
    results = []
    for row in rows:
        if (args.deep_only and not row["deep"]) or not wanted.issubset(row["tags"]):
            continue
        scores = [score(term, row) for term in terms]
        if all(scores):
            results.append((sum(scores), row))
    if not results:
        print("未找到同时匹配的卡片。可减少关键词，或用 --list-tags 查看可选标签。")
    elif args.list_tags:
        counts = Counter(t for _, row in results for t in row["tags"])
        for tag in sorted(counts, key=lambda t: (-counts[t], t)):
            print(f"{tag}\t{counts[tag]}")
    else:
        results.sort(key=lambda item: (-item[0], item[1]["id"]))
        print(f"匹配 {len(results)} 张，显示 {min(len(results), args.limit)} 张。")
        for _, row in results[:args.limit]:
            print(f'{row["id"]}  {row["action"]}')
            print(f'  {" · ".join(row["tags"])}  corpus/{row["card"]}')
            if (args.deep or args.deep_only) and row["deep"]:
                print(f'  深读  corpus/{row["deep"]}')


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()

