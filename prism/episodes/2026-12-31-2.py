"""Original phone rotation film. Enlarged simplified single-axis spring sensor."""
from math import sin,cos,pi,atan2,hypot
from block3d import box,stage
from art import ease

engine='v2'
style='block3d'
lane='engineering'
subject='Everyday gadgets, phone screen rotation and motion sensors'
angle='timely'
signal_url='https://www.ces.tech/About-CES/About-CES/'
signal_date='2027-01-06'
title='Why Does Your Phone Screen Rotate?'
query='Why does your phone screen rotate'
description=('Why does your phone screen rotate? Motion sensors help the phone detect gravity and choose the screen orientation. '
             'Zoom into an enlarged spring sensor, then compare the same phone tilt with rotation locked and unlocked in a supported app. '
             'Original block-built animation and synthetic narration. #PhoneSensors #AutoRotate')
tags=['phone screen rotation','auto rotate screen','phone accelerometer','orientation lock']
sources=[
    'https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion',
    'https://www.analog.com/media/en/technical-documentation/data-sheets/adxl346.pdf',
    'https://support.google.com/accessibility/android/answer/6006961?hl=en-gb',
    'https://support.apple.com/en-gb/118226'
]
hypothesis='A moving choice between rotating and fixed pictures in the first second and early visual proof will keep viewers through the close-up sensor and lock comparison.'
visual_hook='An unbranded turquoise phone tilts sharply while its little golden sun and green mountain picture rights itself.'
condition='Same handset and supported landscape app, same slow quarter turn, orientation lock on versus off. The sensor still responds in either case.'
consequence='When orientation is unlocked, a supported landscape video can fill the wide screen rather than staying sideways.'
techniques=['match cut into enlarged chip','macro dolly','side-lit sectional detail','world-relative arrow','matched replay','pullback into everyday use']
beats=[
 ('Why does your phone screen rotate?', ['Why does your phone','screen rotate?'],2.6),
 ('Sensors find down. The picture follows.', ['Sensors find down.','The picture follows.'],3.05),
 ('Look inside this little chip.', ['Inside the motion chip'],2.65),
 ('A tiny weight moves inside!', ['A tiny weight moves!','Enlarged model'],2.9),
 ('Thin springs hold the weight.', ['Thin springs hold','the tiny weight.'],3.05),
 ('Turn it and gravity pulls sideways.', ['Tilt it. Gravity pulls','along this axis.'],3.2),
 ('The weight shifts towards that side.', ['The weight shifts','towards the lower side.'],3.1),
 ('The gaps change on both sides.', ['One gap shrinks.','The other grows.'],3.1),
 ('The chip senses that change electrically.', ['The chip measures','the gap change electrically.'],3.4),
 ('Other axes help find the direction.', ['Other axes help find','the direction of gravity.'],3.3),
 ('Fast movement affects these readings too.', ['Motion changes','the readings too.'],3.3),
 ('Software works out how the phone is held.', ['Software estimates','the phone orientation.'],3.4),
 ('Try the same turn with rotation locked.', ['Same turn','Rotation locked'],3.55),
 ('The sensor still works, but the picture stays.', ['Sensor still works.','Picture stays locked.'],3.55),
 ('Unlock rotation and turn it again.', ['Unlock rotation.','Turn it again.'],3.35),
 ('In a supported app, the picture turns.', ['In a supported app,','the picture turns.'],3.4),
 ('Now the wide video fills the screen.', ['Wide video fills','the screen.'],3.7)
]
stages=['hook','clue','clue','reveal']+['why']*12+['takeaway']
views=['block3d']*len(beats)
shots=[
 'Recognisable phone rolling in front of magenta workshop wall, mountain picture snaps upright',
 'Hold sideways phone, track down-arrow relative to ground as phone rotates back',
 'Oblique open-back reveal, chip distinguished on circuit board by gold framing',
 'Match cut into enlarged model with plate pair, spring beams and visible mass displacement',
 'Macro view from above showing the spring ends attached to frame and moving mass',
 'Frame turns a quarter turn, fixed world-down arrow remains vertical',
 'Front macro replay moves mass from centre towards lower plate',
 'Near view tracks the two unequal gaps relative to the electrode faces',
 'Electrode and trace lights show differential measurement carried to chip output',
 'Two orthogonal sensing axes shown in the same slowly turning frame, one axis responds differently',
 'Sideways accelerating sensor frame: brief displacement differs from stationary gravity reading',
 'Pull out from chip through phone with signal travelling to screen controller',
 'Repeat phone turn with recognisable closed lock symbol',
 'Locked landscape phone keeps its portrait picture rotated with body, signal still pulses',
 'Unlock and match the identical slow quarter turn',
 'Reveal landscape aspect and upright image, camera slides across screen',
 'Pull back to original block viewer holding landscape phone, full-width mountains in motion'
]
cues={0:'turn',2:'spark',3:'tick',8:'pulse',14:'tick',15:'turn'}

