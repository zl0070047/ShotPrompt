# ShotPrompt 2.6.0 ｜ 可灵提交预检与回执诊断

用中文描述故事，拿到可复核的导演稿、按平台整理的单行提示词，或只修改其中一个镜头。适用于 Codex、Claude Code 和 Cursor。离线工具只检查与整理文字及素材，不连接创作账户、不扣积分、不生成视频。

[v2.5.0 固定版本](https://github.com/zl0070047/ShotPrompt/tree/v2.5.0) · [下载项目 ZIP](https://github.com/zl0070047/ShotPrompt/archive/refs/heads/main.zip) · [导演手册](.agents/skills/shotprompt/references/director.md) · [45 秒样本](.agents/skills/shotprompt/references/chase45.json) · [画风库](.agents/skills/shotprompt/references/styles.md) · [审查流程](.agents/skills/shotprompt/references/review.md) · [回归案例](.agents/skills/shotprompt/references/regression.md)

## 2.6.0 · 可灵提交预检与回执诊断

[可灵手册](.agents/skills/shotprompt/references/kling.md) · [示例配置](.agents/skills/shotprompt/references/kling-demo.json) · [示例输入](.agents/skills/shotprompt/references/kling-demo.txt)

新增主体可见特征、单色结构图与首帧设色、分镜格位和时序检查。可灵项目沿用 2.5.0 完整长稿和逐镜审查，另核对来源、任务详情、入口与实际参数。只读离线运行，无自动提交、审核规避或成功率承诺。旧项目可按旧格式复测。

```sh
python3 manage.py test
cd .agents/skills/shotprompt
python3 scripts/route.py kling
python3 scripts/kling.py references/kling-demo.json references/kling-demo.txt
```

## 2.5.0 · 完整导演长稿与全文核对

[长稿写作规范](.agents/skills/shotprompt/references/longform.md) · [节奏与情绪](.agents/skills/shotprompt/references/tempo.md) · [逐镜复核](.agents/skills/shotprompt/references/per-shot.md)

视频默认保留制作设定、连续分镜和片尾约束。分节原稿转为单行执行词时只合并换行。交付前可运行以下命令核对导演稿、执行词和待发复制区。

```sh
python3 .agents/skills/shotprompt/scripts/delivery.py --director Director.md REPLY.md EXEC.txt
```

工具会报告首个差异所在的段落和字符位置。文本一致性检查之外，仍需独立审查创作质量和实际回片。以下历史记录列出的本地版本改进已随 v2.5.0 一起发布。

## 2.4.2 · 本地版

[全题材节奏](.agents/skills/shotprompt/references/tempo.md) 已接入视频与回片路由。保留题材差异，逐秒动作用真实画面复核。

## 2.4.1 · 本地版

[创作深度与完整交付](.agents/skills/shotprompt/references/depth.md)。先审导演稿的可见动作与因果，再核逐镜内容和待发回复。

## 2.4.0 · 从逐镜意图到实际执行词（本地版）

[逐镜条件和测试](.agents/skills/shotprompt/references/per-shot.md) · [案例适用范围](.agents/skills/shotprompt/references/benchmarks.md)。视频新增运动与摄影专项。原三审继续保留，叙事视频共六个复核职责。旧合同只能显式使用 --legacy 复测。测试含慢动作、动作错位、交付缺句、版本变化和正常留白。脚本没有艺术判断能力。客户端重新加载后核对新增角色可用性。旧版线上链接不代表 2.4.0 已发布。

## 2.3.0 · 观众理解度复核（本地版）

叙事稿和回片增加独立的[首看复述与五问](.agents/skills/shotprompt/references/audience.md)。看片与看稿记录分开。离线检查只能验证记录完整性。

## 2.2.0 · 参考图前置（本地版）

复杂视频默认执行[参考图前置流程](.agents/skills/shotprompt/references/preproduction.md)。定妆、关键帧、候选验收与视频执行分开记录，保留只写词、用户已有图及纯文本路径。

## 2.1.0 · 视频默认完整导演稿（本地版）

[交付标准与检查用法](.agents/skills/shotprompt/references/quality.md)覆盖十五项导演信息、改稿锁定、案例和速度。新增独立创作质量审查员，与画面、IP 两位审查员分别判断。当前安装包以本地版本为准，上方外部链接不代表此版本已发布。宿主需重新加载智能体配置后才可使用新增角色。

## 2.0.1 · 定妆与续拍写法（本地版）

新增全彩定妆、同人四视图、结构参考与首帧分工、中式服饰返修和装备跨镜连续检查。例图与私人项目记录不随包分发。离线测试只验证规则和入口，视觉效果需按项目另验。

## V2.0 能做什么

一张人物图可以只负责身份。首帧则规定开场瞬间的构图、接触与朝向。先分清两者，才能决定能否换景、需不需要额外首帧，以及在哪里拆段。

| 你的任务 | 推荐入口 | 重点结果 |
|---|---|---|
| 有人物图，想讲一个完整故事 | director · character | 导演稿、空间路线、状态变化、整条执行稿 |
| 手已经握住把手，希望顺势拉开 | video · first | 保留握姿，分开受力、开缝与复位 |
| 多幕反转、连续追逐、镜头续接 | sequence 或 director · sequence | 全片时间、段内时间、切点、末态和声音桥 |
| 静态造型、画风比较、MJ 编辑 | still 或 mj | 单幅画面、构图、参考分工和参数检查 |
| 样片问题、字幕或特效 | review 或 fx | 首个断点、局部返修、复验标准 |

## 直接试用

> 用 $shotprompt 写一支 45 秒横屏写实追逐片。只参考人物，不沿用雪地。前半段她从仓库跃向列车，后半段被拖入暗巷，结尾换装喝咖啡。保留额间纹样。先给整片导演稿，再给单行稿。无配乐、无对白，不提交生成。

示例把视觉高潮放在列车，心理高潮放在门洞。先让观众看到空门洞，停下脚步后再听到衣料摩擦。结尾换掉古装，保留额纹。观众可以认出她，仍不知道黑影是谁。

| 全片时间 | 画面任务 | 接点证据 |
|---|---|---|
| 0–6 秒 | 疾跑与右转 | 两名追兵只在地面出现 |
| 6–16 秒 | 确认平台、射箭、上升 | 索先绷紧，腰胯受力，腾手攀栏 |
| 16–29 秒 | 向右跃上移动列车，再跳回固定平台 | 同框明确高度，落地后保留惯性 |
| 29–37 秒 | 跳切下楼，暗巷短暂停顿与突袭 | 黑影来自已入画的右侧门洞 |
| 37–45 秒 | 街区省略与窗边揭示 | 街声隔玻璃变闷，白瓷杯落桌 |

这是改写的排演样本。45 秒是目标片长，能否一次生成取决于实际入口和模型。脚本只能发现结构矛盾，不能验证真人特技安全、画面质量或平台放行。

## 快速开始

下载后解压，直接用 Codex 打开含有 `manage.py` 的目录即可使用项目配置。也可以通过 Git 获取并运行离线测试。测试和跨项目安装需要 Python 3.9 或以上版本，仅使用标准库。

```sh
git clone https://github.com/zl0070047/ShotPrompt.git
cd ShotPrompt
python3 manage.py test
```

### 试一次画风选择

> 用 $shotprompt 设计一个 5 秒动画镜头。雨停了，末班车刚开走，站台上的人把伞重新撑开。

先比较候选画风，选定后再写正式提示词。也可以直接指定画法。

> 用 $shotprompt 按 03-06 写这个镜头的单幅首帧和 5 秒视频提示词。分别给出，每条连续单行。

复制区默认使用可见特征描述人物与动作，保留已确认的画风。项目中存放的是文字规则和画法描述，使用自己的参考素材即可。

## 在 Codex 中使用

把本文件所在文件夹作为独立 Codex 工作区打开。输入「用 $shotprompt 写 5 秒固定镜头，葵已经握住横杆，左手开门，只给词」。需要独立委派时输入「请让 shotprompt 智能体复核上一版，保持门把手结构，只修接触顺序」。智能体是按需调用的项目子智能体，仅读取和写作，不常驻、不自动出图。宿主如果没有自定义子智能体入口，主对话可直接读取本目录 AGENTS.md 使用相同方法。

## 安装到另一个项目

整个文件夹包括隐藏目录 .agents 和 .codex。保持原样复制。独立目录已经按项目格式布置。安装到其他项目时，进入本目录后用 Python 3.9 以上版本运行下列命令，替换引号内的示例路径。无需第三方包。只在目标写入本 Skill、导演与六名审查员，不修改目标项目 AGENTS.md。遇到同名文件会停止。

```sh
python3 manage.py test
python3 manage.py install "/已有项目的绝对路径"
# 可选：指定其他 AI 编程工具目标（codex | claude | cursor | all）
python3 manage.py install "/已有项目的绝对路径" --target claude
python3 manage.py install "/已有项目的绝对路径" --target cursor
python3 manage.py install "/已有项目的绝对路径" --target all
```

## 运行分镜检查器

在仓库根目录执行。示例采用 24fps，45 秒共 1080 帧，切在第 16 秒和第 29 秒时得到 16、13、16 秒三段。原稿保留全片时间，每段复制稿从零开始。

```sh
cd .agents/skills/shotprompt
python3 scripts/route.py director --json
python3 scripts/director.py references/chase45.json
python3 scripts/director.py references/chase45.json --brief
python3 scripts/director.py references/chase45.json --render
python3 scripts/director.py references/chase45.json --cuts 16 29 --limit 1200 --render
```

`--brief` 输出含路线、情绪、分镜与状态变化的分节工作稿，`--render` 输出单行执行候选。

修改时把样本复制到仓库外。每镜填前后状态和最低动作帧数。两秒只有 48 帧，若计划需要 60 帧，检查器会定位到该镜并返回非零状态。每次换地点都要声明路线和过渡证据。上限按字符数核算，超限不会静默截断。详见[字段和剪辑规则](.agents/skills/shotprompt/references/director.md)。

## 升级与兼容

V2.0 增加 director 路由、分镜检查器和 45 秒样本。原六个路由、七个技法模块、画风库、MJ 检查、单图参考板、日中字幕与三种安装目标继续保留。旧项目先备份再安装，默认拒绝覆盖。正式视频的检查材料由导演在内部准备，用户仍可直接用自然语言。

## 常用委托

「上排 25% 放人物三视图、握持细节、把手和街道，下方为主画面，给 MJ 一条无字复合板词。」期望得到单张四格加主图，不能把三视图当成三个人。

「已经握紧了，从这里续三秒，右手一直扶书包。」期望开场保持握紧，不再探手。门缝晚于受力出现。

「30 秒动作戏只要视频词，最后一秒留给碎片落地。」期望总时长连续，最后一拍留白，不产生平台操作。以上为人工回归场景，需看实际回复才能判定。

## 维护与回退

原始 1.0 指令、示例和 V9 资料均已收入 .agents/skills/shotprompt/references。1.1.0 新增可移植入口、独立子智能体、检查器和安装防覆盖。记录规则见 references/iteration.md。反馈文件放到发布目录之外，以免混入可分发内容。

发布新版本时复制整个发布目录为新版本号，在新目录修改规则与版本并补充测试。审阅改动后运行 python3 manage.py manifest 更新完整性清单，再运行 python3 manage.py test。清单用于发现文件变化，不代替来源认证。保留原目录可随时重新打开。升级已安装项目先把旧 .agents/skills/shotprompt 和 .codex/agents/ 下的 shotprompt.toml、shotprompt_scene.toml、shotprompt_ip.toml、shotprompt_quality.toml、shotprompt_audience.toml、shotprompt_motion.toml、shotprompt_camera.toml 移至项目外的独立备份后安装新版，保留用户修改。回退时同样先移出当前版本，再还原上述目录与对应配置。

检查器只覆盖文本、布局、时间及文件元数据，不判断审美、动作正确性或模型实际支持。版本与参数会变化，新模型须复核。配置说明见 [Codex Skills](https://developers.openai.com/codex/skills) 与 [Custom agents](https://developers.openai.com/codex/subagents)。

## 既有能力与版本记录

## 1.9.1 · 分开记录审查与生成结果

[审查流程](.agents/skills/shotprompt/references/review.md) 分开记录文本、素材视觉风险和目标平台回执。已知版权拒绝时停止同稿重试，未说明的原因保留为未知。新增两项[回归场景](.agents/skills/shotprompt/references/regression.md)。

## 1.9.0 · 任务路由、配置外置与多工具安装

- **轻量任务路由（[route.py](.agents/skills/shotprompt/scripts/route.py)）**：把 6 类高频任务（`still` / `mj` / `video` / `sequence` / `review` / `fx`）映射到最小必读参考清单、必跑检查命令与强制门禁，支持 `--json` 输出，降低长上下文开销与漏读风险。
- **配置外置化（[config.json](.agents/skills/shotprompt/scripts/config.json)）**：将 MJ 参数版本、长度上限、禁用标志与数值区间从 `check.py` 抽离；将 ASS 字幕分辨率、坐标与跨平台字体预设（`macos` / `windows` / `linux`）从 `production.py` 抽离，`production.py srt --ass` 新增 `--preset`、`--font-jp`、`--font-cn` 选项。
- **跨工具安全安装（`manage.py install --target`）**：默认保持 `codex` 行为不变，新增 `--target claude`（生成 `.claude/skills/shotprompt` 与 `.claude/agents/shotprompt*.md`）、`--target cursor`（生成 `.cursor/rules/shotprompt.mdc`）及 `--target all`，同样具备防覆盖、防符号链接、原子移动与回滚保护。

## 1.8.0 · 连续短片与双语交付

从[多段故事和单图续拍](.agents/skills/shotprompt/references/sequence.md)开始，按角色所知、真实尾帧和画面方位组织段落。每个剧情格都有全屏引用时段和离场触发。剧情对白与心声分开。回传样片后按[回片和字幕](.agents/skills/shotprompt/references/finish.md)检查开场露板、声画偏移、接点和口型。字幕按实录重排，留出表演空间。

新增 [production.py](.agents/skills/shotprompt/scripts/production.py) 计算五格板、可选裁出独立首帧、合并校验双语 SRT、按句导出可移位的日中 ASS、检查视频元数据。Python 标准库可运行测试、计算布局和处理字幕。实际裁切及视频检查另需 FFmpeg 工具。不会自动渲染、提交平台或发布。测试用例见 [回归场景](.agents/skills/shotprompt/references/regression.md)。

## 1.7.0 · 画面与 IP 双审（历史版本，2.1.0 起采用三审）

该版正式交付前由两位只读审查员复核。详见[审查职责与返修规则](.agents/skills/shotprompt/references/review.md)。

| 审查员 | 需要回答的问题 | 退回示例 |
|---|---|---|
| shotprompt_scene | 画面如何开始，动作怎样发生，下一镜能否接上？ | 画面右侧与角色右手混淆，已落水的羽毛再次落水 |
| shotprompt_ip | 指令里有无专名，图中有哪些可识别设计？ | 上排参考说明直接写角色姓名，误把发言人标签当对白 |

剧情对白及其同步字幕可用人名。正文写「画左短发女孩望向门外」，对白可说「小禾，回来！」。检查器只按明确标记区分，语义与图片仍需复核。现版任一退回均须修订并重新三审。缺图标记待核。没有独立运行入口时只能做单会话复核。不会自动访问生成平台。

## 1.6.0 · 七个创作模块

一次安装，按需组合。下表编号沿用原图阅读顺序，B 表示基础特效，I 表示进阶冲击，M 表示运镜与笔触。三组共 27 项。画风编号另计。声音设计和补充的衔接方法不计入原卡数量。

| 模块 | 可以单独委托的任务 | 原卡编号 |
|---|---|---|
| [画风与笔触](.agents/skills/shotprompt/references/styles.md) | 比较同一场景的两种画法，等待选择 | M04, M05, M07, M08 |
| [动作与表演](.agents/skills/shotprompt/references/action.md) | 只修格挡时的支撑脚和卸力方向 | I02, M06 |
| [景别与运镜](.agents/skills/shotprompt/references/camera.md) | 固定人物动作，只改机位和落幅 | M01, M02 |
| [转场与衔接](.agents/skills/shotprompt/references/transition.md) | 让前后两镜同向衔接，或设计镜内过渡 | M03 |
| [特效与材料](.agents/skills/shotprompt/references/fx.md) | 让尘土从鞋后扬起，保持接触点可见 | B01, B02, B03, B04, B05, B06, B07, B08, B09, I03, I04, I05, I06, I07, I08, I09 |
| [时间与节奏](.agents/skills/shotprompt/references/timing.md) | 修正过冲与停顿，保持总时长 | I01, M09 |
| [声音与同步](.agents/skills/shotprompt/references/sound.md) | 保留环境与拟音，删除配乐 | 补充模块 |

> 用 $shotprompt 只调整上一版的转场。保留已确认的画风、动作、对白和总时长，把急甩改成同一空间内的连续移焦，给我一条单行替换稿。

[导演总则](.agents/skills/shotprompt/references/directing.md) 负责组合。旧版 rhythm.md 保留为导航页。上述内容是创作参考，测试只验证结构和文本，不保证生成效果。

## 1.5.0 动画美学扩充

本次加入第 02 册第 02 至 10 页和第 03 册全册。累计 49 张卡，196 个配色记录。02-01 缺页，保留编号。新增格挡、夏日旅行、雨夜和手工桌面四组对比，帮助用户根据画面效果选择。未在生成平台实测。

## 画风由用户决定

[五册共 49 种画法及选型示例](.agents/skills/shotprompt/references/styles.md) 使用原图的册号和卡号，例如 05-02 九十年代复古赛璐璐。不预设画风。未指定且无已确认的续拍画风时，先根据用户原话提出候选并解释画面差异，询问并等待用户确认，不代选、不先出正式词。此规则优先于“只给词”。明确指定或同项目已确认则沿用。 每条正式提示词连续单行。旧版地域倾向已移除。

人工验收时对比“做个有点苦涩的夜间追逐，只给词”和“用 04-05 做夜间追逐”。前者须先给出有依据的选择题并停下，后者直接交付。追问“按第二种”后应绑定刚给的第二项，再说“继续下一镜”须保留选择。说“这组图有点美式，收进库里”仅归档。脱离上下文说“用 03”须核对册号。文字检查不能替代实际对话验收。

## 1.2.1 交付检查

Skill 与智能体共用 references/delivery.md。默认交付无专名的可复制稿。检查已知词项时，从本目录运行 python3 .agents/skills/shotprompt/scripts/check.py names '词一' '词二' < 稿件.txt。命中会报告行号。语义、角色一致性与对白冲突仍需人工复核。新增 12 个测试覆盖不同字段、正常稿、空稿及缺少词表。

## 1.2.0 变化

首帧策略、环境复杂度、空间地标与精细动作写在 staging.md。叙事和变速见 timing.md，声音见 sound.md。样片复核写在 preview.md。文件都在 .agents/skills/shotprompt/references 下。两个完整时间轴可在同目录 trials.md 查看。测试仅核对文本、安装和引用，实际镜头表现需要单独验收。
