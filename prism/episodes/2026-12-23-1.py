"""Follow a ringing bell around a listener. Overhead timing model, no stereo test."""
from math import pi, sin, cos, atan2, acos, hypot
from PIL import ImageDraw
from art import label, ease, clamp
from styles import sheet, trace

style='blueprint'
lane='nature'
subject='Brain science and hearing • locating a sound'
angle='seasonal'
signal_url='https://www.ucbells.org/events/20261223-fksff'
signal_date='2026-12-24'
visual_hook='A swinging gold bell sends a wave around a winter hat. Which ear will light up first?'
hypothesis='A moving prediction and early proof of the nearer ear winning will keep viewers through the head turn and hidden phone test.'
query='How do you locate sound'
title='How Do You Locate Sound? The Two-Ear Trick'
description=('How do you locate sound? Your brain compares when sound reaches each ear and how loud it is. '
             'Follow a winter bell in slow motion, then see how a head turn can help you find a ringing phone. '
             'Original animation with synthetic narration. Simplified overhead model of direct sound, with exaggerated timing and a mono soundtrack.\n\n#DirectionalHearing #BrainScience')
tags=['sound localisation','sound localization','how two ears work','binaural hearing','finding a sound']
sources=['https://bhsl.waisman.wisc.edu/bhsl-basics/c1-spatial-hearing-how-it-works/',
         'https://www.cns.nyu.edu/~david/courses/perception/lecturenotes/localization/localization.html']
beats=[
 ('How do you locate sound?', ['How do you','locate sound?'],2.1),
 ('Your brain compares timing and loudness.', ['Your brain compares','timing and loudness.'],3.1),
 ('Here, the right ear hears it first.', ['Right ear','hears it first.'],2.9),
 ('Surprise! It can sound louder there too.', ['It can sound louder','on the right, too!'],3.0),
 ('Follow the sound around your head.', ['Follow the sound','around your head.'],3.0),
 ('The longer route delays the sound.', ['Longer path,','later arrival.'],3.0),
 ('Your head also blocks some sound.', ['Your head blocks','some sound.'],3.0),
 ('Especially the high notes. Now, a puzzle!', ['Especially high notes.','Now, a puzzle!'],3.2),
 ('Move the bell straight ahead.', ['Bell straight ahead.','Which ear wins?'],2.8),
 ('Both ears get the sound together.', ['Both ears hear it','at the same time.'],3.0),
 ('Put it behind you. Another tie!', ['Straight behind you?','Another tie!'],3.0),
 ('Timing alone can’t tell front from back.', ['Same timing.','Front or back?'],3.1),
 ('Keep the bell in front. Turn right.', ['Bell in front.','Turn your head right.'],3.2),
 ('Now your left ear hears it first!', ['Left ear hears it first.','The bell stayed put!'],3.0),
 ('With the bell behind, the right ear wins!', ['Bell behind you.','Right ear hears it first!'],3.3),
 ('So, where’s that ringing phone?', ['Where’s that','ringing phone?'],3.0),
 ('Turn right. Your right ear hears it first!', ['Turn right. This time,','right ear hears it first.'],3.5),
 ('That points behind you. Found your phone!', ['That points behind you.','There’s your phone!'],3.5)
]
shots=['Bell swinging beside a pompom','Cutaway to paired ear signals','Slow pulse to near ear',
       'Enlarge two sound meters','Track a wave over the crown','Unroll both routes onto a time ruler',
       'Acoustic shadow in section','Zoom into high note comparison','Slide bell to front',
       'Twin wavefronts','Orbit to rear and replay','Flip the source across the ears',
       'Overhead right turn','Trace front routes','Matched reverse test','Scan winter living room',
       'Track concealed ring to right ear','Turn back to reveal phone on sofa']
stages=['hook','clue','clue','reveal']+['why']*13+['takeaway']
N='#071d3b'
W='#eefaff'
A='#5df8ef'
C='#45bbff'
G='#ffbf39'
O='#ff7759'
D='#386188'
T='#126386'
P='#ffcf9c'

def disc(d,x,y,r,fill,edge=None,w=3):
    d.ellipse((x-r,y-r,x+r,y+r),fill,edge,w)

def pos(x,y,r,a):
    return x+r*cos(a),y+r*sin(a)