NAVY=(25,48,85); DARK=(18,35,62); TEAL=(20,211,208); MINT=(132,255,222)
GOLD=(255,191,54); ORANGE=(250,110,48); WHITE=(249,246,225); PINK=(233,73,140)
LIME=(118,226,129); GREEN=(44,155,112); BLUE=(50,166,240); SKY=(108,207,255)
STEEL=(128,170,192); BOARD=(26,124,107); SKIN=(230,169,120)
# Phone rotates only around the front-facing Z axis. The image is independent
# of the device once orientation software selects a new layout.
def xy(x,y,a):
    return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a))
def put(b,origin,a,x,y,z,w,h,d,c,rz=0):
    X,Y=xy(x,y,a)
    b.append(box((origin[0]+X,origin[1]+Y,origin[2]+z),(w,h,d),c,(0,0,a+rz)))
def link(b,origin,a,x,y,X,Y,z,width,depth,c):
    put(b,origin,a,(x+X)/2,(y+Y)/2,z,width,hypot(X-x,Y-y),depth,c,-atan2(X-x,Y-y))
def arrow(b,o,a,start,end,c=GOLD,width=.07,z=.51):
    x,y=start; X,Y=end
    link(b,o,a,x,y,X,Y,z,width,.08,c)
    ang=atan2(Y-y,X-x)
    for sign in (-1,1):
        h=ang+pi+sign*.56
        link(b,o,a,X,Y,X+.24*cos(h),Y+.24*sin(h),z,width,.08,c)
def ring(b,o,a,x,y,r,c,z=.48):
    for j in range(16):
        f=2*pi*j/16; g=2*pi*(j+1)/16
        link(b,o,a,x+r*cos(f),y+r*sin(f),x+r*cos(g),y+r*sin(g),z,.055,.065,c)
def background(b,t,desk=True):
    if desk:
        put(b,(0,0,0),0,0,.33,-.30,8,.65,5,(62,95,142))
        for j in range(6):
            put(b,(0,0,0),0,-4.6+j*1.8,3.5,-3.5,.50,5,.24,(100,65,142))
        put(b,(0,0,0),0,0,5.65,-3.45,9,.17,.33,PINK)
        put(b,(0,0,0),0,-3.2,.86,-1.35,.7,.40,.74,ORANGE)
        put(b,(0,0,0),0,3.3,1.13,-1.5,.85,.96,.75,TEAL)
def picture(b,o,a,w,h,z,t):
    put(b,o,a,0,0,z,w,h,.045,BLUE)
    # Original miniature animated pixel landscape in the screen plane.
    put(b,o,a,-w*.27,h*.25,z+.032,w*.16,h*.24,.035,GOLD)
    for j in range(9):
        x=w*(-.444+j*.111)
        ht=h*(.13+.33*max(0,1-abs(j-2)/3)+.25*max(0,1-abs(j-6)/3))
        put(b,o,a,x,-h*.5+ht*.5,z+.038,w*.111+.005,ht,.045,GREEN if j<5 else LIME)
    put(b,o,a,0,-h*.43,z+.067,w,h*.14,.035,TEAL)
    x=w*(-.40+.8*((t*.25)%1))
    put(b,o,a,x,h*.42,z+.038,w*.13,h*.055,.04,WHITE)
