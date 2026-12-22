from math import sin, cos, pi, hypot
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from art import ease, label, clamp

style='cinematic'
lane='nature'
subject='plant biology and seed dispersal'
angle='seasonal'
signal_date='2026-11-27'
signal_url='https://www.forestryengland.uk/news/the-ultimate-guide-choosing-and-caring-your-christmas-tree-forestry-england-2'
title='Do Pine Cones Open or Close in the Rain?'
query='do pine cones open or close in the rain'
description=('Do pine cones open or close in the rain? They close as parts of each scale swell by different amounts. '
             'Watch one scale bend on its own, then see how dry weather gives winged seeds a chance to fly. '
             'This original time-lapse animation uses a simplified model of a mature, moisture-responsive pine cone and a synthetic narrator. '
             '#PineCones #PlantScience')
tags=['pine cones in rain','why pine cones close when wet','pine cone time lapse','pine seed dispersal']
sources=['https://www.beilstein-journals.org/bjnano/articles/16/119',
         'https://pmc.ncbi.nlm.nih.gov/articles/PMC5935463/',
         'https://www.tu-darmstadt.de/universitaet/aktuelles_meldungen/archiv_2/2022/2022quartal2/news_archiv_de_371008.en.jsp']
visual_hook='A glossy drop dives into the gaps of a golden pine cone as its scales start folding.'
hypothesis='An immediate open or shut prediction followed by a rain and dry comparison will retain viewers through the single scale reveal.'
stages=['hook','clue','clue','reveal','why','why','why','takeaway']
shots=['Rain dolly in','Closing macro','Matched weather pair','Isolate a scale','Section with moving markers','Trace outer arc','Dry forest return','Follow a flying seed']
beats=[
 ('Rain. Open or shut?', ['Pine cone in rain','Open or shut?'],2.15),
 ('It shuts as the scales swell unevenly.', ['It shuts as the scales','swell unevenly.'],3.1),
 ('Keep one dry, and it stays open.', ['Keep one dry,','and it stays open.'],3.05),
 ('Even a single scale can bend on its own.', ['Even a single scale','can bend on its own.'],3.6),
 ('Watch the dots as water soaks in.', ['Watch the dots','as water soaks in.'],3.2),
 ('The underside stretches more, curling the scale up.', ['The underside stretches','more, curling the scale up.'],3.85),
 ('As it dries, the cone opens again.', ['As it dries,','the cone opens again.'],3.35),
 ('Now the wind can carry its winged seeds away.', ['Now the wind can carry','its winged seeds away.'],4.1)]
def mix(a,b,u):
    return tuple(round(x*(1-u)+y*u) for x,y in zip(a,b))
def forest():
    im=Image.new('RGB',(660,960))
    d=ImageDraw.Draw(im)
    for y in range(960):
        d.line((0,y,660,y),mix((32,98,103),(5,13,27),ease((y-220)/430)))
    for j in range(28):
        x=(j*173)%660
        d.line((x,0,x-45,670),mix((5,31,39),(52,109,114),.45+.42*sin(j)),6+j%23)
    for j in range(155):
        x=j*259%660
        y=j*71%530
        r=3+j%17
        d.ellipse((x-r,y-r,x+r,y+r),mix((11,56,63),(238,242,165),(.5+.5*sin(j*11))**4*.68))
    im=im.filter(ImageFilter.GaussianBlur(8))
    fade=Image.new('L',im.size)
    for y in range(460,960):ImageDraw.Draw(fade).line((0,y,660,y),round(255*ease((y-460)/174)))
    im.paste((5,13,27),(0,0,660,960),fade)
    return im.resize((1320,1920),Image.Resampling.BICUBIC)
wood=forest()
def back(t,sun=0):
    l=int(116+92*sin(.39*t))
    im=wood.crop((l,0,l+1080,1920))
    d=ImageDraw.Draw(im,'RGBA')
    for j in range(7):
        a=550+j*45+60*sin(t*.73)
        d.polygon([(a,0),(a+38,0),(a-505,1090),(a-710,1090)],(255,224,139,round(13*sun)))
    for j in range(36):
        x=(j*131+t*(10+j%9))%1090
        y=60+(j*211+25*sin(j+t))%1100
        r=1+j%5
        d.ellipse((x-r,y-r,x+r,y+r),(255,226,157,round(55+100*sun)))
    return im

def drop(d,x,y,r):
    d.polygon([(x-r*.95,y),(x,y-2.15*r),(x+r*.95,y)],'#86e6fd')
    d.ellipse((x-r,y-r,x+r,y+r),'#319ace','#c6f6ff',max(1,int(r*.1)))
    d.ellipse((x-.65*r,y-.76*r,x-.1*r,y-.13*r),'#fcffff')
    d.arc((x-r*.78,y-r*.78,x+r*.78,y+r*.78),10,115,'#80ffff',max(1,int(.14*r)))
