"""离线核对稿件数字引文、文献表、sources.tsv 和 claims.tsv 的结构对应。"""
import argparse
import csv
import hashlib
import json
import re
import sys
sys.dont_write_bytecode = True
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

SOURCE = 'sid record study identity reading update channel date action'.split()
CLAIM = 'version cid location claim sid key role access locator finding verdict action'.split()
LIMIT = ('只核可读文本的数字引文与表间结构。位置和次数是复核线索。'
         '未查图内文字、文献真伪、发表状态、原文或语义支持。另运行 check_ledger.py。')
ANCHOR = re.compile(r'^\s*\[(B\d{4,})\]\s*')
HEADING = re.compile(r'^(?:(?:\d+\.?|[一二三四五六七八九十]+、)\s*)?'
                     r'(?:references?|bibliography|works cited|参考文献|参考资料|引用文献)$', re.I)
TAIL = re.compile(r'^(?:#{1,6}\s|\[(?:FOOTNOTES|ENDNOTES)\]|'
                  r'(?:fig(?:ure)?s?\.?|tables?|图|表)\s*(?:S?\d|legends?|captions?|[：:]|$)|'
                  r'(?:supplementary materials?|appendix|acknowledg[e]?ments?|declarations?|'
                  r'图例|图注|表注|附录|致谢|补充材料)\b)', re.I)
LABEL = re.compile(r'^\s*(?:\[(\d+)\]|【(\d+)】|〔(\d+)〕|\((\d+)\)|(\d+)(?:[.,)](?!\d)|\s+))\s*(.*)$')
PLACE = re.compile(r'引用\s*待补|待补\s*(?:参考文献|引文|引用)|(?:引文|参考文献)\s*待补|'
                   r'\bcitation\s+(?:needed|required)\b', re.I)
PARENS = re.compile(r'[(（](?:[^\n()（）]{0,120}(?:19|20)\d\d[a-z]?[^()（）\n]{0,100}|'
                    r'[\d,，、;；\s–—-]{1,90})[)）]')
AUTHOR = re.compile(r'(?:[A-Z][A-Za-zÀ-ž\'’.-]+|[\u4e00-\u9fff]{2,}等).{0,60}?(?:19|20)\d\d')
BRACKETS = re.compile(r'\[([^\[\]]*)\]|【([^【】]*)】|〔([^〔〕]*)〕')
SUP = re.compile(r'<sup\b[^>]*>(.*?)</sup>|[⁰¹²³⁴⁵⁶⁷⁸⁹]+(?:\s*[,，、;；–—⁻-]\s*[⁰¹²³⁴⁵⁶⁷⁸⁹]+)*', re.I)
TRANSLATE = str.maketrans('［］（）．：，、;；–—−‑‐⁻⁰¹²³⁴⁵⁶⁷⁸⁹', '[]().:,,,,------0123456789')
DOI = re.compile(r'(?<!\d)10\.\d{4,9}/[^\s<>{}\[\]"，。；、【】]+', re.I)
PMID = re.compile(r'(?:(?<![A-Za-z0-9_])PMID\s*[:=]?\s*|(?:pubmed\.ncbi\.nlm\.nih\.gov|ncbi\.nlm\.nih\.gov/pubmed)/)(\d+)(?![A-Za-z0-9_])', re.I)


def load(path, issue):
    if path.suffix.lower() == '.docx':
        try:
            from manuscript_io import extract
        except ImportError as exc:
            raise ValueError('读取 DOCX 需要同目录的 manuscript_io.py') from exc
        blocks, warnings = extract(path)
        for warning in warnings:
            issue('word_warning', path.name, warning)
        text = '\n'.join(t for _, _, t in blocks)
    else:
        if path.suffix.lower() not in ('.md', '.markdown', '.txt', '.bib', '.ris'):
            raise ValueError(f'不支持 {path.name} 的文件格式')
        text = path.read_text(encoding='utf-8-sig')
    if not text.strip():
        raise ValueError(f'{path.name} 为空')
    return text


