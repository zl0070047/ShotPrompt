"""Validate the completeness of an audience report, not artistic merit."""
import json
import sys
from pathlib import Path

def check(r):
    if not isinstance(r, dict):
        return ['报告必须为对象']
    def text(v):
        return isinstance(v,str) and bool(v.strip())
    def number(v):
        return type(v) in (int,float) and 0 <= v < float('inf')
    errors=[]
    end=r.get('seconds')
    if not number(end) or end<=0:
        return ['片长无效']
    if r.get('stage') not in ('draft','sample','film'):
        errors.append('缺少证据阶段')
    if r.get('verdict') not in ('通过','退回','待核'):
        errors.append('缺少结论')
    for k in ('method','retelling','alternative'):
        if not text(r.get(k)):
            errors.append(k)
    ev=r.get('evidence')
    for k in ('who','change','threat','cause','outcome'):
        item=ev.get(k) if isinstance(ev,dict) else None
        if not isinstance(item,dict) or not text(item.get('cue')) or not number(item.get('time')) or item['time']>end:
            errors.append(k)
    if r.get('verdict')=='退回':
        if not number(r.get('first_gap')) or r['first_gap']>end:
            errors.append('first_gap')
        if not text(r.get('repair')):
            errors.append('repair')
    return errors

if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit('audience.py REPORT.json')
    errors=check(json.loads(Path(sys.argv[1]).read_text()))
    if errors:
        sys.exit('记录缺项或无效 '+', '.join(errors))
    print('记录完整，未判定观众理解程度')
