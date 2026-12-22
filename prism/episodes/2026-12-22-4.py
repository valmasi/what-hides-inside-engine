"""A winter ice race, drawn in section. All time lapses are qualitative."""
from math import sin, cos, pi, sqrt
from PIL import ImageDraw
from art import label, ease
from styles import sheet, trace

style='blueprint'
lane='perception'
subject='Everyday science • temperature perception and heat transfer'
angle='seasonal'
signal_url='https://www.almanac.com/content/first-day-winter-winter-solstice?page=21'
signal_date='2026-12-21'
visual_hook='Two faceted ice cubes drop onto brushed aluminium and bubbled foam. Which one survives?'
hypothesis='A moving choice in the first second and early proof will keep viewers through the explanation and the insulated rematch.'
title='Where Does Ice Melt Faster? Metal or Foam?'
query='Where does ice melt faster'
description=('Where does ice melt faster, on aluminium or foam? At room temperature, aluminium delivers heat to the ice faster, even though it feels colder. '
             'See what changes when a layer of foam gets in the way, and how a cool box helps ice last longer. '
             'Original animated model with compressed time and synthetic narration.\n\n#MeltingIce #HeatTransfer')
tags=['ice melting experiment','why metal feels cold','aluminium vs foam','aluminum heat conduction','how coolers work']
sources=['https://www.andrews.edu/services/physicsenterprises/manuals/melt-manual.pdf',
         'https://van.physics.illinois.edu/ask/listing/44029',
         'https://van.physics.illinois.edu/ask/listing/2739']
beats=[
 ('Where does ice melt faster?', ['Where does ice','melt faster?'],2.1),
 ('Metal! Heat reaches the ice faster.', ['Metal! Heat reaches','the ice faster.'],3.0),
 ('Look! One puddle, one cube.', ['One puddle,','one cube.'],2.4),
 ('But the metal feels colder!', ['But the metal','feels colder!'],2.6),
 ('Both started at twenty degrees Celsius.', ['Both started at 20°C.','Room temperature.'],3.1),
 ('Your warmer fingers lose heat to both.', ['Warm fingers lose','heat to both.'],3.0),
 ('Metal pulls heat from your skin faster.', ['Metal pulls heat','from skin faster.'],3.1),
 ('Your skin cools. That’s what you feel.', ['You feel your','skin cooling.'],3.1),
 ('Now swap your finger for ice.', ['Swap your finger','for ice.'],2.9),
 ('Now the metal is warmer than the ice.', ['The metal is warmer','than the ice.'],3.1),
 ('Heat flows the other way, into the ice!', ['Heat flows up','into the ice!'],3.3),
 ('What if we cover one metal block?', ['Cover just one','metal block?'],3.1),
 ('Same ice. Same metal. Just add foam.', ['Same ice. Same metal.','Just add foam.'],3.1),
 ('Tiny pockets of gas slow the heat down.', ['Trapped gas slows','heat transfer.'],3.3),
 ('See? More ice survives on the foam.', ['More ice survives','on the foam.'],3.3),
 ('Want ice left when you reach the picnic?', ['Want ice left','at the picnic?'],3.3),
 ('Pack it in a foam cool box.', ['Pack it in a','foam cool box.'],3.0),
 ('Less heat gets in, so your ice lasts longer.', ['Less heat gets in.','Your ice lasts longer.'],3.9)
]
stages=['hook','clue','clue','reveal']+['why']*13+['takeaway']
shots=['Paired free fall','Accelerated melt','Overhead puddle','Cold touch close-up',
       'Matched starting gauges','Warm fingertips land','Section through the contacts',
       'Push into cooling skin','Match cut to ice','Temperature comparison','Reverse heat route',
       'Two bare metal supports','Slide foam under one cube','Magnify the gas cells',
       'Time lapse rematch','Truck past the picnic basket','Exploded cool box','Travel cutaway to picnic']
