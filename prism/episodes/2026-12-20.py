from art import *
from math import pi,cos,sin,hypot
title="Why does this circle roll if every dot moves in a straight line?"
sources=["https://math.ucr.edu/home/baez/rolling/rolling_3.html","https://ima.org.uk/static/47deb293-f4ce-4f6b-ac52f94a574a8d24/Mixing-Motions-from-MT-Feb-16.pdf"]
description="Watch what happens when we change only the timing. The dots all slide along straight tracks. With the right delay between neighbours, they trace the rim of a rolling circle. The geometry is known as the Tusi couple."
beats=[
("How can this circle roll if every dot moves in a straight line?",["A rolling circle.","Only straight lines?"],4.0),
("Watch the gold dot. Left, then right.",["The gold dot only","slides sideways."],3.1),
("All eight slide on straight tracks through the centre.",["Eight straight tracks.","One centre."],3.2),
("Here’s the trick. Let’s change just the timing.",["Change just","the timing."],3.1),
("When they all reach the centre together, the circle disappears.",["All at once.","No rolling circle."],4.0),
("Now give each neighbour the same tiny delay.",["One small delay","between neighbours."],3.3),
("Watch where they turn back. One after another, around the edge.",["Each turn comes","a little later."],4.25),
("That stagger keeps all eight dots on the rim of a rolling circle.",["The timing keeps them","on a moving rim."],4.25),
("Think of a stadium wave. Each fan just stands up and sits down.",["Each fan moves","up and down."],4.25),
("But the wave travels sideways.",["The wave travels","sideways."],2.55),
("Same trick here. The pattern rolls. Each dot goes straight.",["The pattern rolls.","Each dot goes straight."],4.0)]
stages=["hook","clue","clue","test","clue","test","clue","reveal","why","why","takeaway"]
cx,cy,R=510,829,392
def xy(j,a,delay=1):
    b=j*pi/8
    r=R*cos(a-delay*b)
    return (cx+r*cos(b),cy+r*sin(b))
def verify():
    for a in np.arange(0,6.3,.03):
        for j in range(8):
            for delay in (0,.25,.6,1):
                x,y=xy(j,a,delay)
                assert abs((x-cx)*sin(j*pi/8)-(y-cy)*cos(j*pi/8))<1e-6
            assert abs(hypot(x-cx-R/2*cos(a),y-cy-R/2*sin(a))-R/2)<1e-6
            assert hypot(xy(j,pi/2,0)[0]-cx,xy(j,pi/2,0)[1]-cy)<1e-6
def stands(im,d,b):
    # Each spectator rises at a fixed seat as the crest passes along the row.
    crest=-2+((b-8)*2%1)*13
    if b>=9:crest=-2+(b-9)*13
    for row in range(3):
        y=703+244*row
        d.rounded_rectangle((70,y+33,950,y+48),8,fill=(53,105,139,130))
        for j in range(9):
            x=110+j*100
            high=math.exp(-((j-crest+.23*row)**2)/1.6)
            col=tuple(int(v+(w-v)*high) for v,w in zip((39,191,211),(255,183,70)))
            head=y-70-92*high
            d.rounded_rectangle((x-35,y-47,x+35,y+20),14,fill=(31,69,94,255))
            d.line([(x,y-11),(x,y+20)],fill=col,width=17)
            d.rounded_rectangle((x-19,head+26,x+19,y-3),15,fill=col)
            for k in (-1,1):
                end=(x+k*38,head+68-89*high)
                d.line([(x+k*10,head+35),end],fill=col,width=10)
                d.ellipse((end[0]-6,end[1]-6,end[0]+6,end[1]+6),fill=col)
            ball(im,x,head,19,AMBER if high>.44 else AQUA)
    if b>=9:
        x=155+695*ease((b-9)*1.55)
        d.line([(115,438),(x,438)],fill=gold,width=7)
        d.polygon([(x+31,438),(x-5,417),(x-5,459)],fill=gold)
def scene(t,i,p,total):
    im=canvas(t)
    d=ImageDraw.Draw(im,'RGBA')
    b=i+p
    header=['TRUST YOUR EYES?','FOLLOW ONE','CHECK THE REST','THE EXPERIMENT','IN SYNC','ADD A DELAY','WATCH THE EDGE','THE HIDDEN CIRCLE','STADIUM WAVE','FOLLOW THE WAVE','LOOK AGAIN'][i]
    label(im,cx,265,header,56,gold if i in (1,4,6,9) else mint,810,True)
    if i in (8,9):
        stands(im,d,b)
        return im
    a=2*pi*([-.12,1,2,3,4,5,6,6.65,0,0,8][i]+[1.12,1,1,1,1,1,.65,1,0,0,.88][i]*p)
    delay=1-ease((b-3.26)*1.7)+ease((b-5.04)*1.25)
    tracks=ease((b-2)*2.0)*(1-ease((b-7.43)*2.1))
    special=ease((b-.95)*4)*(1-ease((b-2.3)*2))
    dim=ease((b-.95)*3)*(1-ease((b-1.92)*2))
    for radius,alpha in [(R+32,88),(R+46,38)]:
        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=(112,185,223,alpha),width=2)
    for j in range(96):
        u=j*pi/48
        v=14 if j%6==0 else 6
        d.line([(cx+z*cos(u),cy+z*sin(u)) for z in [R+19,R+19+v]],fill=(132,212,245,136 if j%6==0 else 60),width=3 if j%6==0 else 2)
    for j in range(8):
        u=j*pi/8
        l=tracks*ease((b-2-j*.065)*4)
        if j==0:l=max(l,special)
        tint=(255,183,74) if j==0 and 1<=b<2.55 else (104,223,251)
        if l:
            pts=[(cx+r*cos(u),cy+r*sin(u)) for r in [-R*l,R*l]]
            d.line(pts,fill=(*tint,int(l*(215 if j==0 else 140))),width=4)
            for x,y in pts:
                r=6
                d.ellipse((x-r,y-r,x+r,y+r),fill=(*tint,int(232*l)))
    ring=ease((b-6.94)*2.8) if i<8 else 1-ease(1.65*p)
    if i==0:ring=1-ease((p-.35)*2)
    if ring:
        x,y=cx+R/2*cos(a),cy+R/2*sin(a)
        r=R/2
        for width,alpha in [(21,22),(10,50),(4,221)]:
            d.arc((x-r,y-r,x+r,y+r),-90,-90+360*ring,fill=(73,254,220,int(alpha*ring)),width=width)
    if i==6:
        for j in range(8):
            ang=a-j*.044
            x,y=cx+(R+32)*cos(ang),cy+(R+32)*sin(ang)
            d.ellipse((x-9,y-9,x+9,y+9),fill=(255,188,76,245-28*j))
    for j in range(7,-1,-1):
        x,y=xy(j,a,delay)
        hot=j==0 and 1<=b<2.55
        if i==6:hot=abs(sin(a-j*pi/8))<.19
        if i==4:hot=abs(cos(a))<.135
        if i==10:hot=j==0
        ball(im,x,y,31 if hot else 27,AMBER if hot else AQUA,1 if j==0 else 1-.92*dim)
    return im
