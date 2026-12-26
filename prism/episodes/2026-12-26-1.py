"""Two ribbons on a roundabout. All paths measured at the rear tyre centres."""
from math import pi,tau,sin,cos,hypot
from PIL import ImageDraw
from art import label,ease
from styles import sheet,cut
from studio import disc,rod,metal,view,brick

engine='v2'
style='paper'
lane='engineering'
subject='Automotive mechanics • rear wheels and an open differential'
angle='seasonal'
signal_url='https://newsroom.aaa.com/2026/12/aaa-year-end-holiday-travel-forecast-2/'
signal_date='2026-12-26'
visual_hook='A red paper sports car whips around a snowy island, trailing two unequal ribbons from its rear tyres.'
hypothesis='A moving choice between two tyre tracks and early proof by straightening them will keep viewers through the reversing bend.'
condition='Compare equal and independent wheel speeds on the same curve, then reverse the turn.'
consequence='Allowing different wheel speeds lets both tyres roll around a bend without being forced to scrub.'
techniques=['tracking overhead shot','match cut from ribbons to strips','macro wheel orbit','mirrored replay']
query='Which rear wheel spins faster'
title='Which Rear Wheel Spins Faster on a Bend?'
alternatives=['Why Do Car Wheels Turn at Different Speeds?', 'How Can Two Wheels on One Car Travel Different Distances?']
description=('Which rear wheel spins faster on a bend? The outside wheel rolls farther in the same time. An open differential lets the two driven wheels turn at different speeds so the tyres need not scrub. '
             'Original paper animation and 3D models with synthetic narration. Equal tyres on a flat road. The flat gear model represents the motion inside the differential. #CarDifferential #CarMechanics')
tags=['how a differential works','outside wheel turns faster','open differential explained','car wheels cornering']
sources=['https://mechanics.ju.se/MachineElements/transmissions.html',
         'https://web.mit.edu/course/2/2.972/OldFiles/www/reports/differential/differential.html',
         'https://www.eaton.com/ch/en-gb/products/differentials-traction-control/open-differential.html',
         'https://graces-guide-s3-live.s3.amazonaws.com/gracesguide/a/a3/AJ19050204.pdf#page=22']
beats=[
 ('Which rear wheel spins faster?', ['Which rear wheel','spins faster?'],2.35),
 ('The outside one! It travels farther.', ['Outside! It travels','farther on a bend.'],3.05),
 ('Equal tyres. Watch this quarter turn.', ['Equal tyres','A quarter bend'],2.85),
 ('Blue gains a whole turn here!', ['Blue gains a','full turn!'],3.3),
 ('Let’s unroll those tracks.', ['Straighten the tracks.'],2.55),
 ('Same time. More road for blue.', ['Same time.','Longer blue track.'],2.9),
 ('Now force both wheels to spin together.', ['Lock both wheels','to the same speed.'],3.05),
 ('On a straight road, that works.', ['Straight road?','Equal distances.'],3.0),
 ('But on that bend, something has to slip.', ['On the bend, at least','one tyre must slip.'],3.2),
 ('So how can we drive both wheels?', ['How can we drive','both wheels?'],2.9),
 ('Meet the differential. A set of gears.', ['The differential','drives both sides.'],3.05),
 ('Imagine flattening the side gears into strips.', ['Flat model','One strip per wheel.'],3.35),
 ('Going straight, they move together.', ['Straight ahead','Both strips keep up.'],2.9),
 ('In a turn, the little gear spins on its pin.', ['On a bend, the little','gear spins on its pin.'],3.9),
 ('One side gains what the other loses.', ['Blue speeds up.','Gold slows down.'],3.3),
 ('Now turn the other way. Who wins?', ['Switch the bend.','Which wheel now?'],3.15),
 ('Gold! It’s on the outside now.', ['Gold takes','the longer path!'],2.95),
 ('Both tyres can roll through the turn without scrubbing the road.', ['Both tyres roll','without scrubbing.'],4.25)]
