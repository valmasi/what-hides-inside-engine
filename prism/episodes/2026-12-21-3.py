"""A matched pair of spur trains and an enlarged single-turn experiment."""
from math import sin, cos, pi, tan, acos, sqrt, isclose
from art import ImageDraw, label, ease, lru_cache
from styles import sheet, trace
style='blueprint'
lane='engineering'
title='Which Gold Gear Spins Faster? The Idler Gear Puzzle'
query='idler gear'
description='Does a bigger idler gear change the output speed? Race two simple gear trains. Both have 20 teeth at each end. The 40-tooth middle gear turns half as fast, then doubles the speed again at the next mesh. #MechanicalEngineering'
tags=['idler gear','gear ratio','spur gears','mechanical engineering']
sources=['https://users.wpi.edu/~rbe1001book/Transmissions.html','https://courses.washington.edu/engr100/Section_Wei/robotics/gears_mechanics/lego_building_tutorial.pdf#page=30']
hypothesis='Matching sweep markers after an immediate mechanical race will hold attention through the single turn proof.'
beats=[
('Which gold gear spins faster?', ['Which gold gear','spins faster?'],2.45),
('Both blue gears turn at the same speed.', ['Blue gears start','at the same speed.'],2.85),
('But one middle gear has twice the teeth.', ['Middle gears','20 vs 40 teeth'],2.85),
('A tie! Watch the gold pointers.', ['A tie!','Watch the pointers.'],2.65),
('Here’s why. Count the teeth.', ['Count the teeth.'],2.15),
('One blue turn moves twenty teeth past this point.', ['One blue turn','moves 20 teeth.'],3.45),
('That turns the forty tooth gear halfway round.', ['20 out of 40','is half a turn.'],3.25),
('Twenty teeth pass here too. Gold turns once!', ['20 out of 20','is a full turn.'],3.6),
('The middle gears turn at different speeds. Gold still ties.', ['Different middle speeds.','Gold still ties.'],3.95)]
stages=['hook','clue','clue','reveal','why','why','why','why','takeaway']
C=506
blue='#54dcff'
plum='#ba9dff'
gold='#ffbd40'
white='#f3fcff'
navy='#061831'
line='#2e658b'
shades=('#116595','#53429b','#b96112')
colours=(blue,plum,gold)
tau=2*pi

def train(n,t,m):
    # Gear teeth start on the horizontal axis, except for a half-pitch on the idler.
    return [(C+(j-1)*(20+n)*m/2,z*m/2,turn,z) for j,(z,turn) in enumerate(((20,t),(n,-20*t/n),(20,t)))]
def verify():
    for n in (20,40):
        for i in range(101):
            t=i/100
            a,b,c=train(n,t,9.4)
            assert isclose(a[2],c[2]) and isclose(-b[2]*n,20*t)
            for u,v in ((a,b),(b,c)):
                assert isclose(v[0]-u[0],u[1]+v[1])
                assert isclose(u[1]*u[2]+v[1]*v[2],0,abs_tol=1e-9)
                assert isclose(u[3]*u[2]+v[3]*v[2],0,abs_tol=1e-9)
        assert (a[2],b[2],c[2])==(1,-20/n,1)
    assert train(40,1,9.4)[0][0]-11*9.4>=90

@lru_cache(None)
def outline(n):
    # Standard 20-degree involute, coordinates in module units.
    r=n/2
    base=r*cos(pi/9)
    start=r-1.25
    def half(s):
        a=acos(min(1,base/s))
        return pi/(2*n)+tan(pi/9)-pi/9-tan(a)+a
    flank=[(s,half(s)) for s in [start]+[max(start,base)+(r+1-max(start,base))*j/5 for j in range(6)]]
    pts=[]
    for j in range(n):
        for s,h in [(s,-h) for s,h in flank]+[(r+1,0)]+flank[::-1]:
            a=tau*j/n+h
            pts.append((s*cos(a),s*sin(a)))
    return pts

def circ(d,x,y,r,fill=None,stroke=None,w=1):
    d.ellipse((x-r,y-r,x+r,y+r),fill,stroke,w)
def xy(x,y,r,a):
    return (x+r*cos(a),y+r*sin(a))
