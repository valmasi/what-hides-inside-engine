"""An original block-built night-sky film. Orbital and atmosphere models are not to scale."""
from math import sin, cos, pi, sqrt, atan2, hypot, floor
from block3d import box, stage
from art import ease

engine='v2'
style='block3d'
lane='space'
subject='Annual meteor showers, orbital debris and the Quadrantids'
angle='timely'
signal_url='https://science.nasa.gov/image-article/apod-2026-december-30-geminids-above-the-road-to-a-new-year/'
signal_date='2026-12-30'
title='Why Do Meteor Showers Return Every Year?'
query='Why do meteor showers return every year'
description=('Why do meteor showers return every year? Earth crosses the same debris trail on its yearly orbit. '
             'Follow a tiny grain into the atmosphere, compare sparse and dense parts of a debris stream, and see why a dark sky helps for the Quadrantids on the night of 3–4 January. '
             'Original block-built animation with simplified models and synthetic narration. #MeteorShower #Quadrantids')
tags=['why meteor showers happen','annual meteor showers','Quadrantid meteor shower','shooting stars explained']
sources=[
    'https://www.nhm.ac.uk/discover/meteor-shower-lyrids-perseids-geminids-leonids-orionids.html',
    'https://science.nasa.gov/solar-system/meteors-meteorites/meteor-showers/',
    'https://science.nasa.gov/solar-system/meteors-meteorites/quadrantids/',
    'https://science.nasa.gov/learn/basics-of-space-flight/chapter1-3/'
]
hypothesis='An immediate moving meteor against a recognisable night skyline and early orbit crossing proof will retain viewers through a matched density comparison.'
visual_hook='Two bright, angled streaks race past an original block house and skywatcher under a starry night sky.'
condition='Keep the same viewing interval and Earth crossing speed; compare sparse and dense parts of a model debris stream, with more encounters in the dense section.'
consequence='The narrow Quadrantid stream has a brief peak around 3–4 January; a darker sky away from artificial lights makes faint meteors easier to see.'
techniques=['low viewpoint tracking shot','extreme scale match cut','moving overhead orbit shot','slow-motion atmospheric section','matched camera density comparison','return to the night skyline']
beats=[
    ('Why do meteor showers return?', ['Why do meteor showers','return?'],2.6),
    ('Earth revisits the same dust trail yearly.', ['Earth revisits the same','dust trail each year.'],3.05),
    ('One orbit brings it back again.', ['One orbit brings it back.','Simplified, not to scale'],2.75),
    ("Those aren't stars. They're tiny grains!", ["Not falling stars.","Tiny grains of debris!"],3.0),
    ("A grain rushes into Earth's air.", ['A grain enters','Earth’s atmosphere.'],3.15),
    ('It squeezes and heats the air.', ['It squeezes and heats','the air ahead.'],3.15),
    ('Hot gas makes that bright streak.', ['Hot gas glows.','That’s the meteor.'],3.15),
    ('Now follow Earth into the stream.', ['Follow Earth','into the debris stream.'],3.1),
    ('Near the edge, debris is sparse.', ['Sparse edge','Fewer encounters'],3.1),
    ('Watch the sky during that crossing.', ['Sparse stream','Fewer meteors'],3.1),
    ('Now cross the denser middle.', ['Same speed, same time','Denser debris'],3.1),
    ('More encounters, more meteors!', ['Denser stream','More meteors!'],3.1),
    ('The Quadrantids have a narrow stream.', ['Quadrantids','A narrow debris stream'],3.35),
    ('So their peak lasts just hours.', ['A brief peak','Just hours'],3.2),
    ('Try the night of January third to fourth.', ['Night of 3–4 January','Try the Quadrantids.'],3.75),
    ('City lights brighten the sky.', ['Bright city sky','Faint meteors can vanish.'],3.2),
    ('A darker sky reveals fainter meteors.', ['Away from bright lights,','spot fainter meteors.'],3.75)
]
stages=['hook','clue','clue','reveal']+['why']*12+['takeaway']
views=['block3d']*len(beats)
shots=[
    'Low garden viewpoint: two unmistakable bright meteors streak above house',
    'Hard scale cut to Earth moving across gold debris in its solar orbit',
    'High oblique orbital replay completes a lap back to the stream',
    'Match cut from faraway star field to enlarged irregular dust grain',
    'Track beside incoming grain toward a stepped blue atmosphere',
    'Macro side section: closely packed atmosphere markers just ahead of the grain',
    'Track behind the grain as the hot air leaves a luminous fading wake',
    'Pull back above the Earth and move into a gold stream section',
    'Matched crossing model with four particles per interval',
    'Same duration on a dark sky: one bright and one faint streak',
    'Replay the identical crossing geometry at higher debris density',
    'Same sky and time interval, several additional visible streaks',
    'Oblique overhead view of a narrow debris stream crossing the orbit',
    'Travel with Earth approaching then leaving the narrow core',
    'Back to a skywatcher outdoors during winter night',
    'A matched suburban skyline raises the sky background; faint streaks blend in',
    'Dark rural sky exposes those same faint streaks above the observer'
]
cues={0:'air',3:'spark',6:'air',10:'turn'}
NAVY=(13,27,59); HORIZON=(29,49,87); GROUND=(12,26,40)
BLUE=(40,139,218); BLUE2=(29,94,162); CYAN=(106,214,240)
GREEN=(76,183,127); GREEN2=(37,121,95)
GOLD=(255,182,72); PALE=(255,237,184); ORANGE=(237,110,44)
WHITE=(242,249,253); STARS=(149,176,217); DARK=(29,57,78)

