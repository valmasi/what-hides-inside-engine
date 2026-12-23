"""A popcorn kernel under a cinema spotlight. Stylised cutaway, slow motion and matched replay."""
from math import sin,cos,pi,tau,sqrt
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from art import ease,clamp,font
from studio import ball,brick,view,metal,disc

engine='v2'
style='cinematic'
lane='perception'
subject='Food science • moisture, steam pressure and popcorn'
angle='seasonal'
signal_url='https://showroomcinema.org.uk/festivals/christmas-2026'
signal_date='2026-12-23'
visual_hook='A white flake springs into the air beside a stubborn amber kernel. Rewind through the shell.'
condition='Use the same heat and starting moisture. Change only whether the shell has a small leak.'
consequence='Airtight storage in a cool cupboard helps unpopped kernels keep the moisture they need to pop.'
techniques=['matched slow-motion replay','macro cutaway','orbit around expanding starch','match cut to a cinema carton']
hypothesis='A moving choice in the first second and early proof inside the shell will sustain curiosity about the kernel that stayed shut.'
title='Why Does Popcorn Pop?'
alternatives=['What Makes Popcorn Fluffy?', 'Why Do Some Kernels Never Pop?']
query='Why does popcorn pop'
description=('Why does popcorn pop? Trapped steam builds pressure until the shell bursts. See how starch puffs up, why some kernels stay hard and how to store unpopped kernels. '
             'Original animation with synthetic narration. Simplified slow motion. Blue dots represent moisture. #Popcorn #FoodScience')
tags=['how popcorn pops','unpopped kernels','popcorn science','why popcorn is fluffy']
sources=['https://www.exploratorium.edu/food/popping-popcorn',
         'https://ag.purdue.edu/news/2020/02/whats-under-the-shell-of-this-popular-snack.html',
         'https://www.popcorn.org/Recipes/Preparing-Perfect-Popcorn']
beats=[
 ('Why does popcorn pop?', ['Why does popcorn pop?'],2.25),
 ('Trapped steam bursts the shell.', ['Trapped steam','bursts the shell.'],2.9),
 ('See those blue dots? That’s water.', ['Blue dots show water','inside the kernel.'],2.95),
 ('And the fluffy white bit? That’s starch!', ['The fluffy white part','is starch!'],3.1),
 ('Let’s rewind. Heat softens the starch.', ['Rewind. Heat softens','the starch.'],3.15),
 ('Some water turns to steam.', ['Some water','turns to steam.'],3.0),
 ('The tough shell holds it in.', ['The tough shell','traps the steam.'],3.1),
 ('Pressure builds until the shell splits.', ['Pressure builds.','The shell splits.'],3.25),
 ('Steam expands and puffs up the starch.', ['Expanding steam','puffs up the starch.'],3.35),
 ('It cools into a crunchy foam.', ['It cools into','a crunchy foam.'],3.05),
 ('So why did this one stay shut?', ['Why did this one','stay shut?'],3.1),
 ('Same heat. But one shell has a tiny crack.', ['Same heat.','One tiny crack.'],3.55),
 ('Now steam can sneak out early.', ['Steam can escape','through the crack.'],3.2),
 ('Now there might not be enough pressure to pop.', ['Pressure may stay','too low to pop.'],3.45),
 ('Even intact kernels can get too dry.', ['Even whole kernels','can get too dry.'],3.45),
 ('Store unpopped kernels in an airtight jar.', ['Unpopped kernels','go in an airtight jar.'],3.4),
 ('A cool cupboard helps keep that moisture in, ready for the next pop!', ['A cool cupboard helps','keep moisture for popping.'],4.9)]
stages=['hook','clue','clue','reveal']+['why']*12+['takeaway']
shots=['Spotlight tracks a burst beside a dud','Section opens along a jagged seam','Follow moisture through a kernel',
       'Orbit a popped flake with a gold shell remnant','Reverse the expansion into a fresh section','Close in on water turning to vapour',
       'Track a vapour trail to the intact wall','Push outwards until the shell separates','Orbit the expanding foam',
       'Dive into a pocket of the cooled flake','Pull back from a striped cinema carton to the leftover kernel',
       'Align two cutaways over equal heat','Macro view through the nick','Replay both outcomes in sync',
       'Time lapse of uncovered kernels losing moisture','Screw a lid over a glass storage jar',
       'Close the cupboard, then match cut to a later carton filling']
