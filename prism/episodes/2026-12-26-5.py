"""Falling in company. Local drop and idealised circular orbit, in separate scales."""
from math import pi,sin,cos,hypot,sqrt
from block3d import box,stage
from art import ease
engine='v2'
style='block3d'
lane='space'
angle='evergreen'
subject='Space station free fall and storing loose objects in orbit'
visual_hook='A gold-visored astronaut tips sideways while a red tomato drifts past the helmet instead of dropping.'
hypothesis='An immediate choice between falling and floating with early proof from a moving floor will hold attention through the orbit test.'
techniques=['rolling character against stationary cabin','tracking cutaway','matched slow motion replay','orbital pullback','macro docking view']
condition='Release an object at the same height in a fixed cabin and then in a freely falling cabin. Separately vary only sideways launch speed in an ideal orbit model.'
consequence='A drifting bag can get lost. Fastening it to the wall keeps it within reach.'
title='Why Do Astronauts Float?'
alternatives=['What Keeps Astronauts off the Floor?', 'How Can You Fall and Still Float?']
query='Why do astronauts float'
description=('Why do astronauts float? Gravity pulls them and their space station into free fall together. Sideways speed keeps them falling around Earth. '
             'Try the moving floor puzzle, then discover what happened to two real space tomatoes. Original block animation with synthetic narration. '
             'Simplified models, enlarged objects and compressed time. The bag scenes illustrate the problem and a possible fix. #Astronauts #FreeFall')
tags=['why astronauts float in space','weightlessness on the ISS','microgravity explained','how orbit works']
sources=['https://www.nasa.gov/centers-and-facilities/glenn/what-is-microgravity/',
'https://blogs.esa.int/tim-peake/2016/03/27/frequently-asked-questions/index.html',
'https://www.nasa.gov/missions/station/iss-research/how-do-we-do-research-in-zero-gravity-we-asked-a-nasa-expert-episode-62/',
'https://www.nasa.gov/missions/station/iss-research/nasa-lets-ketchup-on-international-space-station-tomato-research/']
beats=[
 ('Why do astronauts float?', ['Why do astronauts','float?'],2.25),
 ('They fall with the station under gravity.', ['Gravity makes both','fall together.'],3.15),
 ('See the gap beneath those boots?', ['Watch the gap','below the boots.'],2.8),
 ('Even the floor is falling!', ['The floor falls too!'],2.65),
 ('Both fall at the same rate.', ['Same rate, same gap.'],2.7),
 ('Try this model in slow motion.', ['Slow motion model','Watch the tomato.'],2.7),
 ('Hold the cabin still. Let go.', ['Cabin held still','Release the tomato.'],2.85),
 ('The tomato drops to the floor.', ['The gap closes.'],2.8),
 ('Now release the cabin too.', ['Same start','Let both fall.'],2.7),
 ('Same fall, same gap. It looks weightless!', ['Both fall equally.','Same rate, same gap.'],3.2),
 ('So why doesn’t the station hit Earth?', ['Why does it miss','the ground?'],3.05),
 ('Imagine starting with no sideways speed.', ['Orbit model','No sideways speed'],3.15),
 ('Gravity pulls you straight down.', ['Straight towards Earth.'],2.7),
 ('Now give it enough sideways speed.', ['Same height','Add sideways speed.'],2.85),
 ('Earth curves away as you fall. That’s orbit!', ['Falling around Earth','is orbit!'],3.45),
 ('Inside, even a little nudge can send things drifting.', ['Loose things can','drift out of reach.'],3.55),
 ('Two bagged tomatoes actually went missing for months!', ['Two real tomatoes','lost for months!'],3.45),
 ('Crews use hook and loop strips. Now the bag stays handy!', ['Fasten the bag.','It stays within reach.'],4.6)]
