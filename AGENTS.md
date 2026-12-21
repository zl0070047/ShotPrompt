# ShotPrompt 独立工作区

本项目用于影像提示词与连续短片复核。连续任务读 references/sequence.md，回片和字幕读 references/finish.md，均相对 Skill 根目录。涉及写词及返修时，读取 .agents/skills/shotprompt/SKILL.md，按相对路径读取参考。用户明确要求委派时，可用 .codex/agents/shotprompt.toml 中的 shotprompt 智能体。未提供对应运行入口时，主会话直接按同一规则工作并如实说明。修改版本时读 README.md，保留已发布版本。不得把提示词委托当做外部生成授权。

不预设画风。未指定且无已确认的续拍画风时，先根据用户原话提出候选并解释画面差异，询问并等待用户确认，不代选、不先出正式词。此规则优先于“只给词”。明确指定或同项目已确认则沿用。

每次正式写词与返修按 .agents/skills/shotprompt/references/review.md 调度 shotprompt_scene 与 shotprompt_ip 独立双审。主会话汇总，同版双通过才可称双审通过。无委派能力时明示单会话复核。

V2.0 导演稿入口位于 .agents/skills/shotprompt/references/director.md。角色图长视频读该文件，运行 scripts/route.py director。脚本路径相对 Skill 目录。