def rows(path, columns):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter='\t', strict=True)
        if reader.fieldnames not in columns:
            raise ValueError(f'{path.name} 表头须为 ' + ' 或 '.join(' | '.join(c) for c in columns))
        data = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f'{path.name}:{reader.line_num} 列数不符')
            clean = {k: v.strip() for k, v in row.items()}
            if any(clean.values()):
                data.append(clean)
        if not data:
            raise ValueError(f'{path.name} 没有记录')
        return data


def number(value):
    if not re.fullmatch(r'\d{1,6}', value) or not 1 <= int(value) <= 999999:
        raise ValueError('编号应为正整数且不超过六位')
    return int(value)


def expand(value):
    nums = []
    for part in value.translate(TRANSLATE).split(','):
        limits = [number(s.strip()) for s in part.split('-')]
        if len(limits) > 2 or limits[-1] < limits[0] or limits[-1] - limits[0] + len(nums) >= 1000:
            raise ValueError('范围倒置、格式错误或单组展开超过 1000 项')
        nums.extend(range(limits[0], limits[-1] + 1))
    return nums


def ids(text, where, issue):
    text = unquote(text).replace('：', ':')
    dois = set()
    for match in DOI.findall(text):
        doi = match.lower().rstrip('.,;:!?。*_”’')
        while doi.endswith(')') and doi.count(')') > doi.count('('):
            doi = doi[:-1]
        if doi.split('/', 1)[1]:
            dois.add(doi)
    pmids = set(PMID.findall(text))
    for tag, vals, marker in [('doi', dois, r'\bdoi\s*[:=]|doi\.org/'),
                              ('pmid', pmids, r'\bPMID\s*[:=]')]:
        if len(vals) > 1 or (not vals and re.search(marker, text, re.I)):
            issue('ambiguous_id', where, f'{tag.upper()} 无法唯一解析，请核对原记录')
    return {('doi', d) for d in dois} | {('pmid', p) for p in pmids}


@dataclass
class Entry:
    where: str
    text: str
    num: int = None
    key: str = ''


def split_text(path, text, issue, refs_only=False):
    """Separate numbered bibliography from body, including captions/notes after it."""
    items, body, headings, anchor = [], [], [], ''
    for i, line in enumerate(text.splitlines(), 1):
        where = f'{path.name}:L{i}'
        for _ in PLACE.finditer(line):
            issue('placeholder', where, '残留引用待补占位符')
        a = ANCHOR.match(line)
        if a:
            anchor, line = a[1], line[a.end():]
        if not line.strip():
            continue
        title = line.strip(' \t#*_:：')
        is_ref = bool(HEADING.fullmatch(title))
        headings.append(is_ref)
        items.append((where, line, anchor, is_ref))
    in_refs = refs_only and not any(headings)
    if sum(headings) > 1:
        issue('multiple_lists', path.name, '存在多个文献表标题，须分别核对范围')
    entries = []
    for where, line, anchor, is_ref in items:
        if is_ref:
            in_refs = True
            continue
        if in_refs and TAIL.search(line.lstrip(' \t*_')):
            in_refs = False
        if not in_refs:
            if not refs_only:
                body.append((where, line, anchor))
            elif any(headings) and entries:
                issue('outside_list', where, '外部文献表尾部有其他内容，表图文字请用 --extra')
            continue
        plain = line.translate(TRANSLATE)
        match = LABEL.match(plain)
        if match:
            try:
                num = number(next(s for s in match.groups()[:-1] if s))
            except ValueError as exc:
                issue('unparsed_reference', where, str(exc))
                continue
            entries.append(Entry(where, line[match.start(6):], num))
        elif entries and (line[0].isspace() or re.match(r'^(?:doi\b|pmid\b|https?://)', plain, re.I)):
            entries[-1].text += ' ' + line.strip()
        else:
            issue('unparsed_reference', where, '未识别文献序号或续行，检查断行、Word 自动编号及表图边界')
    if (refs_only or any(headings)) and not entries:
        issue('empty_list', path.name, '没有可识别的数字文献条目')
    return body, entries