def gear(d,x,y,r,turn,n,j,active):
    c=colours[j]
    a=turn*tau
    angle=a+(pi/n if j==1 else 0)
    u,v=cos(angle)*2*r/n,sin(angle)*2*r/n
    pts=[(x+l*u-h*v,y+l*v+h*u) for l,h in outline(n)]
    d.polygon(pts,shades[j])
    d.line(pts+[pts[0]],c,4,joint='curve')
    circ(d,x,y,r*.77,navy,c,3)
    for k in range(6):
        b=a+tau*k/6
        d.line((x,y,*xy(x,y,r*.76,b)),shades[j],int(r*.17))
        circ(d,*xy(x,y,r*.63,b),r*.032,c)
    circ(d,x,y,r*.36,shades[j],c,3)
    circ(d,x,y,r*.17,navy,c,3)
    b=a-pi/2
    d.line((*xy(x,y,.21*r,b),*xy(x,y,.77*r,b)),navy,19)
    d.line((*xy(x,y,.21*r,b),*xy(x,y,.77*r,b)),c,12)
    circ(d,*xy(x,y,.72*r,b),12,white,navy,3)
    if active:
        rr=r*.87
        if j!=1:d.arc((x-rr,y-rr,x+rr,y+rr),-90,-90+max(.1,abs(turn)*360),white,5)
        if j==1:d.arc((x-rr,y-rr,x+rr,y+rr),-90-max(.1,abs(turn)*360),-90,white,5)

def housing(im,y,n,m,t,active=-1):
    d=ImageDraw.Draw(im)
    g=train(n,t,m)
    lo=g[0][0]; hi=g[2][0]
    d.rounded_rectangle((lo-53,y-41,hi+53,y+41),24,'#102f54',line,4)
    for x,r,turn,z in g:
        for k in range(4):
            a=pi/2*k
            d.line((*xy(x,y,r+19,a),*xy(x,y,r+31,a)),line,3)
    for j,(x,r,turn,z) in enumerate(g):gear(d,x,y,r,turn,z,j,active==j)
    return g

def scene(t,i,p,length):
    im=sheet(style)
    d=ImageDraw.Draw(im)
    for x,s in ((96,1),(916,-1)):
        for y,v in ((214,1),(1226,-1)):
            d.line((x+38*s,y,x,y,x,y+38*v),line,4)
    if i<=3 or i==8:
        a=t*.32
        if i==8:a=p
        label(im,C,258,['A   OR   B ?','MATCH THE INPUTS','COUNT THE TEETH','SAME SPEED','BOTH FINISH TOGETHER'][min(i,4)],47,white,740,True)
        for row,(n,y) in enumerate(((20,495),(40,967))):
            g=housing(im,y,n,9.4,a)
            badge=164 if not row else 139
            by=y-146 if not row else y-178
            circ(d,badge,by,34,navy,white,3)
            label(im,badge,by,'AB'[row],41)
            if i==2 or i==8:
                label(im,C,y-(149 if row==0 else 237),str(n)+' TEETH',39,plum,390,True)
            if i in (1,3,8):
                j=0 if i==1 else 2
                x,r,turn,z=g[j]
                c=colours[j]
                if i==8 or i==3:
                    d.line((x+108,y,x+120,y),c,5)
                rr=r+18
                for k in range(24):
                    if abs(sin(k*tau/24))<.48:continue
                    b=k*tau/24
                    d.line((*xy(x,y,rr,b),*xy(x,y,rr+9,b)),c,4)
                b=turn*tau-pi/2
                circ(d,*xy(x,y,.72*r,b),17,white,navy,3)
        if i==0:
            for x,y in ((694,495),(788,967)):
                d.arc((x-119,y-119,x+119,y+119),-75,75,gold,5)
                label(im,x,y+152,'?',61,gold)
        if i==3 or i==8:
            trace(im,[(694,639),(694,690),(789,785),(789,826)],p*2,gold,5)
    else:
        focus=i-5
        a=ease(p/.81) if i>=5 else .45*ease(p)
        label(im,C,270,'B    /    TOOTH COUNT' if i==4 else 'B    /    ONE BLUE TURN',46,white,720,True)
        y=723
        g=housing(im,y,40,9.6,a,focus)
        for j,(x,r,q,n) in enumerate(g):
            c=colours[j]
            trace(im,[(x,y-r-19),(x,411)],p*4,c,4)
            label(im,x,370,str(n),65,c)
        if i>=5:
            x,r,q,n=g[focus]
            where=g[0][0]+g[0][1] if i<=6 else g[1][0]+g[1][1]
            circ(d,where,y,23,None,white,5)
            trace(im,[(where,y+28),(where,967),(C,967)],p*3,white,3)
            count=min(20,int(a*20+.0001))
            label(im,C,1040,f'{count:02} / {n} TEETH',62,colours[focus],710,True)
            for k in range(n):
                xx=C+(k-(n-1)/2)*18
                d.rectangle((xx-6,1103,xx+6,1143),colours[focus] if k<count else line)
        else:
            label(im,C,1065,'TEETH PER GEAR',44,white,690,True)
    return im
