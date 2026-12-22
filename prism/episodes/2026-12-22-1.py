"""A pop-up winter shop opens into a two-branch paper circuit."""
from math import sin, cos, pi, hypot
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from art import W,H,ease,label
from styles import sheet,cut

style='paper'
lane='engineering'
subject='electronics'
angle='seasonal'
signal_url='https://www.kew.org/about-us/press-media/christmas-at-kew-returns-for-2026'
signal_date='2026-11-13'
title='Why Can Half Your Christmas Lights Go Dark?'
query='Christmas lights'
description='Why can half your Christmas lights go dark? In this two-branch model, one loose bulb breaks a shared path. The other branch still has a complete loop. Real strings vary. #ChristmasLights #Electronics'
tags=['Christmas lights','fairy lights','series and parallel circuits','loose bulb']
sources=['https://www.energy.gov/articles/how-do-holiday-lights-work','https://www.bu.edu/gk12/jeff/Unit/Lesson6.htm']
hypothesis='Opening with a sudden half blackout and showing the gap in shot two will keep viewers watching for the branch swap.'
beats=[
 ('Why did half go dark?', ['Why did half','go dark?'],2.30),
 ('One loose bulb broke their shared path.', ['One loose bulb broke','their shared path.'],3.15),
 ('These Christmas lights share one battery.', ['Two rows share','one battery.'],2.80),
 ('Each row has its own loop.', ['Two separate routes','back to the battery'],3.15),
 ('In each row, current passes through all three bulbs.', ['Current flows through','all three in a row.'],3.55),
 ('One gap stops current through that whole row.', ['One gap stops current','in the whole row.'],3.55),
 ('Same gap, different row. Now the bottom lights shine!', ['Switch the gap.','The dark row swaps!'],3.95),
 ('So three dark lights can mean just one loose bulb.', ['Three dark lights.','One loose bulb.'],3.90)]
stages=['hook','clue','clue','reveal','why','why','proof','takeaway']
shots=['push in','socket cutaway','paper unfold','wide trace','tracking detail','contact lift','branch swap','pull back']
ink='#152644'
pine='#006d67'
mint='#62edcf'
butter='#fff8d1'
gold='#ffbd3b'
red='#d63743'
salmon='#fe7356'
plum='#482d50'
paper='#fff4d7'
wire='#395269'
X=(284,505,726)
Y=(560,890)

def disc(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),c)

def star(d,x,y,r,c):
    d.polygon([(x+cos(a*pi/4)*r*(.24 if a%2 else 1),
                y+sin(a*pi/4)*r*(.24 if a%2 else 1)) for a in range(8)],c)

@lru_cache(None)
def glow(r):
    im=Image.new('RGBA',(2*r+1,2*r+1))
    d=ImageDraw.Draw(im)
    for j in range(r,0,-2):
        disc(d,r,r,j,(255,190,39,round(184*(1-j/r)**1.6)))
    return im

def light(im,x,y,r):
    r=round(r)
    a=glow(r)
    im.paste(a,(round(x-r),round(y-r)),a)

def bulb(im,x,y,s,on,t,lift=0):
    # Two pins touch the two separate pads at the base. No wire bypasses the lamp.
    d=ImageDraw.Draw(im)
    def pt(a,b):return x+a*s,y+b*s
    def line(col,w,*q):
        d.line([pt(*v) for v in q],col,max(1,round(w*s)),joint='curve')
    if on:light(im,x,y-86*s,s*(140+7*sin(5*t+x)))
    for sign in [-1,1]:
        line(ink,20,(sign*57,0),(sign*20,0))
        line(gold if on else '#af8792',10,(sign*57,0),(sign*20,0))
        disc(d,*pt(sign*20,0),10*s,ink)
        disc(d,*pt(sign*20,0),6*s,gold)
    y-=lift*s
    for sign in [-1,1]:
        line(ink,12,(sign*20,-42),(sign*20,-4))
        line('#ed9460',6,(sign*20,-42),(sign*20,-4))
    for dy,c in [(7,'#0d1935'),(0,ink),(-1,gold if on else '#8096ae')]:
        r=55 if dy!=-1 else 49
        d.ellipse((*pt(-r,-94-r+dy),*pt(r,-94+r+dy)),c)
    d.pieslice((*pt(-46,-139),*pt(46,-49)),110,261,fill='#ffe875' if on else '#5b718d')
    line(butter if on else ink,5,(-20,-32),(-20,-83),(-28,-98),(-12,-86),(0,-100),(12,-86),(28,-98),(20,-83),(20,-32))
    d.arc((*pt(-37,-130),*pt(37,-56)),208,267,butter,max(2,int(7*s)))
    d.rounded_rectangle((*pt(-35,-58),*pt(35,-20)),int(8*s),ink)
    for k in range(3):
        line('#96c6bd',5,(-27,-50+10*k),(27,-50+10*k))
    if on:
        star(d,*pt(28,-121),(9+4*sin(x+t*6))*s,butter)
        for k in range(5):
            a=pi*(1+k/4)
            h=82+5*sin(5*t+k)
            line('#ffdf70',5,(65*cos(a),-94+65*sin(a)),(h*cos(a),-94+h*sin(a)))

