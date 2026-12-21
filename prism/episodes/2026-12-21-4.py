"""Two seasons in one Arctic eye. All illustration and motion are procedural."""
from math import sin,cos,pi,hypot,exp
from functools import lru_cache
from PIL import Image, ImageDraw
from art import W,H,clamp,ease,label
def plane(im,layer,centre,move,depth):
    xy=tuple(round(centre[i]+move[i]*depth-layer.size[i]/2) for i in (0,1))
    im.paste(layer,xy,layer.getchannel('A'))
def iris(im,inside,centre,p):
    x,y=centre
    r=ease(p)*hypot(max(x,W-x),max(y,H-y))
    mask=Image.new('L',(W,H),0)
    ImageDraw.Draw(mask).ellipse((x-r,y-r,x+r,y+r),255)
    return Image.composite(inside,im,mask)
import numpy as np
style='print'
lane='nature'
title='What Turns Blue Inside Reindeer Eyes in Winter?'
query='reindeer eyes'
description='Inside Arctic reindeer eyes, a mirror-like layer behind the retina reflects gold in summer and deep blue in winter. See what happens to the light on its second pass. #Reindeer #AnimalVision'
tags=['reindeer eyes','Arctic animals','winter vision','tapetum lucidum']
hypothesis='A blue reflection revealed within six seconds and a light ray followed inside the eye will hold interest through the explanation.'
sources=['https://www.nhm.ac.uk/discover/colour-in-collection-reindeer-eye.html','https://pmc.ncbi.nlm.nih.gov/articles/PMC3826237/']
angle='seasonal'
signal_date='2026-12-21'
signal_url='https://www.euronews.com/2026/12/21/how-the-winter-solstice-changes-the-natural-world-from-migrating-birds-to-arctic-reindeer'
beats=[
('What turns blue inside reindeer eyes?', ['What turns blue','inside reindeer eyes?'],2.55),
('A mirror behind the retina.', ['A mirror behind','the retina.'],2.55),
('The retina senses light. Some light slips through.', ['The retina can','miss some light.'],3.55),
('The mirror bounces it back for a second chance.', ['Reflected light','gets a second chance.'],3.65),
('The mirror reflects gold in summer.', ['Summer reflection','Gold'],2.7),
('In winter, tiny fibres pack closer together.', ['In winter, the fibres','pack closer together.'],3.35),
('That changes the reflection from gold to blue.', ['Closer fibres','reflect blue light.'],3.2),
('That may help reindeer see in dim Arctic twilight.', ['It may help them see','in the fading light.'],3.95)]
stages=['hook','clue','clue','reveal','why','why','proof','takeaway']
shots=['track','inside','macro','pov','detail','macro','compare','wide']
ink='#171733'
cream='#fff0cc'
amber='#ffbb39'
ice='#8eece4'
blue='#2962ff'
coral='#ff6d50'
def ring(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),c)
def star(d,x,y,r,c):
    d.polygon([(x+r*a,y+r*b) for a,b in [(0,-1),(.18,-.18),(.8,0),(.18,.18),(0,1),(-.18,.18),(-.8,0),(-.18,-.18)]],c)
def blend(a,b,p):
    return tuple(round(int(a[i:i+2],16)*(1-p)+int(b[i:i+2],16)*p) for i in (1,3,5))
@lru_cache(None)
def sky(day):
    y,x=np.mgrid[:H,:W].astype('float32')
    z=np.clip(y/1220,0,1)
    if day:a,b=(249,111,67),(255,205,85)
    else:a,b=(21,20,58),(30,125,153)
    noise=np.random.default_rng(107).normal(0,2.3,z.shape)
    dot=(((x+y)%12-6)**2+((x-y)%12-6)**2<8)*10
    return Image.fromarray(np.stack([np.clip(l+(h-l)*z+noise-dot,0,255) for l,h in zip(a,b)],-1).astype('uint8'))
@lru_cache(None)
def ridge(level):
    im=Image.new('RGBA',(1580,920))
    d=ImageDraw.Draw(im)
    co=['#47577b','#1d3659',ink][level]
    for i in range(13):
        x=130*i
        y=170+120*sin(i*4+level)+75*cos(i*.5)
        d.polygon([(x-285,550),(x,y),(x+290,550)],co)
        if level==0:d.polygon([(x-110,y+(550-y)*110/285),(x,y),(x+100,y+(550-y)*100/290),(x+44,y+51),(x+22,y+95),(x-18,y+61)],'#84c4c8')
    d.rectangle((0,542,1580,920),co)
    if level:
        for i in range(38):
            x=43*i
            y=250+125*sin(i*.4+level)+42*cos(i*2.9)
            for j in range(4):
                w=22+j*13
                d.polygon([(x,y+j*45),(x-w,y+135+j*55),(x+w,y+135+j*55)],co)
    return im
