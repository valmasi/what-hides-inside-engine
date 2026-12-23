"""Render one silent picture pass for reuse across soundtrack versions."""
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import os,sys,subprocess,time,resource,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from story import *
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'prism'))
from styles import subtitle
import control

@lru_cache
def native():
    src=HERE/'engine.cpp'
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        so=td+'/studio.so'
        subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fPIC','-shared',str(src),'-o',so],check=True)
        lib=ct.CDLL(so)
    f=lib.frame
    f.argtypes=[ct.c_void_p,ct.c_int,ct.c_float,ct.c_float,ct.c_float,ct.c_int]
    f.restype=ct.c_int
    return f

@lru_cache
def font(size,mono=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('Mono' if mono else 'Condensed')+'-Bold.ttf',size)

def picture(n,mode,bare=False,opening=0):
    i,p,a=clock(n)
    if mode=='A': im=control.frame(n/FPS,i,p,a)
    else:
        arr=np.empty((1400,1080,3),dtype='uint8')
        if native()(arr.ctypes.data,i,p,a,n/FPS,opening): raise ValueError('Bad native scene')
        im=Image.new('RGB',(1080,1920),(6,13,23))
        im.paste(Image.fromarray(arr))
    if bare:return im
    draw=ImageDraw.Draw(im)
    accent='#FFBE58'
    draw.text((97,177),chapters[i],font=font(32,True),fill='#E1F0F7',anchor='lm')
    draw.text((907,177),f'{i+1:02} / 18',font=font(25,True),fill=accent,anchor='rm')
    for j in range(18):
        x=98+45*j
        draw.rectangle((x,218,x+36,222),fill=('#FFBE58' if j<i else '#304961'))
        if j==i:draw.rectangle((x,218,x+36*p,222),fill=accent)
    if mode=='A':
        subtitle(im,captions[i],p,'blueprint')
    else:
        for j,s in enumerate(captions[i]):
            f=font(min(70,int(823*66/font(66).getlength(s))))
            assert f.getlength(s)<830
            draw.text((505,1348+86*j),s,font=f,fill=accent if j else '#F2F7FA',anchor='mm')
    return im

def render(mode):
    t=time.monotonic()
    out=mode+'-picture.mp4'
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','4','-crf','16','-pix_fmt','yuv420p',out]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for n in range(cuts[-1]):
            im=picture(n,mode)
            proc.stdin.write(im.tobytes())
            if n%150==0: print(n,round(time.monotonic()-t,2),flush=True)
        proc.stdin.close()
        if proc.wait(): raise RuntimeError(out)
    cpu=resource.getrusage(resource.RUSAGE_SELF)
    children=resource.getrusage(resource.RUSAGE_CHILDREN)
    metrics=dict(wall_seconds=time.monotonic()-t,cpu_seconds=sum(r.ru_utime+r.ru_stime for r in [cpu,children]),parent_peak_kib=cpu.ru_maxrss,largest_child_peak_kib=children.ru_maxrss,frames=cuts[-1],bytes=Path(out).stat().st_size)
    print(metrics)
    Path(mode+'.json').write_text(json.dumps(metrics))

if __name__=='__main__':
    mode=sys.argv[1]
    if mode not in ('A','B'):raise ValueError(mode)
    if (HERE.parent/'PAUSE').exists() or (HERE.parent/'prism/PAUSE').exists():sys.exit('Paused')
    render(mode)