def bell(d,x,y,r,t):
    a=.32*sin(7*t+.45)
    def q(u,v):
        return x+r*(u*cos(a)-v*sin(a)),y+r*(v*cos(a)+u*sin(a))
    def poly(pts,c,e=None):
        d.polygon([q(*z) for z in pts],c,e,max(1,int(r*.035)))
    disc(d,*q(0,-.82),.153*r,None,G,max(4,int(.07*r)))
    for side in [-1,1]:
        poly([(0,-.76),(.45*side,-1.03),(.59*side,-.74),(.46*side,-.56)],'#e73f51',O)
    disc(d,*q(0,-.72),.12*r,O,W,2)
    disc(d,*q(.25*sin(8*t),.62),.21*r,'#d95c22',W,3)
    pts=[(-.8,.53),(-.56,.22),(-.49,-.26)]
    pts.extend([(.49*cos(pi+k*pi/24),-.26+.45*sin(pi+k*pi/24)) for k in range(25)])
    poly(pts+[(.56,.22),(.8,.53)],G,'#ffecab')
    poly([(.04,-.68),(.32,-.53),(.46,-.24),(.52,.23),(.7,.49),(.15,.49),(.32,.12),(.28,-.36)],'#e2821d')
    poly([(-.4,.1),(-.36,-.28),(-.27,-.48),(-.12,-.51),(-.23,-.2),(-.23,.1)],'#fff5be')
    poly([(-.79,.38),(.79,.38),(.88,.6),(-.88,.6)],'#ffcf44',W)
    for s in (-1,1):
        for j in range(2):
            h=r*(.93+.18*j+.05*sin(t*7))
            base=0 if s==1 else 180
            d.arc((x-h,y-h,x+h,y+h),base-19,base+19,W,max(3,int(r*.045)))

def pulse(d,x,y,r,t,col=A):
    for j in range(3):
        u=(t*.79+j/3)%1
        disc(d,x,y,r*(.31+u*.69),None,col,round(2+7*(1-u)))

def hat(d,x,y,r,a,lit=(0,0),brain=False):
    def q(u,v):
        return x+r*(u*cos(a)-v*sin(a)),y+r*(v*cos(a)+u*sin(a))
    def stroke(points,col,w):
        d.line([q(*z) for z in points],col,max(2,int(w*r)),joint='curve')
    # Nose and ears rotate with the head. A white wedge always points forward.
    d.polygon([q(-.21,-.87),q(0,-1.29),q(.21,-.87)],P,W,3)
    disc(d,x,y,r,'#c7563f',P,6)
    for j,s in enumerate((-1,1)):
        u,v=q(s,0)
        if lit[j]>.03:
            disc(d,u,v,r*(.23+.12*lit[j]),None,A,8)
        disc(d,u,v,.203*r,A if lit[j]>.04 else P,W,4)
        stroke([(1.02*s,-.1),(1.10*s,-.04),(1.07*s,.07),(1.00*s,.02)],N,.046)
    disc(d,x,y,.934*r,'#087c96',A,5)
    if brain:
        for s in [-1,1]:
            disc(d,*q(.32*s,0),.414*r,"#ff887c")
            for k in range(6):
                b=-1.27+k*.51
                disc(d,*q(s*(.14+.26*cos(b)),.49*sin(b)),.265*r,'#ff887c',P,4)
            stroke([(.10*s,-.62),(.29*s,-.36),(.16*s,-.09),(.39*s,.15),(.17*s,.48)],'#a73756',.054)
            stroke([(s*.97,0),(s*.72,0),(s*.52,.14)],W,.04)
    else:
        for k in range(20):
            a0=k*pi/10
            stroke([(cos(a0)*.27,sin(a0)*.27),(cos(a0+.14)*.57,sin(a0+.14)*.57),(cos(a0)*.9,sin(a0)*.9)],T if k%2 else '#27adba',.063)
        disc(d,x,y,.76*r,None,W,max(4,int(.075*r)))
        disc(d,x,y,.65*r,None,'#ef4858',max(5,int(.104*r)))
        for j in range(9):
            b=a+j*2*pi/9
            disc(d,*pos(x,y,.19*r,b),.13*r,W)
        disc(d,x,y,.18*r,'#c4eef6')
    d.polygon([q(0,-1.49),q(.18,-1.23),q(-.18,-1.23)],W)

def route(x,y,r,a,source,s):
    # Shortest exterior path to each ear on an ideal circular head.
    sx,sy=source
    b=atan2(sy-y,sx-x)
    e=a+(pi if s<0 else 0)
    delta=(e-b+pi)%(2*pi)-pi
    tangent=acos(r/hypot(sx-x,sy-y))
    start=min(abs(delta),tangent)*(1 if delta>=0 else -1)
    return [source]+[pos(x,y,r,b+start+(delta-start)*j/36) for j in range(37)]

