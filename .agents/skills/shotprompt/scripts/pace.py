"""Explicit speed contradictions only. Human review remains required."""
import re

SLOW = re.compile(r'慢动作|慢镜头|慢放|升格|慢速播放|静止展示|静态展示|全程静止|slow[ -]?mo(?:tion)?\b', re.I)
NEG = re.compile(r'(?:禁止|严禁|不许|不用|不使用|不要|避免|杜绝|拒绝|取消|无|禁用|不|no |without )\s*(?:任何|全程|使用)?\s*$',re.I)

def slow_conflict(text):
    """Flag positive instructions, exempt explicit negative lists and speech."""
    for clause in re.split(r'[，。；！？,;!?.\n]',re.sub('「[^」]*」','',text)):
        for match in SLOW.finditer(clause):
            earlier = clause[:match.start()]
            if NEG.search(earlier):
                continue
            if re.match(r'^\s*(?:禁止|严禁|不用|避免|无|禁用|不要|no |without )', earlier, re.I) and not re.search(r'但|然后|改为|随后|转为|再用',earlier):
                continue
            return match.group()
    return ''


FIXED = re.compile(r'(?:全程|始终|全片|从头到尾)(?:保持|使用|采用)?(?:固定机位|固定镜头|锁死机位|静机|机位不动|摄影机不动|镜头不动)')
MOVING = re.compile(r'追拍|跟拍|跟移|平移|横移|追平|推轨|移轨|环绕拍摄|轨道推进|摄影机(?:后撤|前移|沿|跟|急追)|镜头落后')

def positive(rx,text):
    for clause in re.split(r'[，。；！？,;!?.\n]',re.sub('「[^」]*」','',text)):
        for m in rx.finditer(clause):
            if not NEG.search(clause[:m.start()]) and not clause[:m.start()].endswith(('取消','无需','并非')):
                return True
    return False

def camera_conflict(header,body):
    return positive(FIXED,header+'。'+body) and positive(MOVING,body)