def add(b,x,y,z,w,h,d,c,az=0,ay=0,ax=0):
    b.append(box((x,y,z),(w,h,d),c,(ax,ay,az)))

def line(b,a,c,width,col):
    x,y,z=a; X,Y,Z=c
    dx,dy,dz=X-x,Y-y,Z-z
    L=sqrt(dx*dx+dy*dy+dz*dz)
    # Box length local y. Turning about x first, then z gives the vector.
    ax=atan2(dz,hypot(dx,dy))
    az=atan2(-dx,dy)
    if L>1e-7:
        add(b,(x+X)/2,(y+Y)/2,(z+Z)/2,width,L,width,col,az,0,ax)

def cam(b,target,dist=8,ang=0,up=1,focal=1250,sky=NAVY,horizon=HORIZON,ground=GROUND):
    x,y,z=target
    return stage(b,(x+dist*sin(ang),y+up,z+dist*cos(ang)),target,focal,sky,horizon,ground)

def sphere(b,c,r,colour,kind='earth',spin=0):
    # A 7-wide voxel silhouette. Merge interior rows to limit native geometry.
    h=r/3.4
    for j in range(-3,4):
        for k in range(-3,4):
            q=3.42**2-j*j-k*k
            if q<0:continue
            n=int(sqrt(q))
            if kind=='sun':
                col=GOLD if (j+k)%3 else (255,203,89)
            else:
                col=BLUE2 if j<0 else colour
            add(b,c[0],c[1]+j*h,c[2]+k*h,(2*n+1)*h,h,h,col)
            if kind=='earth':
                # Independent stepped continent patches on the front and back surfaces.
                for l in range(-n,n+1):
                    v=sin(l*1.25+j*.8+spin)+cos(k*.92-j*1.17+spin*.4)
                    if v>1.06 and abs(j)<3 and (abs(k)>=2 or abs(l)==n):
                        add(b,c[0]+l*h,c[1]+j*h,c[2]+k*h,h*1.022,h*1.019,h*1.022,GREEN if j>=0 else GREEN2)
                if abs(j)==3:
                    add(b,c[0],c[1]+j*h,c[2]+k*h,(2*n+1)*h,h*1.005,h*1.005,WHITE)

def starfield(b,shift=0,city=False):
    for n in range(58):
        x=-11+22*((sin(n*15.133+1.24)*43758.5453)%1)
        y=3.7+10*((sin(n*27.719+2.61)*38129.183)%1)
        z=-14-(n%3)*1.4
        s=.042+.025*(n%4)
        c=(88,106,143) if city else (130+16*(n%4),160+12*(n%3),205+9*(n%4))
        add(b,x+shift,y,z,s,s,s,c)

def person(b,x,z,s=1):
    # An original anonymous block skywatcher, head tipped up, warm winter coat.
    add(b,x-.14*s,.37*s,z,.22*s,.70*s,.27*s,(37,62,83),-.035)
    add(b,x+.17*s,.37*s,z,.22*s,.70*s,.27*s,(37,62,83),.05)
    add(b,x,1.02*s,z,.60*s,.68*s,.38*s,(48,119,133))
    add(b,x,1.48*s,z,.37*s,.36*s,.34*s,(210,158,108),0,0,-.18)
    add(b,x,1.67*s,z,.42*s,.19*s,.40*s,(204,122,49),0,0,-.18)
    add(b,x-.36*s,.99*s,z,.20*s,.63*s,.22*s,(48,119,133),-.16)
    add(b,x+.38*s,1.08*s,z,.20*s,.55*s,.22*s,(48,119,133),-.68)
    add(b,x+.55*s,1.30*s,z,.23*s,.19*s,.22*s,(210,158,108),-.68)