def lock_icon(b,o,a,locked,x=.0,y=1.48,z=.24):
    put(b,o,a,x,y,z,.32,.25,.08,GOLD if locked else MINT)
    sx=x if locked else x+.10
    for dx in (-.10,.10):
        put(b,o,a,sx+dx,y+.205,z,.055,.18,.07,WHITE)
    put(b,o,a,sx,y+.285,z,.25,.055,.07,WHITE)
    if not locked: # Open shackle has a visible gap.
        put(b,o,a,sx+.10,y+.075,z,.055,.075,.07,DARK)
    put(b,o,a,x,y,z+.055,.05,.095,.045,NAVY)
def handset(b,o,a,land,t,locked=None,inside=False,signal=0):
    put(b,o,a,0,0,0,2.02,3.55,.30,TEAL)
    put(b,o,a,0,0,.16,1.87,3.40,.075,DARK)
    # Physical speaker / camera shape, no brand or copied UI.
    put(b,o,a,0,1.59,.21,.42,.062,.04,STEEL)
    put(b,o,a,.69,1.58,.21,.11,.11,.04,NAVY)
    put(b,o,a,1.04,.56,0,.08,.43,.19,STEEL)
    if inside:
        put(b,o,a,0,-.08,.215,1.62,2.95,.09,BOARD)
        put(b,o,a,-.45,.95,.29,.54,.51,.105,NAVY)
        for j in range(8):
            for s in (-1,1):
                put(b,o,a,-.45+s*.31,.72+j*.065,.31,.11,.032,.035,GOLD)
        put(b,o,a,.24,-.50,.27,.99,1.56,.09,STEEL)
        for j in range(5):
            y=.35+j*.23
            link(b,o,a,-.45,y,-.72,y,.27,.035,.03,GOLD)
        if signal:
            x=-.45+.8*signal;y=.95-.65*signal
            put(b,o,a,x,y,.39,.13,.13,.055,MINT)
        ring(b,o,a,-.45,.95,.43,GOLD,.41)
    else:
        if land:
            # Screen-sized landscape after discrete orientation change.
            picture(b,o,a+pi/2,3.12,1.755,.22,t)
        else:
            picture(b,o,a,1.755,.99,.22,t)
            for y in (-1.29,1.20):
                put(b,o,a,0,y,.215,1.55,.045,.025,STEEL)
        if locked is not None:lock_icon(b,o,a,locked)
def cam(b,target=(0,2.55,0),dist=8,ang=0,up=.7,focal=1250,macro=False):
    x,y,z=target
    return stage(b,(x+dist*sin(ang),y+up,z+dist*cos(ang)),target,focal,
                 (42,62,128) if not macro else (30,53,112),
                 (169,183,247) if not macro else (107,164,211),
                 (90,115,190) if not macro else (48,102,149))
def tilt(p):return -pi/2*ease(p)
def shift(a,acc=0):
    # Approximate quasi-static spring deflection along local X. Clamped only
    # within depicted range; acceleration term refers to frame, not gravity.
    return -.26*sin(a)-.20*acc
def gap(a,acc=0):
    d=shift(a,acc)
    return (.47+d,.47-d)