views=['studio' if i in (2,3,8) else 'style' for i in range(len(beats))]
cues={0:'tick',3:'spark',8:'pulse',13:'turn',16:'air'}
cream='#fff7dd'
mint='#78f6ff'
gold='#ffbf45'
coral='#ff6541'
ink='#120e22'
def label(d,x,y,s,c=cream,n=38):
    d.text((x,y),s,font=font(n,True),anchor='mm',fill=c)
def oval(d,x,y,r,c,k=1):
    d.ellipse((x-r,y-r*k,x+r,y+r*k),fill=c)
def glow(im,x,y,r,c,a):
    # Radial falloff confined to each light.
    r=round(r)
    m=np.linspace(-1,1,2*r,dtype=np.float32)**2
    mask=Image.fromarray((np.maximum(0,1-m[:,None]-m)**3*a).astype('uint8'))
    im.paste(c,(round(x)-r,round(y)-r,round(x)+r,round(y)+r),mask)
def room(t,cool=False):
    im=base[cool].copy()
    d=ImageDraw.Draw(im,'RGBA')
    for j in range(45):
        x=51+(j*103+26*sin(t*.6+j))%956
        y=1150-(j*57+t*(18+j%11))%910
        oval(d,x,y,1+j%4,(255,206,118,52+int(29*sin(j+t))))
    return im
def stock(cool):

    y,x=np.mgrid[0:480,0:270]
    haze=np.exp(-((x-122)/121)**2-((y-186)/109)**2)
    beam=np.clip(1-abs((x-25)-.48*y)/(1+y*.43),0,1)*np.exp(-((y-183)/140)**2)
    col=[26,62,86] if cool else [94,21,38]
    rgb=np.array([9,7,24])+haze[:,:,None]*col+beam[:,:,None]*[37,22,17]
    return Image.fromarray(rgb.astype('uint8')).resize((1080,1920))
base=[stock(False),stock(True)]
def make_seed():
    y,x=np.mgrid[-1:1:600j,-1:1:540j]
    u=(x+.09*y)/(1-.27*y-.095*y*y)
    q=1-(u/.925)**2-((y+.11)/.865)**2
    z=np.sqrt(q.clip(0))
    light=(.46*z-.39*u-.57*y).clip(0,1)
    s=np.exp(-((u+.43)**2/.043+(y+.62)**2/.015))
    grain=np.sin(47*u+y*9)*3+np.cos(26*u-2*y)*4
    germ=np.exp(-((u-.17)**2/.087+(y-.34)**2/.133))
    rgb=np.stack([133+128*light+36*z,38+138*light+17*z,8+17*light+8*z],2)+s[:,:,None]*[75,121,148]+germ[:,:,None]*[65,93,44]+grain[:,:,None]
    return Image.fromarray(np.dstack([rgb.clip(0,255),255*(q*45).clip(0,1)]).astype('uint8'))
seed=make_seed()
def kernel(im,x,y,r):
    r=round(r)
    tile=seed.resize((2*r,round(2.22*r)),Image.Resampling.BILINEAR)
    im.paste(tile,(round(x-r),round(y-r*1.11)),tile)
def puff_tile():
    im=Image.new('RGBA',(700,700))
    d=ImageDraw.Draw(im)
    for j in range(26):
        a=j*2.4
        s=206*(1-j/27)**.73*(.81+.28*sin(3*a+.3))
        x,y=350+cos(a)*s,349+sin(a)*s*.88
        r=70+int(61*sin(17*j)**2)
        for f in range(36,0,-1):
            k=f/36
            c=(min(255,300-int(100*k*k)),min(252,267-int(115*k**3)),max(50,int(224-150*k**3)))
            oval(d,x-(1-k)*r*.28,y-(1-k)*r*.46,r*k,c,.91)
    d.polygon([(213,477),(348,514),(448,475),(363,558),(288,540)],'#b55218')
    d.polygon([(213,477),(324,511),(288,540)],gold)
    return im
flake=puff_tile()
def puff(im,x,y,r,angle=0):
    r=max(1,int(r))
    f=flake.resize((r*2,r*2),Image.Resampling.BILINEAR)
    if angle:f=f.rotate(angle,Image.Resampling.BILINEAR)
    im.paste(f,(round(x-r),round(y-r)),f)
def flash(d,x,y,r,u):
    if u>=1:return
    for j in range(16):
        a=j*tau/16
        rho=r*(.63+u*.79+j%3*.06)
        end=rho+r*.28*(1-u)
        d.line((x+rho*cos(a),y+rho*sin(a),x+end*cos(a),y+end*sin(a)),gold,round(10*(1-u))+1)
