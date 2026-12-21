"""Offline shot assembly checks. Never submits media or overwrites files."""
import argparse, json, re, subprocess, sys
from fractions import Fraction
from pathlib import Path

def check(ok, message):
    if not ok:
        raise ValueError(message)

def geometry(w,h):
    check(w>0 and h>0 and w*9==h*16 and w%8==h%8==0,
          '须为无边框的标准 16:9 五格板，宽高可被 8 整除。非标准板实测边界')
    return [(i*w//4,0,w//4,h//4) for i in range(4)]+[(w//8,h//4,3*w//4,3*h//4)]

def probe(path):
    p=subprocess.run(['ffprobe','-v','error','-show_streams','-of','json',str(Path(path).resolve())],
                     capture_output=True,text=True,check=True)
    return json.loads(p.stdout)['streams']

def board(a):
    rects=geometry(a.width,a.height)
    print(json.dumps(dict(zip(['A','B','C','D','start'],rects))))
    if a.crop:
        src,dst=a.crop
        v=next((s for s in probe(src) if s['codec_type']=='video'),{})
        check((v.get('width'),v.get('height'))==(a.width,a.height),'实测尺寸不符')
        check(Path(dst).suffix.lower()=='.png','输出须为 PNG')
        x,y,w,h=rects[-1]
        subprocess.run(['ffmpeg','-v','error','-n','-i',str(Path(src).resolve()),'-vf',
                        f'format=rgb24,crop={w}:{h}:{x}:{y}:exact=1','-frames:v','1',
                        str(Path(dst).resolve())],check=True)

def millis(t):
    check(re.fullmatch(r'\d{2}:[0-5]\d:[0-5]\d,\d{3}',t),'时间格式错误 '+t)
    h,m,s,ms=map(int,re.split('[:,]',t))
    return ((h*60+m)*60+s)*1000+ms

def read_srt(body,limit):
    cues=[]
    for n,block in enumerate(re.split(r'\n[ \t]*\n',body.strip()),1):
        lines=block.splitlines()
        check(len(lines)==4 and lines[0]==str(n) and all(t.strip() for t in lines[2:]),
              f'第 {n} 条须连续编号并有两行字幕')
        start,end=map(millis,lines[1].split(' --> '))
        check((cues[-1][1] if cues else 0)<=start<end<=limit,f'第 {n} 条重叠、倒序或越界')
        cues.append((start,end,*lines[2:]))
    return cues

def stamp(ms):
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def ass_stamp(cs):
    return f'{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'

def make_ass(cues,top):
    check(all(1<=n<=len(cues) for n in top),'上移字幕编号不存在')
    lines=['[Script Info]','ScriptType: v4.00+','PlayResX: 1920','PlayResY: 1080',
           'ScaledBorderAndShadow: yes','WrapStyle: 2','','[V4+ Styles]',
           'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding']
    for lang,font,size,edge in [('JP','Hiragino Sans',43,3),('CN','PingFang SC',54,4)]:
        lines.append(f'Style: {lang},{font},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H70000000,-1,0,0,0,100,100,1,0,1,{edge},2,5,0,0,0,1')
    lines.extend(['','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'])
    for i,(s,e,j,c) in enumerate(cues,1):
        start,end=(s+5)//10,(e+5)//10
        check(end>start,'字幕短于 ASS 时间精度')
        for lang,y,t in [('JP',82 if i in top else 935,j),('CN',141 if i in top else 994,c)]:
            check(not any(ch in t for ch in '{}\\'),'ASS 仅接受纯文本，请先检查控制符')
            lines.append(f'Dialogue: 0,{ass_stamp(start)},{ass_stamp(end)},{lang},,0,0,0,,{{\\pos(960,{y})}}{t}')
    return '\n'.join(lines)+'\n'

def captions(a):
    check(a.seconds>0,'时长须为正')
    limit=round(a.seconds*1000)
    cues=[]
    for pair in a.parts:
        offset,path=pair.split('=',1)
        shift=round(float(offset)*1000)
        check(0<=shift<limit,'起始时间越界')
        for start,end,jp,cn in read_srt(Path(path).read_text(encoding='utf-8-sig'),limit-shift):
            check(not cues or cues[-1][1]<=start+shift,'跨段字幕重叠或顺序错误')
            cues.append((start+shift,end+shift,jp,cn))
    check(0<=a.tail<=a.seconds and cues[-1][1]<=limit-round(a.tail*1000),'侵入片尾留白')
    if a.top:
        check(a.ass,'上移仅支持 --ass')
    if a.ass:
        text=make_ass(cues,a.top)
        with open(a.ass,'x',encoding='utf-8-sig') as f:
            f.write(text)
    if a.out:
        with open(a.out,'x',encoding='utf-8') as f:
            for i,(s,e,j,c) in enumerate(cues,1):
                f.write(f'{i}\n{stamp(s)} --> {stamp(e)}\n{j}\n{c}\n\n')
    print(f'{len(cues)} 条双行字幕，末尾无字幕 {(limit-cues[-1][1])/1000:.3f} 秒。语言、语义、听感和避挡须另验')

def video(a):
    streams=probe(a.path)
    v=next((s for s in streams if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic')),None)
    check(v is not None,'缺视频')
    rate=Fraction(a.fps)
    check(rate>0 and a.seconds>0,'时长或帧率无效')
    frames=round(rate*Fraction(str(a.seconds)))
    check(Fraction(v['avg_frame_rate'])==rate and Fraction(v['r_frame_rate'])==rate,'标称或平均帧率不符')
    check(int(v.get('nb_frames',-1))==frames,'帧数不符或元数据缺失，另行解码计帧')
    check(abs(float(v.get('duration',-1))-a.seconds)<=0.5/float(rate),'视频时长不符')
    audio=[s for s in streams if s['codec_type']=='audio']
    check(a.silent or audio,'缺音轨')
    for s in audio:
        check(abs(float(s.get('duration',-1))-a.seconds)<=1/float(rate),'音轨时长偏差超过一帧')
    print(v['width'],v['height'],frames,'帧，音轨',len(audio),'字幕轨',sum(s['codec_type']=='subtitle' for s in streams),'仅元数据检查')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(required=True)
    b=sub.add_parser('board')
    b.add_argument('width',type=int)
    b.add_argument('height',type=int)
    b.add_argument('--crop',nargs=2,metavar=('BOARD','PNG'))
    b.set_defaults(run=board)
    c=sub.add_parser('srt')
    c.add_argument('seconds',type=float)
    c.add_argument('parts',nargs='+',metavar='OFFSET=FILE')
    c.add_argument('--tail',type=float,default=0)
    output=c.add_mutually_exclusive_group()
    output.add_argument('--out')
    output.add_argument('--ass')
    c.add_argument('--top',nargs='+',type=int,default=[])
    c.set_defaults(run=captions)
    v=sub.add_parser('video')
    v.add_argument('path')
    v.add_argument('seconds',type=float)
    v.add_argument('fps')
    v.add_argument('--silent',action='store_true',help='允许无音轨')
    v.set_defaults(run=video)
    a=p.parse_args()
    try:
        a.run(a)
    except (ValueError,KeyError,OSError,ZeroDivisionError,subprocess.CalledProcessError) as exc:
        sys.exit('检查未通过 '+str(exc))
