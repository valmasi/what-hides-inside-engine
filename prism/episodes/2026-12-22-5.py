from math import sin, cos, pi, sqrt, atan2, hypot
from art import ease
from block3d import box, stage

style='block3d'
lane='space'
subject='Moon and motion parallax in human depth perception'
angle='seasonal'
signal_url='https://www.timeanddate.com/moon/phases/uk/london'
signal_date='2026-12-24'
title='Why Does the Moon Follow Your Car?'
query='why does the moon follow your car'
description=('Why does the Moon follow your car? It only looks that way. The Moon is so far away that your view of it barely shifts as you drive past nearby trees. '
             'Watch two trees line up, then separate. This effect, called motion parallax, helps you judge distance. '
             'Original 3D animation with a synthetic narrator. Simplified model with an enlarged Moon and compressed distances. #Moon #MotionParallax')
tags=['why the moon follows me','moon illusion in a moving car','motion parallax example','depth perception']
sources=['https://coolcosmos.ipac.caltech.edu/ask/177-Why-does-the-moon-follow-me-when-I-move?theme=cool_andromeda',
         'https://science.nasa.gov/svs/moon-essentials-parallax/',
         'https://isle.hanover.edu/Ch07DepthSize/Ch07MotionParallaxExpl.html',
         'https://faculty.washington.edu/chudler/pertr.html']
visual_hook='A golden car races through snowy pines while a giant pixel Moon keeps pace above its roof.'
hypothesis='An immediate chase puzzle and an early window view will hold attention through the two trees lining up.'
stages=['hook','clue','clue','reveal','why','why','why','takeaway']
shots=['Tracking the car','Through the passenger window','Near pines and distant cottages','Two trees cross','Crane over fixed trunks','Overhead sight lines','Window replay','Transfer to a winter road']
beats=[
 ('Why does the moon follow your car?', ['Why does the Moon','follow your car?'],2.50),
 ("It's so far away, it barely shifts.", ["It’s so far away,","it barely shifts."],2.95),
 ('Trees zip past. Distant houses drift.', ['Trees zip past.','Distant houses drift.'],3.0),
 ('Watch! One tree hides the other!', ['Watch! One tree','hides the other!'],2.85),
 ('From above, both stay put.', ['From above,','both stay put.'],2.8),
 ('The line to the closer tree turns more.', ['The line to the closer','tree turns more.'],3.7),
 ('So it slides faster across your window.', ['So it slides faster','across your window.'],3.45),
 ('That helps your brain tell which tree is closer.', ['That helps your brain tell','which tree is closer.'],4.1)]
night=(12,14,56)
ink=(17,20,43)
blue=(45,49,105)
snow=(211,239,255)
gold=(255,166,13)
red=(255,58,49)
aqua=(36,245,219)
ice=(115,209,255)
cream=(255,242,155)
def pair():
    return [(0,-6,red),(0,-16,aqua)]
def travel(i,p):
    if i==3:return -2.42*(1-ease(p*1.29))
    if i==4:return -2.42+2.42*p
    if i==5:return 2.48*p
    if i==6:return 2.48*p
    return -2.42+4.84*p
