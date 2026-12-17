"""Offline consistency checks. No network access or scientific inference."""
import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

SRC = 'sid record study identity reading update channel date action'.split()
USE = 'version cid location claim sid key role access locator finding verdict action'.split()

def rows(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", strict=True)
        if reader.fieldnames != fields:
            raise ValueError(f"{path.name} 表头须为 {' | '.join(fields)}")
        result = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name} 第 {reader.line_num} 行列数不符")
            row = {k: v.strip() for k, v in row.items()}
            if any(row.values()):
                result.append(row)
        if not result:
            raise ValueError(f"{path.name} 没有记录")
        return result

def check(row, tag, required, enums):
    for key in required.split():
        if not row[key]:
            raise ValueError(f"{tag} 缺 {key}")
    for key, values in enums.items():
        if row[key] not in values.split():
            raise ValueError(f"{tag} {key} 只能填 {values}")

LEVELS = {'题录', '摘要', '摘录', '正文', '图表', '附件', '未读'}
ALIASES = {'全文':'正文', '已读全文':'正文', '仅摘要':'摘要', '仅题录':'题录',
           '只读摘要':'摘要', '仅据摘要':'摘要', '补充材料':'附件', '附录':'附件',
           '原图':'图表', '图注':'摘录', '全文未读':'未读', '已下载未读':'未读'}
NA = {'', 'NA', 'N/A', '-', '无', '不适用', '未定', '未知', '待核', '不详', '?'}


def access_set(value):
    # Parse explicit declarations only. A phrase like "未看附件" must never grant access.
    head = value.split('|', 1)[0].strip()
    bits = [x.strip() for x in re.split(r'[,，、;；+/＋]', head)]
    marks = {ALIASES.get(x,x) for x in bits}
    if marks - LEVELS or ('未读' in marks and len(marks)>1):
        return None
    return marks


def resolved(action):
    code, _, detail = action.partition('|')
    return code.strip() in ('已核清','已处置') and detail.strip().upper() not in NA