def sensor(b,o,a,d,mark=False,pulse=0,scale=1):
    # Frame, back, two fixed electrodes and a central conducting proof mass.
    # Springs are shown as bent silicon flexures, attached to the mass.
    def P(x,y,z,w,h,dep,c,rz=0):
        put(b,o,a,x*scale,y*scale,z*scale,w*scale,h*scale,dep*scale,c,rz)
    def L(x,y,X,Y,z,w,c):
        link(b,o,a,x*scale,y*scale,X*scale,Y*scale,z*scale,w*scale,.10*scale,c)
    P(0,0,-.22,3.45,2.54,.30,NAVY)
    for s in (-1,1):
        P(s*1.62,0,0,.20,2.54,.48,TEAL)
        P(0,s*1.18,0,3.15,.18,.48,TEAL)
        P(s*1.03,0,.06,.26,1.25,.48,GOLD)
        P(s*1.34,0,.035,.36,.13,.21,GOLD)
    P(d,0,.08,.86,.80,.50,ORANGE)
    P(d,0,.35,.50,.46,.055,GOLD)
    for s in (-1,1):
        # Folded flexure: centre stays on moving weight; outer anchor stays fixed.
        pts=[(0,s*1.09),(0,s*.94),(.36,s*.94),(.36+d*.55,s*.68),(d,s*.68),(d,s*.40)]
        for (x,y),(X,Y) in zip(pts,pts[1:]):
            L(x,y,X,Y,.08,.075,STEEL)
    if mark:
        for s in (-1,1):
            x1=d+s*.43;x2=s*.90
            L(x1,s*.12,x2,s*.12,.42,.045,MINT)
            for x in [x1,x2]:
                L(x,s*.12-.09,x,s*.12+.09,.42,.047,MINT)
    if pulse:
        for s in (-1,1):
            P(s*(1.16+.30*ease(pulse)),0,.37,.10,.14,.06,MINT)
        # Output indicator is qualitative, not a depiction of charge crossing the gap.
        P(0,-1.04,.41,.38+.33*abs(d)/.26,.10,.05,MINT)
def down(b,o,x,y):
    arrow(b,o,0,(x,y),(x,y-1.02),GOLD,.10,.57)
def person(b,t):
    # Custom character with distinct trapezoidal-block silhouette and no game assets.
    for s in (-1,1):
        put(b,(0,0,0),0,s*.36,.31,.17,.61,.47,.87,NAVY)
        put(b,(0,0,0),0,s*.36,.80,0,.53,.71,.61,BLUE)
    put(b,(0,0,0),0,0,1.63,0,1.48,1.0,.74,ORANGE)
    put(b,(0,0,0),0,0,2.58,0,1.12,.94,.88,SKIN)
    put(b,(0,0,0),0,0,3.06,-.03,1.21,.26,.92,NAVY)
    for s in (-1,1):
        put(b,(0,0,0),0,s*.24,2.63,.456,.10,.12,.045,NAVY)
        link(b,(0,0,0),0,s*.73,1.78,s*1.64,1.42,.47,.30,.34,ORANGE)
        put(b,(0,0,0),0,s*1.76,1.43,1.04,.29,.43,.50,SKIN)
    put(b,(0,0,0),0,0,2.39,.463,.28,.045,.028,NAVY)
