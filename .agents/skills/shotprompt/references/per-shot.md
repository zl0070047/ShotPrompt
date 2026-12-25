# 2.4 逐镜创作与交付

## 先写得出来，再检查有没有丢

1. 将用户原话、最新修正、确认过的参考、画幅、声音、节奏和不可更动项先保存在工程中。先看[案例](benchmarks.md)，写独立 BRIEF.json。为每镜预设可观察的起点、原因、反应、结果、速度模式与不可丢的画面。先于执行词锁定证据，不得从成稿自动反摘凑数。自然同义改写时人工核实意图不变，保留旧版和变更原因，重审新版本。
2. 逐镜设想正常速度下观众先看哪里、何时看见危险或情绪、哪次接触改变了什么、上一状态如何被下一镜继承。写 PLAN.json 的具体摄影、动作、曝光、声音、过渡及帧预算。阅读[导演工作流](director.md)。情绪停顿、特写、空镜和慢戏按自身目的写。一个镜头能清楚完成一件事，比堆焦段和形容词更重要。
3. 正式导演稿分节给出。PLAN 中 camera、动作文字、sound、bridge 和总则使用交付原句，导演解释另列。实际发给用户的 EXEC.txt 逐镜保留这些信息及时间。单行只控制换行。只给词也照此执行。用户明确要求精简时按缩减后的委托另建版次，不能回删已批准的底稿。多个独立执行段各用本地时间分别检查，另用全片计划核交接。
4. 先审计划，再审实际复制文本，再执行[审查](review.md)。检查出缺口时由主会话自动修订受影响镜头及前后接缝，重跑检查和同版审查。信息不足才询问具体决定。重复失败先追溯约束冲突，不能删除有效证据来换通过。未解决时说明待核项。不得自动提交或消耗平台额度。

## 十五项在每镜的落点

沿用 [十五项](quality.md)。01 intent 明确目的，02 身份与参考、03 风格、04 服装材质可继承总则，变化处须本镜写。05 start 与空间路线，06 camera 指明机位相对谁及何时停，07 light 写光从哪里来及可见效果，08 cause 和 response 写支点或触发与反馈，09 pace，10 end_s 和动作帧数，11 环境或表演回应，12 sound 含同步或明确静音，13 continuity、end、bridge 和相邻状态，14 risk 写最易出错的画面和修复判断，15 逐镜复核。静态光源可写稳定反射或暗部轮廓。无物理接触可写眼神与注意力变化。不要为凑字段发明动作。没有变化的镜头用不同观察点说明持续条件。

fast 快镜另写 distance 相对位移、tracking 机位与主体速度差或固定机位过框、feedback 可见环境或材质反馈，至少两步动作。近物视差、接触时点、加速后果与终点要能互证。real 原速表演，hold 有意停顿，slow 授权慢放另写 reason 和起止，按需拆镜。全片原速不能夹杂升格。逐镜审查拒绝以“高速”“有冲击力”代替调度。禁止把动作片速度要求强套给对白或产品静物。

## 离线检查

从 [条件](demo-brief.json)、[计划](demo-plan.json)、[执行](demo-exec.txt) 复制结构。总则 shared 填必须保留的真实短句。镜内引文写连续原文，avoid 可选填禁止出现的正向描述。camera、sound、bridge 在 PLAN 中是完整句，BRIEF 只锁关键事实。时间用整数秒区间如 0–4 秒，细节在动作帧中分配。精准帧数只表预算。脚本不测真实速度、语义、审美或平台能力。

```sh
python3 -B scripts/route.py director
python3 -B scripts/director.py references/demo-plan.json
python3 -B scripts/quality.py references/demo-brief.json references/demo-plan.json references/demo-exec.txt
python3 -B scripts/quality.py BRIEF.json PLAN.json EXEC.txt REVIEWS.json
```

第三步成功仅为文字预检。第四步复核记录以第三步输出的 digest 绑定当前三份材料。BRIEF.revision 随参考图或稿件变更而更新，含实际素材版本或文件摘要。镜头时段内核对证据，不从别镜借用。旧版 quality.py --legacy CONTRACT.json DRAFT.txt 仅供复测。

REVIEWS.json 顶层存 digest 及 scene、ip、quality、motion、camera，叙事另有 audience。每项写 verdict（通过、退回、待核）、method_type（独立、代审、自检）、evidence_note 原文或可见证据。quality、motion、camera 各有按镜号排列的 by_shot 字符串数组。audience 另含 [首看五问](audience.md) 的全部字段，稿件 stage=draft。只录真实结论。独立审查受限时记录实际方式，不能伪造独立性。通过仅表示记录完整，不能证明答复真实或实片合格。四份材料及原始审查记录留工程中，不贴到执行词内。

## 复制缺失的自动恢复

执行词定稿后留存同版 MASTER.txt。若 COPY.txt 在复制过程中只丢字句，自动运行 `python3 -B scripts/recover.py BRIEF.json PLAN.json MASTER.txt COPY.txt NEW.txt`。只在确认同版且确属复制遗漏时使用。脚本核原稿、检查删减关系、另存新文件，不覆盖原件。比对摘要与原审查记录，材料有变化即重新审查。新增、调序、同义改写或创作质量问题由导演根据退回原因修订并复验，不能直接还原旧版替代创作。文字检查会识别部分明显矛盾，例如同镜“全程固定机位”又追拍，无法推断全部语义。明确的误报应保留原意，把机位、分段和否定范围写清后复查。

## 2.4.1 创作与交付

视频交付先读 references/depth.md。先独立审导演稿的可拍性，再核逐镜证据。默认直接在聊天内给完整执行词，单条连续单行，链接和节选不能替代。用 scripts/delivery.py 比对待发复制区和锁定稿。用户明确另有交付要求时按当次要求执行。