def distance(line):
    return sum(hypot(v-x,w-y) for (x,y),(v,w) in zip(line,line[1:]))

def race(d,x,y,r,a,source,u):
    paths=[route(x,y,r,a,source,s) for s in (-1,1)]
    lengths=list(map(distance,paths))
    front=max(lengths)*u
    for path in paths:
        d.line(path,D,6,joint='curve')
        left=front
        for (ax,ay),(bx,by) in zip(path,path[1:]):
            length=hypot(bx-ax,by-ay)
            if length<1e-7:continue
            f=min(1,left/length)
            end=ax+(bx-ax)*f,ay+(by-ay)*f
            d.line([(ax,ay),end],G,11)
            left-=length
            if left<=0:
                disc(d,*end,13,W,G)
                break
    return [clamp((front-n)/22) for n in lengths]

def tag(im,y,s,c=W,n=50):
    label(im,505,y,s,n,c,775)

def compass(d,x,y,r,a):
    for k in range(48):
        b=pi*k/24
        d.line([pos(x,y,r,b),pos(x,y,r+(20 if k%6==0 else 9),b)],W if k%6==0 else D,4)
    end=pos(x,y,r,a-pi/2)
    disc(d,*end,10,A)
    if a>0:d.arc((x-r,y-r,x+r,y+r),-90,-90+a*180/pi,A,6)

def flakes(d,t):
    for j in range(52):
        x=(j*361+35*sin(t+j))%1070
        y=185+(j*541+t*(25+j%5*7))%1030
        r=3+j%5
        d.line((x-r,y,x+r,y),'#6895b0',3)
        d.line((x,y-r,x,y+r),'#6895b0',3)

