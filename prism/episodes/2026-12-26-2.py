"""A mallard at first light. Warm colours in diagrams indicate temperature, not oxygen."""
from math import sin, cos, pi, exp, hypot
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from art import ease,label,clamp
from studio import view,disc,metal,rod,ball

engine='v2'
style='cinematic'
lane='nature'
angle='seasonal'
signal_date='2026-12-14'
signal_url='https://www.audubon.org/news/join-audubons-127th-christmas-bird-count-protect-birds-and-find-community'
subject='Winter bird biology and heat exchange in mallard legs'
visual_hook='A bright orange webbed foot folds out of sight under a drake as its reflection disappears on the ice.'
condition='Hold the incoming temperatures and flow fixed. Compare two simplified pairs of vessels with heat exchange off and on.'
consequence='The foot gives up less heat to the ice and returning blood brings warmth back to the body. A tucked foot is sheltered too.'
techniques=['low tracking shot with foreground reeds','match cut from ankle to paired flows','moving macro orbit','matched replay with thermal colours','reflected sunrise pullback']
hypothesis='An immediate moving choice between one foot and two, followed by early visual proof of the tuck, will hold attention through the heat exchange test.'
query='Why do ducks stand on one leg'
title='Why Do Ducks Stand on One Leg?'
alternatives=['Where Did the Other Foot Go?', 'How Can a Duck Stand on Ice and Stay Warm?']
description=('Why do ducks stand on one leg? In cold weather, tucking a foot into feathers helps save body heat. In the other leg, blood flowing back up picks up heat from blood heading down. '
             'Follow a mallard on the ice in original animation with synthetic narration. Simplified models use colour to show temperature, not blood colour. #MallardDuck #HeatExchange')
tags=['duck standing on one foot','ducks on ice','how ducks stay warm','countercurrent heat exchange']
sources=['https://www.ducks.org/conservation/waterfowl-research-science/webbed-wonders',
         'https://beyondpenguins.ehe.osu.edu/issue/arctic-and-anarctic-birds/how-do-birds-stay-warm',
         'https://www.audubon.org/news/why-do-birds-rest-one-leg',
         'https://www.rspb.org.uk/birds-and-wildlife/mallard/']
beats=[
 ('Why do ducks stand on one leg?', ['Why do ducks stand','on one leg?'],2.4),
 ('Feathers keep the tucked foot warm.', ['Tucking a foot in','keeps it warm.'],2.8),
 ('Inside the other leg, blood flows both ways.', ['Inside the other leg','Blood flows both ways.'],3.15),
 ('That foot can be barely above freezing!', ['The foot can be just','above freezing!'],3.05),
 ('Yet the duck’s body stays warm.', ['Cold foot.','Warm body.'],2.65),
 ('Here’s how. Follow the warm blood down.', ['Warm blood','heads down.'],3.1),
 ('Cooler blood flows up beside it.', ['Cooler blood flows up','right beside it.'],3.0),
 ('The two streams stay separate.', ['Two vessels.','Separate streams.'],2.55),
 ('But heat can cross between them!', ['Heat crosses','to the cooler blood.'],2.8),
 ('What if we switch off heat transfer?', ['Model test','Heat transfer off'],3.2),
 ('Warm blood reaches the foot. Cold blood returns.', ['Warm all the way down.','Cold all the way up.'],3.5),
 ('Switch it back on. Watch the colours.', ['Heat transfer on','Watch the colours.'],2.95),
 ('Blood cools on the way down.', ['Less heat reaches','the foot.'],2.7),
 ('The returning blood picks up that heat.', ['That warmth travels','back to the body.'],3.1),
 ('A cooler foot loses less heat to the ice.', ['Cooler foot.','Less heat lost to ice.'],3.55),
 ('So next time you spot a one-legged duck,', ['See just one leg?'],3.0),
 ('Watch the feathers. There’s the missing foot!', ['There’s the other foot!'],3.0),
 ('Back it goes! Now the duck loses less body heat.', ['One foot tucked away.','Less body heat lost.'],4.1)]