W='#f2fdff'
C='#55f5ff'
B='#1975cc'
N='#08234b'
G='#ffbd51'
H='#ff7051'
F='#ffda94'
D='#97501e'
L='#5488a9'
X=(295,705)

def dot(d,x,y,r,fill,edge=None,w=3):
    d.ellipse((x-r,y-r,x+r,y+r),fill,edge,w)

def plate(d,x,y,r,h,foam=False):
    a,b=x-r,x+r
    d.rounded_rectangle((a,y,b,y+h),10,'#b36a2b' if foam else '#254566',W,4)
    if foam:
        for j in range(int((h-12)/23)):
            for k in range(int((2*r-26)/31)):
                dot(d,a+20+k*31+9*(j%2),y+19+23*j,6+(k+j)%4,D,F,2)
    else:
        for j in range(12,int(h-6),9):
            d.line((a+7,y+j,b-7,y+j),L if j%2 else '#37628a',3)
        for f in (.2,.26,.68):
            u=a+2*r*f
            d.polygon([(u,y+5),(u+16,y+5),(u+16-h*.28,y+h-5),(u-h*.28,y+h-5)],'#7394ac')
    d.line((a+5,y+4,b-5,y+4),F if foam else W,8)

def cube(d,x,y,r,m=0):
    # The underside recedes fastest. Small bevels catch the light.
    if m>=.998:return
    w=r*(1-.48*m)
    h=1.88*r*(1-m)**.73
    def face(pts,col,edge=None):
        d.polygon([(x+a*w,y-b*h) for a,b in pts],col,edge,3)
    face([(-1,.1),(-1,.79),(-.62,1),(.89,1),(1,.93),(1,.19),(.68,0),(-.91,0)],'#72eaff',W)
    face([(-.95,.08),(-.95,.76),(.6,.76),(.65,.03)],'#239deb')
    face([(-.94,.12),(-.83,.05),(.61,.05),(.57,.6),(.32,.24),(-.4,.33)],'#1468c7')
    face([(.66,.73),(.97,.91),(.97,.21),(.68,.05)],'#164c9a')
    face([(-.88,.81),(-.58,.97),(.82,.97),(.58,.81)],'#cffeff')
    face([(-.92,.35),(-.92,.72),(-.49,.72)],W)
    face([(-.85,.17),(-.39,.71),(-.18,.71)],'#87f8ff')
    face([(.69,.27),(.95,.7),(.95,.78),(.69,.52)],'#46deff')
    for a,b,s in [(.29,.46,.08),(.11,.37,.04),(-.56,.19,.045),(.04,.22,.068)]:
        dot(d,x+a*w,y-b*h,min(w,h)*s,None,'#b5feff',max(1,int(w*.022)))

def pool(d,x,y,r,m,t,top=False):
    if m<.005:return
    w=r*sqrt(m)
    h=w*(.74 if top else .16)
    pts=[]
    for k in range(100):
        a=k*pi/50
        z=1+.06*sin(5*a+2*t)+.035*cos(7*a-t)
        pts.append((x+z*w*cos(a),y+z*h*sin(a)))
    d.polygon(pts,'#147bca',C,4)
    d.arc((x-.8*w,y-.75*h,x+.8*w,y+.72*h),15,138,W,5)
    d.arc((x-.86*w,y-.8*h,x+.86*w,y+.8*h),194,260,C,5)

def flow(d,x,y,end,p,slow=False):
    s=1 if end>y else -1
    for j in range(3):
        u=(p*(1 if slow else 2.6)+j/3)%1
        a=y+(end-y)*u
        size=(18 if slow else 24)*min(1,6*u,6*(1-u))
        path=[(x-size,a-s*size),(x,a),(x+size,a-s*size)]
        d.line(path,N,max(2,int(size*.88)),joint='curve')
        d.line(path,G if slow else '#ff8956',max(1,int(size*.52)),joint='curve')