def stage(d,y):
    d.rounded_rectangle((47,y,973,y+103),51,fill='#211831')
    d.line((98,y,915,y),'#e5834c',6)
    for j in range(5):
        d.line((163,y+30+j*10,864,y+30+j*10),'#533043',2)
def intro(im,d,p):
    # A defocused striped carton sets the scale behind the two kernels.
    for j in range(7):
        x=-41+68*j-52*p
        d.polygon([(x,397),(x+69,397),(x*.73+51,894),(x*.73,894)],['#822038','#b89276'][j%2])
    for j in range(11):
        puff(im,14+37*j-52*p,367-58*sin(j*pi/10)**2+26*sin(5*j),70,j*33)
    d.rounded_rectangle((-66,381,448-52*p,419),15,fill='#ffc482')
    im.paste(im.crop((0,200,472,918)).filter(ImageFilter.GaussianBlur(9)),(0,200))
    stage(d,1035)
    kernel(im,773,923,105)
    u=clamp(p*1.59+.075)
    r=95+152*ease(u*3)
    x=397+61*u
    y=945-85*ease(u*3)-369*4*u*(1-u)-63*abs(sin(13*max(0,p-.582)))*clamp(1-(p-.582)*2.6)
    glow(im,x,y,331,gold,78)
    puff(im,x,y,r*(1+.025*sin(16*p)),u*151+10*sin(17*p))
    flash(d,x,y,257,clamp(u*1.43))
    if u>=1:
        # Landing is carried by the main flake's shadow.
        oval(d,x,1035,123+22*sin(13*p),'#f69051',.044)
    for j in range(13):
        a=j*2.4
        v=(p*1.5+j*.09)%1
        oval(d,374+cos(a)*317*v,853-500*v+331*v*v+sin(a)*117*v,3+7*(1-v),gold)
def arrow(d,x,y,a,l,w=8):
    def point(u,v):return x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v
    d.line([point(0,0),point(l-14,0)],"#00436d",w)
    d.polygon([point(l,0),point(l-25,-14),point(l-25,14)],"#00436d")
def cut(im,d,x,y,r,p,leak=False,push=False,burst=0,dry=0):
    if burst>.89:
        puff(im,x,y-r*.74*burst,r*burst*1.11,39*burst)
        return
    kernel(im,x,y,r*1.15)
    # A schematic section through a round part of the kernel.
    oval(d,x,y,r,'#bd5019',1.035)
    oval(d,x,y,r*.946,gold,1.035)
    oval(d,x,y,r*.883,'#ef8f33',1.035)
    oval(d,x,y,r*.84,'#ffd583',1.035)
    for j in range(29):
        a=j*2.4+p*.25
        rr=sqrt((j+1)/32)*.73*r
        xx,yy=x+rr*cos(a),y+rr*sin(a)
        oval(d,xx,yy,r*(.071+.010*sin(6*p+j)),'#f6b762')
        oval(d,xx-3,yy-4,r*.049,'#ffebad')
    for j in range(18):
        if j<round(14*dry):continue
        a=j*2.4+.35*sin(5*p+j)
        rr=r*(.18+.49*(.5+.5*sin(j+5*p)))
        xx,yy=x+rr*cos(a),y+rr*sin(a)
        oval(d,xx,yy,r*.055,'#045d92')
        oval(d,xx-1,yy-2,r*.039,'#31defa')
        oval(d,xx-r*.014,yy-r*.018,r*.014,cream)
    if push:
        for j in range(8):
            a=j*pi/4
            arrow(d,x+cos(a)*.46*r,y+sin(a)*.46*r,a,r*(.24+.13*p),max(5,int(.04*r)))
    if leak or burst:
        w=.035 if leak else .04+.47*burst
        d.polygon([(x-r*w,y-r*1.16),(x+r*w,y-r*1.24),(x+r*w*.4,y-.83*r),(x-r*w*.45,y-r*.76)],ink)
        for j in range(14):
            u=(p*1.75+j/14)%1
            xx=x+sin(9*u)*u*.15*r
            yy=y-r*(.86+u*.68)
            oval(d,xx,yy,(.053-.031*u)*r,mint)
    if burst:
        puff(im,x,y-r*.74*burst,r*burst*1.11,39*burst)
def heat(d,x,y,r,t):
    for j in range(-2,3):
        pts=[(x+j*r*.31+7*sin(k*.42-8*t),y-k*3) for k in range(24)]
        d.line(pts,coral,8)