@lru_cache(None)
def town():
    im=sheet('paper')
    d=ImageDraw.Draw(im)
    for i in range(3):
        y=630-125*i
        x=(-95,942,668)[i]
        d.rectangle((x,y,x+431,1640),('#d16552','#af4c47','#ed9668')[i])
        d.polygon([(x-70,y),(x+215,y-237),(x+500,y)],ink)
        for j in range(5):
            for k in range(3):
                u,v=x+43+k*130,y+70+j*190
                d.rectangle((u,v,u+65,v+93),gold)
    cut(im,[(69,322),(508,99),(975,322),(975,1370),(69,1370)],red,17)
    cut(im,[(17,307),(509,56),(1012,307),(994,361),(509,137),(38,361)],ink,9)
    cut(im,[(4,287),(509,34),(1025,287),(1004,319),(509,90),(23,319)],paper,6)
    d.rounded_rectangle((118,348,899,1160),40,plum)
    d.rounded_rectangle((127,359,891,1151),35,ink)
    for j in range(12):
        x=120+j*65
        d.rectangle((x,339,x+64,398),butter if j%2 else salmon)
        d.pieslice((x,366,x+64,430),0,180,butter if j%2 else salmon)
    for y in (715,1038):
        d.line((131,y,890,y),pine,23)
        for x in X:
            d.rectangle((x-50,y-10,x+50,y+12),ink)
    for k in range(9):
        x=165+k*86
        h=(75,113,50)[k%3]
        c=(pine,salmon,gold)[k%3]
        d.rectangle((x,1160-h,x+66,1160),c)
        d.rectangle((x+27,1160-h,x+38,1160),paper)
        d.rectangle((x-4,1152-h,x+70,1164-h),butter)
    cut(im,[(60,1162),(953,1162),(928,1212),(87,1212)],paper,9)
    star(d,507,253,66,gold)
    star(d,507,253,34,butter)
    d.rectangle((0,1350,W,H),'#d2e8df')
    return im

def window(t,p,ending):
    im=town().copy()
    for row,y in enumerate((715,1038)):
        dark=(row==0 if ending else row==1 and p>=.17)
        for j,x in enumerate(X):
            bulb(im,x,y,1.33,not dark,t,46 if dark and j==1 else 0)
    # Truck towards the display, with foreground snow on a separate plane.
    q=ease(p) if ending else 1-ease(p)
    margin=round(56*q)
    if margin:im=im.crop((margin,round(margin*1.32),W-margin,H-round(margin*2.23))).resize((W,H),Image.Resampling.BILINEAR)
    d=ImageDraw.Draw(im)
    for j in range(97):
        x=(j*211+42*sin(j+t*1.4)+t*31)%W
        y=(j*j*19+t*(90+27*(j%5)))%H
        if 115<x<902 and 398<y<1090:continue
        disc(d,x,y,2+j%6,'#ffffff')
    for j in range(2):
        x=-55 if j==0 else 1096
        x+=34*sin(t*1.4+j)
        for k in range(4):
            y=889+107*k
            w=115+27*k
            d.polygon([(x-w,y+190),(x,y-40),(x+w,y+190)],(pine,'#024752')[k%2])
    return im

def socket(t,p):
    im=sheet('paper')
    cut(im,[(72,302),(924,302),(924,1122),(72,1122)],ink,15)
    d=ImageDraw.Draw(im)
    y=964
    for x,z in [(74,348),(662,922)]:
        d.line((x,y,z,y),wire,34)
        d.line((x,y-6,z,y-6),'#9bb5bf',5)
    gap=37+16*ease(p)
    bulb(im,505,y,3.05,False,t,gap)
    d.line((566,y-66,708,y-155,811,y-155),salmon,7)
    label(im,771,y-210,'GAP',49,butter)
    for sign in [-1,1]:
        x=505+61*sign
        h=18+10*sin(6*t)
        d.line((x,y-32,x,y-32-h),salmon,9)
    return im