stages=['hook','clue','clue','reveal']+['why']*13+['takeaway']
views=['block3d']*18
shots=['Tumbling pilot and red fruit','Falling cabin cutaway','Track the boot soles','Drop past measuring posts','Dolly alongside with unchanged gap','Push into test cabin','Stationary shell','Impact close up','Replay with moving floor','Follow tomato past ruler','Solar wings sweep over Earth','Point at rest above globe','Radial descent','Launch along tangent','Circle Earth with glowing trail','Loose pair floats past visor','Bag disappears beyond locker','Fasten patch and pull back to pilot']
cues={0:'air',3:'turn',7:'tick',10:'air',14:'spark',17:'tick'}
ink=(12,21,47)
blue=(53,98,150)
snow=(244,251,255)
slate=(117,165,203)
orange=(255,120,21)
gold=(255,198,47)
mint=(58,255,228)
red=(255,41,33)
leaf=(99,225,59)
sky=(5,8,26)
def part(b,x,y,z,w,h,d,c,a=0):
    b.append(box((x,y,z),(w,h,d),c,(0,0,a)))
def group(b,x,y,z,a,s=1):
    def add(u,v,w,l,h,d,c,r=0):
        part(b,x+s*(u*cos(a)-v*sin(a)),y+s*(v*cos(a)+u*sin(a)),z+s*w,l*s,h*s,d*s,c,a+r)
    return add
def fruit(b,x,y,z,s,a):
    f=group(b,x,y,z,a,s)
    f(0,0,0,.76,.84,.74,red)
    for j in (-1,1):
        f(j*.45,0,0,.14,.56,.56,(245,44,21))
        f(j*.19,.45,0,.36,.08,.17,leaf,j*.17)
    f(.01,.51,0,.09,.18,.11,leaf,-.25)
    f(-.2,.18,.382,.16,.11,.024,(255,186,127))
def pilot(b,x,y,z,s,a,p):
    f=group(b,x,y,z,a,s)
    f(0,.02,-.45,1.35,1.54,.41,slate)
    f(0,0,0,1.16,1.25,.82,snow)
    f(0,-.48,.426,1.17,.15,.05,blue)
    f(0,.13,.462,.78,.49,.104,ink)
    for j in range(3):
        f(-.23+j*.23,.13,.535,.13,.18,.042,[mint,gold,orange][j])
    f(0,.72,0,1.02,.19,.87,ink)
    f(0,1.44,0,1.67,1.26,1.35,snow)
    f(0,1.45,.69,1.49,1.02,.12,ink)
    f(0,1.45,.79,1.36,.87,.08,(210,89,15))
    f(0,1.55,.836,1.36,.65,.012,gold)
    f(-.27,1.76,.85,.55,.092,.014,snow)
    f(-.57,1.61,.85,.1,.16,.014,snow)
    for j in (-1,1):
        f(j*.91,1.42,0,.15,.56,.69,blue)
        f(j*.31,-.77,0,.49,.29,.59,ink)
        f(j*.31,-1.13,0,.52,.44,.61,snow)
        f(j*.31,-1.44,.05,.54,.18,.71,orange)
        f(j*.31,-1.685,.12,.57,.31,.9,snow)
        f(j*.31,-1.91,.12,.58,.14,.91,ink)
        r=j*(.38+.16*sin(p*3+j))
        f(j*.795,.36,0,.43,.48,.66,orange)
        for d,h,c in [(.39,.49,snow),(.72,.17,blue),(.96,.31,snow)]:
            f(j*.795+d*sin(r),.36-d*cos(r),0,.39,h,.53,c,r)
def stars(b):
    for i in range(61):
        w=.04+.06*((i*17)%11)/10
        part(b,(i*37%73-36)*.47,22+(i*31%67-33)*.42,-19-i%5,w,w,w,slate if i%3 else snow)
def camera(b,x,y,z,d,a,h,f=1300):
    return stage(b,(x+d*sin(a),y+h,z+d*cos(a)),(x,y,z),f,sky,(9,23,55),(5,12,30))
def room(b):
    for i in (-1,1):
        part(b,0,22+i*3,-1.6,11,.18,5,blue)
        part(b,0,22+i*2.86,-1,9,.08,.18,mint)
        for j in range(3):
            x=i*(2.12+j*1.2)
            part(b,x,22,-3.6,1.18,5.82,.36,(47,74,111))
            for k in (-1,1):
                part(b,x,22+1.4*k,-3.36,1,2.38,.12,blue)
                part(b,x,22+1.4*k,-3.26,.56,.12,.08,slate)
            part(b,x,22,-3.26,.65,.09,.1,orange)
        part(b,i*1.47,22,-3.52,.1,5.8,.38,slate)
        part(b,0,22+i*2.28,-3.58,2.85,1.16,.32,ink)
        part(b,0,22+i*1.68,-3.52,2.9,.07,.33,mint)
    stars(b)