def landscape(b,city=False,home=False):
    # Background silhouettes and foreground ridges at separate depths.
    for j in range(18):
        x=-12+j*1.4
        h=.45+.32*(j%5)
        add(b,x,h/2,-11-(j%3)*1.0,1.45,h,2.5,(21,43,64))
    for j in range(12):
        x=-11+j*2.0
        h=.48+.3*((j*7)%5)
        add(b,x,h/2,-6-(j%2)*.8,2.05,h,1.7,(25,52,63))
    if city:
        for j in range(9):
            x=-7+j*1.75; h=1.0+.38*((j*7)%5)
            add(b,x,h/2,-5,1.3,h,1.3,(47,68,91))
            for k in range(int(h/.42)):
                for m in (-.28,.28):
                    add(b,x+m,.28+k*.42,-4.33,.16,.19,.025,(251,198,93) if (k+j)%3 else (123,151,177))
    if home:
        x=-2.75
        add(b,x,.85,-3.6,2.15,1.7,1.65,(92,125,139))
        add(b,x-.54,1.88,-3.6,1.34,.2,1.92,(51,91,116),.46)
        add(b,x+.54,1.88,-3.6,1.34,.2,1.92,(51,91,116),-.46)
        add(b,x,.45,-2.76,.44,.90,.045,DARK)
        add(b,x-.63,1.06,-2.76,.43,.48,.05,GOLD)
        add(b,x+.63,1.06,-2.76,.43,.48,.05,GOLD)
    add(b,0,.11,0,13,.22,10,(24,53,63))

def streak(b,x,y,z,L,strength=1,city=False,hero=False):
    # Meteors appear as luminous trails in a small part of the sky;
    # trail widens towards the head, and the motion is consistently down-right.
    head=(x,y,z); dx=.79; dy=-.613
    for j in range(5):
        a=(x-dx*L*(j+1)/5,y-dy*L*(j+1)/5,z)
        c=(x-dx*L*j/5,y-dy*L*j/5,z)
        base=(255,230,167) if j<2 else (229,154,76)
        fade=strength*(1-.14*j)
        bg=(91,111,145) if city else (29,49,87)
        col=tuple(int(v*fade+q*(1-fade)) for v,q in zip(base,bg))
        line(b,a,c,(.18 if hero else .09)*(1-.13*j),col)
    s=.20 if hero else .12
    col=tuple(int(v*strength+q*(1-strength)) for v,q in zip(WHITE,(91,111,145) if city else HORIZON))
    add(b,x,y,z,s,s,s,col)

def night(p,mode='opening'):
    b=[]
    city=mode=='city'; home=mode=='opening'
    landscape(b,city,home)
    starfield(b,city=city)
    person(b,1.4 if home else .65,.1,1.0 if home else .85)
    if mode=='sparse':
        n=2
    elif mode=='dense':
        n=5
    elif mode=='opening':
        n=3
    else:
        n=4
    for j in range(n):
        q=(p*.92+j*.238+.12)%1
        x=-4.5+7.9*q + (.65 if j%2 else -.6)
        y=8.4-4.5*q + .82*sin(j*2.4)
        z=-9-(j%3)*1.2
        strength=1 if j==0 or (mode in ('dense','opening') and j<3) else .45
        if city and j>0:strength=.11
        streak(b,x,y,z,1.4+.4*(j%3),strength,city)
    if mode=='opening':
        # A prominent foreground-projected meteor is the moving visual puzzle.
        x=-.88+4.4*p; y=5.05-1.85*p
        streak(b,x,y,-3.9,2.55,1,False,True)
    # The opening centres the main streak high and house/observer low in frame.
    # The end comparison retains the same skywatcher and apparent tracks.
    target=(0,3.2,-3.3)
    if city:
        return cam(b,target,9.5,ang=-.04+0.03*p,up=-.2,focal=1170,
                   sky=(59,81,120),horizon=(91,111,145),ground=(27,42,58))
    return cam(b,target,9.5,ang=-.22+.45*p if mode=='opening' else -.04+.03*p,up=-.2,focal=1170)

R=3.1
def orbital(q):
    return (R*cos(q),1.55,R*sin(q))