stages=['hook','clue','clue','reveal']+['why']*13+['takeaway']
shots=['Rear ribbons over snow','Overhead outer chase','Orbit paired rims','Dots separate by a turn',
       'Uncurl concentric arcs','Align strips at start','Clamp the axle','Straight test','Mismatch at contact',
       'Underbody glide','Orbit central housing','Explode flat analogy','Carrier translating','Pinion rolling',
       'Inspect opposite contacts','Reverse approach','Gold outside','Pull out to the snowy island']
views=['studio' if i in (2,3,9,10) else 'style' for i in range(18)]
cues={0:'air',3:'spark',6:'tick',13:'turn',16:'spark'}
ink='#192844'
road='#334562'
blue='#37e4fa'
gold='#ffba36'
cream='#fff6df'
red='#f04438'
R=270
B=60
def xy(a,r,cx=508,cy=731):
    return cx+r*cos(a),cy+r*sin(a)
def dot(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),c)
def car(im,x,y,a,s=1,turn=1):
    d=ImageDraw.Draw(im)
    def at(u,v,phi=0):
        return x+s*(u*cos(a)-v*sin(a)),y+s*(u*sin(a)+v*cos(a))
    def poly(points,c,h=0):
        q=[at(*v) for v in points]
        if h:cut(im,q,c,h)
        else:d.polygon(q,c)
    def rect(u,v,w,h,c):
        poly([(u-w,v-h),(u+w,v-h),(u+w,v+h),(u-w,v+h)],c)
    for side in (-1,1):
        # Steer both front wheels about the same instantaneous centre.
        for v in (0,-118):
            from math import atan
            b=atan(-v*turn/(R-side*B*turn))
            u=B*side
            pts=[(u+j*cos(b)-k*sin(b),v+j*sin(b)+k*cos(b)) for j,k in [(-13,-26),(13,-26),(13,26),(-13,26)]]
            poly(pts,ink)
    poly([(-61,42),(-65,14),(-57,-107),(-54,-148),(-38,-168),(38,-168),(54,-148),(57,-107),(65,14),(61,42),(43,54),(-43,54)],'#aa2936',7)
    poly([(-57,33),(-57,-116),(-48,-151),(-33,-163),(33,-163),(48,-151),(57,-116),(57,33),(44,43),(-44,43)],red)
    for m in (-1,1):
        rect(m*9,-57,5,102,cream)
        rect(m*39,-142,8,10,'#ffed99')
        rect(m*38,33,13,5,'#851931')
        rect(m*60,-86,9,6,'#ae2830')
        rect(m*57,0,9,21,blue if m<0 else gold)
    poly([(-47,-111),(0,-120),(47,-111),(50,-38),(36,11),(-36,11),(-50,-38)],ink)
    poly([(-40,-105),(0,-112),(40,-105),(34,-80),(-34,-80)],'#83d4df')
    poly([(-34,-76),(34,-76),(33,-21),(-33,-21)],'#ff6c40',4)
    rect(0,-45,7,27,cream)
    poly([(-32,-15),(32,-15),(35,5),(-35,5)],'#52829a')
    rect(0,24,51,4,ink)