def pouch(b,x,y,z,a):
    f=group(b,x,y,z,a)
    f(0,0,-.25,1.47,1.06,.06,(174,229,253))
    f(0,.49,.005,1.53,.11,.45,orange)
    for j in (-1,1):
        f(.7*j,-.01,.01,.07,.9,.46,slate)
        fruit(b,x+j*.32*cos(a),y+j*.32*sin(a),z+.02,.58,a)
    f(0,-.5,.01,1.45,.06,.46,slate)
    f(0,0,-.32,.9,.58,.08,gold)
def cabin(i,p):
    b=[]
    room(b)
    if i==0:
        pilot(b,-.54+.2*p,21.95+.21*p,0,.88,.47-.92*p,p)
        fruit(b,1.24-.4*p,21.69+1.16*p,1.29,.94,.3-2.5*p)
        return camera(b,0,22,0,8.5-.54*p,-.08+.18*p,.48-.61*p)
    if i==15:
        pilot(b,-.92,22.04,0,.74,.19+.25*p,p)
        pouch(b,.49+1.02*p,21.95+.92*p,1.15,.35-.83*p)
        return camera(b,.22*p,22.21,0,9.35-.5*p,.24-.45*p,.4)
    if i==16:
        pouch(b,-.99+4.14*p,22+.49*p,.5,.4-1.22*p)
        part(b,3.25,22,1.33,2.88,5,.52,blue)
        for j in range(5):
            part(b,2.55,20.4+j*.8,1.62,1.05,.34,.06,slate)
        return camera(b,.42*p,22.22,0,5.85+.8*p,.09-.22*p,.55)
    u=ease(p*1.86)
    part(b,1.1,22,-2.41,.48,5.8,1.98,blue)
    part(b,1.1,22,-1.33,.44,1.75,.18,slate)
    part(b,1.1,22,-1.13,2.1,2.1,.22,blue)
    part(b,1.1,22,-.96,1.06,.68,.12,gold)
    for j in (-1,1):
        part(b,1.1,22+.85*j,-.99,1.81,.076,.07,mint)
    pouch(b,1.1,22,1.15-1.69*u,0)
    pilot(b,-.77-.08*p,21.85+.22*p,-.22,.69,-.17+.22*p,p)
    return camera(b,1.37-1.37*ease(p),22,0,7.15+1.68*ease(p),-.45+.57*p,.83-.55*p)
def fall(u,free):
    dy=2.8*u*u
    return 22-dy*free,22+2.8-dy
def drop(i,p):
    b=[]
    stars(b)
    boots=i<=4
    free=boots or i in (8,9)
    u=([.15+.85*p,.06+.89*p,.1+.85*p,.15+.8*p][i-1] if boots else
       [0,.73*p,min(1,.73+.335*p),p,.06+.9*p][i-5])
    base,mark=fall(u,free)
    for j in (-1,1):
        part(b,j*2.78,23,-1.95,.13,11,.16,blue)
        for n in range(19):
            part(b,j*2.65,18+n*.55,-1.83,.34 if n%2 else .6,.075,.14,gold if n%2 else snow)
        part(b,j*2.08,base+2.55,-1,.16,5.1,.22,slate)
        part(b,j*2.07,base+2.55,-.87,.06,5.1,.04,mint)
        part(b,0,base+2.55+j*2.67,0,4.4,.24,2.5,blue)
        part(b,0,base+2.55+j*2.665,1.27,4.28,.14,.04,orange)
    if boots:
        pilot(b,0,mark-.57,0,.71,0,p)
        low=mark-.57-.71*1.98
    else:
        fruit(b,0,mark+.42,0,1,0)
        low=mark
    gap=low-base
    if gap>.03:
        part(b,.94,base+gap/2,.55,.053,gap,.05,mint)
        for y in [base,low]:part(b,.94,y+.025,.55,.44,.05,.07,mint)
    if i==4:return camera(b,0,base+2.33,0,8.77+1.2*p,-.33+.43*p,.55)
    if i in (2,7,9):
        return camera(b,.23,base+(.68 if boots else 1.71),0,(4.63+.37*p if boots else 6.9+.37*p),.22-.41*p,.83-.4*p)
    if i in (1,3,8):
        return camera(b,0,23.15,0,12.8-.39*p,(-.17+.34*p if i!=3 else .24-.38*p),.64)
    return camera(b,0,base+2.5,0,10.25-.65*p,.34-.38*p,1.8-p)
