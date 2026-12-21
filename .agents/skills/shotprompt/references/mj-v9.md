# ShotPrompt ｜ Midjourney V9 写作与返修指南

2026-12-19 核对。适用于 V9 静图、定妆、产品交互及视频首帧。下文区分官方能力和本项目建议。示例为待试生成的原创新稿，未跑图。

## 调用约定

收到 MJ、Midjourney 或 V9 生图任务，先确认这次要找画风、确定构图、复用角色还是只修局部。用户已有明确目标就直接写。普通任务只交一条能粘贴的完整提示词。有图片时在复制框外注明附件顺序和入口。用户要求对照才输出多版。语言服从用户，默认给英文生成词配一句中文使用说明，英文是工作习惯，未证实优于中文。用户指定旧版本时按指定版本另核参数。不要在静图段塞入运镜时间轴、拟音或下一拍的动作。

## 同一场景，按目的选择写法

**找感觉时，故意留白。** 写一个有辨识度的主体、一处光线变化和一种媒介。让模型探索街道、云层和构图。以下适合选美术方向，不承担握姿验收。

```text
A schoolgirl with a lavender backpack beside a pale blue-gray sedan on a quiet Japanese residential street. A stripe of morning sun catches the car door. Hand-painted 1990s TV anime cel, cool shadows and warm cream highlights --ar 16:9 --v 9
```

**定首帧时，写出可见的空间证据。** 项目推荐句序为“哪一瞬间、从哪里看、主体如何分布、关键部位如何连接、光色与笔触、参数”。这是方便检查漏项的顺序。角色自身左右和画面左右分开。每个形容词尽量落在有名字的物体上。手势已经错时，先重排镜位，别先加画质词。

```text
A single hand-drawn 1990s Japanese TV anime frame. Medium close view from just behind a schoolgirl’s left shoulder, camera level with her shoulder. The girl stands on the right facing the closed rear door of a pale blue-gray sedan pointing screen left. She has black twin ponytails, a pale yellow jacket and a lavender backpack. Her right hand holds the right backpack strap. Her left sleeve runs diagonally from her visible left shoulder through a bent elbow to her wrist at the center of the frame. A slim body-colored horizontal bar spans a recessed rectangular pocket in the door. Her four left fingertips rest just below the bar, a narrow strip of dark recess still visible between fingers and bar. Both ends of the bar are exposed. The child's hand and handle share the same depth plane. Fine ink contours and two flat shadow tones on both the girl and the car, a single pale reflection on the side window, softly painted street beyond --ar 16:9 --v 9 --no lettering, watermark
```

这张首帧只演到将触未触。若下一镜从握紧开始，用下句替换指尖悬停句，保留杆两端可见。不能同时要求指尖在杆背并清晰看见五指。

```text
Her four left fingers curl up into the recess behind the bar, their tips hidden by the bar. Her left thumb rests on its outer face. The door seam is still closed.
```

**复用已有设计时，给参考图分工。** 网页端按顺序放入 Edit with prompt。图一为想保留的整幅构图，图二为左手握姿，图三为横杆与凹槽实物。下例假设三张齐全。实际交付时删掉没有的图，按真实内容重新编号。写清各图的可辨内容，不依赖图号单独生效。

```text
Keep the schoolgirl scene in the first image as the base. Preserve its framing, face, yellow jacket, lavender backpack, lighting and painted cel style. Correct only her left forearm, grip and the exterior rear door handle. Borrow the finger placement from the hand study in image two, scaled to the child’s wrist. Use the handle close-up in image three for geometry only. Draw its long body-colored bar across a dark rectangular recess in the same flat ink-and-paint style as the door. The left sleeve connects continuously to her left wrist. Four fingertips disappear behind the bar from below, with the thumb visible on the outside. Keep the door closed and her right hand on the backpack strap --ar 16:9
```

在 V9 网页环境操作。编辑实际由 V8.2 Edit Model 执行，故此段不硬塞版本参数。若用户只要修左手且把手已经正确，删掉修改把手的要求，改用下段。

```text
Keep the entire composition and the existing handle geometry. Redraw only the girl's left forearm and hand. Follow the yellow sleeve from her left elbow to a small wrist. Four fingers curl behind the existing bar from below, fingertips occluded. The thumb rests on the outer face. Keep both ends of the bar visible.
```

**动作戏首帧选择接触前的空隙。** 遮挡、轮廓和留白先于特效。下例把唯一的红色锁孔与橙色面罩分给不同主体，可用来试 Thinking。