def finger(d,x,y,r,cool):
    d.rectangle((x-r,-1,x+r,y-r), '#ec805b', F,6)
    d.rounded_rectangle((x-r,y-3.9*r,x+r,y),int(r),'#ec805b',F,6)
    d.rectangle((x-r+6,0,x+r-6,y-1.6*r),'#ec805b')
    for a in (3.02,3.23):d.arc((x-.8*r,y-(a+.47)*r,x+.8*r,y-(a-.1)*r),28,152,'#983a34',5)
    d.rounded_rectangle((x-.73*r,y-2.46*r,x+.73*r,y-.66*r),int(.62*r),'#ffbd95','#88394a',5)
    d.arc((x-.58*r,y-2.28*r,x+.58*r,y-1.1*r),190,282,W,9)
    if cool:
        for k in range(3):
            rr=(.89-.16*k)*r
            d.arc((x-rr,y-rr*2-5,x+rr,y-5),90-int(63*cool),90+int(63*cool),C,max(4,int(.085*r)))

def melt(p,foam):
    # Illustrative relative rates. Same initial temperature and cube size.
    return min(1,p*(.105 if foam else 1.05))

def race(im,d,t,u,rematch=False,drop=0):
    for j,x in enumerate(X):
        base=851
        foam=j==1
        y=base-85*int(rematch and foam)
        m=melt(u,foam)
        plate(d,x,base,176,137,foam and not rematch)
        if rematch and foam:plate(d,x,y,176,85,True)
        pool(d,x,y,156,m,t)
        cube(d,x,y-drop,129,m)
        label(im,x,1065,('METAL','FOAM' if not rematch else 'METAL + FOAM')[j],48,F if foam else W,365)

def sparkle(d,x,y,t):
    for k in range(4):
        a=pi*k/2
        s=19+10*sin(6*t)
        d.line((x,y,x+cos(a)*s,y+sin(a)*s),W,6)

def gauge(im,d,x,y,p):
    d.rounded_rectangle((x-144,y-70,x+144,y+70),22,N,C,4)
    label(im,x,y,'20°C',73,W)
    trace(im,[(x,y+70),(x,y+236)],p*1.6,C,6)
    dot(d,x,y+236,12+3*sin(12*p),C)

def timer(im,d,p):
    label(im,558,297,'TIME LAPSE',44,W)
    dot(d,349,297,38,N,W)
    d.line((349,297,349+27*sin(p*9),297-27*cos(p*9)),G,6)

def cooler(im,d,x,y,p,closed):
    # Cutaway through a foam box, seen from the side.
    d.rounded_rectangle((x-302,y-397,x+302,y+19),28,'#e05046',W,5)
    d.rectangle((x-280,y-380,x+280,y-6),N)
    plate(d,x,y-67,272,61,True)
    for j in (-1,1):
        plate(d,x+j*244,y-371,28,304,True)
    for j in (-1,1):
        a=x+j*104
        m=.07+.12*p if closed else 0
        pool(d,a,y-67,87,m,5*p)
        cube(d,a,y-67-(0 if closed else 120*(1-ease(3*p))),92,m)
    z=y-398-(0 if closed else 153*(1-ease((p-.24)*1.55)))
    d.rounded_rectangle((x-313,z-74,x+313,z+25),24,'#e35247',W,5)
    plate(d,x,z-45,283,64,True)
    d.rounded_rectangle((x-128,z-139,x+128,z-67),26,None,W,18)
    if closed:
        for j in (-1,1):
            for k in range(3):
                u=(p*1.65+.34*k)%1
                a=x+j*(375-132*u)
                d.line([(a+15*j,y-237),(a,y-220),(a+15*j,y-203)],G,9)

