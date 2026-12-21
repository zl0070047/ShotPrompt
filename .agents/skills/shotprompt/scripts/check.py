"""Check one MJ prompt or continuous, non-overlapping shot intervals on stdin."""
import json, re, sys
from decimal import Decimal
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().with_name('config.json')

def load_mj_config():
    return json.loads(CONFIG_PATH.read_text(encoding='utf-8'))['mj']

def time_check(body, duration):
    end = Decimal(0)
    rows = 0
    for line in body.splitlines():
        if not line.strip():
            continue
        m = re.match(r'^\s*(\d+(?:\.\d+)?)\s*[-–—~至]\s*(\d+(?:\.\d+)?)\s*(?:秒|s|$)', line)
        if not m:
            raise ValueError('每行先写起止秒数，例如 0–2 秒')
        a,b = map(Decimal,m.groups())
        if a != end or a >= b:
            raise ValueError('区间重复、漏时或倒置 '+line)
        rows += 1
        end = b
    if not rows or end != Decimal(duration):
        raise ValueError('时长不匹配')
    return f'{rows} 段，连续覆盖 {end} 秒'

def line_check(body):
    if not body.strip() or re.search(r'[\r\n\v\f\x1c-\x1e\x85\u2028\u2029]',body):
        raise ValueError('每条提示词须为非空单行，不含行尾符')
    return '单行通过'

def mj_check(body):
    cfg = load_mj_config()
    line_check(body.removesuffix('\n'))
    body = body.strip()
    if not body or len(body)>cfg['max_length'] or '::' in body:
        raise ValueError('检查正文、长度或旧版权重')
    forbidden = '|'.join(re.escape(flag) for flag in cfg['forbidden_flags'])
    if forbidden and re.search(r'(?i)(?:^|\s)--(?:' + forbidden + r')(?=\s|$)',body):
        raise ValueError(f"检测到 V{cfg['default_version']} 不兼容参数")
    for key,(lo,hi) in cfg['numeric_ranges'].items():
        for m in re.finditer(r'(?:^|\s)--'+re.escape(key)+r'(?=\s|$)(?:\s+(\S+))?',body):
            v = Decimal(m.group(1) or 'NaN')
            if not v.is_finite() or not Decimal(str(lo))<=v<=Decimal(str(hi)):
                raise ValueError('参数值有误 '+key)
    return f"V{cfg['default_version']} 基础检查通过，字符数 {len(body)}"

def name_check(body,terms):
    import unicodedata
    def normalize(t):
        return unicodedata.normalize('NFKC',t).casefold().strip()
    if not body.strip() or not terms or any(not normalize(t) for t in terms):
        raise ValueError('须提供完整稿和非空词项')
    terms=list(dict.fromkeys(terms))
    hits=[]
    for i,line in enumerate(body.splitlines(),1):
        text=normalize(line)
        for word in terms:
            if normalize(word) in text:
                hits.append(f'行 {i} 命中 {word}')
    if hits:
        raise ValueError(chr(10).join(hits))
    return f'未命中给定的 {len(terms)} 个词项，仍需人工复核'

def speech_check(body, args):
    if args.count('--') != 1 or len(args)<2 or not body.strip():
        raise ValueError('speech 人名 ... -- 其他词项 ... 需要非空稿件和词表')
    pos=args.index('--')
    people, other=args[:pos],args[pos+1:]
    # Only mark confirmed spoken text and paired translations in the audit copy.
    outside=re.sub(r'(?:对白|同步字幕)「[^「」\r\n]+」','□',body)
    issues=[]
    for text,terms in ((outside,people),(body,other)):
        if terms:
            try: name_check(text,terms)
            except ValueError as err: issues.append(str(err))
    if issues: raise ValueError(chr(10).join(issues))
    return '未发现越界词项，仍需核对发声、字幕及图像'

if __name__=='__main__':
    try:
        s=sys.stdin.read()
        if sys.argv[1:2]==['names']:
            print(name_check(s,sys.argv[2:]))
        elif sys.argv[1:2]==['speech']:
            print(speech_check(s,sys.argv[2:]))
        elif sys.argv[1:]==['line']:
            print(line_check(s))
        elif sys.argv[1:]==['mj']:
            print(mj_check(s))
        elif len(sys.argv)==3 and sys.argv[1]=='time':
            print(time_check(s,sys.argv[2]))
        else:
            raise ValueError('usage: check.py line | check.py mj | check.py time SECONDS | check.py names TERM ... | check.py speech NAME ... -- TERM ...')
    except (ValueError,ArithmeticError) as err:
        sys.exit(str(err))
