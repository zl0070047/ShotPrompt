# ShotPrompt 1.3.0 ｜ 影像提示词导演

把本文件所在文件夹作为独立 Codex 工作区打开。输入「用 $shotprompt 写 5 秒固定镜头，葵已经握住横杆，左手开门，只给词」。需要独立委派时输入「请让 shotprompt 智能体复核上一版，保持门把手结构，只修接触顺序」。智能体是按需调用的项目子智能体，仅读取和写作，不常驻、不自动出图。宿主如果没有自定义子智能体入口，主对话可直接读取本目录 AGENTS.md 使用相同方法。

## 1.3.0 动画美学与单行交付

[十种画法与同场景对照](.agents/skills/shotprompt/references/styles.md) 按原卡顺序编号。新动画偏美式。可以直接说「按 01 写骑手追逐，借 10 的留白」「切到 03，只改画法」「保持上一镜，继续五秒」。已确认风格优先。每条提示词可独立复制，区间写在同一行。样例仅供文本对比，未实拍。

## 1.2.1 交付检查

Skill 与智能体共用 references/delivery.md。默认交付无专名的可复制稿。检查已知词项时，从本目录运行 python3 .agents/skills/shotprompt/scripts/check.py names '词一' '词二' < 稿件.txt。命中会报告行号。语义、角色一致性与对白冲突仍需人工复核。新增 12 个测试覆盖不同字段、正常稿、空稿及缺少词表。

## 1.2.0 变化

首帧策略、环境复杂度、空间地标与精细动作写在 staging.md。叙事、变速与声音写在 rhythm.md。样片复核写在 preview.md。文件都在 .agents/skills/shotprompt/references 下。两个完整时间轴可在同目录 trials.md 查看。测试仅核对文本、安装和引用，实际镜头表现需要单独验收。

## 安装到另一个项目

整个文件夹包括隐藏目录 .agents 和 .codex。保持原样复制。独立目录已经按项目格式布置。安装到其他项目时，进入本目录后用 Python 3.9 以上版本运行下列命令，替换引号内的示例路径。无需第三方包。只在目标写入本 Skill 与本智能体，不修改目标项目 AGENTS.md。遇到同名文件会停止。

```sh
python3 manage.py test
python3 manage.py install "/已有项目的绝对路径"
```

## 常用委托

「上排 25% 放人物三视图、握持细节、把手和街道，下方为主画面，给 MJ 一条无字复合板词。」期望得到单张四格加主图，不能把三视图当成三个人。

「已经握紧了，从这里续三秒，右手一直扶书包。」期望开场保持握紧，不再探手。门缝晚于受力出现。

「30 秒动作戏只要视频词，最后一秒留给碎片落地。」期望总时长连续，最后一拍留白，不产生平台操作。以上为人工回归场景，需看实际回复才能判定。

## 维护与回退

原始 1.0 指令、示例和 V9 资料均已收入 .agents/skills/shotprompt/references。1.1.0 新增可移植入口、独立子智能体、检查器和安装防覆盖。记录规则见 references/iteration.md。反馈文件放到发布目录之外，以免混入可分发内容。

发布新版本时复制整个发布目录为新版本号，在新目录修改规则与版本并补充测试。审阅改动后运行 python3 manage.py manifest 更新完整性清单，再运行 python3 manage.py test。清单用于发现文件变化，不代替来源认证。保留原目录可随时重新打开。升级已安装项目先把旧 .agents/skills/shotprompt 和 .codex/agents/shotprompt.toml 移至项目外的独立备份后安装新版，保留用户修改。回退时同样先移出当前版本，再还原那两个路径。

检查器只覆盖基础语法与时间区间，不判断审美、动作正确性或模型实际支持。版本与参数会变化，新模型须复核。配置说明见 [Codex Skills](https://developers.openai.com/codex/skills) 与 [Custom agents](https://developers.openai.com/codex/subagents)。