```text
A widescreen hand-painted anime cel at night. Low side view across a wet zebra crossing. On the left, a white rescue mech with a narrow orange visor and fluorescent yellow arm stripes braces between a parked blue-gray sedan and a mass of liquid black metal on the right. A single red keyhole glows inside the black mass. A tapered black tendril hangs one handspan from the mech's raised white forearm. A thin wedge of pale sky separates their silhouettes. The planted boot overlaps a worn white stripe. The car remains fully behind the mech. Hard-edged navy shadows, ink outlines, broken bands of red reflected in puddles --ar 16:9 --v 9 --thinking
```

## 官方功能如何分工

| 需求 | 使用入口 | 写法和限制 |
|---|---|---|
| 从零生成 | Imagine | 描述完整画面。V9 文本阈值为 4096 字符，继续加长可能触发自动缩写。重要数量写实数。参数放末尾。 |
| 借构图、配色、内容 | Use for inspiration | 描述最终画面，避免把文字写成修图工单。仅此类图片受 --iw 影响，0–3，默认 1。 |
| 借笔触、光感、色调 | Style Reference | 网页放进风格栏，或用 --sref 配真实地址或风格码。--sw 为 0–1000，默认 100，与 Moodboard 不兼容。正文优先写内容，删掉冲突的风格描述。 |
| 沿用人物、改变视角、组合物件 | Edit with prompt | 最多四张编辑图。先写保留项，再写变化。首图决定默认比例，需要横幅时显式写 --ar 16:9。人物混淆可试先合成一张清晰站位图。 |
| 比较复杂关系 | --thinking | 可直接用于 V9 生成。标准 SD 约 1 GPU 分钟，Thinking SD 约 2.5 GPU 分钟。只在关键关系需要比较时试用。 |
| 控制自动美化 | --s 或 --raw | --s 范围 0–1000，默认 100。Raw 减少自动美化，短词可能偏摄影感。动画要写清人物和车身共用的画法。 |
| 排除干扰 | --no | 用独立名词。审核会拆读单词，避免将“多余的手”写成 --no extra hands。改用可见的左右手分工。 |

V9 生成时不拼接 --oref、--ow、--cref、--cw、--q、--turbo、--niji 或文本分段权重 ::。旧版角色参考改走编辑。--seed 适合比较相近条件，不能替代身份参考。版本参数 --v 9 与风格参考版本 --sv 含义不同。没有真实风格码不填。带图附件时实时预览关闭。

## 试图、判断、返修

先确认版本、附件用途、个性化和画幅。网页 Draft 一次给 24 张，适合找构图，Discord 的 V9 不提供这一入口。16:9 下 Draft 约 624×352，SD 为 1456×816，HD 为 2912×1632。小图看站位，正式尺寸再看手指和接缝。Draft 重出 HD 会重新生成，要重新查细节。

用同一条葵的完整首帧词做 SD 基准。固定其余设置和同一测试 seed，如 --seed 2718。第二组只加 --thinking。若两组主要差在手臂连接，记录每组四张中肩肘腕正确、左右手正确、杆槽正确、整车同画风且四项同时通过的张数。更换一个 seed 复验。样本少时只描述本轮差异，不据此宣布某参数普遍更优。

若车身太写实，先把“车漆高光”改成“单块平涂反光”，删掉实拍材质词。需要比较时由基准单独试 --s 50，再回基准单独试 --raw。若姿势大体正确但手指仍错，保留最佳整图进入局部编辑。若角色身份漂移，增加清晰的角色编辑参考。若仅风格漂移，换风格参考。多次失败时换为更容易看见腕部的机位。不要把所有开关一次打开。

## 核查出处

[官方版本兼容表](https://docs.midjourney.com/hc/en-us/articles/32199405667853-Version) · [提示词基础](https://docs.midjourney.com/hc/en-us/articles/32023408776205-Prompt-Basics) · [编辑模型](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model) · [灵感图](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Inspiration-Images) · [风格参考](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)

[Raw](https://docs.midjourney.com/hc/en-us/articles/32634113811853-Raw) · [Stylize](https://docs.midjourney.com/hc/en-us/articles/32196176868109-Stylize) · [No](https://docs.midjourney.com/hc/en-us/articles/32173351982093-No) · [分辨率](https://docs.midjourney.com/hc/en-us/articles/35577175650957-Resolution) · [GPU 时间](https://docs.midjourney.com/hc/en-us/articles/32016412137741-GPU-Speed-Fast-Relax-Turbo)

[Arvin 的首帧实践](https://x.com/Arvin010717/status/2132812405474500880) 用于构图启发。[Diko 的单图多参实践](https://x.com/zdk003zdk/status/2133249490949914831) 适用于下游单图场景。两者均不作为 V9 参数依据。