def studio(i,p):
    frost=metal((255,238,181),.08,.47)
    white=metal((255,250,217),.07,.47)
    amber=metal((255,133,14),.28,.22)
    cyan=metal((26,192,255),.20,.58)
    if i==2:
        parts=[disc((0,0,-.28),(0,0,1),1.71,.51,amber,1.48),
               disc((0,0,-.31),(0,0,1),1.52,.33,frost)]
        for j in range(35):
            a=j*2.4
            r=1.32*sqrt(j/35)
            parts.append(ball((r*cos(a),r*sin(a),-.08),.19,white))
        for j in range(12):
            a=j*2.4+.15*sin(5*p+j)
            r=.28+1.0*sqrt(j/12)
            parts.append(ball((r*cos(a),r*sin(a),.25+.07*sin(j+6*p)),.115,cyan))
        return view(parts,yaw=.52-.92*p,pitch=.24-.29*p,distance=9,scale=198+44*p)
    f=.39+.61*ease(p*1.63) if i==8 else 1
    parts=[]
    for j in range(40):
        a=j*2.4
        v=1-2*(j+.5)/40
        r=sqrt(1-v*v)*(.83+.21*sin(8*j)+.11*sin(3*a))
        parts.append(ball((f*r*cos(a),f*v,f*r*sin(a)),f*(.53+.18*sin(3*j)),white if j%4 else frost))
    for j in range(5):
        parts.append(brick(((j-2)*.16*f,(-1.1+.06*abs(j-2))*f,.99*f),(.25*f,.27*f,.36*f),amber,(j-2)*.21))
    return view(parts,yaw=-.65+1.39*p,pitch=-.11+.19*sin(pi*p) if i==3 else .56-.39*p,distance=9,scale=233+22*p,warm=True)

def cinema(im,d,p,final=False):
    # Projector haze and velvet rails behind a striped carton.
    for j in range(5):
        x=116+j*203-17*p
        d.rounded_rectangle((x-88,420,x+88,895),71,fill='#4d182b',outline='#702034',width=7)
    stage(d,1112)
    x=427 if not final else 509
    y=650+22*p
    d.polygon([(x-231,y),(x+231,y),(x+162,1109),(x-162,1109)],cream)
    for j in range(-3,4):
        d.polygon([(x+64*j-18,y),(x+64*j+18,y),(x+45*j+12,1109),(x+45*j-12,1109)],'#e7403f')
    for j in range(15):
        xx=x+((j*97)%390)-195
        yy=y-11-(j%4)*47+abs(xx-x)*.22+28*sin(2*j)
        puff(im,xx,yy+sin(j+7*p)*7,85+j%4*6,j*19)
    d.rounded_rectangle((x-243,y,x+243,y+34),15,fill='#ffdbaf')
    oval(d,x,868,139,ink,.67)
    label(d,x,861,'POP!',cream,72)
    if not final:
        kernel(im,788+54*ease(p),1031,77)
        if p>.22:
            r=103+11*sin(11*p)
            d.arc((819-r,1021-r,819+r,1021+r),-86,-86+350*ease((p-.22)*2),mint,6)
    else:
        for j in range(4):
            q=clamp((p-j*.108)*1.66)
            if 0<q<1:
                puff(im,x-141+j*98,559-134*4*q*(1-q),45+47*q,195*q)
def storage(im,d,p,sealed):
    y=544
    x=511
    d.rounded_rectangle((133,386,890,1164),22,fill='#281f33',outline='#95674d',width=15)
    for j in range(2):
        d.rectangle((150+j*702,413,180+j*702,1129),fill='#563846')
    d.rounded_rectangle((147,1083,876,1126),7,fill='#be8860')
    d.rounded_rectangle((311,y+28,711,1080),65,fill='#1a3c4e',outline='#8ed4de',width=8)
    d.rectangle((346,y-10,676,y+85),fill='#1a3c4e',outline='#8ed4de',width=7)
    for j in range(4):
        for k in range(5):
            xx=369+70*k+10*sin(4*j+k)
            yy=1016-j*79+sin(k*3+j)*15
            kernel(im,xx,yy,45)
    d.rounded_rectangle((330,652,341,957),5,fill='#ccfcfc')
    if sealed:
        z=y-43-141*(1-ease(2*p))
        d.rounded_rectangle((320,z,702,z+76),17,fill='#ff5341',outline='#ff9972',width=5)
        for j in range(15):
            xx=343+(j*22+77*ease((p-.5)*2))%342
            d.line((xx,z+16,xx,z+60),'#aa2734',6)
        for j in range(8):
            oval(d,401+31*j,684+11*sin(7*p+j),9,mint)
    else:
        for j in range(19):
            u=(j/19+p*.86)%1
            oval(d,x+116*sin(j*3+u*.86),725-323*u,13-9*u,mint)