def scene(t,i,p,length):
    im=sheet(style)
    d=ImageDraw.Draw(im)
    def head(word,c=W):
        label(im,500,273,word,53,c,780)
    if i==0:
        fall=max(0,1-(.17+1.97*p)**2)
        for x in X:
            for k in (-1,0,1):
                z=530-237*fall
                d.line((x+k*75,z-53+abs(k)*33,x+k*75,z+24),L,5)
        race(im,d,t,.12*max(0,p-.43),drop=237*fall)
        for x in X:
            sparkle(d,x+79,632-237*fall,t)
    elif i==1:
        timer(im,d,p)
        race(im,d,t,.068+.932*p)
    elif i==2:
        head('FROM ABOVE',C)
        for j,x in enumerate(X):
            d.rounded_rectangle((x-184,525,x+184,893),17,('#345e82',D)[j],W,5)
            for a in range(10):
                if not j:d.line((x-172,543+35*a,x+172,543+35*a),L,4)
                else:
                    for b in range(10):dot(d,x-157+a*35,550+b*35,11,None,F,2)
            pool(d,x,710,158,1 if not j else .61,t,True)
            if j:
                d.rounded_rectangle((x-115,595,x+115,825),34,'#53caff',W,8)
                d.polygon([(x-87,630),(x-87,768),(x+44,630)],'#d8ffff')
                for a in range(3):dot(d,x+25*a,769-29*a,13-3*a,None,W,4)
            else:sparkle(d,x+86,767,t)
            label(im,x,1010,['ALUMINIUM','FOAM'][j],48,W,357)
    elif i==3:
        r=138+28*ease(p)
        y=901-124*(1-ease(p*3))
        plate(d,500,901,362,156)
        finger(d,500,y,r,ease((p-.31)*2))
        if p>.36:
            for j in (-1,1):
                for k in (-1,0,1):
                    trace(im,[(500+j*188,822+k*25),(500+j*284,815+k*81)],(p-.36)*3,C,10)
        label(im,500,1140,'ALUMINIUM',50,W)
    elif i==4:
        head('BEFORE THE TEST')
        for j,x in enumerate(X):
            # Bring matching probe readouts down to the two surfaces together.
            base=832-42*p
            plate(d,x,base,155+22*p,160,j)
            gauge(im,d,x,base-236-144*(1-ease(1.18*p)),p)
            if p>.84:trace(im,[(440,base-236),(560,base-236)],(p-.84)*7,C,7)
            label(im,x,base+240,['ALUMINIUM','FOAM'][j],46,W,360)
    elif i in (5,6):
        for j,x in enumerate(X):
            plate(d,x,797,175,248,j)
            finger(d,x,797-(118*(1-ease(1.4*p)) if i==5 else 0),111,0 if i==5 else (.25 if j else 1)*ease(p))
            if i==6:
                for k in ([0] if j else [-1,0,1]):
                    flow(d,x+k*79,770,1030,p,j)
            label(im,x,1126,['METAL','FOAM'][j],47,W)
    elif i==7:
        r=188+40*p
        plate(d,500,982,385,126)
        finger(d,500,982,r,.54+.46*p)
        for x in [400,500,600]:flow(d,x,934,1081,p)
    elif i in (8,9,10):
        y=808
        plate(d,500,y,360,258)
        if i==8:
            finger(d,500-790*ease(p*2),y,138,.9)
            cube(d,500+790*(1-ease((p-.32)*1.7)),y,178)
        else:
            m=(.03*p if i==9 else .03+.78*p)
            pool(d,500,y,277,m,t)
            cube(d,500,y,178,m)
            if i==9:
                head('MELTING ICE',C)
                d.rounded_rectangle((393,578,607,687),19,N,W,4)
                label(im,500,636,'0°C',72,W)
                d.rounded_rectangle((247,878,753,1002),19,N,W,4)
                label(im,500,940,'START   20°C',65,W)
                trace(im,[(741,941),(811,941),(811,640),(741,640)],p,G,8)
                if p>.86:d.polygon([(746,618),(712,640),(746,662)],G)
            else:
                timer(im,d,p)
                for x in (428,500,572):flow(d,x,1050,765,p)
        label(im,500,1150,'ALUMINIUM',48,W)
    elif i in (11,12):
        head('REMATCH' if i==11 else 'ONE FOAM LAYER',F)
        for j,x in enumerate(X):
            plate(d,x,851,176,137)
            label(im,x,1070,'METAL',48,W)
            y=617+39*p if i==11 else 656+(195-j*85)*ease((p-.35)*1.6)
            cube(d,x,y,129)
            if i==11:trace(im,[(x-142,689),(x-142,738),(x+142,738),(x+142,689)],p,F if j else L,5)
        if i==12:plate(d,705+492*(1-ease(2.5*p)),766,176,85,True)
    elif i==13:
        head('INSIDE THE FOAM',F)
        z=.94+.19*p
        d.rectangle((88,420,912,1060),D)
        for a in range(-3,4):
            for b in range(-2,3):
                x=500+(a+.42*(b%2))*139*z
                y=742+b*130*z
                if 55<x<970 and 385<y<1090:
                    dot(d,x,y,65*z,'#653e3c',F,7)
                    for k in range(7):
                        u=2*pi*k/7
                        rr=z*(31+9*sin(k+8*p))
                        dot(d,x+rr*cos(u+p),y+rr*sin(u+p),5,W)
        for x in (271,500,729):flow(d,x,1022,438,p,True)
        label(im,500,1175,'SLOWER HEAT FLOW',44,W)
    elif i==14:
        timer(im,d,p)
        race(im,d,t,p,True)
    elif i==15:
        # Travel along the picnic cloth to a pair of ice cubes.
        head('PICNIC DAY',G)
        for k in range(-2,11):
            x=116*k-142*p
            d.rectangle((x,866,x+58,1210),'#863855')
        for k in range(3):d.rectangle((0,866+116*k,1080,924+116*k),'#d35658')
        x=390-110*p
        d.arc((x-159,474,x+159,827),180,360,G,24)
        d.polygon([(x-176,659),(x+176,659),(x+137,949),(x-137,949)],D,F,6)
        for k in range(6):d.line((x-149,689+k*45,x+149,689+k*45),G,15)
        x=763-97*p
        d.rounded_rectangle((x-112,477,x+112,916),48,'#128ea3',C,7)
        d.rounded_rectangle((x-67,428,x+67,505),14,G,W,4)
        d.ellipse((x-79,609,x+79,767),G,W,7)
        for k in range(8):
            a=k*pi/4
            d.line((x,688,x+75*cos(a),688+75*sin(a)),W,4)
        cube(d,511-54*p,1060,86)
        cube(d,723-54*p,1100,89)
    else:
        head('FOAM COOL BOX' if i==16 else 'AT THE PICNIC',C)
        if i==17:
            for k in range(-1,11):
                x=k*126-76*p
                d.rectangle((x,1090,x+63,1215),'#cf5364')
            d.rectangle((0,1125,1080,1152),'#fb937f')
        cooler(im,d,500,1067,p,i==17)
    return im

def verify():
    assert len(shots)==len(beats)==len(stages)
    # Check the sign of heat flow before and after the contact swap.
    skin,room,ice=33,20,0
    assert skin>room>ice
    assert (skin-room)*(ice-room)<0
    for n in range(1,101):
        u=n/100
        assert 0<melt(u,True)<melt(u,False)<=1
        for f in (False,True):assert melt(u,f)>=melt(u-.01,f)
    assert melt(1,False)==1 and melt(1,True)<.2
    # Adding a positive resistance in series reduces heat flow for a fixed gradient.
    for resistance in [.1,1,10,100]:
        assert 0<(room-ice)/(1+resistance)<(room-ice)
    assert 851-85==766 and 705+176<910 and 295-176>90