def rain(im,t,end=1080):
    d=ImageDraw.Draw(im,'RGBA')
    for j in range(80):
        y=((j*97+t*(670+40*(j%8)))%1210)
        x=(j*317-y*.16)%end
        d.line((x,y,x+5,y-32),(166,231,255,80+12*(j%9)),2+j%3)
def twig(d,x,y,z,t):
    for side in (-1,1):
        for j in range(44):
            a=.03+.9*(j%13)/13+.04*sin(t+j*.21)
            u=x+side*(20+8*j)*z
            v=y+z*(37+1.8*j)
            h=(95+90*sin(j)**2)*z
            d.line((u,v,u+side*h*cos(a),v-h*sin(a)),mix((5,45,39),(76,167,116),.5+.45*sin(j*42)),max(2,round(7*z)))
    d.line((x-790*z,y+128*z,x,y,x+790*z,y+150*z),'#392128',int(42*z))
    d.line((x-790*z,y+111*z,x,y-17*z,x+790*z,y+133*z),'#935432',int(9*z))

def reach(row,wet):
    f=row/8
    r=(.31+.69*sin(pi*(.135+.84*f))**.72)
    a=.29+.44*f+wet*.79
    return r*(70+274*cos(a)),r*274*sin(a)
def cone(im,x,y,z,wet,spin=0):
    d=ImageDraw.Draw(im)
    def pt(a,b):return x+a*z,y+b*z
    d.ellipse([pt(-77,-517),pt(77,40)],'#472020')
    for j in range(8,-1,-1):
        R,h=reach(j,wet)
        for k in sorted(range(11),key=lambda k:cos(2*pi*k/11+j*2.4+spin)):
            a=2*pi*k/11+j*2.4+spin
            sn,cs=sin(a),cos(a)
            if cs<-.39: continue
            v=-j*70
            w=(.17*R+30)*(1-.035*j)
            tip=v-h+cs*R*.18
            def xy(q,b):
                return pt(sn*(54+(R-54)*q)+cs*w*b,v+(tip-v)*q+b*sn*w*.18)
            def poly(points,c):
                d.polygon([xy(*m) for m in points],c)
            light=clamp(.58+.29*cs-.25*sn+.085*sin(3*j+k)-.18*wet)
            mid=mix((91,36,21),(222,119,43),light)
            top=mix((154,66,27),(255,210,115),light)
            poly([(0,-.47),(.8,-1.05),(1.13,-.37),(1.11,.55),(.8,1.04),(0,.45)],'#401d1a')
            poly([(.1,0),(.79,-1),(1.1,-.35),(1.07,.52),(.8,.99)],mid)
            poly([(.1,0),(.79,-1),(.77,-.28),(.66,.4)],mix(mid,(53,19,21),.55))
            poly([(.1,0),(.83,.12),(.8,.99)],mix(mid,(65,14,26),.72))
            for m in range(-3,4):
                d.line([xy(.25,m*.04),xy(.82,m*.23)],mix(mid,(46,20,16),.34),max(1,int(2*z)))
            poly([(.79,-1),(1.1,-.35),(1.07,.52),(.8,.99),(.64,0)],top)
            poly([(.79,-1),(.87,-.06),(.64,0)],mid)
            poly([(.64,0),(.89,-.12),(1.07,.52),(.8,.99)],mix(mid,(92,33,22),.39))
            poly([(.77,-.24),(.98,.04),(.77,.29)],'#652718')
            d.line([xy(.79,-1),xy(1.1,-.35),xy(1.07,.52)],mix(top,(255,244,193),.6),max(2,int(4*z)))
            if wet>.1 and (k+j)%5==1 and cs>.18:
                drop(d,*xy(.76,.51),max(2,11*z*wet))
def arc(u,b,wet):
    # Illustrative longitudinal section. The lower edge follows the longer arc.
    a=.08+wet*.86
    r=570*(1+.075*wet)/a
    return 192+(r+b)*sin(u*a),894-r+(r+b)*cos(u*a)
