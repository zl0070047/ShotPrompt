"""Offline project installation. Python 3.9+, standard library."""
import sys, subprocess, hashlib, shutil, tempfile, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SK=Path('.agents/skills/shotprompt')
AG=Path('.codex/agents/shotprompt.toml')
REVIEWERS=tuple(AG.with_name('shotprompt_'+role+'.toml') for role in ('scene','ip'))
TARGETS=(SK,AG,*REVIEWERS)
def require(ok,msg):
    if not ok: raise SystemExit(msg)
def digest(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def files(folder):
    return sorted(p for p in folder.rglob('*') if p.is_file() and p.name not in ('SHA256SUMS','.DS_Store') and '__pycache__' not in p.parts and '.git' not in p.parts)
def manifest():
    return ''.join(digest(p)+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in files(ROOT))
def verify():
    require((ROOT/'SHA256SUMS').read_text()==manifest(),'文件或清单已变化，请核对版本')
def install(dest):
    verify()
    require(dest.is_dir(),'目标须为已存在的项目文件夹')
    for p in TARGETS:
        for d in [p,*p.parents]:
            require(not (dest/d).is_symlink(),'目标含符号链接，停止')
        require(not (dest/p).exists(),'保留已有版本，停止安装 '+str(dest/p))
    for p in TARGETS:
        (dest/p).parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        t=Path(tmp)
        shutil.copytree(ROOT/SK,t/'skill',ignore=shutil.ignore_patterns('__pycache__','.DS_Store'))
        for p in TARGETS[1:]:
            shutil.copy2(ROOT/p,t/p.name)
        staged=[(t/'skill',dest/SK)]+[(t/p.name,dest/p) for p in TARGETS[1:]]
        moved=[]
        try:
            for source,target in staged:
                require(not target.exists() and not target.is_symlink(),'目标已变化')
                source.rename(target)
                moved.append((source,target))
            for p in [*files(ROOT/SK),*(ROOT/a for a in TARGETS[1:])]:
                require(digest(p)==digest(dest/p.relative_to(ROOT)),'安装校验失败')
        except (Exception,SystemExit):
            for source,target in reversed(moved):
                target.rename(source)
            raise
def test():
    verify()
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
    agent=(ROOT/AG).read_text()
    modules = ['styles', 'action', 'camera', 'transition', 'fx', 'timing', 'sound']
    owners = ['fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'timing', 'action', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'fx', 'camera', 'camera', 'transition', 'styles', 'styles', 'action', 'styles', 'styles', 'timing']
    expected = ['火焰作画', '流体作画', '雷电作画', '气流作画', '烟尘作画', '爆炸作画', '碎片作画', '斩击特效', '冲击波', '黑白冲击帧', '涂抹帧与残影', '中村丰方块碎块', '金田伊功锯齿火', '冲击波气压环', '霸气黑红裂雷', '新月墨痕斩击', '板野马戏团弹幕', '压迫尘浪烟爆', '背景作画旋转', '极度透视压缩', '急甩镜头切场', '压感G笔与枯笔', '村田式密排阴影', '软管弹性', '九十年代胶片光晕', '清晰剪影定格', '顿帧与过冲回弹']
    def check_modules(root):
        refs=root/SK/'references'
        seen={}
        for mod in modules:
            body=(refs/(mod+'.md')).read_text()
            require(len(body)>200,'模块缺少内容 '+mod)
            for key,label,desc in re.findall(r'^### ([BIM]\d{2}) (.+)\n\n(.+)$',body,re.M):
                require(key not in seen and len(desc)>5,'技法重复或缺少说明 '+key)
                seen[key]=(mod,label)
        require(seen=={'BIM'[i//9]+str(i%9+1).zfill(2):(m,expected[i]) for i,m in enumerate(owners)},'原卡编号、名称或归属错误')
        for doc in [*refs.glob('*.md'),root/SK/'SKILL.md']:
            for link in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
                if '://' not in link and not link.startswith('#'):
                    require((doc.parent/link.split('#')[0]).is_file(),'链接失效 '+link)
    check_modules(ROOT)
    for mod in ('sequence.md','finish.md'):
        require(all(mod in x for x in [guide,agent,*[(ROOT/q).read_text() for q in REVIEWERS]]),'连续短片入口遗漏 '+mod)
    subprocess.run([sys.executable,'-B',str(ROOT/SK/'scripts/test_production.py')],check=True)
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
        cfg=(ROOT/path).read_text()
        require('name = "'+path.stem+'"' in cfg and 'sandbox_mode = "read-only"' in cfg and 'review.md' in cfg,'审查员配置不完整')
        require(path.stem in review and all(path.stem in x and 'review.md' in x for x in (agent,guide)),'双审漏接')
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
    print(f'{len(cases)} 个文本用例通过，7 个模块、27 项技法、引用、安装和防覆盖检查通过')
if __name__=='__main__':
    args=sys.argv[1:]
    if args==['test']: test()
    elif args==['manifest']: (ROOT/'SHA256SUMS').write_text(manifest())
    elif len(args)==2 and args[0]=='install':
        install(Path(args[1]).expanduser().resolve())
        print('项目安装完成')
    else: sys.exit('manage.py test | install PROJECT_DIRECTORY | manifest')
