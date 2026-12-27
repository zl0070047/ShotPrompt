"""ShotPrompt 2.6 offline checks. Never submits work or predicts moderation."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path


def string(x):
    return isinstance(x, str) and bool(x.strip())


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def classify(detail):
    if not string(detail):
        return '无详情', '读取对应任务详情，保留原文。'
    if re.search(r'no copyright restrictions|无版权限制|未侵犯版权|未违反社区|无敏感词', detail, re.I):
        return '待核', '存在否定表述，需核对任务原文。'
    rules = [
        (r'copyright restrictions|copyright (?:infringement|violation)|版权限制|侵犯版权|版权原因|因版权|版权拒绝',
         '版权拒绝', '停止同方案重试。核对素材使用依据，若疑似误判则附证明申请人工复核。'),
        (r'敏感词|sensitive words?|content (?:policy violation|moderation failed)|违反社区|内容未通过审核|内容违规|违规内容',
         '内容审核', '核对明确提示与创作范围。未指明具体原因时不猜触发项。'),
        (r'insufficient credits|积分不足|余额不足', '额度不足', '核对账户额度，不自动购买。'),
        (r'invalid parameter|unsupported format|exceeds? (?:the )?limit|参数错误|格式不支持|超出上限',
         '参数异常', '对照当前模型和入口的实际限制检查。'),
        (r'network error|service unavailable|timed? out|网络错误|服务不可用|超时', '技术异常', '记录时间和错误码，检查服务状态。'),
        (r'failed|失败|refunded|credits returned|已退回', '失败原因未明', '退款或失败摘要不能确定原因。查看任务详情。'),
        (r'creating\.\.\.|processing|queued|排队中|生成中|处理中', '处理中', '等待原任务，不重复提交。'),
        (r'generated successfully|generation successful|生成成功', '生成成功', '单独检查成片与动作，不推广为平台保证。')]
    for pattern, label, advice in rules:
        if re.search(pattern, detail, re.I):
            return label, advice
    return '待核', '无法从回执确定状态，需人工确认。'


def inspect(cfg, text):
    if not isinstance(cfg, dict) or not string(text):
        raise ValueError('需提供配置对象与非空执行词')
    issues = []
    def require(ok, msg):
        if not ok:
            issues.append(msg)

    def evidence(obj, fields, prefix):
        if not isinstance(obj, dict):
            issues.append(prefix+'需要对象')
            return
        for field in fields.split():
            value = obj.get(field)
            require(string(value) and value in text, prefix+'缺执行词证据 '+field)

    for key in ('model', 'entry', 'revision'):
        require(string(cfg.get(key)), '缺少 '+key)
    require(cfg.get('rights') in ('original','licensed','public_domain') and
            string(cfg.get('basis')), '素材来源或使用依据待核')
    seconds = cfg.get('seconds')
    require(number(seconds) and seconds > 0, '时长无效')
    require(len(text.splitlines()) == 1, '执行词需单行')
    subjects = cfg.get('subjects')
    if not isinstance(subjects, list) or not subjects:
        issues.append('缺少主体可见特征')
    else:
        for i, item in enumerate(subjects,1):
            evidence(item, 'appearance action position', '主体%d '%i)
    refs = cfg.get('refs')
    if not isinstance(refs,list):
        raise ValueError('refs 应为数组')
    for key, count in [('max_refs',len(refs)),('max_seconds',seconds),('max_chars',len(text))]:
        if key in cfg:
            limit = cfg[key]
            require(number(limit) and limit >= 0 and number(count) and count <= limit, key+' 超限或配置无效')
    ids = set()
    first = 0
    for i, ref in enumerate(refs,1):
        if not isinstance(ref,dict):
            raise ValueError('参考应为对象')
        label = '图%d'%i
        ids.add(i)
        require(ref.get('id') == label and re.search(label+r'(?!\d)', text), label+' 缺失或顺序错误')
        kind, role = ref.get('kind'), ref.get('role')
        require(kind in ('color','line','gray','ink','board'),label+' 类型无效')
        require(role in ('first','structure','style','identity','sequence'),label+' 用途无效')
        first += int(role == 'first')
        evidence(ref,'use',label)
        if kind in ('line','gray','ink') and cfg.get('output') == 'color':
            require(role != 'first', label+' 单色严格首帧与首帧全彩冲突')
            evidence(ref,'palette',label)
            require('首帧全彩' in text or '第一帧全彩' in text, '缺少首帧全彩说明')
        if kind == 'board':
            require(role == 'sequence', label+' 分镜板仅作顺序参考')
            evidence(ref,'single',label)
            cells = ref.get('cells')
            if not isinstance(cells,list) or len(cells)<2:
                issues.append(label+' 至少需要两格')
                continue
            last, pos, seen = -1, -1, set()
            for cell in cells:
                if not isinstance(cell,dict):
                    raise ValueError('格位需为对象')
                at, slot, cue = (cell.get(k) for k in ('at','slot','cue'))
                require(string(slot) and slot not in seen, label+' 格位重复或为空')
                if string(slot):
                    seen.add(slot)
                require(number(at) and number(seconds) and 0 <= at <= seconds and at > last, label+' 时间越界或乱序')
                if number(at):
                    last = at
                found = text.find(cue,pos+1) if string(cue) and string(slot) and slot in cue else -1
                require(found >= 0, label+' 缺少按序格位动作 '+str(slot))
                pos = max(found,pos)
        else:
            require(role != 'sequence',label+' 需提供分镜板')
    require(first <= 1, '存在多个严格首帧')
    require(cfg.get('output') in ('color','mono'), '需声明输出色彩')
    for n in set(map(int,re.findall(r'(?:图|Image)\s*(\d+)',text,re.I))) - ids:
        issues.append('无对应素材 图%d'%n)
    receipt = cfg.get('receipt')
    if receipt is None:
        status, advice = '未提交', '仅完成本地检查。'
    else:
        if not isinstance(receipt,dict):
            raise ValueError('receipt 应为对象')
        status, advice = classify(receipt.get('detail'))
        require(string(receipt.get('task')) and receipt.get('revision') == cfg.get('revision'), '回执缺任务标识或版次不符')
        require(status == '生成成功', status+'。'+advice)
    return dict(issues=issues, status=status, advice=advice,
                sha256=hashlib.sha256(text.encode()).hexdigest(), chars=len(text), refs=len(refs))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',nargs='?')
    parser.add_argument('prompt',nargs='?')
    parser.add_argument('--detail')
    args=parser.parse_args()
    if args.detail is not None:
        status, advice = classify(args.detail)
        result=dict(status=status,advice=advice)
    elif args.file and args.prompt:
        result=inspect(json.loads(Path(args.file).read_text(encoding='utf-8')),
                       Path(args.prompt).read_text(encoding='utf-8').rstrip('\r\n'))
    else:
        parser.error('KLING.json EXEC.txt 或 --detail "任务详情"')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get('issues'):
        raise SystemExit(1)


if __name__ == '__main__':
    try:
        main()
    except (ValueError,OSError,OverflowError) as exc:
        raise SystemExit('检查失败 '+str(exc))
