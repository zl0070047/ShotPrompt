"""Offline project installation. Python 3.9+, standard library."""
import sys, subprocess, hashlib, shutil, tempfile, re, json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SK=Path('.agents/skills/shotprompt')
AG=Path('.codex/agents/shotprompt.toml')
REVIEWERS=tuple(AG.with_name('shotprompt_'+role+'.toml') for role in ('scene','ip','quality','audience','motion','camera'))
TARGETS=(SK,AG,*REVIEWERS)
VALID_TARGETS=('codex','claude','cursor','all')

def require(ok,msg):
    if not ok: raise SystemExit(msg)

def digest(f): return hashlib.sha256(f.read_bytes()).hexdigest()

def files(folder):
    return sorted(p for p in folder.rglob('*') if p.is_file() and p.name not in ('SHA256SUMS','.DS_Store') and '__pycache__' not in p.parts and '.git' not in p.parts)

def manifest():
    return ''.join(digest(p)+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in files(ROOT))

def verify():
    require((ROOT/'SHA256SUMS').read_text()==manifest(),'文件或清单已变化，请核对版本')

def parse_agent_toml(path):
    raw=path.read_text(encoding='utf-8')
    name=re.search(r'^name\s*=\s*"([^"]+)"',raw,re.M)
    desc=re.search(r'^description\s*=\s*"([^"]+)"',raw,re.M)
    body=re.search(r'developer_instructions\s*=\s*"""\n?(.*?)\n?"""',raw,re.S)
    require(name and desc and body,'智能体配置解析失败 '+str(path))
    return name.group(1),desc.group(1),body.group(1).strip()

def render_claude_agent(toml_path):
    name,desc,body=parse_agent_toml(toml_path)
    adapted=body.replace('.agents/skills/shotprompt','.claude/skills/shotprompt')
    return (
        '---\n'
        f'name: {name}\n'
        f'description: {desc}\n'
        'tools: Read, Glob, Grep, Bash\n'
        '---\n\n'
        f'{adapted}\n'
    )

def render_cursor_rule():
    return (
        '---\n'
        'description: ShotPrompt 影像提示词导演与三审规范（静图定妆、MJ、首帧、连续短片、回片与双语字幕）\n'
        'alwaysApply: false\n'
        '---\n\n'
        '# ShotPrompt 影像提示词导演\n\n'
        '处理影像提示词、定妆、首帧、连续镜头、样片复核或双语字幕任务时：\n'
        '1. 先运行 `python3 .agents/skills/shotprompt/scripts/route.py <still|mj|video|sequence|director|review|fx|kling>` 获取最小必读文档清单与门禁。\n'
        '2. 按清单读取 `.agents/skills/shotprompt/SKILL.md` 及对应 `references/*.md`。\n'
        '3. 严格执行画风确认门禁（未指定画风时先给候选并等待确认，优先于“只给词”）。\n'
        '4. 正式交付前运行 `scripts/check.py` 校验，并按 `references/review.md` 完成画面、IP 与创作质量三审，视频追加运动和摄影复核，按 per-shot.md 逐镜核稿，叙事另按 references/audience.md 核对首看理解度（无独立子智能体时明示单会话复核）。\n'
    )