def parse_body(body, superscript, issue):
    hits = []
    for where, raw, anchor in body:
        def collect(token, value):
            try:
                nums = expand(value)
            except ValueError as exc:
                issue('unparsed_citation', where, f'{token[:70]} {exc}')
                return
            if len(set(nums)) != len(nums):
                issue('repeated_number', where, f'同组引文重复 {token[:70]}')
            for num in nums:
                hits.append(dict(where=where, anchor=anchor, number=num))

        def sup(match):
            value = match[1] if match[1] is not None else match[0]
            if not re.search(r'[\d⁰¹²³⁴⁵⁶⁷⁸⁹]', value):
                return ' '
            if not superscript:
                issue('possible_superscript', where, '疑似上标引文或指数，核清后可用 --superscript')
            else:
                value = value.strip().translate(TRANSLATE)
                bracketed = BRACKETS.fullmatch(value)
                collect(match[0], value[1:-1] if bracketed else value)
            return ' '

        def bracket(match):
            value = next(s for s in match.groups() if s is not None).strip()
            if value in ('FOOTNOTES', 'ENDNOTES') or PLACE.search(value):
                return ' '
            if line[match.end():].startswith('(') or line[max(0, match.start()-1):match.start()] == '!':
                if re.match(r'[\d@]', value):
                    issue('linked_candidate', where, '数字或引文键位于 Markdown 链接内，需核对')
                return ' '
            collect(match[0], value)
            return ' '

        line = SUP.sub(sup, raw).translate(TRANSLATE)
        rest = BRACKETS.sub(bracket, line)
        if re.search(r'[\[\]【】〔〕]|\\\w*cite\w*\s*\{|(?<![\w.])@[\w-]+|<sup\b|'
                     r'(?:et\s+al\.?|等)[\s,]*(?:19|20)\d\d', rest, re.I):
            issue('unparsed_citation', where, '未配对括号或不支持的引文标记，请核对')
        for m in PARENS.finditer(rest):
            value = m[0][1:-1].strip()
            if AUTHOR.search(value) or re.fullmatch(r'[\d,\s-]+', value):
                issue('possible_nonstandard', where, '疑似作者年份、圆括号引文或普通数字，未计入')
    return hits


def parse_ris(path, text, issue):
    entry = None
    for i, line in enumerate(text.splitlines(), 1):
        where = f'{path.name}:L{i}'
        if not line.strip():
            continue
        tag = re.match(r'^([A-Z0-9]{2})\s*-\s*(.*)$', line)
        if not tag:
            if entry and line[0].isspace():
                entry.text += ' ' + line.strip()
            else:
                issue('unparsed_reference', where, '无法解析 RIS 行')
            continue
        field, value = tag[1], tag[2].strip()
        if field == 'TY':
            if entry:
                issue('unparsed_reference', entry.where, 'RIS 条目缺 ER 结束标记')
            entry = Entry(where, '')
        elif not entry:
            issue('unparsed_reference', where, 'RIS 条目缺 TY 开始标记')
        elif field == 'ER':
            yield entry
            entry = None
        elif field == 'ID':
            if entry.key:
                issue('duplicate_key', where, 'RIS 条目有多个 ID')
            entry.key = value
        elif field in ('DO', 'UR', 'AN', 'TI', 'T1', 'JO', 'PY', 'Y1'):
            entry.text += (' DOI: ' if field == 'DO' else ' ') + value
    if entry:
        issue('unparsed_reference', entry.where, 'RIS 条目缺 ER 结束标记')


