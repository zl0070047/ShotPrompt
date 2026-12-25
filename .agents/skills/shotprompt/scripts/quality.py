"""Check a director's declared constraints against the actual execution copy."""
import json
import sys
from pathlib import Path

def legacy_check(c, text):
    issues = []
    def valid(value):
        return isinstance(value, str) and bool(value.strip())
    def group(key):
        value = c.get(key)
        if not isinstance(value, dict):
            issues.append('缺少对象 '+key)
            return {}
        return value
    if not isinstance(c, dict) or not valid(text):
        return ['需要检查表和非空执行稿']
    for key in ('baseline','change','speed'):
        if not valid(c.get(key)):
            issues.append('缺少 '+key)
    for key, fields in [('case', ('source','borrow','exclude','result')),
                        ('review', ('weakest','retest'))]:
        block = group(key)
        for field in fields:
            if not valid(block.get(field)):
                issues.append('缺少 '+key+'.'+field)
    locks = group('locks')
    if not locks:
        issues.append('缺少锁定条件')
    for label, choices in locks.items():
        if not (valid(label) and isinstance(choices, list) and choices and
                all(map(valid,choices)) and any(s in text for s in choices)):
            issues.append('未找到锁定证据 '+label)
    avoid = c.get('avoid')
    if not isinstance(avoid,list) or not all(map(valid,avoid)):
        issues.append('冲突词清单无效')
    else:
        issues.extend('命中冲突 '+v for v in avoid if v in text)
    evidence, omitted = group('evidence'), group('omitted')
    ids = {f'{i:02}' for i in range(1,15)}
    if (set(evidence)|set(omitted))-ids or set(evidence)&set(omitted):
        issues.append('项目编号越界或重复')
    for k in sorted(ids):
        if k in omitted:
            if k in {'01','02','03','05','06','09','10','12','13','14'} or not valid(omitted[k]):
                issues.append('不能省略 '+k)
        elif not valid(evidence.get(k)) or evidence[k] not in text:
            issues.append('导演证据缺失 '+k)
    return issues

def check(c, text, plan=None):
    if plan is None:
        return ['旧全片证据仅作历史复测，正式稿须提供独立逐镜条件和导演计划']
    from shot_audit import assess
    return assess(c, plan, text)

if __name__ == '__main__':
    import shot_audit
    try:
        if sys.argv[1:2]==['--legacy'] and len(sys.argv)==4:
            issues=legacy_check(shot_audit.load(sys.argv[2]),Path(sys.argv[3]).read_text())
            if issues:
                sys.exit(chr(10).join(issues))
            print('历史声明匹配，不能用作新版签收')
        else:
            shot_audit.run(sys.argv[1:])
    except (ValueError,OSError,KeyError,TypeError,AttributeError) as exc:
        sys.exit('退回 '+str(exc))