def macro(im,wet,section,t):
    d=ImageDraw.Draw(im)
    def point(k,b):
        return arc(k/48,b,wet)
    for j in range(6):
        d.line((110+j*13,730,112+j*13,1060),['#50201a','#793420','#a2562b'][j%3],16)
    for j,c in enumerate(['#ffe388','#b56035','#fa8043']):
        lo=-47+32*j
        d.polygon([point(k,lo) for k in range(49)]+[point(k,lo+33) for k in range(48,-1,-1)],c if section else ['#e79845','#bd5a24','#84361c'][j])
    def tip(u,b):return arc(u,b,wet)
    d.polygon([tip(.91,-47),tip(.98,-76),tip(1.085,-30),tip(1.064,32),tip(.94,50)],'#e68a3f')
    d.polygon([tip(.91,-47),tip(.98,-76),tip(1.085,-30),tip(1,.04)],'#ffdc85')
    d.polygon([tip(.94,50),tip(1,0),tip(1.064,32)],'#823721')
    if section:
        for b in (-31,33):
            for k in range(0,44,6):
                x,y=point(k,b)
                d.ellipse((x-11,y-11,x+11,y+11),'#142738')
                d.ellipse((x-6,y-6,x+6,y+6),'#e5ffff')
        d.line([point(k,50) for k in range(45)],'#6ffff0',8)
    for j in range(5):
        u=.12+.165*j
        a=(.67*t+.37*j)%1
        x,y=arc(u,-48,wet)
        if a<.86:drop(d,x,y-320*(1-a/.86),14)
        else:
            r=15+90*(a-.86)
            d.arc((x-r,y-9,x+r,y+9),180,360,'#abedff',4)
def seed(d,x,y,z,a):
    def pt(u,v):return x+z*(u*cos(a)-v*sin(a)),y+z*(v*cos(a)+u*sin(a))
    d.polygon([pt(0,0),pt(26,-87),pt(89,-158),pt(127,-163),pt(137,-123),pt(89,-55),pt(17,6)],'#ffda85')
    for k in range(5):
        d.line([pt(2,0),pt(44+9*k,-82+6*k),pt(104+7*k,-156+8*k)],'#d68245',max(1,int(2*z)))
    d.polygon([pt(30*cos(j*pi/16),42*sin(j*pi/16)) for j in range(32)],'#8b391b',outline='#ffbf59',width=4)
    d.line([pt(-19,9),pt(-17,-14),pt(-6,-24)],'#ffd575',max(1,int(5*z)))

def scene(t,i,p,length):
    u=ease(p)
    im=back(t,[0,0,.5,0,0,0,u,1][i])
    d=ImageDraw.Draw(im)
    if i in (0,1,6):
        if i<2:rain(im,t)
        z=[1+.12*p,1.12-.09*u,0,0,0,0,1.04-.08*p][i]
        wet=(.06+.21*p if i==0 else .27+.73*ease(p*1.3) if i==1 else 1-u)
        twig(d,502,1095,z,t)
        cone(im,502,1095,z,wet,.22*sin(t*.65))
        if i==0:
            for j in range(3):
                a=(.2+1.33*t+.37*j)%1
                drop(d,390+j*127-47*a,128+404*a,45*(1-ease(4*a-3))+1)
        label(im,510,1185,'TIME-LAPSE',34,'#c3f6fc')
    elif i==2:
        rain(im,t,500)
        d.line((500,361,500,1080),'#82afb5',3)
        for j in range(2):
            x=288+j*423
            cone(im,x,979,.56,ease(p*1.45) if j==0 else 0,.3*sin(t))
            if j==1 and p>.55:
                q=ease((p-.55)*3)
                a=2*pi*7/11+4*2.4+.3*sin(t)
                r,h=reach(4,0)
                tx=x+.56*r*sin(a)
                ty=979+.56*(-280-h+.18*r*cos(a))
                radius=round(84-31*q)
                d.arc((tx-radius,ty-radius,tx+radius,ty+radius),-90,-90+359*q,'#67fff3',7)
            label(im,x,1070,['RAIN','DRY'][j],49)
    elif i<6:
        wet=ease(p*1.16) if i==3 else .57*u if i==4 else .57+.43*u
        macro(im,wet,i>=4,t)
        label(im,510,354,'ONE SCALE' if i==3 else 'SIMPLIFIED CUTAWAY',44)
        if i==5:
            d.line([arc(k/100,52,wet) for k in range(int(88*p)+2)],'#fffdb7',11)
    else:
        for j in range(5):
            x=(t*320+j*263)%1420-300
            d.line([(x+k,645+70*j+45*sin((x+k)/120+j)) for k in range(0,218,4)],'#76beb6',3)
        cone(im,150-460*u,1080,.87,0,.2)
        seed(d,339+378*p,760+230*p+54*sin(2*pi*p),.56+1.03*u,-.78+.64*sin(t*2.7))
    return im

def verify():
    for j in range(9):
        assert reach(j,1)[0]<reach(j,0)[0] and reach(j,1)[1]>reach(j,0)[1]
    def span(b,w):
        points=[arc(i/100,b,w) for i in range(101)]
        return sum(hypot(x-X,y-Y) for (x,y),(X,Y) in zip(points,points[1:]))
    assert span(33,1)/span(33,0)>span(-31,1)/span(-31,0)>1
    assert arc(1,0,1)[1]<arc(1,0,0)[1]
    assert len(shots)==len(stages)==len(beats)