stages=['hook','clue','clue','reveal']+['why']*13+['takeaway']
shots=['At ice level, orange web folds away','Tight replay under the belly','Orbit two columns of blood',
       'Sweep a cold glow across the planted web','Pull back into a heat map','Enter descending vessel',
       'Pan over to ascending vessel','Two parallel channels edge-on','Gold pulses cross intact walls',
       'Freeze the exchange setting','Track both temperature markers','Rebuild gradients in step',
       'Chase the cool front towards the toes','Ride a returning pulse upwards','Heat escapes over blue ice',
       'Look through stems at a resting bird','Foot drops from feathers','Tuck again as the lake opens out']
views=['studio' if j in (2,7,8) else 'style' for j in range(18)]
cues={0:'air',3:'spark',5:'turn',9:'tick',11:'pulse',16:'spark'}
white='#fff7dc'
cold='#7de8ff'
hot='#ffc063'
navy='#092436'
def mix(a,b,p):
    return tuple(round(u+(v-u)*clamp(p)) for u,v in zip(a,b))
def temp(z,up,k):
    # z runs from the body (0) to foot (1). Matched heat capacities.
    return k*(1-z) if up else 1-k*z
def colour(x):
    return mix((51,189,255),(255,113,35),x)
def snowfield():
    y,x=np.mgrid[0:480,0:270]
    c=np.array([np.interp(y,[0,60,150,206,215,264,343,420,479],v) for v in
       [[4,10,75,233,66,60,5,4,4],[10,36,110,160,134,127,18,12,12],[26,65,150,139,175,163,36,25,25]]]).transpose(1,2,0)
    c+=np.exp(-((x-187)**2+(y-168)**2)/3800)[:,:,None]*[147,79,31]
    im=Image.fromarray(np.clip(c,0,255).astype('uint8')).resize((1080,1920),Image.Resampling.BICUBIC)
    d=ImageDraw.Draw(im)
    d.ellipse((650,561,858,769),'#ffe7a5')
    for j in range(3):
        for n in range(50):
            xx=25*n-40
            yy=755+j*41+44*sin(n*.21+j)
            h=55+65*(.5+.5*sin(35*n+j))
            d.polygon([(xx-48,873),(xx,yy-h),(xx+45,873)],['#616882','#345776','#1f425c'][j])
    im=im.filter(ImageFilter.GaussianBlur(10))
    d=ImageDraw.Draw(im,'RGBA')
    for n in range(390):
        yy=876+(n*97)%407
        xx=1100*((n*.618)%1)
        d.line((xx,yy,xx+12+n%110,yy), (255,229,167,76) if abs(xx-731)<82 else (168,244,255,43),1+n%3)
    return im
lake=snowfield()
def oval(d,x,y,a,b,c):
    d.ellipse((x-a,y-b,x+a,y+b),c)
def leg(u):
    # Side view. Heel folds back while the web draws under the flank.
    return 418-70*u,1020-205*u,1-.75*u