def arctic(t,move):
    im=sky(False).copy()
    d=ImageDraw.Draw(im)
    for k in range(3):
        for x in range(-8,W,6):
            y=355+85*sin(x*.006+t*.45+k*.47)+x*.11+k*37
            d.line((x,y,x+45,y-132-66*sin(.013*x+t)),['#295385','#248ea2','#41ccb3'][k],6)
    for j in range(33):
        star(d,((j*193)%1093),130+((j*j*97)%410),5+4*sin(t+j),cream)
    ring(d,775-move*.1,420,133,cream)
    for k in range(3):
        plane(im,ridge(k),(540,1040+k*145),(-move,0),(.22,.48,1)[k])
    return im
def snow(d,t):
    for k in range(86):
        x=(k*163+47*sin(t+k)-t*(10+k%5*9))%W
        y=(k*233+t*(55+k%5*21))%H
        ring(d,x,y,1+k%5,cream if k%2 else ice)
def deer(im,x,y,s,t):
    d=ImageDraw.Draw(im)
    def pt(a,b):return (x+a*s,y+b*s)
    def poly(c,*points):d.polygon([pt(*v) for v in points],c)
    def pen(c,w,*points):
        d.line([pt(*v) for v in points],c,max(1,round(w*s)),joint='curve')
    def oval(c,a,b,u,v):
        d.ellipse((*pt(a-u,b-v),*pt(a+u,b+v)),c)
    def branch(points,w,col):
        for j,(a,b) in enumerate(zip(points,points[1:])):
            q=w*(1-j/len(points))**.85
            pen(col,q,a,b)
            oval(col,*a,q*.5,q*.5)
    for dx,col in [(68,'#a64340'),(0,ink)]:
        for pts,w in [([(-107,-101),(-128,-218),(-253,-271),(-354,-372),(-373,-481),(-348,-561)],36),
                      ([(-293,-312),(-281,-429),(-226,-525)],25),
                      ([(-357,-375),(-447,-422),(-479,-493)],21),
                      ([(-232,-265),(-171,-353),(-152,-459)],22),
                      ([(-144,-227),(-41,-283),(-15,-381)],22),
                      ([(-77,-262),(-13,-245),(46,-290)],16)]:
            branch([(a+dx,b-abs(dx)*.66) for a,b in pts],w,col)
    poly(ink,(-148,-86),(-325,-167),(-426,-149),(-364,-62),(-180,25))
    poly(coral,(-183,-73),(-323,-133),(-382,-134),(-325,-87))
    poly(ink,(-590,785),(-333,376),(-235,151),(-186,-58),(-98,-161),(36,-148),(143,-20),(346,101),(362,163),(298,213),(94,183),(10,216),(-14,434),(-158,828))
    poly('#a3423c',(-482,692),(-271,290),(-171,-13),(-76,-142),(7,-112),(-42,31),(-103,180),(-243,385))
    poly('#e67f48',(-205,96),(-143,-65),(-77,-132),(19,-116),(113,3),(279,97),(219,149),(17,104),(-87,190),(-50,75))
    poly(cream,(-38,140),(80,95),(243,149),(322,158),(289,193),(87,165),(1,198),(-29,369),(-80,328),(-149,450),(-117,305),(-237,440),(-99,190))
    poly('#f6b95f',(-89,-59),(-33,-95),(39,-72),(91,-1),(256,87),(118,56),(16,8))
    poly(ink,(238,99),(293,73),(350,101),(358,152),(292,174),(234,140))
    oval('#5c4353',305,106,25,10)
    pen(ink,7,(286,182),(204,167),(148,143))
    for k in range(15):
        pen('#feaa68',4,(-148-k*3,10+13*k),(-125-k*3,-15+13*k))
    h=max(2,30*(1-exp(-((t-1.25)/.07)**2)))
    oval(ink,0,0,59,h+5)
    oval('#a66230',0,0,36,h)
    oval(ink,2,0,35,h*.49)
    if h>12:oval(cream,17,-9,9,7)
    pen(ink,9,(-65,-11),(-28,-36),(21,-32),(66,-10))
def section(im,t,summer=False,scale=1):
    d=ImageDraw.Draw(im)
    x,y=451-(scale-1)*260,735
    r=318*scale
    hue=amber if summer else blue
    ring(d,x,y,r+12,ink)
    ring(d,x,y,r,cream)
    ring(d,x,y,r-15,'#192044')
    for z,c,w in [(r-23,hue,40),(r-63,coral,19)]:
        d.arc((x-z,y-z,x+z,y+z),-79,79,c,w)
    for j in range(-9,10):
        a=j*.128
        ring(d,x+(r-89)*cos(a),y+(r-89)*sin(a),7,'#ffaf7f')
    d.ellipse((x-r-7,y-91,x-r+65,y+91),'#64d7d5')
    d.ellipse((x-r+70,y-153,x-r+139,y+153),'#cdf4e4')
    d.arc((x-r+84,y-128,x-r+126,y+128),88,270,'#7bcaca',9)
    for sign in (1,-1):
        d.line((x-r+63,y+sign*73,x-r+63,y+sign*171),ink,21)
    return x+r-42,y,x+r-75