def ring(b):
    # Small floor track segments lie in the orbital plane; no claim of literal rails.
    for j in range(72):
        a=2*pi*j/72; c=2*pi*(j+1)/72
        line(b,(R*cos(a),1.51,R*sin(a)),(R*cos(c),1.51,R*sin(c)),.043,(75,133,173))

def stream(b,width=.62,density=8):
    # Stream extends radially across the local part of the orbit (not to scale).
    for j in range(density):
        for k in range(6):
            x=1.87+.55*k+.12*sin(j*8.2+k)
            z=width*((j+.5)/density-.5)+.08*sin(k*4.2+j)
            y=1.55+.26*sin(k*2.8+j*1.4)
            s=.055+.025*((j+k)%3)
            add(b,x,y,z,s,s,s,GOLD if (j+k)%2 else PALE,.31*j,.4*k)
def orbit(p,mode):
    b=[]
    ring(b)
    sphere(b,(0,1.55,0),.92,GOLD,'sun')
    stream(b,.36 if mode in ('narrow','peak') else .82,9)
    if mode=='answer': q=-.50+.83*p
    elif mode=='lap': q=.22+(2*pi-.16)*ease(p)
    else: q=-.56+1.12*ease(p)
    c=orbital(q)
    sphere(b,c,.57,BLUE,spin=q*.8)
    if mode=='answer':
        return cam(b,(.82,1.55,.0),8.3,ang=.10+.12*p,up=8.0,focal=1370)
    if mode=='lap':
        return cam(b,(.6,1.55,0),7.8,ang=-.28+.16*p,up=10.8,focal=1310)
    return cam(b,(1.42,1.55,0),7.2,ang=.65+.18*p,up=8.0,focal=1330)

def rock(b,x,y,z,L=.48):
    # Irregular chipped grain, no spherical star shape; deliberately enlarged.
    add(b,x,y,z,L*.82,L*.74,L*.8,(159,110,70),.28,.2)
    add(b,x+L*.3,y-L*.09,z+L*.1,L*.36,L*.47,L*.45,(200,151,94),.43,.14)
    add(b,x-L*.24,y+L*.28,z-L*.02,L*.45,L*.45,L*.5,(222,178,117),-.21,.3)
    add(b,x+L*.05,y+L*.05,z+L*.42,L*.29,L*.26,L*.14,(115,89,68),.1)

def grain_reveal(p):
    b=[]
    starfield(b)
    # The distant stars remain stationary; the nearby irregular grain rotates.
    x=-.75+1.4*p; y=2.5-.48*p
    rock(b,x,y,0,1.30)
    for j in range(5):
        add(b,x-.8-j*.32,y+.36+j*.12,-.2,.11,.11,.10,(157,147,109))
    return cam(b,(0,2.35,0),5.7,ang=-.20+.36*p,up=.9,focal=1250)

def atmos(b):
    # A cutaway patch: Earth surface curves down at the sides.
    for j in range(-9,10):
        x=j*.40
        top=.97-.035*x*x
        add(b,x,top*.5,-.85,.407,top,2.7,BLUE2)
        add(b,x,top+.035,-.85,.407,.07,2.7,BLUE)
    # Widely spaced blue markers represent air; not a solid atmospheric shell.
    for j in range(14):
        x=-3.15+j*.48
        for k in range(4):
            y=1.32+k*.48-.020*x*x
            if (j*3+k)%4!=0:
                s=.055+.015*(3-k)
                add(b,x,y,-.24-(j%3)*.36,s,s,s,(71,166,218) if k<2 else (56,100,161))

def atmospheric(p,mode):
    b=[]; atmos(b)
    if mode=='entry':
        x=-2.5+1.45*p; y=3.45-1.36*p
        rock(b,x,y,.3,.32)
        target=(-.55,2.10,0); dist=6.4; up=.65; ang=-.20+.08*p
    elif mode=='compress':
        x=-.75+1.0*p; y=2.35-.40*p
        rock(b,x,y,.43,.43)
        # Air in front of the grain is compressed in this qualitative magnification.
        for j in range(5):
            for k in range(3):
                q=.28+j*.10 + (1-ease(p))*(.10+.16*j)
                dx=q; dy=-q*.39+(k-1)*(.095+.035*j+(1-ease(p))*.115)
                hot=ease(p*1.4) if j<2 else 0
                col=tuple(round(a+(c-a)*hot) for a,c in zip(CYAN,(255,184,86)))
                add(b,x+dx+.09,y+dy,.45,.085,.085,.085,col)
        target=(x+.33,y+.02,.18);dist=3.8;up=.52;ang=.08+.11*p
    else:
        x=-1.25+2.45*p;y=2.46-.78*p
        rock(b,x,y,.43,.35)
        # Ahead: heated air. Wake: progressively fading gas behind.
        for j in range(5):
            q=.10+j*.12
            add(b,x+q,y-q*.32,.45,.075,.095,.085,GOLD if j<2 else CYAN)
        for j in range(8):
            q=.20+j*.23
            w=.16-.011*j
            col=(255,230,167) if j<2 else (239,143,62) if j<5 else (133,116,104)
            add(b,x-q,y+q*.318,.42,w,w,w,col)
        line(b,(x-.16,y+.05,.42),(x-1.66,y+.53,.42),.09,ORANGE)
        target=(x-.66,y+.04,0);dist=5.25;up=.50;ang=-.08+.18*p
    return cam(b,target,dist,ang,up,1280)