R=3.54
def globe(b):
    for v in range(-7,8):
        for u in range(-7,8):
            r=u*u+v*v
            if r>56:continue
            z=sqrt(56.25-r)*.31
            land=(sin(.8*u+.3*v)+cos(.98*v-u*.35)+sin(.55*v+u*.56))>.73
            c=(54,212,147) if land else (24,125+v*4,228)
            if abs(v)>5 or (v in (-3,2) and (u+v)%8<3):c=snow
            part(b,u*.31,22+v*.31,0,.31,.31,2*z,c)
def station(b,x,y,a,s):
    f=group(b,x,y,0,-a,s)
    f(0,0,0,1.07,.51,.56,snow)
    f(0,.02,.34,.4,.35,.12,orange)
    for j in (-1,1):
        f(j*.68,0,0,.29,.1,.1,slate)
        f(j*1.33,0,0,1.01,1.09,.08,gold)
        for m in range(3):
            for n in (-1,1):
                f(j*(1.04+m*.29),n*.247,.06,.26,.456,.04,(55,121,252))
def orbit(a,r=R):return r*sin(a),22+r*cos(a)
def world(i,p):
    b=[]
    stars(b)
    globe(b)
    if i==10:
        a=-.84+1.38*p
        x,y=orbit(a)
        station(b,x,y,a,.54)
        return camera(b,x,y-.93,0,5.21+3*p,-.24+.38*p,1.98-p)
    if i in (11,12):
        # From rest, ideal radial fall. Stop before the model surface.
        u=.33*p if i==11 else .33+.67*p
        phi=.46*u
        for _ in range(5):
            phi-=(phi+sin(2*phi)/2-(.46+sin(.92)/2)*u)/(1+cos(2*phi))
        r=R*cos(phi)**2
        x,y=orbit(0,r)
        for j in range(1,10):
            if R-j*.09>r+.12:part(b,0,22+R-j*.09,0,.042,.045,.042,gold)
        station(b,x,y,0,.29)
        return camera(b,0,24.8,0,4.15+.7*p,.45-.84*p,1.1-.7*p)
    a=.95*p if i==13 else .95+5.33*p
    for j in range(84):
        if .075*j<a-.16 and a-.075*j<6.11:
            xx,yy=orbit(.075*j)
            part(b,xx,yy,0,.071,.071,.071,mint)
    x,y=orbit(a)
    station(b,x,y,a,.29)
    if i==13:
        return camera(b,x*.89,y-1.17,0,5.13+4.1*p,.07-.3*p,1.01)
    return camera(b,0,22,0,13.8-.77*p,-.22+.48*p,1.6-2*p,1220)
def scene(t,i,p,length):
    if i==0 or i>=15:return cabin(i,p)
    if i<10:return drop(i,p)
    return world(i,p)
def verify():
    for n in range(101):
        p=n*.01
        h,m=fall(p,True)
        assert abs(m-h-2.8)<1e-9
        fixed,other=fall(p,False)
        assert m==other and other>=fixed and abs(other-fixed-2.8*(1-p*p))<1e-9
        a=2*pi*p
        x,y=orbit(a)
        assert abs(hypot(x,y-22)-R)<1e-9
        # d2r/dt2 = -mu r / R^3 for a circle with unit angular rate.
        dt=.001
        for z,lo,hi,offset in zip((x,y),orbit(a-dt),orbit(a+dt),(0,22)):
            assert abs((hi+lo-2*z)/dt**2+(z-offset))<1.e-5
        assert R*cos(.46*p)**2-.29*.55>2.55
    assert abs(fall(1,False)[1]-22)<1e-9
    assert abs(1.15-1.69-.36+.9)<1.e-9
    for i in range(len(beats)):
        for n in range(21):
            cam,b=scene(0,i,n/20,55)
            assert 0<len(b)<=512
            direction=[cam[j+3]-cam[j] for j in range(3)]
            for item in b:
                depth=sum((item[j]-cam[j])*direction[j] for j in range(3))/hypot(*direction)
                assert depth>hypot(*item[3:6])/2+.05 and min(item[3:6])>0,(i,n,item,depth)