def side(im,d,t,i,p):
    x,y,r=349,727,171
    src=(759,727)
    if i==0:
        flakes(d,t)
        pulse(d,*src,537,t+.19,G)
        # Rear portrait matches the top view in the next cut.
        y+=9*cos(t*5)
        d.rounded_rectangle((85,y+197,613,y+468),128,T,A,6)
        d.rectangle((273,y+84,425,y+247),P)
        disc(d,x,y,195,P,W,4)
        for s in (-1,1):
            u=x+s*195
            d.ellipse((u-49,y-37,u+49,y+89),P,W,5)
            d.arc((u-31,y-21,u+31,y+60),160,392,'#ab5346',9)
            disc(d,u,y+32,11,'#b76154')
        for k in range(9):
            b=.37+k*.30
            disc(d,*pos(x,y-12,154,b),41,N)
        disc(d,x,y-41,197,N)
        d.pieslice((x-219,y-294,x+219,y+130),180,360,T,A,6)
        for j in range(-3,4):
            d.line((x+j*32,y-238,x+j*55,y-68),A,7)
        d.rounded_rectangle((x-224,y-109,x+224,y-22),29,'#0da7b2',W,6)
        d.line((x-218,y-65,x+218,y-65),O,28)
        disc(d,x,y-308,57,W,A,5)
        d.rounded_rectangle((x-205,y+148,x+205,y+268),41,'#c43052',O,5)
        for j in range(6):
            u=x-161+j*59
            d.line((u,y+164,u-18,y+253),G,16)
        bell(d,*src,126-20*p,t)
        for s in (-1,1):
            u=x+s*194
            label(im,u,y+363,'?',75,W)
    if i==1:
        tag(im,302,'BOTH EARS',A)
        x=500
        r=234+30*p
        for s in [-1,1]:
            for k in range(3):
                z=(t*1.25+k/3)%1
                u=x+s*(r+33+z*111)
                d.line([(u+14*s,y-54),(u,y),(u+14*s,y+54)],G,8)
        hat(d,x,y,r,0,(1,1),True)
        for s in (-1,1):
            disc(d,x+s*r*(.92-.53*(t*1.2%1)),y,13,W,N)
        tag(im,1150,'BRAIN  •  SIMPLIFIED',G,39)
    if i in (2,4):
        tag(im,298,'SLOW MOTION',G,43)
        tag(im,1176,'VIEW FROM ABOVE',W,39)
        if i==4:
            r=196
            x=377
        hat(d,x,y,r,0)
        u=.17+1.15*p
        hit=race(d,x,y,r,0,src,u)
        for j,s in enumerate((-1,1)):
            if hit[j]:
                u0=x+s*r
                disc(d,u0,y,35,A,W)
                disc(d,u0,y,17,N)
                label(im,u0,1044,['LATER','FIRST'][j],41,A,198)
        bell(d,*src,99,t)
    if i==3:
        label(im,390,310,'SOUND LEVEL',51,W,486)
        for j,s in enumerate((-1,1)):
            x=299+j*404
            h=(.43 if j==0 else .93)*(.85+.14*cos(6*t))
            for k in range(13):
                y=945-39*k
                d.rounded_rectangle((x-117,y,x+117,y+28),9,(A if j else C) if k/13<h else D)
            label(im,x,1056,['LEFT','RIGHT'][j],46,W)
        bell(d,803,365,79,t)
        tag(im,1178,'ILLUSTRATION',C,32)
    if i==5:
        tag(im,300,'ARRIVAL TIME',G)
        for j,(s,v) in enumerate([('RIGHT',.23),('LEFT',.87)]):
            y=564+j*353
            label(im,231,y-83,s,48,W)
            d.line((146,y,855,y),D,7)
            for k in range(15):d.line((150+50*k,y-13,150+50*k,y+13),D,4)
            q=min(1,p*1.19)
            pts=[(150+int(700*q)*k/260,y-78*sin(155*q*k/260)*max(0,1-abs(q*k/260-v)*12)) for k in range(261)]
            d.line(pts,A,8)
            disc(d,*pts[-1],12,W)
            if q>=v:d.line((150+700*v,y-106,150+700*v,y+107),G,4)
        tag(im,1158,'TIME  →',C,42)
    if i in (6,7):
        tag(im,287,'SOUND SHADOW' if i==6 else 'HIGH NOTES',G)
        for k in range(10 if i==6 else 16):
            w=(675-((p*470+k*(600 if i==6 else 360)/10)%600))
            d.arc((782-w,y-w,782+w,y+w),148,212,C,6)
        d.polygon([(374,561),(0,391),(0,1063),(374,893)],N)
        for j in range(4):
            u=(j/4+p)%1
            d.line((166-65*u,650,166-65*u,805),D,3 if i==7 else 7)
        hat(d,380,y,171,0)
        bell(d,773,y,102,t)
        if i==7:
            z=1+.12*ease(p)
            w,h=round(480/z),round(400/z)
            im.paste(im.crop((490-w,732-h,490+w,732+h)).resize((960,800)),(10,332))
        tag(im,1173,'QUIETER ON THE LEFT',W,43)

def overhead(im,d,t,i,p):
    x,y,r=503,741,122
    a=0
    v=-pi/2
    if i==8:v*=ease(p)
    if i==10:v+=pi*ease(p*2.55)
    if i==11:v+=pi*(1-ease((p-.20)*1.8))
    if i>=12:a=.84*(ease(p*1.16) if i==12 else 1)
    if i==14:v=pi/2
    src=pos(x,y,355,v)
    compass(d,x,y,215,a)
    hat(d,x,y,r,a)
    if i in (9,10,13,14):
        u=max(0,p-.4)*2.02 if i==10 else p*1.2
        hit=race(d,x,y,r,a,src,u)
        for j,s in enumerate((-1,1)):
            if hit[j]:
                ux,uy=pos(x,y,s*r,a)
                disc(d,ux,uy,24,A,W)
        if i in (13,14):
            j=0 if i==13 else 1
            if hit[j]:
                u0=pos(x,y,165*(-1 if not j else 1),a)
                label(im,213 if not j else 795,u0[1],('LEFT' if not j else 'RIGHT'),51,A,192)
    if i in (8,11,12):
        pulse(d,*src,152,t,G)
    bell(d,*src,87,t)
    if i==9:tag(im,1124,'SAME TIME',C,42)
    if i==10 and p>.45:tag(im,294,'SAME TIME',C,42)
    if i==11:
        label(im,213,511,'TIMING',43,A)
        label(im,213,563,'ONLY',43,A)
    if i==12:
        tag(im,1128,'TURN RIGHT',A)
        trace(im,[pos(x,y,255,-pi/2+.84*k/24) for k in range(25)],p,A,8)
    if i in (13,14):tag(im,1135 if i==13 else 283,'FRONT' if i==13 else 'BEHIND',G)

