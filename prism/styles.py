"""Procedural materials for custom scenes. Compose these layers using each episode's geometry."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from functools import lru_cache
from art import W,H,label,ease
INK={'block3d':('#111930','#6efbda'),'paper':('#221735','#ffdc73'),'blueprint':('#ffffff','#ffbc56'),
     'print':('#231d31','#ff7967'),'cinematic':('#f4fbff','#69fbef')}
@lru_cache(None)
def stock(style):
    y,x=np.mgrid[:H,:W].astype(np.float32)
    grain=np.random.default_rng(872).normal(0,1.0,(H,W))
    if style=='paper':
        rgb=(255,237,204)
        v=-12*((x-W*.35)**2+(y-730)**2)/1e6+grain*3.7
    elif style=='blueprint':
        rgb=(8,34,67)
        v=15*np.exp(-((x-515)**2+(y-720)**2)/350000)+grain
        for d,q in [(42,6),(210,11)]:
            v+=(np.minimum(x%d,y%d)<2)*q
    elif style=='print':
        rgb=(250,225,173)
        v=-16*(((x+y)%14-7)**2+((x-y)%14-7)**2<11)+grain*3.3
    else:
        rgb=(4,7,22)
        v=27*np.exp(-((x-340)**2+(y-724)**2)/250000)+grain
    return Image.fromarray(np.clip(v[:,:,None]+np.array(rgb),0,255).astype('uint8'))
def sheet(style):
    return stock(style).copy()
def cut(im,points,colour,lift=12):
    # Tall paper shapes cast softer, longer shadows. Limit blur to the local layer.
    x,y=zip(*points)
    pad=4*lift+6
    l,u=int(min(x))-pad,int(min(y))-pad
    mask=Image.new('L',(int(max(x))-l+pad,int(max(y))-u+pad))
    ImageDraw.Draw(mask).polygon([(a-l,b-u) for a,b in points],105)
    im.paste('#291736',(l+lift//2,u+lift),mask.filter(ImageFilter.GaussianBlur(lift*.5)))
    d=ImageDraw.Draw(im)
    d.polygon([(a,b+4) for a,b in points],'#a9533c')
    d.polygon(points,colour)
    d.line(points[:2],'#ffefce',3)
def trace(im,points,p,colour='#7ce4ff',width=5):
    # Constant speed across line segments of unequal lengths.
    a=np.asarray(points,dtype=float)
    length=np.linalg.norm(np.diff(a,axis=0),axis=1)
    remain=ease(p)*length.sum()
    d=ImageDraw.Draw(im)
    for start,end,n in zip(a,a[1:],length):
        if n<=0:continue
        tip=start+(end-start)*min(remain/n,1)
        d.line([tuple(start),tuple(tip)],colour,width)
        remain-=n
        if remain<=0:break
def screen(im,points,colour,offset=7):
    d=ImageDraw.Draw(im)
    d.polygon([(x+offset,y+offset) for x,y in points],'#f6533d')
    d.polygon(points,colour,outline='#231d31',width=7)
def subtitle(im,lines,p,style):
    dark,accent=INK[style]
    d=ImageDraw.Draw(im)
    y=1350+round(11*(1-ease(p*8)))
    if style in ('print','paper','block3d'):
        d.rounded_rectangle((66,1285,951,1502),16,fill=dark)
        dark='#fff7e2'
    for i,line in enumerate(lines):
        label(im,507,y+i*86,line,68,dark if i==0 else accent,838)