def audit(sources, pairs):
    refs, seen, wording = {}, set(), {}
    review, notes = [], []
    studies, source_uses, keyclaims = defaultdict(set), defaultdict(list), defaultdict(list)
    access, bad, accepted, usages = {}, {}, [], []
    no_study = []
    for s in sources:
        sid = s["sid"]
        check(s, sid or "文献", "sid record reading", {
            "identity":"已核 冲突 待核 未定位",
            "update":"已查未见 更正 关注声明 撤稿 恢复 冲突 查询失败 未查"})
        if sid in refs:
            raise ValueError(f"{sid} 文献 ID 重复")
        refs[sid] = s
        if s['date']:
            date.fromisoformat(s['date'])
        if s['update'] != '未查' and not (s['channel'] and s['date']):
            raise ValueError(f"{sid} 缺更新核查来源或日期")
        study_ids = {v.strip() for v in re.split(r'[;；]',s['study']) if v.strip().upper() not in NA}
        if not study_ids:
            no_study.append(sid)
        for study in study_ids:
            studies[study].add(sid)
        access[sid] = access_set(s['reading'])
        reasons = []
        if access[sid] is None:
            reasons.append('reading 非结构化或矛盾，须标注实际阅读范围')
        if s['identity'] != '已核':
            reasons.append("身份" + s['identity'])
        status = s['update']
        if status in ('更正','恢复'):
            if resolved(s['action']):
                notes.append(f"{sid} {status}处置记录 {s['action']}")
            else:
                reasons.append(f"{status}，需核通告并填写 已核清|依据及影响")
        elif status in ('关注声明','冲突','查询失败'):
            reasons.append(status)
        if reasons:
            review.append(f"{sid} " + '，'.join(reasons))
        bad[sid] = reasons

    versions = {p['version'] for p in pairs}
    if len(versions) != 1:
        raise ValueError("需分版本运行")
    keyrefs = set()
    for p in pairs:
        cid, sid = p["cid"], p["sid"]
        tag = f"{cid}/{sid}"
        check(p, tag, "version cid location claim sid finding", {
            "key":"0 1", "role":"证据 讨论通告",
            "access":"未读 题录 摘要 摘录 正文 图表 附件",
            "verdict":"支持 部分支持 不支持 相反 资料不足 未核"})
        if sid not in refs:
            raise ValueError(f"{tag} 文献 ID 不存在")
        if (cid, sid) in seen:
            raise ValueError(f"{tag} 配对重复")
        seen.add((cid,sid))
        info = (p['location'], p['claim'], p['key'])
        if wording.setdefault(cid, info) != info:
            raise ValueError(f"{cid} 同一 ID 的位置、论断或承重标记不一致")
        source_uses[sid].append(p)
        s = refs[sid]
        issues = list(bad[sid])
        is_key = p['key']=='1'
        evidence = p['role']=='证据'
        if is_key:
            keyrefs.add(sid)
            if s['update']=='未查':
                issues.append('承重来源发表状态未查')
            if evidence:
                keyclaims[cid].append(sid)
        if evidence and s['update']=='撤稿':
            issues.append('撤稿不能作支持证据')
        reach = p['access']
        if access[sid] is not None and reach not in ('未读','题录') and reach not in access[sid]:
            issues.append(f"阅读范围冲突 reading={s['reading']}，access={reach}")
        if reach == '题录' and access[sid] == {'未读'}:
            issues.append('阅读范围冲突，文献未读')
        if (reach=='未读' or (reach=='题录' and evidence)) and p['verdict'] not in ('未核','资料不足'):
            issues.append("阅读范围与判定冲突")
        if p['verdict'] not in ('未核','资料不足') and not p['locator']:
            issues.append('缺原文定位')
        if p['verdict'] != '支持':
            issues.append(p['verdict']+'，'+(p['action'] or '须处理'))
        elif reach in ('摘要','摘录'):
            issues.append(f"仅据{reach}，不可算核过全文相应位置")
        if issues:
            review.append(f"{tag} " + '，'.join(issues))
        elif evidence:
            accepted.append(p)
        else:
            usages.append(tag)

    for sid,rec in refs.items():
        if rec['update']=='撤稿':
            citing = source_uses[sid]
            if not citing:
                review.append(f'{sid} 撤稿来源未登记用途')
            elif all(p['role']=='讨论通告' for p in citing):
                notes.append(f'{sid} 撤稿仅作通告讨论，不计入证据')
    eligible = {p['cid'] for p in accepted}
    for cid,ids in sorted(keyclaims.items()):
        if cid not in eligible:
            reason='唯一来源' if len(ids)==1 else '全部来源'
            review.append(f"{cid} 承重论断{reason}未通过配对检查 {','.join(sorted(ids))}")
    for study,ids in sorted(studies.items()):
        if len(ids)>1:
            notes.append(f"共享研究 {study} {', '.join(sorted(ids))}，核对队列重叠与重复计入")
    if no_study:
        notes.append('未分配研究 ID（不计入独立数） '+', '.join(sorted(no_study)))
    evidence_ids={p['sid'] for p in accepted}
    print("仅统计表内记录。版本",next(iter(versions)))
    print("文献 ID",len(refs),"配对涉及文献",len(source_uses),"承重来源",len(keyrefs),
          "论断位置",len(wording),"配对",len(seen))
    print("按填报 ID 去重的队列/试验数",len(studies),"其中有合规证据配对的研究 ID 数",
          sum(bool(study_sids & evidence_ids) for study_sids in studies.values()))
    for label, items, col in [('身份',sources,'identity'),('发表更新',sources,'update'),
                              ('配对原始填报',pairs,'verdict'),('配对阅读范围',pairs,'access')]:
        print(label,dict(Counter(item[col] for item in items)))
    print("通过记录检查的支持证据配对",len(accepted),dict(Counter(p['access'] for p in accepted)))
    print("单列的通告讨论配对",len(usages))
    print("此结果不验证文献、样本独立性、语义或投稿准备度。")
    for note in notes:
        print("记录",note)
    for issue in review:
        print("复查",issue)
    return int(bool(review))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sources', type=Path)
    cli.add_argument('claims', type=Path)
    args = cli.parse_args()
    try:
        return audit(rows(args.sources, SRC), rows(args.claims, USE))
    except (ValueError, OSError, csv.Error) as exc:
        print("输入错误",exc,file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