def scene(t,i,p,length):
    b=[]; o=(0,2.60,0)
    if i==0:
        background(b,t)
        a=-pi/2*ease(.13+1.22*p)
        handset(b,o,a,a<-.77,t)
        return cam(b,target=(0,2.62,0),dist=7.4-.5*p,ang=.20-.16*p,up=.55,focal=1380)
    if i==1:
        background(b,t)
        a=-pi/2+pi/2*ease(p)
        handset(b,(-.63,2.65,0),a,a<-.77,t)
        down(b,(0,0,0),1.62,3.28)
        return cam(b,dist=7.9,ang=-.12+.18*p,up=.4,focal=1360)
    if i==2:
        background(b,t);handset(b,o,-.06,False,t,inside=True,signal=p)
        return cam(b,target=(-.42,3.28,0),dist=7.5-3.0*ease(p),ang=.27-.10*p,up=.8,focal=1190)
    if i in (3,4,5,6,7,8):
        o=(0,2.7,0)
        a=tilt(p) if i in (3,5,6) else (-.0 if i==4 else -pi/2)
        d=shift(a)
        sensor(b,o,a,d,mark=i in (6,7),pulse=(.15+.85*p) if i==8 else 0)
        if i in (3,5,6):
            down(b,o,2.00,.55)
        settings={3:(7.3,.15,.65,1370),4:(5.65,-.29,.95,1270),
                  5:(7.8,.08,.32,1280),6:(5.8,-.08,.27,1240),
                  7:(5.35,.13,.48,1200),8:(6.3,-.26,.75,1250)}
        dist,ang,up,focal=settings[i]
        return cam(b,o,dist-.23*p,ang+.16*(p-.5),up,focal,True)
    if i==9:
        # Two idealised sensing cells, each rotated ninety degrees around Z.
        # Vertically staggered models are a comparison, not chip packaging.
        a=tilt(p)
        sensor(b,(0,3.82,0),a,shift(a),scale=.55,mark=True)
        sensor(b,(0,1.38,0),a+pi/2,shift(a+pi/2),scale=.55,mark=True)
        down(b,(0,0,0),1.62,3.06)
        return cam(b,(0,2.64,0),7.2-.15*p,.13+.14*p,.48,1310,True)
    if i==10:
        # Small acceleration to right and then left; inertial displacement
        # opposes the acceleration. A short sine-driven position path.
        a=0; x=.27*sin(2*pi*p);acc=-sin(2*pi*p)
        sensor(b,(x,2.65,0),a,shift(a,acc),mark=True)
        if abs(acc)>.12:
            arrow(b,(x,2.65,0),0,(-.1,1.60),(.85*acc,1.60),GOLD,.075,.48)
        return cam(b,dist=7.45,ang=.10-.16*p,up=.40,focal=1280,macro=True)
    if i==11:
        background(b,t);handset(b,o,-pi/2*ease(p),False,t,inside=True,signal=.10+.89*p)
        return cam(b,target=(0,2.58,0),dist=6.2+1.5*ease(p),ang=-.20+.28*p,up=.5,focal=1300)
    if i in (12,13,14,15):
        background(b,t)
        a=tilt(p) if i in (12,14) else -pi/2
        locked=i in (12,13)
        handset(b,o,a,(not locked and a<-.77),t,locked=locked)
        if i==13:
            down(b,o,2.05,.52)
            # Moving indicator next to physical edge illustrates sensor data
            # continuing despite unchanged image orientation.
            for j in range(3):
                put(b,o,0,1.88+j*.14,-.75,.58,.10,.16+.18*ease((p*3-j)%1),.09,MINT)
        return cam(b,dist=7.7-.45*p,ang=.12-.22*p,up=.48,focal=1320)
    background(b,t)
    # Lower viewpoint travels back to reveal hands supporting the landscape phone.
    person(b,t)
    handset(b,(0,1.43,1.05),-pi/2,True,t)
    return cam(b,target=(0,1.80,.62),dist=7.9+.45*p,ang=-.12+.24*p,up=.48,focal=1350)

def verify():
    assert abs(shift(0))<1e-8 and abs(shift(-pi/2)-.26)<1e-8
    assert abs(shift(pi/2)+.26)<1e-8
    for j in range(101):
        a=-pi/2*j/100
        d=shift(a)
        left,right=gap(a)
        assert abs(left+right-.94)<1e-8 and min(left,right)>=.21-1e-8
        assert d>=-1e-8 and d+.43<.90 and d-.43>-.90
        X,Y=xy(d,0,a)
        assert Y<=1e-8 and abs(hypot(X,Y)-abs(d))<1e-8
        x,y=xy(1,0,a);xx,yy=xy(0,1,a)
        assert abs(x*xx+y*yy)<1e-8
        assert abs(shift(a)**2+shift(a+pi/2)**2-.26**2)<1e-8
    assert shift(0,1)<0<shift(0,-1)
    assert abs(sum(gap(0,1))-.94)<1e-8
    for i in range(len(beats)):
        for p in (0,.27,.51,.76,.99):
            camera,blocks=scene(i*3+p,i,p,55)
            assert 1<=len(blocks)<=512 and camera[1]>0
            # All positive dimensions; camera is in front of all boxes.
            for v in blocks:
                assert min(v[3:6])>0 and v[1]+max(v[3:6])>0