def scene(t,i,p,length):
    B=[]
    def put(x,y,z,w,h,d,c,a=0):
        B.append(box((x,y,z),(w,h,d),c,(0,0,a)))
    def car(x):
        put(x,.51,0,3.96,.37,1.76,ink)
        put(x,.81,0,4.14,.55,1.85,gold)
        put(x-.2,1.36,0,2.57,.72,1.66,gold)
        put(x-.2,1.76,0,2.65,.15,1.75,(255,211,47))
        put(x-.24,1.86,0,2.11,.09,1.44,snow)
        for s in [-1,1]:
            put(x+s*2.06,.55,0,.21,.2,1.94,snow)
            put(x+s*1.87,.91,0,.4,.23,1.9,cream if s>0 else red)
            put(x-.20+1.29*s,1.38,0,.04,.47,1.53,blue)
            put(x-.87,1.37,.85*s,1.06,.51,.05,(41,103,160))
            put(x+.4,1.37,.85*s,1.15,.51,.05,(41,103,160))
            put(x+.88,1.17,1.01*s,.24,.18,.34,red)
            put(x-.12,.94,.935*s,.26,.055,.045,ink)
            for k in [-1,1]:
                cx=x+1.29*k
                for j in range(6):
                    put(cx,.427,s*.88,.83,.23,.38,ink,j*pi/6)
                put(cx,.427,s*1.08,.47,.47,.06,snow,-x/.43)
                put(cx,.427,s*1.12,.22,.22,.04,blue,-x/.43)
    def tree(x,z,h,c):
        put(x,.175*h,z,.081*h,.35*h,.081*h,(121,61,47))
        for j in range(4):
            w=h*(.448-.089*j)
            put(x,(.34+.159*j)*h,z,w,.185*h,w,c)
            put(x,(.434+.159*j)*h,z,w*.92,.05*h,w*.92,snow)
        put(x,.95*h,z,.074*h,.1*h,.074*h,snow)
    def house(x,z,h):
        put(x,.29*h,z,h,.58*h,.73*h,(160,64,71))
        for j in range(4):
            put(x,h*(.63+.10*j),z,h*(1.16-.27*j),h*.105,h*.88,snow)
        put(x-.31*h,.89*h,z,h*.13,h*.34,h*.19,(92,56,65))
        for j in (-1,1):
            put(x+j*.29*h,.35*h,z+h*.37,h*.18,h*.21,.04,cream)
        put(x,.16*h,z+h*.37,h*.17,h*.32,.055,ink)
    def moon():
        # One fixed billboard made of horizontal voxel rows. Enlarged for legibility.
        for j in range(-11,12):
            w=int(sqrt(11.6**2-j*j))
            put(0,201+j*7,-720,7*(2*w+1),7.01,1,(255,255,205))
        for x,y,w,h in [(-5,4,5,3),(-6,1,3,3),(2,-5,4,2),(5,-3,3,3),(6,5,2,2),(-3,-7,2,1)]:
            put(x*7,201+y*7,-719,7*w,7*h,.5,(242,207,136))
        for j in range(77):
            x=(j*127)%660-330
            y=60+j*71%420
            if hypot(x,y-201)<92:continue
            u=1.5+j%3
            put(x,y,-745,u,u,1,snow)
            if j%8==0:
                put(x,y,-744,u*3,.8,1,cream)
                put(x,y,-744,.8,u*3,1,cream)
    def road(x):
        put(x,.01,0,35,.02,4.7,(40,43,75))
        for s in (-1,1):
            put(x,.034,2.21*s,35,.025,.094,cream)
        for j in range(-7,8):
            put(2*j,.034,1.57,1.06,.02,.115,snow)
    def line(x,z,X,Z,c):
        dx,dz=X-x,Z-z
        B.append(box(((x+X)/2,2.03,(z+Z)/2),(hypot(dx,dz),.16,.24),c,(0,-atan2(dz,dx),0)))
    if i in (4,5):
        x=travel(i,p)
        road(0)
        car(x)
        for a,b,c in pair():
            tree(a,b,3.2,c)
            if i==5:line(x,0,a,b,c)
        for j in range(-5,6):
            for k in (-1,1):
                put(6*k,.02,-7+2*j,.26,.04,.26,(86,131,181))
        if i==4:
            eye=(-4+4*p,19+4*p,4-9*p)
        else:
            eye=(.3,22,-4.8+1.2*p)
        return stage(B,eye,(.3,0,-7.9),945,night,blue,(81,125,157))
    x=(-6+12*p) if i==0 else (-8+16*p) if i in (1,2) else travel(i,p)
    if i==7 and p>.56:
        # Resolve the depth prediction from a moving three-quarter view.
        u=(p-.56)/.44
        road(0)
        car(x)
        for a,b,c in pair():tree(a,b,3.2,c)
        return stage(B,(9+u,10+3*u,5-u),(0,1,-6.6),780,night,blue,(143,180,222))
    moon()
    for j in range(-6,7):
        h=8+4*cos(3*j)
        for k in range(4):
            put(j*9, h*(.19+.18*k),-70,16-k*3.4,.38*h,6,[(77,74,151),(95,95,181),(131,143,214),snow][k])
    if i in (0,1,2):
        for j in range(-4,5):
            house(j*6+1,-29,4.1)
        for j in range(-5,6):
            tree(3.7*j+.9,-8.6,3.35+.33*sin(j),(21,166,144))
        if i==0:
            road(0)
            car(x)
            return stage(B,(x,2.25,7.02-.29*p),(x,2.04,0),1080,night,(87,86,181),(143,180,222))
    else:
        for a,b,c in pair():
            tree(a,b,3.2,c)
        for j in [-2,-1,1,2]:
            house(j*7,-41,4.4)
    # The passenger's window translates without panning.
    focal=[0,885,755,735,0,0,735,735][i]
    for sign in (-1,1):
        put(x+sign*490/focal,1.38,-1,.12,2,.12,ink)
        put(x+sign*461/focal,1.38,-.93,.06,2,.06,gold)
    put(x,1.38-900/focal,-1,1.7,860/focal,.07,ink)
    put(x,1.38-485/focal,-.948,1.6,36/focal,.06,gold)
    put(x,1.38-607/focal,-.945,.38,.076,.06,blue)
    put(x,1.38+675/focal,-1,1.7,414/focal,.07,ink)
    put(x,1.38+470/focal,-.976,1.7,25/focal,.04,gold)
    return stage(B,(x,1.38,0),(x,1.38,-5),focal,night,(87,86,181),(143,180,222))

def verify():
    assert len(beats)==len(stages)==len(shots)
    for i in (3,6,7):
        a,b=travel(i,0),travel(i,1)
        shifts=[735*abs(b-a)/d for d in (6,16,720)]
        assert shifts[0]>2*shifts[1] and shifts[2]<6
        assert abs(atan2(b,6)-atan2(a,6))>abs(atan2(b,16)-atan2(a,16))
    assert travel(3,1)==travel(6,0)==0
    for i in range(8):
        for p in (0,.25,.5,.75,1):
            cam,parts=scene(i*3+p*3,i,p,26)
            assert len(parts)<=512
            if i==5:
                for obj in (q for q in parts if q[1]==2.03):
                    assert abs(obj[0]+obj[3]*cos(obj[7])/2)<1e-6
                    assert abs(2*obj[0]-travel(i,p))<1e-6