def bird(t,s,cx,cy,u,thermal=False):
    im=lake.copy()
    d=ImageDraw.Draw(im,'RGBA')
    def pt(x,y):return cx+(x-510)*s,cy+(y-750)*s
    def o(x,y,a,b,c):oval(d,*pt(x,y),a*s,b*s,c)
    def pl(pts,c):d.polygon([pt(*a) for a in pts],c)
    def ln(pts,c,w):d.line([pt(*a) for a in pts],c,max(1,round(w*s)),joint='curve')
    def web(x,y,q,far):
        base='#ca5521' if far else '#fb7823'
        light='#ffbe4c' if not far else '#ff9533'
        if thermal:base,light='#279ede',cold
        heel=(x,y)
        joint=(x-24+47*(1-q),y-100*q)
        for w,c in [(32,'#622d25'),(26,base),(8,light)]:
            ln([(x+20,797),joint,heel],c,w)
        o(*joint,16,14,base)
        for j in range(1,7):
            a=j/7
            xx=joint[0]*(1-a)+x*a
            yy=joint[1]*(1-a)+y*a
            ln([(xx-10,yy),(xx+9,yy+3)],'#155d9e' if thermal else '#b95323',2)
        def f(a,b):return (x+q*a,y+q*b)
        pl([heel,f(90,-7),f(69,5),f(114,16),f(75,21),f(71,35),f(12,21),f(-9,14)],base)
        for a,b in [(90,-7),(114,16),(71,35),(-24,5)]:
            ln([heel,f(a,b)],light,8*q)
            o(*f(a,b),4*q,4*q,light)
        o(x,y,13,12,base)
    o(508,1043,303,29,(6,29,53,85))
    for x,y,q,far in [(*leg(u),True),(554,1041,1,False)]:
        if q>.83:o(x+45,y+18,104,14,(5,26,48,102))
        web(x,y,q,far)
    # Lifted tail, dark rump, white tail edges.
    pl([(387,732),(128,596),(178,684),(139,671),(260,799)],'#122134')
    pl([(161,626),(240,681),(340,709),(208,678)],white)
    o(351,757,144,104,'#152238')
    o(504,738,239,159,'#8697ae')
    for j in range(30):
        o(507+j*.54,728-j*1.4,236-j,156-j*.7,mix((146,160,184),(253,239,212),j/29))
    o(672,707,126,147,'#623239')
    for j in range(19):
        o(686+j*1.3,695-j*2,104-j*1.9,134-j*2.2,mix((113,51,41),(196,98,47),j/18))
    for j in range(40):
        xx=665+(j*47)%98
        yy=662+(j*29)%123
        ln([(xx,yy),(xx+5,yy+9),(xx+10,yy+3)],(255,184,108,82),2)
    # Layered folded wing and blue speculum bordered with white.
    pl([(200,620),(307,656),(500,620),(554,752),(233,704)],'#293448')
    o(437,706,191,96,'#5b6477')
    for j in range(13):
        o(429+j*3,698-j*1.4,184-3*j,85-1.3*j,mix((113,127,147),(221,213,181),j/12))
    for j in range(7):
        x=285+j*39
        ln([(x,665),(x+23,697),(x+57,700)],(60,64,78,100),3)
    pl([(248,682),(428,728),(460,774),(286,742)],white)
    pl([(259,693),(424,735),(448,766),(281,731)],'#173c94')
    ln([(282,709),(420,747)],'#568bfa',7)
    ln([(296,740),(461,776)],'#222637',6)
    for j in range(8):
        a=pi*j/8
        ln([(550+47*cos(a),730+27*sin(a)),(500+43*cos(a),742+24*sin(a))],(255,244,202,90),3)
    # Iridescent head, drake collar and broad yellow bill.
    bob=5*sin(2.6*t)
    pl([(593,485),(712,471),(729,606),(697,644),(619,628),(580,602)],'#0b4948')
    ln([(587,596),(637,617),(689,621),(725,602)],white,14)
    o(648,491+bob,116,117,'#052633')
    for j in range(33):
        o(648+j*.56,486+bob-j*1.25,113-j*1.45,110-j*1.44,mix((4,63,64),(19,169,121),j/32))
    ln([(582,409+bob),(617,388+bob),(670,383+bob),(710,397+bob)],'#a0f7ca',5)
    pl([(731,480+bob),(782,513+bob),(878,538+bob),(866,558+bob),(786,551+bob),(722,528+bob)],'#ee9a24')
    pl([(731,480+bob),(780,510+bob),(869,533+bob),(881,544+bob),(833,548+bob),(720,517+bob)],'#ffd34d')
    ln([(736,523+bob),(811,541+bob),(870,544+bob)],'#754322',4)
    o(776,522+bob,10,4,'#714221')
    o(872,540+bob,9,6,ink)
    blink=max(.08,min(1,abs((t%3.6)-1.75)*14))
    o(697,462+bob,20,21*blink,'#e4a340')
    o(697,462+bob,16,18*blink,ink)
    if blink>.6:o(703,455+bob,5,5,white)
    if thermal:
        for j in range(35):
            o(511,722,214-4*j,151-j*3,(255,99+3*j,30,17))
        o(524,717,66+6*sin(t*4),48,(255,226,128,162))
    # Mirror only the band below the ice contact.
    h=int(pt(530,1079)[1])
    if 840<h<1230:
        band=im.crop((0,h-142,1080,h)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(4))
        im.paste(band,(0,h),Image.new('L',band.size,57))
    return im
