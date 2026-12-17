"""Extract visible text in document order. Reads no external relationships."""
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

MAX_XML = 64 * 1024 * 1024

def local(tag):
    return tag.rsplit('}', 1)[-1]

def attr(element, name):
    return next((v for k, v in element.attrib.items() if local(k)==name), '')

def load_xml(z, key):
    if z.getinfo(key).file_size > MAX_XML:
        raise ValueError(f'{key} 太大，请另存所需文本后重试')
    data = z.read(key)
    if b'<!DOCTYPE' in data.replace(b'\0', b'').upper():
        raise ValueError('不支持带 DTD 的 Word XML')
    return ET.fromstring(data)

def run_text(n, warnings):
    kind = local(n.tag)
    if kind in ('del','moveFrom','delText','instrText','pPr','rPr','commentReference'):
        return ''
    if kind in ('drawing','pict','object','AlternateContent','txbxContent','oMath','oMathPara'):
        warnings.add('含图片、公式或特殊对象，需按原文另核图中文字、对象位置与公式')
        return ''
    if kind in ('footnoteReference','endnoteReference'):
        return f"({kind.replace('Reference','')} {attr(n,'id')})"
    if kind == 't':
        return n.text or ''
    if kind in ('br','cr'):
        return '\n'
    if kind == 'tab':
        return '\t'
    if kind == 'noBreakHyphen':
        return '‑'
    if kind == 'r':
        pr=n.find('{*}rPr')
        sup=False
        if pr is not None:
            if any(local(ch.tag) in ('vanish','webHidden') and attr(ch,'val') not in ('0','false','off') for ch in pr):
                return ''
            sup=any(local(ch.tag)=='vertAlign' and attr(ch,'val')=='superscript' for ch in pr)
        t=''.join(run_text(ch,warnings) for ch in n)
        return '<sup>'+t+'</sup>' if sup and t else t
    return ''.join(run_text(ch,warnings) for ch in n)

def word_blocks(path, warnings):
    """Return (origin, kind, text) triples, including paragraphs in table cells."""
    result=[]
    def walk(node, prefix, in_table=False):
        kind=local(node.tag)
        if kind in ('del','moveFrom','drawing','pict','txbxContent','object'):
            return
        if kind == 'p':
            if node.find('./{*}pPr/{*}numPr') is not None:
                warnings.add('检测到自动列表，编号可能不在文字流内，请核对可见编号')
            txt=re.sub(r'</sup>\s*<sup>', '',run_text(node,warnings)).strip()
            if txt:
                result.append((prefix, 'table' if in_table else 'paragraph', txt))
            return
        for i,ch in enumerate(node,1):
            walk(ch, f'{prefix}/{local(ch.tag)}{i}',in_table or kind=='tbl')
    try:
        with zipfile.ZipFile(path) as z:
            names=z.namelist()
            if names.count('word/document.xml')!=1:
                raise ValueError('Word 主文档不存在或重复')
            doc=load_xml(z,'word/document.xml')
            if any(local(t.tag) in ('del','ins','moveFrom','moveTo') for t in doc.iter()):
                warnings.add('检测到修订，采用含插入、不含删除的文本视图，须与作者确认版本')
            body=doc.find('{*}body')
            if body is None:
                raise ValueError('Word 文件缺少正文')
            walk(body,'body')
            for part in ('footnotes','endnotes'):
                key='word/'+part+'.xml'
                if key not in names:
                    continue
                marked=False
                for note in load_xml(z,key):
                    nid=attr(note,'id')
                    if attr(note,'type') not in ('','normal') or nid.startswith('-'):
                        continue
                    if not marked:
                        result.append((part,'section','['+part.upper()+']'))
                        marked=True
                    walk(note,part+'#'+nid)
    except (ET.ParseError,zipfile.BadZipFile,KeyError,RuntimeError) as exc:
        raise ValueError(f'Word 读取失败 {exc}') from exc
    return result

def markdown_blocks(text):
    result=[]
    buf=[]
    fence=''
    def flush():
        if buf:
            result.append((f'L{buf[0][0]}-L{buf[-1][0]}','text','\n'.join(x[1] for x in buf).strip('\n')))
            buf.clear()
    for i,line in enumerate(text.splitlines(),1):
        if fence:
            buf.append((i,line))
            if re.match(r'^\s*'+re.escape(fence[0])+'{'+str(len(fence))+r',}\s*$',line):
                fence=''
                flush()
            continue
        marker=re.match(r'^\s*('+'~{3,}|'+chr(96)+'{3,})',line)
        if marker:
            flush()
            fence=marker.group(1)
            buf.append((i,line))
        elif not line.strip():
            flush()
        elif re.match(r'^\s*(?:#{1,6}\s+|[-*+]\s+|\d+[.)]\s+|\[\d+\]\s+|[|].*[|]\s*$)',line):
            flush()
            buf.append((i,line))
            if line.lstrip().startswith(('#','|')):
                flush()
        else:
            buf.append((i,line))
    flush()
    return result

def extract(path):
    path=Path(path)
    warnings=set()
    if path.suffix.lower()=='.docx':
        blocks=word_blocks(path,warnings)
    elif path.suffix.lower() in ('.md','.markdown','.txt'):
        blocks=markdown_blocks(path.read_text(encoding='utf-8-sig'))
    else:
        raise ValueError('稿件支持 .md/.txt/.docx')
    if not blocks:
        raise ValueError('没有可提取的文本')
    return blocks, sorted(warnings)

def read_text(path):
    path=Path(path)
    if path.suffix.lower()=='.docx':
        return '\n'.join(t for _,_,t in extract(path)[0])
    return path.read_text(encoding='utf-8-sig')
