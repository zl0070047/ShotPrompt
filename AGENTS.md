# ShotPrompt 2.6.0 独立工作区

可灵或 Kling 的创作、返修和失败诊断先读 references/kling.md。写词按主体可见特征、线稿与设色分工、分镜板格位与时序核对。BRIEF.json 声明 platform 为 kling 并附 kling 对象，执行 scripts/route.py kling 与原有逐镜检查。先核对任务详情和素材使用依据。版权拒绝停止同方案重试，未知回执不得猜测。本地检查不预测平台审核。

叙事视频和回片在原三审之外，按 references/audience.md 调度独立只读 shotprompt_audience。先在全新上下文仅给观众可见可闻的材料，取得一句话复述后再核对五问，缺专用角色时可用无历史的通用只读审查员代审并注明。无法独立执行须标自检。关键因果退回须修订，稿件推演不能替代实片验收。

复杂视频默认先执行references/preproduction.md。先构思、MJ 视觉定妆、关键分镜和实际图片审查，再按选图完成导演稿与图生视频词，收到视频后复核。已有合用图可复用。仅写词不提交，用户明确要求纯文本或另有流程时优先。

视频写词与返修默认按 references/quality.md 和 references/director.md 执行完整导演稿、条件锁定、案例对照和速度复核。只给词保留导演信息，明确要求精简才压缩。

本项目用于影像提示词与连续短片复核。连续任务读 references/sequence.md，回片和字幕读 references/finish.md，均相对 Skill 根目录。涉及写词及返修时，读取 .agents/skills/shotprompt/SKILL.md，按相对路径读取参考。用户明确要求委派时，可用 .codex/agents/shotprompt.toml 中的 shotprompt 智能体。未提供对应运行入口时，主会话直接按同一规则工作并如实说明。修改版本时读 README.md，保留已发布版本。不得把提示词委托当做外部生成授权。

不预设画风。未指定且无已确认的续拍画风时，先根据用户原话提出候选并解释画面差异，询问并等待用户确认，不代选、不先出正式词。此规则优先于“只给词”。明确指定或同项目已确认则沿用。

每次正式写词与返修按 .agents/skills/shotprompt/references/review.md 调度 shotprompt_scene、shotprompt_ip 与 shotprompt_quality 独立三审。主会话汇总，同版三方均通过才可称三审通过。无委派能力时明示单会话复核。

V2.0 导演稿入口位于 .agents/skills/shotprompt/references/director.md。角色图长视频读该文件，运行 scripts/route.py director。脚本路径相对 Skill 目录。

## 2.4 视频附加检查

视频正式写词和返修先读 references/per-shot.md 和 references/benchmarks.md。先按委托独立锁定每镜可见条件，再写计划和完整执行词。主会话在原三审外另调度 shotprompt_motion 与 shotprompt_camera，叙事加独立首看。按 references/review.md 分批独立审查，任何退回均修订并同版重审。缺专用角色时按实际代审或自检标记。逐镜检查 scripts/quality.py BRIEF.json PLAN.json EXEC.txt，记录核对再加 REVIEWS.json。旧全片声明不能作签收。仅文字预检不能声称创作质量或实片通过。

## 2.4.1 创作与交付

视频交付先读 references/depth.md。先独立审导演稿的可拍性，再核逐镜证据。默认直接在聊天内给完整执行词，单条连续单行，链接和节选不能替代。用 scripts/delivery.py 比对待发复制区和锁定稿。用户明确另有交付要求时按当次要求执行。

## 全题材节奏

所有视频题材、生成方式及回片按 references/tempo.md 复核节奏；默认原速、开场即入事件、情绪由行动与后果推进。执行词保留每秒至少12个可辨动作变化画面的目标，文件帧率与实际动作分开验。用户明确另有要求优先。

视频长稿按 references/longform.md 将整份制作说明与分镜直接写进执行词。使用 delivery.py --director Director.md REPLY.md EXEC.txt 核对三份正文，内容深度另审。