def glint(d,x,y,hue):
    ring(d,x,y,20,hue)
    star(d,x,y,40,cream)
def fabric(d,x,y,spacing,colour,t,width=700):
    for j in range(-3,4):
        pts=[]
        for k in range(-64,65):
            a=k/64
            pts.append((x+width*.5*a,y+j*spacing+18*sin(a*3+t)))
        d.line(pts,ink,38)
        d.line(pts,colour,29)
        d.line([(a,b-7) for a,b in pts],cream,4)
def scene(t,i,p,length):
    if i in (0,7):
        q=ease(p)
        im=arctic(t,(p if i==0 else q)*168)
        s=(.88+.39*p) if i==0 else (.99-.26*q)
        deer(im,496+22*sin(t),807+9*sin(t*2),s,t)
        d=ImageDraw.Draw(im)
        snow(d,t)
        if i==0 and p>.76:
            nxt=sky(False).copy()
            section(nxt,t)
            im=iris(im,nxt,(496+22*sin(t),807+9*sin(t*2)),(p-.76)/.24)
        return im
    im=sky(False).copy()
    d=ImageDraw.Draw(im)
    if i<=4:
        k=1+(.12*ease(p) if i==1 else .12 if i==2 else .12-.12*ease(p) if i==3 else .04*sin(pi*p))
        m,y,z=section(im,t,i==4,k)
        if i==1:
            label(im,507,282,'WINTER',62,cream)
            a=-.91+1.82*p
            glint(d,m-(318*k-42)*(1-cos(a)),y+(318*k-42)*sin(a),blue)
            d.line((m-29,y+112,845,1027,845,1138,712,1138),ice,6)
            label(im,491,1138,'Blue mirror',55,cream)
        if i==2:
            label(im,507,280,'FIRST PASS',60,cream)
            start,end=(94,m)
            v=ease(p)
            tip=start+(end-start)*v
            d.line((start,y,tip,y),cream,10)
            glint(d,tip,y,amber)
            d.line((z-15,y+96,624,1165,545,1165),coral,7)
            label(im,412,1165,'Retina',54,cream)
        if i==3:
            im=sky(False).copy()
            d=ImageDraw.Draw(im)
            label(im,507,271,'SECOND PASS',58,cream)
            d.rounded_rectangle((83,409,927,1074),65,ink,cream,6)
            d.rounded_rectangle((748,432,877,1045),42,blue,ice,6)
            label(im,785,1150,'Mirror',45,cream)
            label(im,355,1150,'Retina',45,cream)
            for j in range(9):
                v=475+66*j
                glow=j==4 and p>.73
                d.rounded_rectangle((251,v-23,439,v+23),19,amber if glow else coral)
                ring(d,239,v,23,cream if glow else '#ffb095')
                d.line((135,v-16,195,v,220,v),cream,4)
            x=135+611*ease(p/.32) if p<.32 else 746-305*ease((p-.32)/.45)
            d.line((135,743,x if p<.32 else 746,743),'#83758a',5)
            if p>.32:d.line((746,743,x,743),ice,10)
            glint(d,x,743,ice)
            if p>.72:
                for j in range(8):
                    a=pi*j/4
                    rr=35+160*(p-.72)/.28
                    star(d,346+rr*cos(a),743+rr*sin(a),15,cream)
        if i==4:
            label(im,507,280,'SUMMER',61,cream)
            a=-1.12+2.24*p
            glint(d,m-(318*k-42)*(1-cos(a)),y+(318*k-42)*sin(a),amber)
            for j in range(6):
                star(d,490+125*cos(t*2+j),735+177*sin(t*2+j),15,amber)
    if i==5:
        q=ease(p)
        label(im,507,287,'INSIDE THE MIRROR',52,cream,740)
        fabric(d,505,748,94-46*q,blend(amber,blue,q),t)
        for sign in (-1,1):
            y=748+sign*(371-140*q)
            d.polygon([(471,y+sign*37),(539,y+sign*37),(505,y)],cream)
    if i==6:
        for j,(y,col,space,season) in enumerate(((531,amber,54,'SUMMER'),(1015,blue,34,'WINTER'))):
            label(im,505,269+513*j,season,53,cream)
            fabric(d,505,y,space,col,1.1*t,710)
            glint(d,150+p*710,y+18*sin((p*2-1)*3+1.1*t),col)
    return im
def verify():
    assert sum(b[-1] for b in beats[:2])<=6
    assert 135+611*ease(1)==746 and 746-305*ease(1)==441
    assert 48<94 and 34<54
    for s in (1,1.04,1.12):
        x=451-(s-1)*260
        mirror=x+318*s-42
        retina=x+318*s-75
        assert 94<x<retina<mirror<910
        assert mirror>retina>retina-15
    assert all(94-46*ease(i/100)>=48 for i in range(101))
