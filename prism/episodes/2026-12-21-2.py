"""A paper garden with two fixed coral discs and interchangeable surroundings."""
from art import *
from styles import sheet,cut
from math import sin,cos,pi
style='paper'
lane='perception'
title='Which Red Circle Is Bigger? The Ebbinghaus Illusion'
query='Ebbinghaus illusion'
tags=['Ebbinghaus illusion','size contrast','optical illusion','Titchener circles']
description='Which red circle looks bigger? Try the Ebbinghaus illusion with two paper flowers. Check the guides, then watch the petals swap sizes. The surrounding shapes can change how large the centre appears. #OpticalIllusion'
hypothesis='Opening on the moving comparison and revealing the guides early gives viewers time to test the illusion again.'
sources=['https://dictionary.apa.org/ebbinghaus-illusion','https://www.illusionsindex.org/i/ebbinghaus-illusion']
beats=[
('Which red circle looks bigger?', ['Which red circle','looks bigger?'],2.15),
('Top or bottom?', ['Top or bottom?'],2.35),
('Watch the petals slide away.', ['Ignore the petals.'],2.65),
('It’s a tie. Both fit the same gap.', ['Same width.','A perfect match.'],3.35),
('So why can they look different?', ['Why the illusion?'],2.55),
('The petals give you something to compare against.', ['Your eyes compare','nearby sizes.'],3.35),
('Next to tiny petals, the centre can look bigger.', ['Small petals can','make it look bigger.'],3.65),
('Big petals can make it look smaller.', ['Big petals can','make it look smaller.'],3.1),
('Now swap the petals. Did your answer flip?', ['Only the petals','changed. Try again.'],3.7)]
stages=['hook','clue','clue','reveal','test','why','why','why','takeaway']
X=511
Y=(442,983)
R=66
ink='#20283c'
@lru_cache(None)
def garden():
    im=sheet(style)
    for side in (0,1):
        for j in range(7):
            angle=(-.85 if j%2 else .95)
            h=210+j*194+side*80
            length=195+35*sin(j)
            points=[]
            for k in range(81):
                a=2*pi*k/80
                x=length*(1-cos(a))/2
                y=47*sin(a)
                u=x*cos(angle)-y*sin(angle)-37
                v=x*sin(angle)+y*cos(angle)+h
                points.append((u if not side else W-u,v))
            cut(im,points,('#286055','#7c9e72','#c9a452')[j%3],9)
    d=ImageDraw.Draw(im)
    for y in Y:
        for j in range(72):
            a=j*pi/36
            r=305
            d.ellipse((X+r*cos(a)-2,y+236*sin(a)-2,X+r*cos(a)+2,y+236*sin(a)+2),'#bc946d')
    return im
@lru_cache(90)
def disc(r,red=False):
    size=2*r+56
    y,x=np.mgrid[:size,:size].astype('float32')-size//2
    dist=np.hypot(x,y)
    shade=np.clip((r-np.hypot(x-5,y-11))/19+.51,0,1)*.36
    shape=np.clip(r+.5-dist,0,1)
    alpha=shape+(1-shape)*shade
    base=(225,44,27) if red else (21,115,121)
    grain=np.random.default_rng(902).normal(0,3.5,x.shape)
    lum=grain-(x+y)*13/r+np.where(dist>r-4,np.where(x+y<0,43,-24),0)
    rgb=np.array(base)+lum[:,:,None]
    rgb=(shape[:,:,None]*rgb+((1-shape)*shade)[:,:,None]*np.array([62,25,29]))/np.maximum(.0001,alpha[:,:,None])
    return Image.fromarray(np.clip(np.dstack([rgb,alpha*255]),0,255).astype('uint8'))
def paste(im,x,y,r,red=False):
    piece=disc(r,red)
    im.paste(piece,(round(x)-r-28,round(y)-r-28),piece.getchannel('A'))
def config(i,p,j):
    travel=.38*(1-ease(p*2.6)) if i==0 else 0
    if i==2:travel=ease(p*1.23)*4
    if i in (3,4):travel=4
    if i==5:travel=(1-ease(p*1.65))*4
    q=1-j
    if i==8:q=q+(1-2*q)*ease((p-.06)*1.5)
    r=round(24+64*q)
    return r,100+82*q+travel*198,R
def verify():
    for i in range(len(beats)):
        for k in range(101):
            for j in range(2):
                r,d,c=config(i,k/100,j)
                assert c==66 and d-r>c and d>=2*r
    assert config(1,0,1)==config(8,1,0)
    assert config(1,0,0)==config(8,1,1)
def scene(t,i,p,length):
    im=garden().copy()
    d=ImageDraw.Draw(im)
    # Each petal travels out sideways on its own half of the page.
    for j,y in enumerate(Y):
        r,dist,c=config(i,p,j)
        for k in range(6):
            a=pi*k/3+(.10*sin(t*2.3))
            offset=dist-(100+82*(r-24)/64)
            x=X+(dist-offset)*cos(a)+(offset if cos(a)>0 else -offset)
            v=y+(dist-offset)*sin(a)
            paste(im,x,v,r)
        paste(im,X,y,c,True)
    if i==2 and p>.36:
        q=ease((p-.36)/.64)
        for sign in (-1,1):
            x=X+sign*181
            d.line((x,306,x,306+815*q),ink,5)
            y=306+815*q
            d.ellipse((x-7,y-7,x+7,y+7),ink)
    if i in (3,4) or i==5 and p<.22:
        q=ease(p*2.4) if i==3 else 1-ease(p*4.55) if i==5 else 1
        if i==4:q=1
        for sign in (-1,1):
            x=X+sign*(R+1+int(114*(1-q)))
            d.line((x,306,x,1121),fill=ink,width=4)
            for y in Y:
                d.line((x,y,x+sign*int(60+27*sin(t*5)),y),ink,5)
        if i==3 and p>.42 or i==4 or i==5 and p<.15:
            for y in Y:
                d.line((X-R+4,y,X+R-4,y),'#ffebbc',4)
                for sign in (1,-1):
                    x=X+sign*(R-6)
                    d.polygon([(x,y),(x-sign*14,y-9),(x-sign*14,y+9)],'#ffebbc')
    if i==3 or i==4:
        for y in Y:
            angle=int(165*t)
            d.arc((X-100,y-100,X+100,y+100),angle,angle+75,ink,6)
            d.arc((X-100,y-100,X+100,y+100),angle+180,angle+255,ink,6)
        d.rounded_rectangle((364,670,660,754),40,ink)
        label(im,512,710,'SAME SIZE',39,'#fff1ba')
    if i in (6,7):
        y=Y[1 if i==6 else 0]
        radius=150 if i==6 else 286
        for sign in (-1,1):
            x=X+sign*(radius+int(16*sin(t*5)))
            d.polygon([(x,y),(x+sign*32,y-20),(x+sign*32,y+20)],ink)
    return im
