from art import *
from math import pi,cos,sin,hypot
title="Which of these dots actually moves in a circle?"
sources=["https://math.ucr.edu/home/baez/rolling/rolling_3.html","https://ima.org.uk/static/47deb293-f4ce-4f6b-ac52f94a574a8d24/Mixing-Motions-from-MT-Feb-16.pdf"]
description="Pick one dot and follow it. Eight straight paths make a rolling circle. The geometry behind the illusion is called the Tusi couple."
beats=[
("Which dot moves in a circle?",["Which dot moves","in a circle?"],2.65),
("Pick one before I change the colour.",["Pick one.","Keep watching."],2.75),
("Now follow the gold one.",["Follow the gold dot."],2.55),
("It only slides left and right.",["Left and right.","That’s all."],3.35),
("Maybe the others are different?",["What about","the other seven?"],2.45),
("None of them. Look at the tracks. Every path is straight.",["None of them.","All straight."],3.95),
("Each dot turns back a little later than the last.",["One turns back,","then the next."],3.75),
("That timing keeps all eight dots on a rolling circle.",["Together, they form","a rolling circle."],4.0),
("Take the tracks away. Can you still see the lines?",["Still see","the straight lines?"],3.9)]
cx,cy,R=510,829,392
def xy(j,a):
    b=j*pi/8
    return (cx+R*cos(a-b)*cos(b),cy+R*cos(a-b)*sin(b))
def verify():
    for a in np.arange(0,6.3,.03):
        for j in range(8):
            x,y=xy(j,a)
            assert abs((x-cx)*sin(j*pi/8)-(y-cy)*cos(j*pi/8))<1e-6
            assert abs(hypot(x-cx-R/2*cos(a),y-cy-R/2*sin(a))-R/2)<1e-6
def scene(t,i,p,total):
    im=canvas(t)
    d=ImageDraw.Draw(im,'RGBA')
    a=2*pi*(.89+round(total/3.25)*t/total)
    b=i+p
    tracks=ease((b-4.12)*1.4)*(1-ease((b-8)*2.5))
    special=ease((b-2.36)*2.1)*(1-ease((b-4.2)*1.6))
    dim=ease((b-2.45)*2.2)*(1-ease((b-4)*2))
    header=['TRUST YOUR EYES?','LOCK ON','FOLLOW ONE','ONE STRAIGHT LINE','CHECK THE REST','THE REVEAL','THE TIMING','THE HIDDEN CIRCLE','LOOK AGAIN'][i]
    if b>8.55:header='TRUST YOUR EYES?'
    label(im,cx,265,header,57,gold if 2<=i<=3 else mint,813,True)
    for radius,alpha in [(R+32,88),(R+46,38)]:
        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=(112,185,223,alpha),width=2)
    for j in range(96):
        u=j*pi/48
        v=14 if j%6==0 else 6
        d.line([(cx+z*cos(u),cy+z*sin(u)) for z in [R+19,R+19+v]],fill=(132,212,245,136 if j%6==0 else 60),width=3 if j%6==0 else 2)
    for j in range(8):
        u=j*pi/8
        l=tracks*ease((b-4.1-j*.108)*3)
        if j==0:l=max(l,special)
        tint=(255,183,74) if j==0 and 2<=b<7 else (104,223,251)
        if l:
            pts=[(cx+r*cos(u),cy+r*sin(u)) for r in [-R*l,R*l]]
            d.line(pts,fill=(*tint,int(l*(225 if j==0 else 133))),width=4)
            for x,y in pts:
                r=6+int(10*max(0,1-abs(sin(a-u))*5)) if i==6 else 6
                d.ellipse((x-r,y-r,x+r,y+r),fill=(*tint,int(232*l)))
    ring=ease((b-6.93)*3)*(1-ease((b-8.04)*3.5))
    if ring:
        x,y=cx+R/2*cos(a),cy+R/2*sin(a)
        r=R/2
        for width,alpha in [(21,22),(10,50),(4,221)]:
            d.arc((x-r,y-r,x+r,y+r),-90,-90+360*ring,fill=(73,254,220,int(alpha*ring)),width=width)
    for j in range(7,-1,-1):
        x,y=xy(j,a)
        hot=j==0 and 2<=b<7
        if i==6: hot=abs(sin(a-j*pi/8))<.19
        if j==0 and i==2:
            r=45+round(37*(1-p)**2)
            d.ellipse((x-r,y-r,x+r,y+r),outline=(255,210,105,int(218*(1-p))),width=4)
        ball(im,x,y,31 if hot else 27,AMBER if hot else AQUA,1 if j==0 else 1-.92*dim)
    return im
