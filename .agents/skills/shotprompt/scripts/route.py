"""Minimal reference-loading router for ShotPrompt tasks. Python 3.9+, stdlib only."""
import argparse, json, sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent

ROUTES = {
    "still": {
        "label": "静图定妆 / 设定板 / 独立首帧",
        "required_refs": [
            "references/directing.md",
            "references/styles.md",
            "references/staging.md",
            "references/delivery.md",
            "references/review.md",
        ],
        "optional_refs": ["references/mj-v9.md", "references/examples.md"],
        "checks": ["check.py line", "check.py names <词项...>"],
        "gates": ["画风确认优先于只给词", "纯静图不输出声音与时间", "正式交付须双审（shotprompt_scene + shotprompt_ip）"],
    },
    "mj": {
        "label": "Midjourney V9 静图生成与局部编辑",
        "required_refs": [
            "references/directing.md",
            "references/styles.md",
            "references/staging.md",
            "references/mj-v9.md",
            "references/delivery.md",
            "references/review.md",
        ],
        "optional_refs": ["references/examples.md"],
        "checks": ["check.py mj", "check.py line", "check.py names <词项...>"],
        "gates": ["画风确认优先于只给词", "禁止混入 V9 不兼容参数", "正式交付须双审（shotprompt_scene + shotprompt_ip）"],
    },
    "video": {
        "label": "单镜视频 / 首帧续动",
        "required_refs": [
            "references/directing.md",
            "references/styles.md",
            "references/staging.md",
            "references/action.md",
            "references/camera.md",
            "references/timing.md",
            "references/delivery.md",
            "references/review.md",
        ],
        "optional_refs": ["references/sound.md", "references/fx.md", "references/transition.md"],
        "checks": ["check.py line", "check.py time <秒数>", "check.py speech <人名...> -- <禁词...>"],
        "gates": ["画风确认优先于只给词", "按起始局面-动作因果-结束证据写", "正式交付须双审（shotprompt_scene + shotprompt_ip）"],
    },
    "sequence": {
        "label": "多段连续短片 / 反转叙事 / 单图复合板续拍",
        "required_refs": [
            "references/directing.md",
            "references/styles.md",
            "references/sequence.md",
            "references/transition.md",
            "references/timing.md",
            "references/sound.md",
            "references/delivery.md",
            "references/review.md",
        ],
        "optional_refs": ["references/staging.md", "references/action.md", "references/camera.md", "references/fx.md", "references/trials.md"],
        "checks": ["check.py line", "check.py time <秒数>", "check.py speech <人名...> -- <禁词...>", "production.py board <W> <H>"],
        "gates": ["先倒排观众所知与可见证据", "区分设定格与演出格", "剧情对白与心声分开", "正式交付须双审"],
    },
    "review": {
        "label": "样片回片复核 / 双语字幕校准 / 成片校验",
        "required_refs": [
            "references/preview.md",
            "references/finish.md",
            "references/sound.md",
            "references/review.md",
        ],
        "optional_refs": ["references/sequence.md", "references/iteration.md"],
        "checks": ["production.py srt <秒数> <OFFSET=FILE...>", "production.py video <文件> <秒数> <FPS>"],
        "gates": ["先听后看，不凭文本推定成片通过", "只要词时不执行媒体操作", "仅在用户明确要求时运行 production.py"],
    },
    "fx": {
        "label": "局部返修（只改动作 / 运镜 / 转场 / 特效 / 声音之一）",
        "required_refs": [
            "references/directing.md",
            "references/delivery.md",
            "references/review.md",
        ],
        "optional_refs": [
            "references/styles.md",
            "references/action.md",
            "references/camera.md",
            "references/transition.md",
            "references/fx.md",
            "references/timing.md",
            "references/sound.md",
        ],
        "checks": ["check.py line", "check.py names <词项...>"],
        "gates": ["只改目标一项，锁定其余已确认条件", "每条替换稿须为完整可复制单行", "修订后双方重新双审"],
    },
}


ROUTES["director"] = {
    "label": "一图长视频 / 跨场调度 / 完整导演稿",
    "required_refs": [*ROUTES["sequence"]["required_refs"], "references/director.md",
                      "references/action.md", "references/camera.md", "references/staging.md"],
    "optional_refs": ["references/chase45.json", "references/fx.md", "references/finish.md"],
    "checks": ["director.py PLAN.json", *ROUTES["sequence"]["checks"]],
    "gates": ["画风未确认时先询问", *ROUTES["sequence"]["gates"], "确认参考用途、路线、状态、帧预算和平台限制"],
}
for key in ("video", "sequence", "review"):
    ROUTES[key]["optional_refs"].append("references/director.md")


def resolve(task: str):
    if task not in ROUTES:
        raise ValueError(f"未知任务类型: {task}，可选: {', '.join(ROUTES)}")
    item = dict(ROUTES[task])
    missing = [
        ref
        for ref in [*item["required_refs"], *item["optional_refs"]]
        if not (SKILL_ROOT / ref).is_file()
    ]
    if missing:
        raise FileNotFoundError(f"路由指向缺失文件: {', '.join(missing)}")
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=[*ROUTES.keys(), "list"], help="任务类型，或 list 查看全部")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    args = parser.parse_args()
    if args.task == "list":
        summary = {k: v["label"] for k, v in ROUTES.items()}
        if args.json:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            for k, label in summary.items():
                print(f"{k:10s} {label}")
        return
    data = resolve(args.task)
    if args.json:
        print(json.dumps({"task": args.task, **data}, ensure_ascii=False, indent=2))
    else:
        print(f"[{args.task}] {data['label']}")
        print("必读:", ", ".join(data["required_refs"]))
        print("按需:", ", ".join(data["optional_refs"]))
        print("检查:", " | ".join(data["checks"]))
        print("门禁:", "；".join(data["gates"]))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError) as exc:
        sys.exit(str(exc))