def parse_bib(path, text, issue):
    """A conservative subset. Do not try to expand macros or infer record order."""
    starts = list(re.finditer(r'(?m)^[ \t]*@([A-Za-z]+)\s*([{(])', text))
    front = text[:starts[0].start()] if starts else text
    if any(t.strip() and not t.lstrip().startswith('%') for t in front.splitlines()):
        issue('unparsed_reference', path.name, 'BibTeX 起始内容无法解析')
    for i, m in enumerate(starts):
        where = f'{path.name}:L{text.count(chr(10), 0, m.start()) + 1}'
        block = text[m.end():starts[i+1].start() if i+1 < len(starts) else len(text)]
        block = re.sub(r'(?m)^[ \t]*%.*$', '', block).strip()
        end = '}' if m[2] == '{' else ')'
        key, _, data = block[:-1].partition(',')
        if (m[1].lower() in ('string', 'comment', 'preamble') or not block.endswith(end)
                or not re.fullmatch(r'[^\s,{}()]+', key.strip()) or not data.strip()
                or re.search(r'@\w+\s*[{(]', data)
                or len(re.findall(r'(?<!\\){', data)) != len(re.findall(r'(?<!\\)}', data))):
            issue('unparsed_reference', where, 'BibTeX 条目不完整、存在宏或未逐条分行')
            continue
        values = []
        for field in ('doi', 'pmid', 'url', 'title', 'year'):
            matches = re.findall(r'(?:^|,)\s*' + field + r'\s*=\s*(?:\{([^{}]*)\}|"([^"]*)"|([^\s,{}"]+))', data, re.I)
            if field in ('doi', 'pmid') and re.search(r'\b'+field+r'\s*=', data, re.I) and len(matches) != 1:
                issue('ambiguous_id', where, f'{field} 字段重复或无法解析')
            for group in matches:
                values.append(field + ': ' + ''.join(group))
        yield Entry(where, ' '.join(values), key=key.strip())


def gaps(numbers):
    previous = 0
    for current in sorted(numbers):
        if current > previous + 1:
            yield str(previous + 1) if current == previous + 2 else f'{previous+1}–{current-1}'
        previous = current


