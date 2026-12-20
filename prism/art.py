"""1080 x 1920 motion graphics. Leave bottom and right edges clear of Shorts controls."""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import numpy as np
import math
W,H=1080,1920
ice='#f0f9ff'
mint='#65f8ed'
gold='#ffc46a'
def clamp(x):return min(1,max(0,x))
def ease(x):
    x=clamp(x)
    return x*x*(3-2*x)
@lru_cache(None)
def font(n,mono=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('Mono' if mono else 'Condensed')+'-Bold.ttf',n)
def label(im,x,y,s,n,c=ice,limit=855,mono=False):
    d=ImageDraw.Draw(im)
    while font(n,mono).getlength(s)>limit and n>17:n-=1
    d.text((x,y),s,fill=c,font=font(n,mono),anchor='mm')
@lru_cache(None)
def field():
    y,x=np.mgrid[0:H,0:W].astype('float32')
    u=np.exp(-((x-390)**2+(y-870)**2)/375000)
    v=np.exp(-((x-1040)**2+(y-350)**2)/335000)
    noise=np.random.default_rng(173).normal(0,1.1,x.shape)
    bg=Image.fromarray(np.clip(np.stack([5+7*u+13*v,10+24*u+7*v,24+36*u+18*v],-1)+noise[:,:,None],0,255).astype('uint8'))
    return bg
stars=np.random.default_rng(51).uniform(size=(150,4))
def canvas(t):
    im=field().copy()
    d=ImageDraw.Draw(im,'RGBA')
    for x,y,z,a in stars:
        px=x*W+9*math.sin(z*t*.75+a*10)
        py=(y*H-t*(5+7*z))%H
        r=1+z
        d.ellipse((px-r,py-r,px+r,py+r),fill=(160,220,255,int(35+52*a+25*math.sin(t+20*z))))
    return im
@lru_cache(maxsize=80)
def sphere(r,palette):
    q=4*r
    y,x=np.mgrid[-q:q+1,-q:q+1]/r
    z=x*x+y*y
    dark,mid,bright=palette
    surface=np.clip(.63-.35*y-.25*x-.37*z+.5*np.exp(-((z-.87)**2)/.014),0,1)
    spec=np.exp(-((x+.32)**2+(y+.43)**2)/.055)
    rim=np.exp(-((z-.93)**2)/.006)
    glow=.36*np.exp(-z*.36)+.47*np.exp(-z)
    a=np.clip((1-np.sqrt(z))*r+.5,0,1)
    alpha=a+(1-a)*glow
    rgb=np.array(mid)+(np.array(dark)-np.array(mid))*(1-surface[:,:,None])
    rgb+=(np.array(bright)-np.array(mid))*surface[:,:,None]**3
    rgb+=spec[:,:,None]*135+rim[:,:,None]*45
    rgb=(a[:,:,None]*rgb+(1-a[:,:,None])*glow[:,:,None]*np.array(mid))/np.maximum(alpha[:,:,None],.00001)
    return Image.fromarray(np.clip(np.dstack((rgb,255*alpha)),0,255).astype('uint8'))
AQUA=((2,76,133),(0,219,230),(197,255,249))
AMBER=((148,40,7),(255,150,16),(255,246,183))
def ball(im,x,y,r,palette=AQUA,opacity=1):
    pic=sphere(r,palette)
    a=pic.getchannel('A')
    if opacity<1:a=a.point(lambda v:v*clamp(opacity))
    im.paste(pic,(round(x)-4*r,round(y)-4*r),a)
def captions(im,lines,p):
    for i,line in enumerate(lines):
        y=1350+i*86+round(15*(1-ease(p*9)))
        label(im,511,y,line,69,ice if i==0 else mint,864)