def crossing(p,dense=False,approach=False):
    b=[]
    # Same small section of orbit, speed and geometry; debris density alone changes.
    for j in range(20):
        z=-2.7+j*.28
        add(b,0,1.54,z,.045,.045,.18,(76,135,177))
    n=14 if dense else 4
    z=-1.58+2.92*ease(p)
    if approach:z=-2.08+1.0*p
    for j in range(n):
        # Deterministic, fixed grain positions within the model stream.
        x=-1.44+2.88*((j*.618+.21)%1)
        zz=-.54+1.08*((j*.382+.19)%1)
        y=1.56+.30*sin(j*2.2)
        # An encountered grain is not shown passing unimpeded through solid Earth.
        d=sqrt(x*x+(zz-z)**2+(y-1.55)**2)
        if d>.80 and not (abs(x)<.67 and zz<z):
            rock(b,x,y,zz,.13)
    sphere(b,(0,1.55,z),.67,BLUE,spin=.10*p)
    # Very small contact glow when the model sphere meets a nearby grain;
    # never suggest Earth consumes all of a stream or changes its speed.
    if abs(z)<.65:
        for j in range(n):
            xx=-1.44+2.88*((j*.618+.21)%1)
            zz=-.54+1.08*((j*.382+.19)%1)
            yy=1.56+.30*sin(j*2.2)
            if .80<sqrt(xx*xx+(zz-z)**2+(yy-1.55)**2)<1.04:
                add(b,xx,yy,zz,.12,.12,.12,PALE)
    return cam(b,(0,1.55,0),5.6,ang=.63+.08*p,up=4.5,focal=1320)

def scene(t,i,p,length):
    if i==0:return night(p,'opening')
    if i==1:return orbit(p,'answer')
    if i==2:return orbit(p,'lap')
    if i==3:return grain_reveal(p)
    if i==4:return atmospheric(p,'entry')
    if i==5:return atmospheric(p,'compress')
    if i==6:return atmospheric(p,'wake')
    if i==7:return crossing(p,True,True)
    if i==8:return crossing(p)
    if i==9:return night(p,'sparse')
    if i==10:return crossing(p,True)
    if i==11:return night(p,'dense')
    if i==12:return orbit(p,'narrow')
    if i==13:return orbit(p,'peak')
    if i==14:return night(p,'opening')
    if i==15:return night(p,'city')
    return night(p,'dark')

def verify():
    # Same orbital phase returns to the same physical model position after one lap.
    for q in (-.5,0,.5,pi):
        a=orbital(q);c=orbital(q+2*pi)
        assert max(abs(x-y) for x,y in zip(a,c))<1e-8
        assert abs(hypot(a[0],a[2])-R)<1e-8
    # Orbit crosses this debris band at the positive-x point, not at the Sun.
    x,y,z=orbital(0)
    assert 1.8<x<4.8 and abs(z)<.18
    assert abs(orbital(.5)[2])>.41
    # A narrower band at the same crossing speed is crossed in less time.
    assert 2*asin_ratio(.18)<2*asin_ratio(.41)
    # Same Earth trajectory and elapsed time: dense setup contains more encounters.
    def encounters(n):
        return sum(abs(-1.44+2.88*((j*.618+.21)%1))<.67 for j in range(n))
    assert encounters(14)>encounters(4)>0
    for i in range(len(beats)):
        for p in (0,.5,.999):
            camera,b=scene(0,i,p,55)
            assert 1<=len(b)<=512 and camera[1]>0
            assert all(min(z[3:6])>0 for z in b)

def asin_ratio(w):
    from math import asin
    return asin(w/R)
