import json, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
def dur(p):
    r = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True)
    return float(r.stdout.strip() or 0)
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print('ERR', ' '.join(cmd[:6]), r.stderr[-500:]); sys.exit(1)

manifest = json.load(open(os.path.join(BASE,'manifest.json'),encoding='utf-8'))
os.makedirs(os.path.join(BASE,'segments'), exist_ok=True)
os.makedirs(os.path.join(BASE,'成片'), exist_ok=True)
TITLES = {'A':'A线-冬至到谁先进锅','B':'B线-冬至节气连载第1集','C':'C线-大雪封山敏姐为什么还开着灶','D':'D线-不做连锁只输出小院模式'}

for v in ['A','B','C','D']:
    shots = [s for s in manifest if s['video']==v]
    seg_files = []
    ass = ["[Script Info]\nScriptType: v4.00+\nPlayResX: 720\nPlayResY: 1280\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BorderStyle, Outline, Shadow, Alignment, MarginV\nStyle: Sub, Noto Sans CJK SC, 44, &H00FFFFFF, &H00000000, 1, 3, 1, 2, 90\n\n[Events]\nFormat: Layer, Start, End, Style, Text"]
    t = 0.0
    def ts(x):
        return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
    for s in shots:
        clip = os.path.join(BASE,'clips',f"{v}-{s['shot']:02d}.mp4")
        audio = os.path.join(BASE,'tts',f"{v}-{s['shot']:02d}.mp3")
        if not os.path.exists(clip):
            print('missing clip', clip); sys.exit(1)
        cd, ad = dur(clip), dur(audio)
        seg_dur = max(cd, ad + 0.4)
        seg = os.path.join(BASE,'segments',f"{v}-{s['shot']:02d}.mp4")
        if not os.path.exists(seg):
            run(['ffmpeg','-y','-stream_loop','-1','-i',clip,'-i',audio,
                 '-filter_complex',f"[0:v]trim=0:{seg_dur:.2f},setpts=PTS-STARTPTS,fps=30,scale=720:1280[v];[1:a]apad,atrim=0:{seg_dur:.2f}[a]",
                 '-map','[v]','-map','[a]','-c:v','libx264','-preset','fast','-crf','20','-c:a','aac','-shortest',seg])
        seg_files.append(seg)
        line = s['line'].replace('（脚步声，风雪声）','').replace('（推门声）','')
        if line.strip():
            ass.append(f"Dialogue: 0,{ts(t)},{ts(t+seg_dur)},Sub,{s['speaker']}：{line}" if s['speaker'] not in ('旁白',) else f"Dialogue: 0,{ts(t)},{ts(t+seg_dur)},Sub,{line}")
        t += seg_dur
    lst = os.path.join(BASE,'segments',f'{v}-list.txt')
    open(lst,'w').write('\n'.join(f"file '{f}'" for f in seg_files))
    assf = os.path.join(BASE,'segments',f'{v}.ass')
    open(assf,'w',encoding='utf-8').write('\n'.join(ass))
    raw = os.path.join(BASE,'segments',f'{v}-raw.mp4')
    run(['ffmpeg','-y','-f','concat','-safe','0','-i',lst,'-c','copy',raw])
    out = os.path.join(BASE,'成片',TITLES[v]+'.mp4')
    run(['ffmpeg','-y','-i',raw,'-vf',f"ass={assf},drawtext=text='AI生成':fontfile=/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc:fontsize=28:fontcolor=white:borderw=2:x=w-tw-20:y=20",'-c:a','copy',out])
    print(v, 'done', round(dur(out),1), 's ->', out)
