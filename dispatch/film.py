"""Generate a narrated portrait master. No credentials or billable services."""
import json, re, subprocess, wave, sys, os, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from .rules import require,digest
FPS=24
SR=24000
W=Path('build/investigation')
FRAMES=W/'frames'


def voiceover(d,voice):
    takes=[]
    for beat in d['beats']:
        x,sr=voice.create(beat['line'],voice='bm_george',speed=1.0,lang='en-gb')
        require(sr==SR and np.isfinite(x).all() and np.std(x)>.003,'bad speech')
        nz=np.where(np.abs(x)>.008)[0]
        x=x[max(0,nz[0]-600):nz[-1]+720]
        require(1<len(x)/SR<11,'speech duration')
        takes.append(x*min(.88/np.max(abs(x)),.122/np.std(x)))
    seconds=sum(map(len,takes))/SR
    factor=seconds/(83-.32*len(takes))
    require(.74<=factor<=1.29,'speech tempo out of bounds')
    counts=[]
    with wave.open(str(W/'voice.wav'),'wb') as stream:
        stream.setparams((1,2,SR,0,'NONE','not compressed'))
        for x in takes:
            y=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={factor}','-f','s16le','-'],input=x.astype('<f4').tobytes(),stdout=subprocess.PIPE,check=True).stdout
            n=round((len(y)/2/SR+.32)*FPS)
            require(1.7<=n/FPS<=9,'take length')
            stream.writeframes(bytes(2*1200)+y+bytes(2*(n*SR//FPS-1200)-len(y)))
            counts.append(n)
    require(80<=sum(counts)/FPS<=90,'runtime')
    return counts


def clock(frame):
    cs=round(frame*100/FPS)
    return f'0:{cs//6000:02}:{cs//100%60:02}.{cs%100:02}'


def titles(d,counts):
    header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voice,Liberation Serif,72,&H00FFFFFF,&H00FFFFFF,&H00100D09,&H99000000,-1,0,0,0,100,100,0,0,1,3,2,2,55,110,445,1
Style: Scene,DejaVu Sans,37,&H00FFFFFF,&H00FFFFFF,&H20120D05,&HAC0D0906,-1,0,0,0,100,100,1,0,1,2,2,7,60,80,153,1
Style: Brand,DejaVu Sans,29,&H007EDAFF,&H00FFFFFF,&H00120D05,&HAC0D0906,-1,0,0,0,100,100,3,0,1,2,1,7,60,55,101,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    from PIL import ImageFont
    font=ImageFont.truetype('LiberationSerif-Bold.ttf',72)
    def add(a,b,style,line):
        nonlocal header
        header+=f'Dialogue: 0,{clock(a)},{clock(b)},{style},,0,0,0,,{line}\n'
    add(0,sum(counts),'Brand','WHAT HIDES INSIDE   /   RECONSTRUCTION')
    start=0
    for beat,n in zip(d['beats'],counts):
        add(start,start+n,'Scene',beat['label'])
        words=beat['line'].split()
        groups=[]
        while words:
            line=[words.pop(0)]
            while words and len(line)<5 and font.getlength(' '.join(line+[words[0]]))<875:
                line.append(words.pop(0))
            if len(words)==1 and len(line)>=3: words.insert(0,line.pop())
            groups.append(line)
        weights=[sum(2+len(w) for w in group) for group in groups]
        a=start
        for idx,group in enumerate(groups):
            end=start+round(n*sum(weights[:idx+1])/sum(weights))
            require(font.getlength(' '.join(group))<895 and end>a,'caption does not fit')
            j=max(range(len(group)),key=lambda i:len(group[i]))
            group[j]=r'{\c&H56D9FF&}'+group[j]+r'{\c&HFFFFFF&}'
            add(a,end,'Voice',' '.join(group))
            a=end
        start+=n
    (W/'caps.ass').write_text(header)


def audit(d,counts):
    total=sum(counts)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(W/'master.mp4')]))
    v,a=meta['streams']
    require((v['width'],v['height'],v['codec_name'],v['r_frame_rate'])==(1080,1920,'h264','24/1') and int(v['nb_frames'])==total,'video spec')
    require(a['codec_name']=='aac' and abs(float(a['duration'])-total/FPS)<.15,'audio sync')
    analysis=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(W/'master.mp4'),'-af','ebur128=peak=true','-vf','blackdetect=d=0.4,freezedetect=n=-54dB:d=1.4','-f','null','-'],stderr=subprocess.PIPE,text=True,check=True).stderr
    require('freeze_start' not in analysis and 'black_start' not in analysis,'black or frozen footage')
    loudness=float(re.findall(r'I:\s+(-?[0-9.]+) LUFS',analysis)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[0-9.]+) dBFS',analysis)[-1])
    require(-17<=loudness<=-12 and peak<=-.4,'audio mix')
    start=0
    for n in counts:
        for f in [start+n//4,start+3*n//4]:
            im=np.array(Image.open(FRAMES/f'{f:05}.png').convert('L'))
            require(10<im.mean()<246 and im.std()>5,'blank scene')
        start+=n
    record=dict(duration=total/FPS,lufs=loudness,peak=peak,views=len(counts)*2,digest=digest(d),
                video=hashlib.sha256((W/'master.mp4').read_bytes()).hexdigest())
    (W/'qa.json').write_text(json.dumps(record))
    print('Master passed',total,'frames',loudness,'LUFS')


def encode(d,counts):
    titles(d,counts)
    vf=f'scale=1080:1920:flags=lanczos,vignette=PI/5,ass={W}/caps.ass,format=yuv420p'
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',str(FRAMES/'%05d.png'),'-i',str(W/'voice.wav'),'-vf',vf,
                    '-af','loudnorm=I=-14:TP=-1.8:LRA=9','-ar','48000','-c:a','aac','-b:a','160k','-c:v','libx264','-crf','16','-preset','fast','-movflags','+faststart',str(W/'master.mp4')],check=True)
    audit(d,counts)


if __name__=='__main__':
    from prism.voice import load
    W.mkdir(parents=True,exist_ok=True)
    doc=json.loads((W/'today.json').read_text())
    counts=voiceover(doc,load())
    (W/'timing.json').write_text(json.dumps(counts))
    print('Voice complete, rendering',sum(counts),'frames',flush=True)
    # Keep native Blender output and scene data off the public job log.
    with (W/'cycles.log').open('w') as log:
        subprocess.run(['.cycles/bin/python','-m','dispatch.frames'],stdout=log,stderr=log,check=True)
    encode(doc,counts)