def scene(t,i,p,length):
    if views[i]=='studio':return studio(i,p)
    im=room(t,i in (5,6,9,12,14,15,16))
    d=ImageDraw.Draw(im)
    if i==0:intro(im,d,p)
    elif i in (1,4,5,6,7,12):
        labels={1:'INSIDE A KERNEL',4:'REWIND',5:'WATER TO STEAM',6:'SEALED',7:'SLOW MOTION',12:'THE LEAK'}
        label(d,511,282,labels[i],mint)
        b=ease((p-.46)*2.2) if i==1 else 1-ease(p*2.2) if i==4 else .53*ease((p-.71)*3.5) if i==7 else 0
        r=237+22*ease(p) if i!=12 else 327
        y=795 if i!=12 else 899
        if i==5:r=268+113*ease(p)
        if i==6:r=381-141*ease(p)
        glow(im,510,y,445,coral,84)
        cut(im,d,510,y,r,p,i==12,i in (1,6,7),b,dry=.84*p if i==12 else 0)
        if i in (4,7):heat(d,510,1191,239,t)
        if i==5:
            for j in range(12):
                u=(p*1.3+j/12)%1
                xx=510+r*.48*sin(j*4+u)
                yy=y+r*(.51-1.02*u)
                z=10+u*26
                d.ellipse((xx-z,yy-z,xx+z,yy+z),outline='#0386ba',width=7)
    elif i==9:
        label(d,510,286,'INSIDE THE PUFF',mint)
        puff(im,477,781,405+52*p,12*p)
        r=111+67*ease(p)
        x,y=666,622+21*p
        oval(d,x,y,r,cream)
        for j in range(31):
            a=j*2.4
            g=.78*r*sqrt(j/31)
            xx=x+cos(a)*g
            yy=y+sin(a)*g
            oval(d,xx,yy,r*(.089+.065*sin(j)**2),'#dea354')
            oval(d,xx+2,yy+5,r*.078,'#9e5c39')
        d.ellipse((x-r,y-r,x+r,y+r),outline=mint,width=11)
    elif i==10:cinema(im,d,p)
    elif i in (11,13):
        label(d,510,331,'SAME HEAT',cream,43)
        for j in range(2):
            x=290+j*426
            label(d,x,464,['SEALED','CRACKED'][j],gold if not j else mint,37)
            f=ease((p-.24)*2.85) if i==13 and not j else 0
            if f<1:cut(im,d,x,789,167,p,bool(j),not j and i==13,dry=j*.85*p)
            if f>0:
                puff(im,x,789-70*sin(pi*f),70+151*f,79*f)
                flash(d,x,789,184,f)
            heat(d,x,1122,181,t)
        stage(d,1149)
    elif i in (14,15):
        label(d,510,291,'OVER TIME' if i==14 else 'STORAGE',mint)
        storage(im,d,p,i==15)
    elif i==16:
        if p<.5:
            label(d,510,291,'COOL CUPBOARD',mint)
            storage(im,d,.82+.18*p,True)
            w=int(379*ease((p-.21)/.29))
            for x in (132,890-w):
                d.rectangle((x,383,x+w,1167),fill='#754538')
                if w>55:oval(d,x+(w-35 if x==132 else 35),755,16,gold)
        else:
            label(d,510,284,'NEXT FILM NIGHT',gold)
            cinema(im,d,2*p-1,True)
    return im

def verify():
    assert len(beats)==len(views)==len(shots)==17
    assert 50<=sum(k[2] for k in beats)<=56
    for k in range(101):
        p=k/100
        # Bounded tracer paths. Remaining blue marks show retention, not a pressure scale.
        assert .18+.49*(.5+.5*sin(p*5))+.055<.84
        assert 18-round(14*.85*p)<=18
        assert 18-round(14*.85*p)>=18-round(14*.85*min(1,p+.01))
        assert .39<=.39+.61*ease(p*1.63)<=1
        for i in (2,3,8):
            a=studio(i,p)
            assert 1<=len(a.parts)<=50
            assert all(q[7]>0 for q in a.parts if q[0]==3)
    # Same idealised heat input. Venting can keep pressure below rupture.
    def excess(k,loss):
        level=0
        for _ in range(k):level=level*(1-loss)+.02
        return level
    assert excess(0,0)==excess(0,.12)
    assert excess(65,0)>1>excess(65,.12)