def route(row):
    y=Y[row]
    out=[(398,1102),(153,1102),(153,y)]
    for x in X:
        out.extend([(x-20,y),(x-20,y-90),(x+20,y-90),(x+20,y)])
    return out+[(857,y),(857,1102),(612,1102)]

def flow(d,row,t):
    path=route(row)
    distance=0
    for (x,y),(a,b) in zip(path,path[1:]):
        length=hypot(a-x,b-y)
        j=(t*182-distance)%94
        while j<length:
            disc(d,x+(a-x)*j/length,y+(b-y)*j/length,8,butter)
            j+=94
        distance+=length

def lifts(i,p):
    if i==2:return (0,59*(1-ease((p-.32)/.32)))
    if i in (3,4):return (0,0)
    if i==5:return (0,59*ease((p-.14)/.35))
    return (59*ease((p-.55)/.28),59*(1-ease((p-.06)/.27)))

def board(t,i,p):
    im=sheet('paper')
    cut(im,[(70,193),(942,193),(942,1212),(70,1212)],ink,16)
    d=ImageDraw.Draw(im)
    for k in range(4):
        x,y=(99+812*(k%2),222+961*(k//2))
        disc(d,x,y,12,'#a1c3c9')
        d.line((x-6,y+5,x+6,y-5),ink,4)
    title={2:'UNDER THE LIGHTS',3:'TWO COMPLETE LOOPS',4:'ONE ROW',5:'ONE BREAK',6:'SAME BATTERY'}[i]
    label(im,504,276,title,53,butter,737)
    gap=lifts(i,p)
    for x,z in ((153,398),(857,612)):
        d.line((x,Y[0],x,1102,z,1102),wire,24)
    for row,y in enumerate(Y):
        on=gap[row]==0
        for a,b in zip((153,341,562,783),(227,448,669,857)):
            d.line((a,y,b,y),wire,24)
        for x in (153,857):disc(d,x,y,16,mint)
        if on:
            for a,b in zip(route(row),route(row)[1:]):d.line((*a,*b),pine,16)
            flow(d,row,t)
        for j,x in enumerate(X):
            bulb(im,x,y,1,on,t,gap[row] if j==1 else 0)
        if not on and gap[row]>28:
            x=505
            for sign in (-1,1):
                star(d,x+sign*39,y-27,10+5*sin(t*6),salmon)
            d.line((x,y+12,x,y+47),salmon,7)
            label(im,x,y+82,'GAP',43,salmon)
    d.rounded_rectangle((394,1052,616,1152),18,butter)
    d.rounded_rectangle((379,1077,400,1127),6,butter)
    d.rounded_rectangle((398,1056,478,1148),10,red)
    label(im,438,1098,'+',57,butter)
    label(im,561,1098,'−',55,ink)
    if i==3:
        for y in Y:
            x=198+610*p
            d.polygon([(x-14,y+65),(x-14,y+101),(x+13,y+83)],mint)
    if i==4:
        # Macro tracking shot across the upper chain.
        x=round(137+45*ease(p))
        im=im.crop((x,90,x+704,1342)).resize((W,H),Image.Resampling.BICUBIC)
        d=ImageDraw.Draw(im)
        d.rectangle((0,916,W,H),ink)
        label(im,505,1050,'ONE SHARED PATH',55,mint)
        u=round(189+630*p)
        d.line((190,850,u,850),mint,9)
        disc(d,u,850,17,butter)
    if i==2 and p<.29:
        a=round(540*ease(p/.29))
        front=window(t,.99,False)
        for l,r,s in [(0,540,-a),(540,1080,a)]:
            im.paste(front.crop((l,0,r,H)),(l+s,0))
    return im

def scene(t,i,p,length):
    if i in (0,7):return window(t,p,i==7)
    if i==1:return socket(t,p)
    return board(t,i,p)

def verify():
    # Reachability of each three-lamp branch between battery terminals.
    for broken in (None,0,1):
        branches=[]
        for row in range(2):
            nodes={'plus'}
            for index in range(3):
                a='plus' if index==0 else index
                b='minus' if index==2 else index+1
                if a in nodes and (row,index)!=(broken,1):nodes.add(b)
            branches.append('minus' in nodes)
            q=route(row)
            assert q[0]==(398,1102) and q[-1]==(612,1102)
            assert all((a==x) != (b==y) for (a,b),(x,y) in zip(q,q[1:]))
        assert sum(branches)*3==(6 if broken is None else 3)
        for i in (3,5,6):
            if {3:None,5:1,6:0}[i]==broken:
                assert [v==0 for v in lifts(i,1)]==branches
    assert sum(b[2] for b in beats[:2])<6
