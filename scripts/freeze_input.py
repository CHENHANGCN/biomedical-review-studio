"""Create a new versioned review pack or verify an existing one. Standard library."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
sys.dont_write_bytecode = True
from collections import Counter
from manuscript_io import extract

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):
            h.update(block)
    return h.hexdigest()

def files(root):
    if not root.is_dir() or root.is_symlink():
        raise ValueError('冻结包目录不存在或为符号链接')
    items={}
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or getattr(p,'is_junction',lambda:False)():
            raise ValueError(f'不接受外部链接 {p.name}')
        if p.is_file() and p!=root/'manifest.json':
            items[p.relative_to(root).as_posix()]=digest(p)
    return items

def verify(folder, expected=None):
    path=folder/'manifest.json'
    if path.is_symlink() or (expected and digest(path)!=expected.lower()):
        raise ValueError('清单摘要不一致或为链接')
    doc=json.loads(path.read_text(encoding='utf-8'))
    table=doc['files']
    required={'anchored.md','anchors.tsv',doc['source']}
    if not required.issubset(table) or not isinstance(doc.get('version'),str):
        raise ValueError('清单缺少必要项目')
    actual=files(folder)
    if actual!=table:
        raise ValueError('冻结包内容不一致 '+', '.join(sorted(k for k in set(actual)|set(table) if actual.get(k)!=table.get(k))))
    return doc

def ids(previous, signatures):
    keep={}
    highest=0
    if previous:
        old=verify(previous)
        highest=int(old['max_id'])
        with (previous/'anchors.tsv').open(encoding='utf8',newline='') as f:
            records=list(csv.DictReader(f,delimiter='\t'))
        then=Counter(r['sha256'] for r in records)
        now=Counter(signatures)
        for r in records:
            code=r['id']
            if not re.fullmatch('B[0-9]{4,}',code) or int(code[1:])>highest:
                raise ValueError('旧锚点表不合法')
            sig=r['sha256']
            if then[sig]==now[sig]==1:
                keep[sig]=code
    assigned=[]
    for sig in signatures:
        code=keep.get(sig)
        if not code:
            highest+=1
            code=f'B{highest:04d}'
        assigned.append(code)
    return assigned,highest

def copy_frozen(source,dest):
    if not source.is_file():
        raise ValueError(f'找不到输入文件 {source.name}')
    before=digest(source)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with source.open('rb') as src,dest.open('xb') as out:
        shutil.copyfileobj(src,out)
    if before!=digest(dest) or before!=digest(source):
        raise ValueError('冻结期间源文件发生变化，请使用新目录重试')

def create(source,out,version,extras,previous):
    if not source.is_file() or not version.strip():
        raise ValueError('请提供已有稿件和非空版本号')
    if out.exists():
        raise ValueError('输出目录已存在，请另建新版本，原包不会被覆盖')
    if previous and previous.resolve() in out.resolve().parents:
        raise ValueError('新包不可位于旧包内')
    if any((base/'manifest.json').is_file() and (base/'anchors.tsv').exists() for base in out.resolve().parents):
        raise ValueError('不能在已有冻结包内创建新版本')
    if any(not p.is_file() for p in extras):
        raise ValueError('某个附加文件不存在')
    snap=digest(source)
    blocks,warnings=extract(source)
    if any(re.search(r'(?m)^\s*\[B\d{4,}\](?:\s|$)',t) for _,_,t in blocks):
        raise ValueError('检测到既有段落锚点，请使用未标记的稿件及 --previous')
    signatures=[hashlib.sha256(t.encode('utf8')).hexdigest() for _,_,t in blocks]
    anchors,highest=ids(previous,signatures)
    out.mkdir(parents=True,exist_ok=False)
    src='original/'+source.name
    copy_frozen(source,out/src)
    if digest(out/src)!=snap:
        raise ValueError('读取后原稿发生变化，当前目录未完成冻结')
    for i,extra in enumerate(extras,1):
        copy_frozen(extra,out/'materials'/f'{i:03d}_{extra.name}')
    with (out/'anchors.tsv').open('x',encoding='utf8',newline='') as f, (out/'anchored.md').open('x',encoding='utf8',newline='\n') as md:
        tsv=csv.writer(f,delimiter='\t',lineterminator='\n')
        tsv.writerow(['id','source_location','kind','line_start','line_end','sha256'])
        line=1
        for anchor,sig,(locator,kind,txt) in zip(anchors,signatures,blocks):
            end=line+1+txt.count('\n')
            tsv.writerow([anchor,locator,kind,line+1,end,sig])
            md.write(f'[{anchor}]\n{txt}\n\n')
            line=end+2
    data={'version':version,'source':src,'blocks':len(blocks),'max_id':highest,
          'previous_manifest':digest(previous/'manifest.json') if previous else None,
          'warnings':warnings,'files':files(out)}
    with (out/'manifest.json').open('x',encoding='utf8',newline='\n') as h:
        json.dump(data,h,ensure_ascii=False,indent=2)
    return verify(out)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,nargs='?')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--version')
    parser.add_argument('--extra',type=Path,action='append',default=[])
    parser.add_argument('--previous',type=Path)
    parser.add_argument('--verify',type=Path)
    parser.add_argument('--sha256',help='Previously recorded manifest SHA-256')
    args=parser.parse_args()
    try:
        if args.verify:
            if any((args.source,args.out,args.version,args.previous,args.extra)):
                parser.error('--verify 请单独使用，可加 --sha256')
            path=args.verify
            doc=verify(path,args.sha256)
        else:
            if not (args.source and args.out and args.version) or args.sha256:
                parser.error('创建需要 SOURCE --out DIR --version VERSION')
            path=args.out
            doc=create(args.source,path,args.version,args.extra,args.previous)
        print('版本',doc['version'],'段落块',doc['blocks'],'原稿 SHA-256',doc['files'][doc['source']])
        print('manifest.json SHA-256',digest(path/'manifest.json'))
        for msg in doc['warnings']:
            print('提示',msg)
        return 0
    except (ValueError,OSError,KeyError,TypeError,csv.Error) as e:
        print('冻结或核验失败',e,file=sys.stderr)
        return 2

if __name__=='__main__':
    sys.exit(main())
