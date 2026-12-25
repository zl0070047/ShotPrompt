"""Validate an editorial plan and compile paste-ready shots. Python 3.9+."""
import argparse
import json
import sys
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(x):
    return type(x) is int and x > 0


def line(x):
    return isinstance(x, str) and bool(x.strip()) and len(x.splitlines()) == 1 and x == x.strip()


def state_map(x):
    return isinstance(x, dict) and bool(x) and all(line(k) and line(v) for k, v in x.items())


def validate(plan):
    require(isinstance(plan, dict), "根节点须为对象")
    fps, duration = plan["fps"], plan["seconds"]
    require(number(fps) and number(duration), "帧率和总秒数须为正整数")
    require(plan["mode"] in ("character", "first", "sequence"), "未知参考模式")
    for key in ("identity", "look", "audio", "reference"):
        require(line(plan[key]), key + " 需为非空单行")
    require(state_map(plan["initial"]), "缺少初态")
    state = plan["initial"].copy()
    require("place" in state, "初态缺少 place")
    fixed = plan["fixed"]
    require(isinstance(fixed, list) and all(line(k) and k in state for k in fixed), "固定属性未初始化")
    edges = plan["links"]
    require(isinstance(edges, list) and all(isinstance(e, list) and len(e) == 2 and
            all(line(x) for x in e) for e in edges), "路径需为有向地点对")
    shots = plan["shots"]
    require(isinstance(shots, list) and shots, "镜头为空")
    cursor, rows = 0, []
    for i, s in enumerate(shots, 1):
        prefix = f"镜 {i}（{cursor}s）"
        require(isinstance(s, dict), prefix + "格式错误")
        end = s["end"]
        require(number(end) and end > cursor, prefix + "结束时间须递增")
        require(state_map(s["in"]) and state_map(s["out"]), prefix + "初末状态不完整")
        require(s["in"] == state, prefix + "首态不接上镜，检查 " +
                ", ".join(sorted(k for k in state.keys() | s["in"].keys() if state.get(k) != s["in"].get(k))))
        after = s["out"]
        require(after.keys() == state.keys(), prefix + "道具或状态字段增减，改用明确状态")
        require(all(after[k] == state[k] for k in fixed), prefix + "固定特征发生变化")
        if state["place"] != after["place"]:
            require([state["place"], after["place"]] in edges, prefix + "缺少路径或明示的跳切")
            require(line(s.get("bridge")), prefix + "缺少空间过渡证据")
        for k in ("camera", "sound", "beat", "pressure"):
            require(line(s[k]), prefix + "缺少单行 " + k)
        actions = s["actions"]
        require(isinstance(actions, list) and actions, prefix + "缺少顺序动作")
        need = 0
        for action in actions:
            require(isinstance(action, list) and len(action) == 2 and number(action[0])
                    and line(action[1]), prefix + "动作需写成 [最低帧数, 可见动作]")
            need += action[0]
        # A plan alone cannot certify artistic quality or compliance with the brief.
        from pace import slow_conflict, camera_conflict
        require(not camera_conflict(plan['look'], '。'.join([s['camera'],*[a[1] for a in actions]])),prefix+'全程固定与跟移矛盾')
        if s.get("pace") in ("fast","real") or "全程原速" in plan["look"]:
            require(not slow_conflict("，".join([s["camera"],*[a[1] for a in actions]])),prefix+"原速与慢放或静态展示冲突")
        budget = (end-cursor)*fps
        require(need <= budget, prefix + f"至少需 {need} 帧，只有 {budget} 帧")
        if "bridge" in s:
            require(line(s["bridge"]), prefix + "过渡必须单行")
        rows.append((cursor, end, need, budget, s))
        state, cursor = after, end
    require(cursor == duration, f"末镜止于 {cursor}s，目标 {duration}s")
    return rows


def render(plan, cuts=(), limit=None):
    rows = validate(plan)
    require(isinstance(cuts, (list, tuple)) and all(number(c) for c in cuts)
            and sorted(set(cuts)) == list(cuts)
            and set(cuts) <= {row[1] for row in rows[:-1]}, "切点须递增且位于片内镜尾")
    require(limit is None or number(limit), "字数上限须为正整数")
    result, start, lines = [], 0, []
    for t, end, _, _, s in rows:
        if not lines:
            entry = plan["reference"] if start == 0 else "从上一段末态继续"
            initial = "、".join(s["in"].values())
        detail = "，".join([s["camera"], *[a[1] for a in s["actions"]],
                           *([s["bridge"]] if s.get("bridge") else []), s["sound"]])
        lines.append(f"{t-start}–{end-start}秒，{detail}。")
        if end in cuts or end == plan["seconds"]:
            text = "。".join([f"{end-start}秒，{plan['fps']}fps", entry, plan["identity"],
                              plan["look"], plan["audio"], "开场状态为" + initial, "".join(lines)])
            require(limit is None or len(text) <= limit, f"{start}–{end}秒共 {len(text)} 字，超过上限，请手动精简或分段")
            result.append(text)
            start, lines = end, []
    return result


def brief(plan):
    """Human review view. All state values are declarations, not observed footage."""
    rows = validate(plan)
    modes = {"character": "角色参考", "first": "独立首帧", "sequence": "多段精控"}
    out = [f"# {plan['seconds']} 秒导演工作稿 · {modes[plan['mode']]}",
           plan["reference"], plan["identity"], plan["look"], plan["audio"],
           "## 节奏与压力", " → ".join(s["beat"] + "（" + s["pressure"] + "）" for *_, s in rows),
           "## 场景路线", " → ".join([plan["initial"]["place"]] +
           [s["out"]["place"] for *_, s in rows if s["out"]["place"] != s["in"]["place"]]),
           "## 初态", "、".join(plan["initial"].values())]
    for t, end, need, budget, s in rows:
        changes = [f"{old} → {s['out'][k]}" for k, old in s["in"].items() if s["out"][k] != old]
        out.extend([f"### {t}–{end} 秒 · {s['beat']}（预计至少 {need}/{budget} 帧）",
                    s["camera"] + "。"+ "。".join(a[1] for a in s["actions"]) + "。",
                    s.get("bridge", "") + "  " + s["sound"], "状态变化  " + "，".join(changes or ["保持"])])
    return "\n\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--brief", action="store_true", help="输出全片导演工作稿")
    output.add_argument("--render", action="store_true", help="每段输出一行候选稿")
    parser.add_argument("--cuts", type=int, nargs="+", default=[], help="全片切点，整数秒")
    parser.add_argument("--limit", type=int, help="每段字符上限")
    args = parser.parse_args()
    try:
        data = json.loads(args.plan.read_text(encoding="utf-8"))
        drafts = render(data, args.cuts, args.limit)
        if args.brief:
            print(brief(data))
        elif args.render:
            sys.stdout.write("\n".join(drafts))
        else:
            for t, end, need, budget, s in validate(data):
                print(f"{t:02}–{end:02}s  {need}/{budget}帧  {s['beat']} | {s['pressure']}")
            print("结构预检完成，须另验逐镜条件。候选稿各段字符数", *map(len, drafts), "（待复核画面、IP、质量、运动和摄影，叙事另核首看）")
    except (ValueError, KeyError, OSError, TypeError) as exc:
        sys.exit(f"计划错误：{exc}")


if __name__ == "__main__":
    main()