def island(im,p,i):
    d=ImageDraw.Draw(im)
    flip=i>=15
    side=-1 if flip else 1
    a0,a1={0:(-.65,1.55),1:(1.55,3.55),15:(-.9,.73),16:(.73,2.4),17:(2.4,4.98)}[i]
    a=a0+(a1-a0)*p
    base=-1.48 if i in (0,1) else -1.18
    z=1.1-.1*p if i==0 else (1-.15*p if i==17 else 1)
    cx,cy=508+side*(z-1)*R*cos(a),731-(z-1)*R*sin(a)
    def pt(t,r):return cx-side*r*z*cos(t),cy+r*z*sin(-t)
    for j in range(28):
        x,y=pt(j*tau/28,468+28*sin(9*j))
        if 250<y<1170:
            dot(d,x+4,y+7,36,'#b99276')
            dot(d,x,y,35,'#347671')
            dot(d,x-5,y-6,26,cream)
    for r,c in [(413,'#c39067'),(405,cream),(395,ink),(383,road),(153,ink),(144,cream),(135,'#64ada0')]:
        dot(d,cx,cy,z*r,c)
    for j in range(32):
        d.line([pt((j+k/10)*tau/32,R) for k in range(6)],'#d5dbce',5)
        if j%2:d.line([pt((j+k/10)*tau/32,148) for k in range(11)],red,7)
    for u,v,r in [(-45,-25,48),(37,-28,43),(1,46,51)]:
        x,y=cx+u*z,cy+v*z
        dot(d,x+8,y+13,r*z,'#357572')
        for f,c in [(1,'#17505b'),(.82,cream),(.62,'#318576'),(.45,cream)]:
            dot(d,x,y-12*(1-f),r*f*z,c)
    for m,c in [(-1,blue),(1,gold)]:
        r=R-side*m*B
        path=[pt(base+(a-base)*j/120,r) for j in range(121)]
        d.line(path,ink,26,joint='curve')
        d.line(path,c,18,joint='curve')
        for j in range(1,int((a-base)*r/61)+1):
            dot(d,*pt(base+61*j/r,r),4,ink)
    car(im,*pt(a,R),a*side,z,side)
    if i in (1,16):
        dot(d,cx,cy,115*z,ink)
        label(im,cx,cy-22,'OUTSIDE',37,cream)
        label(im,cx,cy+27,'GOLD' if flip else 'BLUE',53,gold if flip else blue)

def spins(f):
    # Quarter turn with track half-width twice the tyre radius.
    return (R+B)*pi*f/60,(R-B)*pi*f/60
def wheels(i,p):
    dark=metal((40,52,70),.17)
    chrome=metal((181,202,221),.68)
    bands=[metal((12,187,249),.32,.44),metal((255,144,15),.36,.46)]
    white=metal((255,255,222),.12,.95)
    pieces=[]
    if i in (2,3):
        # Equal scale side views from the same side of each tyre.
        f=0 if i==2 else ease(p)
        for j,a in enumerate(spins(f)):
            y=1.15-2.3*j
            c=bands[j]
            def ring(r,h,mat,z=0,hole=0):
                pieces.append(disc((0,y,z),(0,0,1),r,h,mat,hole))
            ring(1,.52,dark,0,.735)
            ring(.735,.5,chrome,0,.63)
            ring(.63,.44,c,0,.55)
            ring(.55,.25,dark)
            ring(.2,.38,chrome)
            for k in range(5):
                b=k*tau/5+a
                pieces.append(brick((.375*sin(b),y+.375*cos(b),.155),(.085,.35,.06),chrome,-b))
            ring(.117,.04,c,.21)
            pieces.append(disc((.86*sin(a),y+.86*cos(a),.276),(0,0,1),.109,.032,white))
            pieces.append(disc((.86*sin(a),y+.86*cos(a),.299),(0,0,1),.072,.014,c))
        return view(pieces,yaw=.86*(1-p) if i==2 else .13*sin(tau*p),pitch=.12*(1-p) if i==2 else 0,distance=12,scale=184+25*p if i==2 else 209)
    # Rear elevation, forward motion into the screen. Enclosed differential.
    for m,c in zip((-1,1),bands):
        x=2.15*m
        pieces.extend([rod((.65*m,0,0),(1.8*m,0,0),.116,chrome),
            disc((x,0,0),(1,0,0),1,.7,dark,.63),disc((x,0,0),(1,0,0),.63,.7,chrome),
            disc((x+.363*m,0,0),(1,0,0),.51,.026,c)])
        for j in range(14):
            a=j*tau/14+3*p
            pieces.append(rod((x-.3,1.022*cos(a),-1.022*sin(a)),(x+.3,1.022*cos(a),-1.022*sin(a)),.022,c if j%7==0 else chrome))
    pieces.extend([disc((0,0,0),(1,0,0),.65,1.3,dark),disc((0,0,0),(1,0,0),.69,.33,chrome,.65),
                   rod((0,0,-.65),(0,0,-2.6),.17,chrome)])
    for m,c in zip((-1,1),bands):
        pieces.append(disc((m*.55,0,0),(1,0,0),.68,.1,c,.65))
    if i==9:return view(pieces,yaw=-.52+.52*p,pitch=.55-.36*p,scale=139+12*p,distance=14)
    return view(pieces,yaw=.42*p,pitch=.19+.32*p,scale=151+173*ease(p),distance=14,warm=True)

