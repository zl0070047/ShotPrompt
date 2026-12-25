"""Check staged chat copy against each locked execution text."""
from pathlib import Path
import re
import sys
from itertools import zip_longest

def check(reply, masters):
    blocks=re.findall(r'^```(?:text|txt)?[ \t]*\n(.*?)\n^```[ \t]*$',reply,re.M|re.S)
    if not masters or len(blocks)!=len(masters):
        raise ValueError(f'需完整复制区 {len(masters)} 条，找到 {len(blocks)} 条')
    for n,(actual,want) in enumerate(zip(blocks,masters),1):
        want=want.removesuffix('\n')
        if not want.strip() or len(want.splitlines())!=1:
            raise ValueError(f'第{n}条底稿必须非空单行')
        for i,(x,y) in enumerate(zip_longest(actual,want)):
            if x!=y:
                spans=re.findall(r'\d+[–—-]\d+\s*秒',want[:i+1])
                where=spans[-1] if spans else '总则'
                raise ValueError(f'第{n}条 {where} 字符{i+1}起与锁定稿不同')
def match_director(source, actual):
    """Only join physical lines. Keep stage directions, spaces and punctuation."""
    expected = ''.join(source.splitlines())
    actual = actual.removesuffix('\n')
    if not expected.strip():
        raise ValueError('导演正文为空')
    for i,(a,b) in enumerate(zip_longest(expected,actual)):
        if a != b:
            labels = re.findall(r'【[^】]+】|\d+[–—-]\d+秒',expected[:i])
            section = labels[-1] if labels else '开篇'
            raise ValueError(f'{section} 第{i+1}字符起有差异，原稿 {expected[i:i+28]!r}，执行词 {actual[i:i+28]!r}')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--director',action='append',type=Path,default=[])
    parser.add_argument('reply',type=Path)
    parser.add_argument('masters',type=Path,nargs='+')
    args=parser.parse_args()
    try:
        masters=[p.read_text(encoding='utf-8') for p in args.masters]
        if args.director:
            if len(args.director)!=len(masters):
                raise ValueError('每条执行词均需一份对应分节原文')
            for p,body in zip(args.director,masters):
                match_director(p.read_text(encoding='utf-8'),body)
        check(args.reply.read_text(encoding='utf-8'),masters)
        print('分节原文、执行词与待发区一致。' if args.director else '只核对了执行词与待发区，未比对分节原文。')
    except (OSError,ValueError) as exc:
        sys.exit(str(exc))