def install(dest, target='codex'):
    verify()
    require(target in VALID_TARGETS,'未知安装目标，可选: '+', '.join(VALID_TARGETS))
    require(dest.is_dir(),'目标须为已存在的项目文件夹')
    want_codex=target in ('codex','all')
    want_claude=target in ('claude','all')
    want_cursor=target in ('cursor','all')

    dest_paths=[]
    if want_codex or want_cursor:
        dest_paths.append(SK)
    if want_codex:
        dest_paths.extend((AG,*REVIEWERS))
    if want_claude:
        dest_paths.append(Path('.claude/skills/shotprompt'))
        dest_paths.extend(Path('.claude/agents')/(p.stem+'.md') for p in (AG,*REVIEWERS))
    if want_cursor:
        dest_paths.append(Path('.cursor/rules/shotprompt.mdc'))

    for p in dest_paths:
        for d in [p,*p.parents]:
            require(not (dest/d).is_symlink(),'目标含符号链接，停止')
        require(not (dest/p).exists(),'保留已有版本，停止安装 '+str(dest/p))
    for p in dest_paths:
        (dest/p).parent.mkdir(exist_ok=True, parents=True)

    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        t=Path(tmp)
        staged=[]
        check_pairs=[]
        if want_codex or want_cursor:
            s_dir=t/'codex_skill'
            shutil.copytree(ROOT/SK,s_dir,ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
            staged.append((s_dir,dest/SK))
            check_pairs.extend((p,dest/p.relative_to(ROOT)) for p in files(ROOT/SK))
        if want_codex:
            for p in (AG,*REVIEWERS):
                s_file=t/('codex_'+p.name)
                shutil.copy2(ROOT/p,s_file)
                staged.append((s_file,dest/p))
                check_pairs.append((ROOT/p,dest/p))
        if want_claude:
            c_dir=t/'claude_skill'
            shutil.copytree(ROOT/SK,c_dir,ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
            staged.append((c_dir,dest/'.claude/skills/shotprompt'))
            for p in files(ROOT/SK):
                rel=p.relative_to(ROOT/SK)
                check_pairs.append((p,dest/'.claude/skills/shotprompt'/rel))
            for p in (AG,*REVIEWERS):
                c_file=t/('claude_'+p.stem+'.md')
                c_file.write_text(render_claude_agent(ROOT/p),encoding='utf-8')
                staged.append((c_file,dest/'.claude/agents'/(p.stem+'.md')))
        if want_cursor:
            cur_file=t/'shotprompt.mdc'
            cur_file.write_text(render_cursor_rule(),encoding='utf-8')
            staged.append((cur_file,dest/'.cursor/rules/shotprompt.mdc'))

        moved=[]
        try:
            for source,dst in staged:
                require(not dst.exists() and not dst.is_symlink(),'目标已变化')
                source.rename(dst)
                moved.append((source,dst))
            for src_f,dst_f in check_pairs:
                require(digest(src_f)==digest(dst_f),'安装校验失败')
        except (Exception,SystemExit):
            for source,dst in reversed(moved):
                dst.rename(source)
            raise

def test():
    verify()
    cfg=json.loads((ROOT/SK/'scripts/config.json').read_text(encoding='utf-8'))
    require({'mj','ass'} <= set(cfg),'config.json 缺少顶层配置项')
    require({'macos','windows','linux'} <= set(cfg['ass']['presets']),'config.json 缺少跨平台字体预设')

    cases=[('time 5','0–1.5 秒\n1.5–5 秒',True),('time 5','0–1 秒\n2–5 秒',False),
           ('time 5','0–3 秒\n2–5 秒',False),('time 5','0–4 秒',False),
           ('mj','girl --v 9 --s 100 --iw 1',True),('mj','x --oref link',False),
           ('mj','x --q 2',False),('mj','x --sw 1001',False),('mj','x --iw 4',False),
           ('mj','x --v 7',False),('mj','x'*4097,False),('mj','x::2',False)]
    for body in re.findall(r'```text\n(.*?)\n```',(ROOT/SK/'references/mj-v9.md').read_text(),re.S):
        cases.append(('mj',body,True))
    trials=(ROOT/SK/'references/trials.md').read_text()
    timelines=re.findall(r'```time (\d+)\n(.*?)\n```',trials,re.S)
    require({'5','30'} <= {n for n,_ in timelines},'缺少产品或动作样例')
    for n,body in timelines:
        cases.append(('time '+n,body,True))
        cases.append(('time '+n,body.split('\n',1)[1],False))
    guide=(ROOT/SK/'SKILL.md').read_text()
    direction=(ROOT/SK/'references/directing.md').read_text()
    delivery=(ROOT/SK/'references/delivery.md').read_text()
    require('明确要求四视图' in guide,'缺少四视图入口')
    for case, rules, example in [
        ('四视图',('白底无字','正面、背面、侧前、侧后','优先于通用三栏'),'四名演员'),
        ('色彩',('线稿仅管结构','默认全彩','严格首帧入口'),'保留单色'),
        ('风格返修',('领襟','保留已认可','仅限原项目'),'旧甲加纹饰'),
        ('连续动作',('受力路径','每段可独立复制','释放和回收'),'手腕出线')]:
        require(all(rule in direction for rule in rules) and example in delivery,case+'规则或反例缺失')
    agent=(ROOT/AG).read_text()
    modules = ['styles', 'action', 'camera', 'transition', 'fx', 'timing', 'sound']
    owners = ['fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'timing', 'action', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'camera', 'camera', 'transition', 'styles', 'styles', 'action', 'styles', 'styles', 'timing']
    expected = ['火焰作画', '流体作画', '雷电作画', '气流作画', '烟尘作画', '爆炸作画', '碎片作画', '斩击特效', '冲击波', '黑白冲击帧', '涂抹帧与残影', '中村丰方块碎块', '金田伊功锯齿火', '冲击波气压环', '霸气黑红裂雷', '新月墨痕斩击', '板野马戏团弹幕', '压迫尘浪烟爆', '背景作画旋转', '极度透视压缩', '急甩镜头切场', '压感G笔与枯笔', '村田式密排阴影', '软管弹性', '九十年代胶片光晕', '清晰剪影定格', '顿帧与过冲回弹']
    def check_modules(root, skill_dir=SK):
        refs=root/skill_dir/'references'
        seen={}
        for mod in modules:
            body=(refs/(mod+'.md')).read_text()
            require(len(body)>200,'模块缺少内容 '+mod)
            for key,label,desc in re.findall(r'^### ([BIM]\d{2}) (.+)\n\n(.+)$',body,re.M):
                require(key not in seen and len(desc)>5,'技法重复或缺少说明 '+key)
                seen[key]=(mod,label)
        require(seen=={'BIM'[i//9]+str(i%9+1).zfill(2):(m,expected[i]) for i,m in enumerate(owners)},'原卡编号、名称或归属错误')
        for doc in [*refs.glob('*.md'),root/skill_dir/'SKILL.md']:
            for link in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
                if '://' not in link and not link.startswith('#'):
                    require((doc.parent/link.split('#')[0]).is_file(),'链接失效 '+link)
    check_modules(ROOT)
    require(all('director.md' in s for s in [guide,agent,*[(ROOT/q).read_text() for q in REVIEWERS]]),'导演工作流入口遗漏')
    for link in re.findall(r'\]\(([^)]+)\)', (ROOT/'README.md').read_text()):
        if '://' not in link and not link.startswith('#'):
            require((ROOT/link.split('#')[0]).is_file(),'README 链接失效 '+link)
    for mod in ('sequence.md','finish.md'):
        require(all(mod in x for x in [guide,agent,*[(ROOT/q).read_text() for q in REVIEWERS]]),'连续短片入口遗漏 '+mod)
    subprocess.run([sys.executable,'-B',str(ROOT/SK/'scripts/test_production.py')],check=True)
    subprocess.run([sys.executable,'-B',str(ROOT/SK/'scripts/test_director.py')],check=True)
    subprocess.run([sys.executable,'-B',str(ROOT/SK/'scripts/test_quality.py')],check=True)
    subprocess.run([sys.executable,'-B',str(ROOT/SK/'scripts/test_audience.py')],check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/SK/"scripts/test_shots.py")],check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/SK/"scripts/test_delivery.py")],check=True)
    subprocess.run([sys.executable,"-B",str(ROOT/SK/"scripts/test_longform.py")],check=True)
    single=subprocess.check_output([sys.executable,'-B',str(ROOT/SK/'scripts/director.py'),str(ROOT/SK/'references/chase45.json'),'--render'])
    subprocess.run([sys.executable,'-B',str(ROOT/SK/'scripts/check.py'),'line'],input=single,check=True)
    subprocess.run([sys.executable,'-B',str(ROOT/SK/'scripts/test_kling.py')],check=True)
    for task in ('still','mj','video','sequence','review','fx','director','kling'):
        r_out=subprocess.run([sys.executable,'-B',str(ROOT/SK/'scripts/route.py'),task,'--json'],capture_output=True,text=True,check=True)
        payload=json.loads(r_out.stdout)
        require(payload['task']==task and payload['required_refs'],'路由输出异常 '+task)
    for mod in [m+'.md' for m in modules]+['staging.md','preview.md','delivery.md']:
        require('references/'+mod in guide and mod in agent,'入口漏接 '+mod)
    for field,term in [('标题','星港纪'),('人物','林霁'),('组织','蓝塔会'),('地标','落星城'),('道具','白鹭刃'),('招式','飞羽式'),('日语对白','青い彗星'),('配乐','ＳＫＹＦＡＬＬ'),('负面约束','林霁')]:
        cases.append(('names 星港纪 林霁 蓝塔会 落星城 白鹭刃 飞羽式 青い彗星 skyfall','画面从远景开始。\n'+field+' '+term,False))
    cases.extend([('names 林霁 星港纪','黄衣女孩抬手，左袖擦过横杆。',True),('names 林霁','',False),('names','空词表',False)])
    styles=(ROOT/SK/'references/styles.md').read_text()
    cards=re.findall(r'^## (\d\d-\d\d) (.+)\n([^\n]+)\n\n(.+)$',styles,re.M)
    require([i for i,*_ in cards]==[f'{v:02}-{k:02}' for v in range(1,6) for k in range(1,11) if (v,k)!=(2,1)],'卡号错误')
    for path in [ROOT/AG,ROOT/SK/'SKILL.md',ROOT/'README.md',ROOT/'AGENTS.md',ROOT/SK/'references/delivery.md',ROOT/SK/'references/styles.md']:
        data=path.read_text()
        require('等待用户确认' in data and not re.search('偏美式|美式是偏好',data),str(path))
    for term in ('用户原话','不替用户决定','裸号','仍重号','未回复','不交正式提示词','用户确认的画风'):
        require(term in styles,'缺少画风确认规则 '+term)
    require('02-01 缺页' in styles and all('缺页不猜' in t for t in [agent,guide]),'缺页处理缺失')
    require(len(set(t for _,t,*_ in cards))==49,'重复名称')
    for i,title,palette,detail in cards:
        require(len(set(re.findall(r'#[0-9A-F]{6}\b',palette)))==4 and len(detail)>45,'卡片不完整 '+i)
    samples=re.findall(r'```text\n(.*?)\n```',styles,re.S)
    require(len(samples)==3 and all('等待用户确认' in t and '不预设画风' in t and '连续单行' in t for t in [agent,guide]),'偏好或样例缺失')
    cases.extend(('line',b,True) for b in samples)
    cases.extend(('line','前'+sep+'后',False) for sep in '\r\n\v\f\x1c\x1d\x1e\x85\u2028\u2029')
    cases.extend([('line',' ',False),('line','正文\n',False),('mj','图\n--v 9',False),('line','0–2 秒，停步。2–5 秒，起跳。',True)])
    review=(ROOT/SK/'references/review.md').read_text()
    for path in REVIEWERS:
        cfg_txt=(ROOT/path).read_text()
        require('name = "'+path.stem+'"' in cfg_txt and 'sandbox_mode = "read-only"' in cfg_txt and 'review.md' in cfg_txt,'审查员配置不完整')
        require(path.stem in review and all(path.stem in x and 'review.md' in x for x in (agent,guide)),'三审漏接')
    speech='speech 林霁 リン -- 蓝塔会 SKYFALL'
    for text,ok in [('对白「リン、待って！」同步字幕「林霁，等等！」',True),
                    ('上排第一格林霁的正脸。对白「林霁！」',False),
                    ('林霁对白「快走！」',False),('心声「林霁。」',False),
                    ('对白「林霁，蓝塔会来了。」',False),('对白「ＳＫＹＦＡＬＬ」',False),
                    ('字幕说明「林霁」',False),('对白「林霁」画右林霁转头。',False),
                    ('对白「林霁',False),('对白「林霁」',True)]:
        cases.append((speech,text,ok))
    cases.extend([('speech --','对白「林霁」',False),('speech 林霁 -- 林霁','对白「林霁」',False)])
    for cmd,body,want in cases:
        r=subprocess.run([sys.executable,str(ROOT/SK/'scripts/check.py'),*cmd.split()],input=body,text=True,capture_output=True)
        require((r.returncode==0)==want and 'Traceback' not in r.stderr,cmd+': '+r.stderr)
    for ref in re.findall(r'\]\(([^)]+)\)',(ROOT/SK/'SKILL.md').read_text()):
        require((ROOT/SK/ref).exists(),ref)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        install(d)
        check_modules(d)
        try: install(d)
        except SystemExit as err: require('保留已有版本' in str(err),'错误拒绝')
        else: raise SystemExit('重复安装未阻止')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        path=d/REVIEWERS[-1]
        path.parent.mkdir(parents=True)
        path.write_text('keep')
        try: install(d)
        except SystemExit: pass
        else: raise SystemExit('审查员覆盖未阻止')
        require(path.read_text()=='keep' and not any((d/p).exists() for p in TARGETS[:-1]),'部分安装')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        install(d,target='claude')
        check_modules(d,skill_dir=Path('.claude/skills/shotprompt'))
        for name in ('shotprompt.md','shotprompt_scene.md','shotprompt_ip.md','shotprompt_quality.md','shotprompt_audience.md','shotprompt_motion.md','shotprompt_camera.md'):
            md=(d/'.claude/agents'/name).read_text(encoding='utf-8')
            require('.claude/skills/shotprompt' in md,'Claude 智能体路径未转换')
        try: install(d,target='claude')
        except SystemExit as err: require('保留已有版本' in str(err),'Claude 重复安装未阻止')
        else: raise SystemExit('Claude 重复安装未阻止')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        install(d,target='cursor')
        check_modules(d)
        require((d/'.cursor/rules/shotprompt.mdc').is_file(),'Cursor 规则未生成')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        install(d,target='all')
        check_modules(d)
        check_modules(d,skill_dir=Path('.claude/skills/shotprompt'))
        require((d/'.cursor/rules/shotprompt.mdc').is_file(),'all 目标缺少 Cursor 规则')
    print(f'{len(cases)} 个文本用例通过，7 个模块、27 项技法、路由、配置与多目标安装防覆盖检查通过')

if __name__=='__main__':
    args=sys.argv[1:]
    if args==['test']: test()
    elif args==['manifest']: (ROOT/'SHA256SUMS').write_text(manifest())
    elif len(args) in (2,4) and args[0]=='install':
        target='codex'
        if len(args)==4:
            require(args[2]=='--target','用法: manage.py install PROJECT_DIRECTORY [--target codex|claude|cursor|all]')
            target=args[3]
        install(Path(args[1]).expanduser().resolve(),target=target)
        print(f'项目安装完成（目标：{target}）')
    else: sys.exit('manage.py test | install PROJECT_DIRECTORY [--target codex|claude|cursor|all] | manifest')