ink='#061526'

def flakes(im,t,p,near=False):
    d=ImageDraw.Draw(im,'RGBA')
    for j in range(74):
        q=.25+.75*((j*73)%101)/100
        x=(71*j+t*q*52+22*sin(t+j))%1090
        y=(167*j+t*q*93)%1340
        r=1+3*q
        oval(d,x,y,r,r,(239,251,255,int(165*q)))
    if near:
        for j in range(12):
            x=(-85+33*j if j<6 else 779+34*j)+75*sin(p*2+j/4)
            y=980+132*sin(j*13)
            d.line((x-18,y,x+71,1320),(10,28,42,202),9)
            oval(d,x-13,y,13,58,(57,42,39,210))
    return im

def channels(i,p):
    # Longitudinal section. Bands encode temperature, beads mark flow.
    parts=[]
    for up in (0,1):
        x=-.56+1.12*up
        for j in range(14):
            z=(j+.5)/14
            c=metal(colour(temp(z,up,.76)),.24,.28)
            parts.append(disc((x,1.95-j*.3,0),(0,1,0),.37,.3,c))
        for j in range(5):
            y=1.9-3.8*((j/5+p*(1-2*up))%1)
            parts.append(ball((x,y,.45),.08,metal((251,255,227),.13,.91)))
        for n in (-1,1):
            parts.append(rod((x+n*.394,-2.1,0),(x+n*.394,2.1,0),.024,metal((185,214,231),.7,.14)))
    if i==8:
        for j in range(6):
            x=-.084+.168*((p*3+j*.33)%1)
            parts.append(ball((x,1.5-.6*j,0),.055,metal((255,177,46),.2,.96)))
    yaw={2:-.8+.92*p,7:1.04-.99*p,8:.05-.3*p}[i]
    return view(parts,yaw=yaw,pitch=.21*cos(pi*p),distance=11,scale=174+29*p,warm=i==8)

def background():
    y,x=np.mgrid[0:480,0:270]
    a=np.exp(-((x-125)**2+(y-176)**2)/11600)
    return Image.fromarray(np.uint8(np.stack((6+21*a,13+47*a,25+58*a),axis=2))).resize((1080,1920))