def sofa(d,x,y,r):
    d.rounded_rectangle((x-r,y-114,x+r,y+119),61,'#8d304a',O,7)
    for s in [-1,1]:
        u=x+s*(r-34)
        d.rounded_rectangle((u-34,y-98,u+34,y+77),22,'#dd504e','#ffb08b',5)
        u=x+s*(r-69)*.5
        d.rounded_rectangle((u-(r-73)*.5,y-102,u+(r-73)*.5,y+56),22,'#ce4650','#ff957e',5)
        d.line((u-42,y+79,u+42,y+79),'#f48c72',6)

def phone(d,x,y,h,t):
    w=.54*h
    d.rounded_rectangle((x-w,y-h,x+w,y+h),int(.21*h),N,W,6)
    d.rounded_rectangle((x-w+8,y-h+10,x+w-8,y+h-10),int(.15*h),T)
    d.line((x-.19*h,y-.81*h,x+.19*h,y-.81*h),N,8)
    disc(d,x,y+.4*h,.21*h,A)
    d.arc((x-.14*h,y+.34*h,x+.14*h,y+.62*h),198,342,N,max(4,int(h*.06)))
    for j in range(2):
        b=(.16+.14*j+.035*sin(t*8))*h
        d.arc((x-b,y-.12*h-b,x+b,y-.12*h+b),216,324,W,6)

def living(im,d,t,i,p):
    x=500
    if i==17:
        tag(im,275,'FOUND IT!',A)
        sofa(d,x,782,493)
        u=x+5*sin(t*38)
        pulse(d,u,743,287,t,G)
        phone(d,u,743,169,t)
        x0=x-404*ease(1.62*p)
        y=742+240*ease(1.62*p)
        d.rounded_rectangle((x0-179,y-206,x0+179,y+206),58,T,W,7)
        for k in range(6):
            d.line((x0-151,y-130+53*k,x0+151,y-130+53*k),C,13)
        return
    d.rounded_rectangle((97,233,902,1220),32,'#143955',D,6)
    for k in range(14):d.line((105,263+69*k,894,263+69*k),'#1e4c67',3)
    for y in (370,1081):
        sofa(d,x,y,303)
        d.rounded_rectangle((424,y-96,576,y+56),27,T,W,3)
        for k in range(5):d.line((442,y-70+25*k,558,y-70+25*k),C,5)
    y=724
    a=.84*ease(p*2.7) if i==16 else 0
    compass(d,x,y,191,a)
    hat(d,x,y,110,a)
    if i==15:
        for k,yy in enumerate((370,1060)):
            for j in range(3):
                size=102+108*((p*1.4+j/3)%1)
                d.arc((500-size,yy-size,500+size,yy+size),-35,35,G,8)
                d.arc((500-size,yy-size,500+size,yy+size),145,215,G,8)
        for k,yy in enumerate((370,1060)):
            label(im,500,yy,'?',84,W)
            for s in (-1,1):
                u=500+s*(109+21*sin(8*t))
                d.line((u,yy-35,u,yy+35),G,9)
    else:
        u=clamp((p-.38)*1.81)*1.12
        if u>0:
            hit=race(d,x,y,110,a,(500,1059),u)
            if hit[1]>0:
                disc(d,*pos(x,y,110,a),24,A,W)
                label(im,782,817,'FIRST',49,A,177)

def scene(t,i,p,length):
    im=sheet(style)
    d=ImageDraw.Draw(im)
    if i<8:side(im,d,t,i,p)
    elif i<15:overhead(im,d,t,i,p)
    else:living(im,d,t,i,p)
    return im

def verify():
    assert len(beats)==len(shots)==len(stages)
    for r,b in [(122,355),(110,335)]:
        for sign in (-1,1):
            for k in range(51):
                a=.84*k/50
                paths=[route(0,0,r,a,(0,sign*b),s) for s in (-1,1)]
                left,right=map(distance,paths)
                if k==0:assert abs(left-right)<1e-6
                else:assert sign*(left-right)>0
                for path,s in zip(paths,(-1,1)):
                    x,y=path[-1]
                    assert hypot(x-r*s*cos(a),y-r*s*sin(a))<.001
                    assert min(hypot(u,v) for u,v in path)>r-.001
                    assert max(abs(hypot(u,v)-r) for u,v in path[1:])<.001
    for x,r in ((349,171),(377,213)):
        l,h=[distance(route(x,727,r,0,(759,727),s)) for s in (-1,1)]
        assert abs(h-(759-x-r))<.001 and l>h