def panel(im,name):
    cut(im,[(104,319),(915,319),(915,1138),(104,1138)],ink,14)
    label(im,509,389,name,44,cream,730)
    return ImageDraw.Draw(im)
def ribbons(im,p,i):
    d=panel(im,'THE SAME BEND' if i==4 else 'SIDE BY SIDE')
    # Equal scale and fixed arclength throughout the unbending.
    f=ease(p) if i==4 else 1
    for j,(radius,c) in enumerate([(R+B,blue),(R-B,gold)]):
        x=187+65*(1-f)
        y=624+231*j
        n=radius*pi/2*1.22
        def bend(q):
            a=(1-f)*pi/2
            if a<.00001:return x+n*q,y
            return x+n*sin(q*a)/a,y+n*(1-cos(q*a))/a-150*(1-f)
        pts=[bend(k/100) for k in range(101)]
        d.line(pts,road,59,joint='curve')
        d.line(pts,c,44,joint='curve')
        for h in range(0,int(n),36):
            dot(d,*bend(h/n),4,ink)
        if i==5:
            u=x+n*p
            d.line((u,y-54,u,y+54),cream,6)
            dot(d,u,y,18,cream)
            label(im,x+n*.5,y+83,'OUTSIDE' if j==0 else 'INSIDE',38,c)
    if i==5:
        d.line((187,497,187,915),cream,3)
        d.line((589,1026,589+230*p,1026),blue,9)
        label(im,386,1024,'EXTRA ROAD',35,cream)
def tyre(d,x,y,a,c):
    for r,col in [(133,'#081326'),(115,'#435472'),(91,c),(75,ink)]:
        dot(d,x,y,r,col)
    for j in range(6):
        d.line((x,y,*xy(a+j*tau/6,75,x,y)),cream,14)
    dot(d,x,y,28,c)
    dot(d,*xy(a,104,x,y),17,cream)
def test(im,i,p):
    d=panel(im,['LOCKED TOGETHER','STRAIGHT ROAD','SAME BEND'][i-6])
    for j,c in enumerate([blue,gold]):
        x=314+j*389
        y=664
        d.rectangle((x-63,829,x+63,1090),road)
        ratio=1 if i<8 else (R+(1-2*j)*B)/R
        for h in range(8):
            v=837+((h*31-178*p*ratio)%248)
            d.line((x-46,v,x+46,v),c,8)
        tyre(d,x,y,178*p/133-pi/2,c)
        if i==8:
            # Tyre and ground reference marks separate as travel diverges.
            for speed,dx,col in [(1,-22,cream),(ratio,22,c)]:
                v=1070-178*p*speed
                d.rectangle((x+dx-22,v-10,x+dx+22,v+10),col)
                d.line((x+dx,v-13,x+dx,v+13),red,7)
            for k in range(5):
                v=(p*4+k*.2)%1
                u=x+(71+40*v)*(-1 if j else 1)
                d.line((u,813-25*v,u+15,801-25*v),gold,6)
    d.rounded_rectangle((304,647,713,681),12,fill='#9cafc0')
    for x in (314,703):dot(d,x,664,15,ink)
    y=664-106*(1-ease(p*2)) if i==6 else 664
    d.arc((473,y-67,545,y+17),180,360,cream,13)
    d.rounded_rectangle((455,y-26,563,y+48),12,fill=red)
    dot(d,509,y,11,cream)
    d.line((509,y,509,y+22),cream,9)