deep=background()
def flow(i,p):
    im=deep.copy()
    d=ImageDraw.Draw(im,'RGBA')
    k=.76*(1-ease((p-.22)*2.4)) if i==9 else 0 if i==10 else (.76*ease(p*1.6) if i==11 else .76)
    left,right=412,600
    if i in (5,6):
        left=506-102*(i-5+p)
        right=left+208
    for up,x in enumerate([left,right]):
        fade=.32 if (i in (5,12) and up) or (i in (6,13) and not up) else 1
        for j in range(5):
            w=66+5*j
            d.rounded_rectangle((x-w,405,x+w,1070),w,fill=(91,189,246,14))
        for j in range(106):
            z=j/105
            c=colour(temp(z,up,k))
            c=mix((4,18,33),c,fade)
            y=430+610*z
            d.rectangle((x-63,y,x+63,y+7),c)
            d.rectangle((x-46,y,x-38,y+7),(255,255,255,58))
            d.rectangle((x+38,y,x+63,y+7),(0,11,37,60))
        sign=1-2*up
        for j in range(5):
            z=(j/5+sign*p*.91)%1
            y=470+z*525
            d.line([(x-21,y-13*sign),(x,y+9*sign),(x+21,y-13*sign)],ink,10,joint='curve')
        label(im,x,1100,'UP' if up else 'DOWN',34,white)
    if k and i>=9:
        for j in range(6):
            f=(p*2.36+j*.41)%1
            x=left+63+f*(right-left-126)
            oval(d,x,495+92*j,10*min(1,k*2),7,hot)
    if i in (9,10,11):
        x=444+121*k/.76
        d.rounded_rectangle((396,284,616,362),39,fill='#163545',outline=white,width=3)
        oval(d,x,323,29,29,hot if k else '#8cabc3')
        label(im,507,1183,'MODEL  •  HEAT TRANSFER '+('ON' if k else 'OFF'),31,hot if k else white)
    else:
        label(im,507,315,'BODY',43,hot)
        label(im,507,1178,'FOOT',42,cold)
    if i==10:
        for up,x in enumerate((left,right)):
            y=458+550*(1-p if up else p)
            xx=x+(196 if up else -196)
            d.line((x+(-64 if not up else 64),y,xx,y),white,5)
            for r,col in [(65,white),(58,ink),(50,colour(1-up))]:oval(d,xx,y,r,r,col)
            oval(d,xx-13,y-16,12,9,white)
    if i in (12,13,5,6):
        up=int(i in (6,13))
        y=458+550*(1-p if up else p)
        x=right if up else left
        c=colour(temp((y-430)/610,up,k))
        xx=x+(196 if up else -196)
        d.line((x+(-64 if not up else 64),y,xx,y),white,5)
        for r,col in [(65,white),(58,ink),(50,c)]:oval(d,xx,y,r,r,col)
        oval(d,xx-13,y-16,12,9,white)
    return im
def fieldshot(i,p,t):
    q=ease(p)
    if i==0:
        s=.94+.095*q
        u=ease(.16+1.32*p)
        x=502+12*p
        y=1045-291*s
    elif i in (1,3,14):
        s=1.75+.39*q if i==1 else 2.18-.44*p
        u=ease(1.6*p) if i==1 else 1
        x=(630-112*p if i==1 else 336+85*p)
        y=1010-s*291
    elif i==4:
        s=1.02-.10*q
        x=496
        y=1045-s*291
        u=1
    elif i==15:
        x=486+35*p
        s=.83+.13*p
        y=1045-s*291
        u=1
    elif i==16:
        s=1.24+.14*p
        x=464+47*p
        y=1045-s*291
        u=1-ease(1.4*p)
    else:
        s=1.08-.28*q
        x=511-21*p
        y=1045-s*291
        u=ease(1.64*p)
    im=bird(t,s,x,y,u,i in (3,4,14))
    d=ImageDraw.Draw(im,'RGBA')
    if i in (3,4,14):
        d.rounded_rectangle((265,240,745,310),22,fill=ink)
        label(im,505,275,'TEMPERATURE MODEL',34,white)
        if i!=4:
            for j in range(16):
                a=(j*.217+p*1.3)%1
                xx=x+s*(48+104*((j*37)%101)/100)
                yy=1102+a*109
                if j%4:continue
                oval(d,xx,yy,5,10,(255,197,79,round(210*(1-a))))
    return flakes(im,t,p,i in (0,15,17))
def scene(t,i,p,length):
    if views[i]=='studio':return channels(i,p)
    if i in (5,6,9,10,11,12,13):return flow(i,p)
    return fieldshot(i,p,t)
def verify():
    for n in range(101):
        p=n/100
        for k in [0,.38,.76]:
            a,b=temp(p,False,k),temp(p,True,k)
            assert 0<=b<a<=1
            assert abs((a-b)-(1-k))<1.e-9
            assert abs((1-temp(1,0,k))-temp(0,1,k))<1.e-9
        assert temp(1,False,.76)<temp(1,False,0)
        x,y,q=leg(p)
        assert x<554-112*q and y<=1020 and q>=.25
        for j in (2,7,8):
            m=channels(j,p)
            assert len(m.parts)<=48 and m.camera[5]>8
            assert .56-.394-.024>.084+.055
    assert leg(1)[1]+35*leg(1)[2]<860