class Alignment:
    def __init__(self):
        self.issues, self.records, self.hits = [], [], []
        self.sources, self.keys, self.mapping, self.assignments = {}, {}, {}, {}
        self.owner = defaultdict(set)
        self.used_keys = set()
        self.ref_ids = defaultdict(set)

    def issue(self, code, where, detail):
        self.issues.append(dict(code=code, where=where, detail=detail))

    def add_ids(self, identifiers, seen, where):
        for kind, value in sorted(identifiers):
            old = seen.setdefault((kind, value), where)
            if old != where:
                self.issue('duplicate_' + kind, where, f'与 {old} 重复 {kind.upper()} {value}')

    def read_ledger(self, args):
        seen, inverse = {}, {}
        for row in rows(args.sources, [SOURCE]):
            sid = row['sid']
            if not sid or not row['record']:
                raise ValueError('文献表缺 sid 或 record')
            if sid in self.sources:
                raise ValueError(f'文献 ID 重复 {sid}')
            identifiers = ids(row['record'], sid, self.issue)
            self.sources[sid] = identifiers
            self.add_ids(identifiers, seen, sid)
            for identity in identifiers:
                self.owner[identity].add(sid)
        self.claims = rows(args.claims, [CLAIM])
        versions = {r['version'] for r in self.claims}
        if len(versions) != 1 or '' in versions:
            raise ValueError('claims.tsv 须填写版本且按单一版本核对')
        self.version = versions.pop()
        if not args.map:
            return
        for row in rows(args.map, [['number', 'sid'], ['number', 'sid', 'key']]):
            num, sid, key = number(row['number']), row['sid'], row.get('key', '')
            if not sid:
                raise ValueError(f'映射 {num} 缺 sid')
            if sid not in self.sources:
                self.issue('map_without_source', sid, '映射的 sid 在 sources.tsv 中不存在')
            if num in self.mapping or sid in inverse or (key and key in self.keys):
                self.issue('mapping_conflict', sid, f'重复或矛盾的编号、sid 或 key，涉及 {num} {key}')
                continue
            self.mapping[num] = sid
            inverse[sid] = num
            if key:
                self.keys[key] = num

    def link(self, item, identifiers):
        """Resolve conservatively from explicit links and unique identifiers only."""
        num = item.num
        candidates = set()
        bases = []
        if item.key in self.keys:
            self.used_keys.add(item.key)
            num = self.keys[item.key]
            bases.append('key')
        if num in self.mapping:
            candidates.add(self.mapping[num])
            bases.append('map')
        for identity in sorted(identifiers):
            if len(self.owner[identity]) == 1:
                candidates.update(self.owner[identity])
                bases.append(identity[0])
        if len(candidates) > 1:
            self.issue('mapping_conflict', item.where, '映射或标识符指向多个 sid ' + ', '.join(sorted(candidates)))
            return num, None, bases
        sid = next(iter(candidates), None)
        if sid not in self.sources:
            self.issue('unmapped_reference', item.where, '没有唯一对应的来源，请补相同 DOI/PMID 或显式映射')
            return num, None, bases
        if num is None:
            options = {n for table in (self.mapping, self.assignments) for n, s in table.items() if s == sid}
            if len(options) != 1:
                self.issue('unknown_number', item.where, f'{sid} 无唯一稿件编号，不能用导出顺序代替')
                return None, sid, bases
            num = options.pop()
            bases.append('number_from_sid')
        for kind, value in sorted(identifiers):
            other = {v for k, v in self.sources[sid] | self.ref_ids[num] if k == kind}
            if other and other != {value}:
                self.issue('mapping_conflict', item.where, f'{num}/{sid} 与来源表或另一文献表的 {kind} 冲突')
                return num, None, bases
        for table in (self.mapping, self.assignments):
            if table.get(num, sid) != sid or any(n != num and s == sid for n, s in table.items()):
                self.issue('mapping_conflict', item.where, f'{num}/{sid} 与其他编号对应冲突')
                return num, None, bases
        self.assignments[num] = sid
        self.ref_ids[num].update(identifiers)
        return num, sid, bases

    def check_list(self, label, entries, body_nums):
        seen, numbers, keys = {}, set(), set()
        if not entries:
            self.issue('no_references', label, '没有可核对的文献表，检查标题、格式或 --refs')
        for item in entries:
            if not item.text.strip():
                self.issue('unparsed_reference', item.where, '条目为空或无可识别的字段')
            if item.key:
                if item.key in keys:
                    self.issue('duplicate_key', item.where, f'重复文献键 {item.key}')
                keys.add(item.key)
            identifiers = ids(item.text, item.where, self.issue)
            self.add_ids(identifiers, seen, item.where)
            num, sid, bases = self.link(item, identifiers)
            self.records.append(dict(where=item.where, number=num, sid=sid, key=item.key, basis=bases))
            if num is not None:
                if num in numbers:
                    self.issue('duplicate_number', item.where, f'文献表编号 {num} 重复')
                numbers.add(num)
                if num not in body_nums:
                    self.issue('unused_reference', item.where, f'文献表编号 {num} 未在正文或表图中检出')
        for gap in gaps(numbers):
            self.issue('reference_gap', label, f'文献表断号 {gap}')
        for num in sorted(body_nums - numbers):
            where = next(h['where'] for h in self.hits if h['number'] == num)
            self.issue('citation_without_reference', where, f'编号 {num} 在 {label} 找不到条目')

    def check_claims(self, main):
        counts, expected, paired, metadata = Counter(), Counter(), set(), {}
        for hit in self.hits:
            sid = self.assignments.get(hit['number'])
            hit['sid'] = sid
            if sid is None:
                self.issue('unmapped_citation', hit['where'], f"引文 {hit['number']} 无可靠 sid 对应")
            else:
                counts[sid] += 1
        for row in self.claims:
            cid, sid, loc = row['cid'], row['sid'], row['location']
            if not cid or not sid or not loc:
                raise ValueError('claims.tsv 缺 cid、sid 或 location')
            if (cid, sid) in paired:
                self.issue('duplicate_pair', cid, f'重复配对 {sid}')
            paired.add((cid, sid))
            info = loc, row['claim'], row['key']
            if metadata.setdefault(cid, info) != info:
                self.issue('claim_conflict', cid, '同一 cid 的位置、论断或承重标记不一致')
            if sid not in self.sources:
                self.issue('claim_without_source', cid, f'配对引用未知来源 {sid}')
            expected[sid] += 1
            anchor = re.search(r'(?<![A-Za-z0-9])B\d{4,}(?![A-Za-z0-9])', loc)
            if anchor:
                matches = [h for h in self.hits if h['anchor'] == anchor[0]]
            elif re.fullmatch(r'(?:[^:]+:)?L[1-9]\d*', loc):
                target = loc if ':' in loc else f'{main}:{loc}'
                matches = [h for h in self.hits if h['where'] == target]
            else:
                self.issue('unverified_location', cid, f'{sid} 仅比对次数，位置 {loc} 未逐处解析')
                continue
            local = [h for h in matches if h['sid'] == sid]
            if not local:
                self.issue('location_mismatch', cid, f'{loc} 未检出对应 {sid} 的引文')
            if len(local) > 1:
                self.issue('ambiguous_location', cid, f'{loc} 有多处 {sid} 引文，请核对到句')
            for h in local:
                h.setdefault('claims', []).append(cid)
        for h in self.hits:
            if h['sid'] and not h.get('claims'):
                self.issue('citation_without_claim', h['where'], f"{h['sid']} 此处未对应可定位的论断")
        for sid in sorted(self.sources):
            if sid not in self.assignments.values():
                self.issue('source_without_reference', sid, '来源未对应到有稿件编号的文献条目')
            if not expected[sid]:
                self.issue('source_without_claim', sid, '来源没有论断配对')
            elif not counts[sid]:
                self.issue('claim_not_cited', sid, '已配对的来源未在正文或表图引文中检出')
            if counts[sid] != expected[sid]:
                self.issue('occurrence_mismatch', sid,
                           f'引文出现 {counts[sid]} 次，配对 {expected[sid]} 条，请核同句多命题或遗漏')

    def frozen(self, path):
        manifest = path.with_name('manifest.json')
        if (path.name != 'anchored.md' or not manifest.is_file()
                or not path.with_name('anchors.tsv').is_file()):
            return
        info = json.loads(manifest.read_text(encoding='utf-8-sig'))
        if not isinstance(info, dict) or not isinstance(info.get('files'), dict):
            raise ValueError('冻结清单格式不符')
        if info.get('version') != self.version:
            self.issue('version_mismatch', path.name, '冻结稿与配对表的版本不一致')
        if info['files'].get(path.name) != hashlib.sha256(path.read_bytes()).hexdigest():
            self.issue('digest_mismatch', path.name, '稿件 SHA-256 与冻结清单不一致')
        for warning in info.get('warnings') or []:
            self.issue('word_warning', path.name, str(warning))

    def run(self, args):
        self.read_ledger(args)
        self.frozen(args.manuscript)
        body, lists, anchors = [], [], set()
        for path in [args.manuscript] + args.extra:
            if path.suffix.lower() in ('.bib', '.ris'):
                raise ValueError('BibTeX 或 RIS 文件请使用 --refs')
            text = load(path, self.issue)
            for a in re.finditer(r'(?m)^[ \t]*\[(B\d{4,})\]', text):
                if a[1] in anchors:
                    self.issue('duplicate_anchor', path.name, f'重复定位锚点 {a[1]}')
                anchors.add(a[1])
            lines, entries = split_text(path, text, self.issue)
            body.extend(lines)
            if entries:
                lists.append((path.name, entries))
        if args.refs:
            path = args.refs
            text = load(path, self.issue)
            parser = {'.bib': parse_bib, '.ris': parse_ris}.get(path.suffix.lower())
            if parser:
                if PLACE.search(text):
                    self.issue('placeholder', path.name, '外部文献表有引用待补占位符')
                entries = list(parser(path, text, self.issue))
            else:
                _, entries = split_text(path, text, self.issue, refs_only=True)
            lists.append((path.name, entries))
        self.hits = parse_body(body, args.superscript, self.issue)
        body_nums = {h['number'] for h in self.hits}
        if not self.hits:
            self.issue('no_numeric_citations', args.manuscript.name, '未检出可解析的数字引文，请核格式与范围')
        for gap in gaps(body_nums):
            self.issue('citation_gap', args.manuscript.name, f'正文及表图引文断号 {gap}')
        for label, entries in lists or [(args.manuscript.name, [])]:
            self.check_list(label, entries, body_nums)
        for num in sorted(set(self.mapping) - {r['number'] for r in self.records}):
            self.issue('map_without_reference', self.mapping[num], f'映射编号 {num} 没有条目')
        if args.refs and args.refs.suffix.lower() in ('.bib', '.ris'):
            for key in sorted(set(self.keys) - self.used_keys):
                self.issue('map_key_missing', args.refs.name, f'未找到显式映射的文献键 {key}')
        self.check_claims(args.manuscript.name)
        return dict(version=self.version, limitation=LIMIT, status='review' if self.issues else 'no_flags',
                    counts=dict(citation_uses=len(self.hits), cited_numbers=len(body_nums),
                                lists=len(lists), entries=len(self.records), linked_numbers=len(self.assignments),
                                sources=len(self.sources), pairs=len(self.claims), issues=len(self.issues)),
                    occurrences=self.hits, references=self.records, issues=self.issues)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('manuscript', type=Path, help='MD、TXT 或 DOCX')
    cli.add_argument('--sources', type=Path, required=True)
    cli.add_argument('--claims', type=Path, required=True)
    cli.add_argument('--refs', type=Path, help='外部数字文献表、.bib 或 .ris')
    cli.add_argument('--map', type=Path, help='UTF-8 TSV，number、sid、可选 key')
    cli.add_argument('--extra', type=Path, action='append', default=[], help='附加图注或表格文本，可重复')
    cli.add_argument('--superscript', action='store_true', help='将数字上标计为引文，须先排除指数和脚注')
    cli.add_argument('--json', type=Path, help='报告路径，- 表示只向标准输出写 JSON')
    args = cli.parse_args()
    try:
        inputs = [p for p in [args.manuscript, args.sources, args.claims, args.map, args.refs, *args.extra] if p]
        if len(set(p.resolve() for p in inputs)) != len(inputs):
            raise ValueError('同一文件重复传入')
        text_inputs = [args.manuscript, *args.extra] + ([args.refs] if args.refs else [])
        if len({p.name for p in text_inputs}) != len(text_inputs):
            raise ValueError('为保证行号可定位，稿件、表图和外部文献表须使用不同文件名')
        if args.json and str(args.json) != '-' and args.json.exists() and any(args.json.samefile(p) for p in inputs):
            raise ValueError('报告路径不可覆盖输入文件')
        if args.json and str(args.json) != '-' and any(
                (base/'manifest.json').is_file() and (base/'anchors.tsv').exists() for base in args.json.resolve().parents):
            raise ValueError('报告路径请放在冻结包外')
        result = Alignment().run(args)
        if args.json:
            data = json.dumps(result, ensure_ascii=False, indent=2)
            if str(args.json) == '-':
                print(data)
            else:
                args.json.write_text(data + '\n', encoding='utf-8')
        if str(args.json) != '-':
            print(LIMIT)
            print('稿件版本', result['version'], '引文按号展开，文献条目按各表分别计数')
            print(' '.join(f'{k}={v}' for k, v in result['counts'].items()))
            for flag in result['issues']:
                print('复查', flag['code'], flag['where'], flag['detail'])
            if not result['issues']:
                print('在上述文本和位置范围内未触发结构提醒。')
        return int(bool(result['issues']))
    except (OSError, csv.Error, ValueError, ParseError, BadZipFile, KeyError, RuntimeError, TypeError) as exc:
        print('输入错误', exc, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
