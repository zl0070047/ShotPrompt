"""Per-shot checks against a separately authored brief and production plan."""
import hashlib
import json
import re
import sys
from pathlib import Path

import audience
import director

SPAN = re.compile(r'(?<![\d.])(\d+)\s*[–—~～至-]\s*(\d+)\s*(?:秒|s)(?=[，,:：、\s])')
SYMBOLS = re.compile(r'[\s，,。；;：:、！!？?]+')
ROLES = ('scene', 'ip', 'quality', 'motion', 'camera')
FIELDS = ('start', 'cause', 'response', 'end', 'camera', 'light', 'continuity')
FAST = ('distance', 'tracking', 'feedback')
from pace import slow_conflict, camera_conflict

def clean(x):
    return SYMBOLS.sub('',x)

def present(x):
    return isinstance(x,str) and bool(clean(x))

def hash_of(*items):
    return hashlib.sha256(json.dumps(items,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def timeline(text):
    if not director.line(text):
        raise ValueError('执行稿应为一条非空单行，保留各镜时间')
    m=list(SPAN.finditer(text))
    if not m:
        raise ValueError('缺少逐镜时间，例 0–4 秒，…')
    return text[:m[0].start()],[(int(x[1]),int(x[2]),text[x.end():m[i+1].start() if i+1<len(m) else None]) for i,x in enumerate(m)]

def assess(b,p,text):
    rows=director.validate(p)
    header,parts=timeline(text)
    issues=[]
    def need(ok,why):
        if not ok:
            issues.append(why)
    if b.get('schema')!='shotprompt/2.4':
        return ['缺少 2.4 独立逐镜条件，旧全片证据不能签收']
    for k in ('request','revision','format','weakest','retest'):
        need(present(b.get(k)), '缺少 '+k)
    need(type(b.get('narrative')) is bool,'须声明是否叙事')
    if 'kling' in b or re.search('kling|可灵',str(b.get('platform','')),re.I):
        import kling
        cfg=b.get('kling')
        if not isinstance(cfg,dict):
            issues.append('可灵项目缺少 kling 配置')
        else:
            need(cfg.get('revision')==b.get('revision'),'可灵版次不一致')
            need(cfg.get('seconds')==b.get('seconds'),'可灵时长不一致')
            issues.extend(kling.inspect(cfg,text)['issues'])
    case=b.get('case',{})
    for k in ('source','scope','borrow','exclude','target'):
        need(present(case.get(k)),'缺少案例 '+k)
    need(case.get('status') in ('认可','反例','演练','待验证'),'案例缺少可信范围')
    need(present(b.get('format')) and clean(b['format']) in clean(header),'画幅与委托不符')
    need(b.get('seconds')==p['seconds'] and b.get('fps')==p['fps'],'片长或帧率不符')
    need(len(rows)==len(parts)==len(b['shots']),'镜数不符，禁止合并或丢镜')
    for key in ('identity','reference','look','audio'):
        need(clean(p[key]) in clean(header),'开场总则遗漏 '+key)
    shared=b.get('shared')
    if not isinstance(shared,list) or not shared:
        issues.append('缺少全片锁定条件')
    else:
        for cue in shared:
            need(present(cue) and clean(cue) in clean(header),'总则缺锁定项 '+str(cue))
    if any(x.get('pace') in ('fast','real') for x in b['shots']):
        need(not slow_conflict(header),'总则与高速镜冲突，改在指定镜内写变速')
    for i,((start,end,_,_,s),(a,z,body),spec) in enumerate(zip(rows,parts,b['shots']),1):
        prefix=f'镜{i} {start}–{end}秒 '
        def test(ok,msg):
            need(ok,prefix+msg)
        test((a,z)==(start,end) and spec.get('end_s')==end,'时间与预设不符')
        test(not camera_conflict(header,body),'摄影矛盾：全程固定与跟移并存')
        pace=spec.get('pace')
        if 'pace' in s:
            test(s['pace']==pace,'计划改变速度意图')
        test(pace in ('fast','real','hold','slow'),'速度意图未定义')
        test(present(spec.get('intent')),'缺少观众要看见的结果')
        test(present(spec.get('risk')),'缺少易错点及复验条件')
        if pace=='slow':
            test('全程原速' not in header,'全程原速与本镜慢放冲突')
            test(present(spec.get('reason')),'慢放需授权或明确创作依据')
        if pace in ('fast','real'):
            bad=slow_conflict(body)
            test(not bad,'速度冲突 '+bad)
        if pace=='fast':
            test(len(s['actions'])>=2,'高速镜至少区分动作与反馈两个节点')
        wanted=FIELDS+(FAST if pace=='fast' else ())
        for k in wanted:
            v=spec.get(k)
            test(present(v) and clean(v) in clean(body),'本镜证据缺失 '+k+' '+str(v))
        if all(present(spec.get(k)) for k in wanted):
            test(len({clean(spec[k]) for k in ('start','cause','response','end')})==4,'不能用同一句代替起因、反应与结果')
            if pace=='fast':
                test(len({clean(spec[k]) for k in FAST})==3,'缺少独立速度证据')
        # Exact content coverage, including the actual ordered action chain.
        flat=clean(body)
        for k in ('camera','sound','bridge'):
            test(present(s.get(k)) and clean(s[k]) in flat,'导演稿丢失 '+k)
        pos=0
        for j,(_,act) in enumerate(s['actions'],1):
            t=flat.find(clean(act),pos)
            test(t>=0,f'动作{j}遗漏或倒序')
            if t>=0:
                pos=t+len(clean(act))
        if not isinstance(spec.get('avoid',[]),list):
            raise ValueError(prefix+'avoid 应是列表')
        for token in spec.get('avoid',[]):
            test(present(token) and token not in body,'出现本镜禁用描述 '+str(token))
    return issues

def reviewed(report,b,digest):
    errors=[]
    if report.get('digest')!=digest:
        errors.append('版本已变，按当前完整稿重审')
    if any(v.get('verdict') in ('退回','待核') for v in report.values() if isinstance(v,dict)):
        errors.append('存在未解决的退回或待核')
    for role in ROLES+(('audience',) if b['narrative'] else ()):
        item=report.get(role,{})
        if item.get('verdict')!='通过' or not present(item.get('evidence_note')):
            errors.append(role+' 缺结论、退回或待核')
        if item.get('method_type') not in ('独立','代审','自检'):
            errors.append(role+' 缺实际复核方式')
        if role=='audience':
            if item.get('stage')!='draft' or item.get('seconds')!=b['seconds'] or audience.check(item):
                errors.append('观众复述与五问不完整或阶段不符')
        elif role in ('motion','camera','quality'):
            notes=item.get('by_shot')
            if not isinstance(notes,list) or len(notes)!=len(b['shots']) or not all(present(v) for v in notes):
                errors.append(role+' 缺逐镜判据')
    return errors

def run(args):
    if len(args) not in (3,4):
        raise ValueError('quality.py BRIEF.json PLAN.json EXEC.txt [REVIEWS.json]')
    b,p=map(load,args[:2])
    text=Path(args[2]).read_text(encoding='utf-8').rstrip('\r\n')
    errors=assess(b,p,text)
    digest=hash_of(b,p,text)
    if errors:
        raise ValueError('\n'.join(errors))
    print('逐镜文字与计划匹配，尚非艺术或成片验收。版本',digest)
    if len(args)==4:
        review=load(args[3])
        errors=reviewed(review,b,digest)
        if errors:
            raise ValueError('\n'.join(errors))
        print('复核记录完整，实际方式请以记录为准。')
    else:
        print('未提供复核记录，待审。')

if __name__=='__main__':
    try:
        run(sys.argv[1:])
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
        sys.exit('退回 '+str(exc))
