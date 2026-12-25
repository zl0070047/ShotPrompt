"""Recover a copy with pure deletions from a separately retained master."""
import sys
from pathlib import Path
from shot_audit import load, assess, hash_of

def recover(brief,plan,master,copy,out):
    b,p=load(brief),load(plan)
    original=Path(master).read_text(encoding='utf8').rstrip('\r\n')
    damaged=Path(copy).read_text(encoding='utf8').rstrip('\r\n')
    errors=assess(b,p,original)
    if errors:
        raise ValueError('底稿未过逐镜预检：'+'、'.join(errors))
    if damaged==original:
        raise ValueError('副本与底稿相同，无需恢复')
    chars=iter(original)
    if not damaged.strip() or not all(c in chars for c in damaged):
        raise ValueError('有新增、改写或顺序变化，请导演复核差异，保留双方原件')
    with Path(out).open('x',encoding='utf8') as f:
        f.write(original)
    return hash_of(b,p,original)

if __name__=='__main__':
    if len(sys.argv)!=6:
        sys.exit('recover.py BRIEF.json PLAN.json MASTER.txt COPY.txt NEW.txt')
    try:
        print('仅补回复制缺失，另存候选，核对摘要与原审查范围',recover(*sys.argv[1:]))
    except (ValueError,OSError,KeyError,TypeError,AttributeError) as exc:
        sys.exit(str(exc))