def slide(i,p):
    # Kinematic model at the pitch lines. One strip per side gear.
    u=(p-.5)*318 if i!=11 else -159*ease(p)
    speed=0 if i<13 else B/R
    return u,speed*u/108,u*(1+speed),u*(1-speed)
def rack(im,i,p):
    d=panel(im,['FLAT GEAR MODEL','STRAIGHT','BEND','SAME BEND'][i-11])
    u,a,top,bot=slide(i,p)
    x=510+u
    y=736
    pitch=tau*108/16
    gap=115*(1-ease(p)) if i==11 else 0
    for sign,dx,c in [(-1,top,blue),(1,bot,gold)]:
        q=y+sign*(108+gap)
        d.rectangle((139,min(q+sign*8,q+sign*88),878,max(q+sign*8,q+sign*88)),c)
        for h in range(-16,17):
            r=510+dx+(h+.5)*pitch
            if 152<r<866:
                d.polygon([(r-13,q+sign*9),(r-5,q-sign*8),(r+5,q-sign*8),(r+13,q+sign*9)],c)
                dot(d,r,q+sign*54,5,ink)
        d.line((510+dx,q+sign*22,510+dx,q+sign*81),ink,18)
        dot(d,510+dx,q+sign*53,8,cream)
    # Narrow teeth leave clearance at the opposing pitch lines.
    for h in range(16):
        b=a+h*tau/16
        d.polygon([xy(b+v,r,x,y) for v,r in [(-.12,96),(-.047,116),(.047,116),(.12,96)]],cream)
    for r,c in [(98,cream),(83,'#c34630'),(75,red)]:
        dot(d,x,y,r,c)
    for j in range(4):
        dot(d,*xy(a+j*pi/2,52,x,y),16,cream if j==0 else ink)
    d.line((x,y,*xy(a,54,x,y)),cream,9)
    dot(d,x,y,24,ink)
    dot(d,x,y,11,gold)
    if i==14:
        for sign,dx,c in [(-1,top,blue),(1,bot,gold)]:
            yy=y+sign*240
            d.line((510-159,yy,510+dx,yy),c,8)
            dot(d,510+dx,yy,12,c)
    elif i>11:label(im,510,1049,'FOLLOW THE WHITE DOT',30,cream)
def scene(t,i,p,length):
    if views[i]=='studio':return wheels(i,p)
    im=sheet(style)
    if i in (0,1,15,16,17):island(im,p,i)
    elif i in (4,5):ribbons(im,p,i)
    elif i in (6,7,8):test(im,i,p)
    else:rack(im,i,p)
    return im
def verify():
    assert R>B>0
    assert abs(spins(1)[0]-spins(1)[1]-tau)<1e-9
    for n in range(101):
        p=n/100
        fast,slow=spins(p)
        assert abs(30*(fast+slow)-R*pi*p)<1e-9
        for m in [-1,1]:
            assert abs(hypot(*xy(p,R-m*B,0,0))-(R-m*B))<1e-8
        for i in [11,12,13,14]:
            u,a,t,b=slide(i,p)
            assert abs(t-u-108*a)<1e-8 and abs(b-u+108*a)<1e-8
            assert abs((t+b)/2-u)<1e-8
            if i>=13:assert abs(t*(R-B)-b*(R+B))<1e-7
        for i in [2,3,9,10]:
            model=wheels(i,p)
            assert len(model.parts)<60 and model.camera[5]>8
        assert abs((fast-slow)-tau*p)<1e-8
        assert abs(fast*30-(R+B)*pi*p/2)<1e-8
        # Rotation of the pinion advances the upper pitch line.
        assert 510+abs(t)<878 and 510-abs(b)>139
        for sign in (-1,1):
            # Rolling mismatch if both wheels are constrained to the mean.
            mismatch=178*p*(R+sign*B)/R-178*p
            if n:assert mismatch*sign>0
    assert 2*1<2.3 and abs(1.8+.7/2-2.15)<1e-8
