from math import sin, cos, pi, hypot, atan2
from PIL import Image, ImageDraw
from art import ease, clamp, label
from styles import sheet

title='Does GPS Work Offline?'
query='does GPS work offline'
lane='space'
style='print'
angle='seasonal'
signal_url='https://media.rac.co.uk/christmas-getaway-set-to-be-the-second-busiest-on-record-despite-increased-cost-of-fuel'
signal_date='2026-12-16'
subject='phone GPS and offline navigation'
visual_hook='A crossed-out signal meter snaps into place as a blue location dot keeps racing across a phone map.'
hypothesis='A moving dot that survives a sudden connection loss will keep viewers watching for the map layer reveal.'
description=('Does GPS work offline? Yes, with enough satellite signals your phone can work out its position without internet. '
             'For a holiday drive, download a Google Maps area covering the whole route before leaving, where available. '
             'Offline driving directions can still work, but live traffic needs a connection. '
             'Original print animation, simplified diagrams and synthetic narration. #GPS #OfflineMaps')
tags=['GPS without internet','offline navigation','does GPS need mobile data','download Google Maps offline']
sources=['https://spaceplace.nasa.gov/gps/en/','https://www.gps.gov/faq',
         'https://beready.campaign.gov.uk/be-informed-about-hazards/phone-broadband-outages/',
         'https://support.google.com/maps/answer/6291838?co=GENIE.PlatformAndroid&hl=en']
stages=['hook','clue','clue','reveal','why','why','why','takeaway']
shots=['Signal icon snaps into an offline handset','Orbit cutaway','Follow incoming signals to a receiver',
       'Peel streets from the position dot','Lock the dot over a blank grid','Pull back to a download boundary',
       'Unfold saved roads offline','Trace the turn and arrive at the house']
beats=[
 ('Does G P S work offline?', ['Does GPS work offline?'],2.2),
 ('Yes! It uses satellite signals.', ['Yes! It uses','satellite signals.'],2.95),
 ('Your phone uses them to find your position.', ['Your phone uses them','to find your position.'],3.25),
 ('But look! The map is a separate layer.', ['But look! The map','is a separate layer.'],3.05),
 ('A dot alone can’t show you the roads.', ['A dot alone can’t','show you the roads.'],3.0),
 ('Before driving, download the whole area in Google Maps.', ['Before driving, download','the whole area in Google Maps.'],4.35),
 ('Now you can get driving directions offline.', ['Now you can get driving','directions offline.'],3.45),
 ('You can see your turn, even without live traffic.', ['You can see your turn,','even without live traffic.'],3.8)]

ink='#201d38'
cream='#fff4d6'
yellow='#ffcc34'
red='#fa5540'
blue='#174de8'
mint='#56ddba'
sky='#99e5ec'
white='#ffffff'
path=[(-155,185),(-155,37),(19,37),(19,-117),(151,-117),(151,-190)]

def point(p):
    distances=[hypot(x-u,y-v) for (x,y),(u,v) in zip(path,path[1:])]
    d=clamp(p)*sum(distances)
    for a,b,L in zip(path,path[1:],distances):
        if d<=L:
            return tuple(x+(u-x)*d/L for x,u in zip(a,b))
        d-=L
    return path[-1]

def roundbox(d,x,y,w,h,r,c,b=6,edge=ink):
    d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),r,c,edge,b)

def disk(d,x,y,r,c,b=0,edge=ink):
    d.ellipse((x-r,y-r,x+r,y+r),c,edge if b else None,b)

def burst(d,x,y,r,t,c):
    for j in range(20):
        a=pi*j/10+.09*sin(t)
        s=r*(1+.06*sin(3*t+j))
        d.polygon([(x+s*cos(a),y+s*sin(a)),(x+1900*cos(a-.059),y+1900*sin(a-.059)),
                   (x+1900*cos(a+.059),y+1900*sin(a+.059))],c)

def ping(d,x,y,t,r=31):
    a=t*1.4%1
    w=r*(1.3+a*.8)
    d.ellipse((x-w,y-w,x+w,y+w),outline=blue,width=max(1,int(6*(1-a))))
    disk(d,x,y,r+3,ink)
    disk(d,x,y,r,white)
    disk(d,x,y,.72*r,blue)
    disk(d,x-r*.18,y-r*.2,.16*r,white)

def house(d,x,y,k):
    roundbox(d,x,y,54*k,48*k,2,cream,4)
    d.polygon([(x-38*k,y-18*k),(x,y-52*k),(x+38*k,y-18*k)],red,ink,5)
    roundbox(d,x,y+10*k,17*k,28*k,1,ink,1)

def streets(k,route):
    m=Image.new('RGB',(int(480*k),int(578*k)),cream)
    d=ImageDraw.Draw(m)
    def P(x,y):return ((240+x)*k,(289+y)*k)
    for x,y,w,h,c in [(-66,-198,132,109,mint),(-63,121,109,128,yellow),(170,162,151,150,mint),
                      (-199,-55,58,141,yellow),(80,-35,85,96,'#ffaf83'),(-65,-39,122,83,'#fed788')]:
        X,Y=P(x,y)
        roundbox(d,X,Y,w*k,h*k,10,c,2)
    for j in range(-300,300,10):
        for a in range(-240,240,10):
            if (a+60)**2+(j+210)**2<41**2 or (a-169)**2+(j-159)**2<59**2:
                disk(d,*P(a,j),2*k,ink)
    for L in [[(-240,37),(240,37)],[(-155,289),(-155,-289)],[(19,289),(19,-289)],
              [(-240,-117),(240,-117)],[(151,37),(151,-289)],[(-240,202),(240,202)],
              [(-240,-250),(19,-250)],[(80,289),(80,37)]]:
        d.line([P(*pt) for pt in L],ink,int(23*k))
        d.line([P(*pt) for pt in L],white,int(16*k))
    d.line([P(-253,132),P(-61,251),P(20,260),P(245,306)],sky,int(34*k))
    if route:
        d.line([P(*pt) for pt in path],blue,int(13*k),joint='curve')
        for a in path:disk(d,*P(*a),6*k,blue)
        disk(d,*P(*path[0]),10*k,white,4)
        house(d,*P(151,-215),k)
    return m

maps={(k,r):streets(k,r) for k in (1,1.36,1.51) for r in (0,1)}
def sat(d,x,y,k,a):
    def at(u,v):return (x+k*(u*cos(a)-v*sin(a)),y+k*(u*sin(a)+v*cos(a)))
    def part(u,v,w,h,c,b=4):
        d.polygon([at(u+w*i/2,v+h*j/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],c,ink,b)
    part(0,0,164,11,cream)
    for s in [-1,1]:
        part(70*s,0,75,53,blue)
        for l in [-1,1]:
            d.line([at(s*70+12*l,-23),at(s*70+12*l,23)],sky,2)
        d.line([at(s*70-33,0),at(s*70+33,0)],sky,2)
    part(0,0,51,64,yellow)
    part(0,-20,47,15,red,2)
    d.polygon([at(-34,33),at(34,33),at(18,51),at(-18,51)],cream,ink,3)
    d.line([at(0,48),at(0,66)],ink,5)
    disk(d,*at(0,66),6*k,red)

def orbit(im,d,t,i,p):
    d.rectangle((0,0,1080,1920),ink)
    for j in range(100):
        x,y=(j*151-t*8)%1080,j*53%1230
        disk(d,x,y,1+j%4,cream if j%3 else sky)
    u=ease(p)
    if i==1:
        x,y=508,909
        R=850
        disk(d,x,y+R,R+14,cream)
        disk(d,x,y+R,R,blue)
        for j in range(23):
            a=(j-11)*.061
            X=x+sin(a)*(R-49)
            Y=y+R-cos(a)*(R-49)
            disk(d,X,Y,29+15*sin(j*6.8+t),mint)
        coords=[(142+29*p,590),(367+32*p,360),(645+32*p,343),(840+19*p,572)]
        scale=1.08
    else:
        x,y=508,840
        coords=[(143+25*p,541),(355+19*p,348),(653+19*p,354),(838+25*p,537)]
        scale=1.03
    for j,(X,Y) in enumerate(coords):
        a=atan2(y-Y,x-X)-pi/2
        for n in range(3):
            f=.18+.79*((t*.72+n/3+j*.15)%1)
            U,V=X+(x-X)*f,Y+(y-Y)*f
            d.arc((U-47,V-47,U+47,V+47),60+a*180/pi,120+a*180/pi,yellow,11)
        sat(d,X,Y,scale,a)
    if i==1:
        roundbox(d,x,y-35,90,145,17,red,7)
        roundbox(d,x,y-35,64,104,7,cream,2)
        ping(d,x,y-35,t,18)
    else:
        k=.88+.33*u
        roundbox(d,x,y+127*k,385*k,295*k,34,red,10)
        roundbox(d,x,y+127*k,345*k,248*k,22,cream,7)
        for j in range(4):
            disk(d,x+(j-1.5)*39*k,y+41*k,11*k,mint if p>.09*j else ink,3)
        ping(d,x,y+146*k,t,41*k)
        for s in [-1,1]:
            d.line((x+s*62*k,y+146*k,x+s*(136-47*u)*k,y+146*k),ink,6)
    label(im,507,1192,'SIMPLIFIED VIEW',31,cream)

def scene(t,i,p,length):
    im=sheet('print')
    d=ImageDraw.Draw(im)
    u=ease(p)
    if i in (1,2):
        orbit(im,d,t,i,p)
        return im
    burst(d,507,704,357,t,'#ffba43')
    x,y=507,748
    if i==5:
        k=1.36
        roundbox(d,x+16,y+14,688,812,19,red)
        roundbox(d,x,y,688,812,19,ink)
        im.paste(maps[k,1],(x-326,y-393))
        W=164+456*ease(p*1.65)
        H=179+516*ease(p*1.65)
        d.rounded_rectangle((x-W/2,y-H/2,x+W/2,y+H/2),16,outline=ink,width=12)
        d.rounded_rectangle((x-W/2+3,y-H/2+3,x+W/2-3,y+H/2-3),14,outline=red,width=6)
        for a in (-1,1):
            for b in (-1,1):
                disk(d,x+a*W/2,y+b*H/2,15,cream,5)
        roundbox(d,x,277,467,95,44,ink)
        label(im,x,277,'SAVE MAP AREA',43,cream)
        roundbox(d,x,1190,523,60,33,ink)
        z=482*ease((p-.5)*2)
        if z>2:d.rounded_rectangle((266,1173,266+z,1207),17,mint)
        return im
    k=1.51 if i in (3,4,7) else 1
    if k==1:
        y+=round(15*sin(3*t))
        roundbox(d,x+26,y+12,575,935,85,red,9)
        roundbox(d,x,y-13,575,935,85,ink)
        roundbox(d,x,y-13,527,874,62,cream)
        roundbox(d,x,y-422,141,28,13,ink)
        roundbox(d,x,y+380,152,15,7,ink)
        n=0
        for j in range(4 if i else 0):
            H=17+j*14
            roundbox(d,x-201+26*j,y-327-H/2,21,H,4,blue if j<n else cream,4)
        if i==6:
            d.line((x-218,y-399,x-107,y-319),red,12)
        if i==6 or p>.54:label(im,x+57,y-355,'OFFLINE',49,red)
    else:
        roundbox(d,x+14,y+15,754,905,28,red)
        roundbox(d,x,y,754,905,28,ink)
    X,Y=round(x-240*k),round(y-289*k)
    w,h=maps[k,0].size
    d.rectangle((X,Y,X+w,Y+h),cream)
    for a in range(-4,5):
        d.line((x+a*51*k,Y,x+a*51*k,Y+h),'#c6b69c',3)
    for a in range(-5,6):
        d.line((X,y+a*51*k,X+w,y+a*51*k),'#c6b69c',3)
    dx=0
    if i==3:dx=round(1176*ease((p-.08)*1.17))
    if i==4:dx=1200
    if i==6:dx=-round(w*(1-ease(2*p)))
    if abs(dx)<1000:
        m=maps[k,int(i>=6)]
        if i==6:
            if dx+w>0:im.paste(m.crop((-dx,0,w,h)),(X,Y))
        else:im.paste(m,(X+dx,Y))
        if i==3:
            d.line((X+dx,Y,X+dx,Y+h),red,12)
    if i in (3,4,7):
        roundbox(d,x,247,526,89,41,ink)
        label(im,x,246,['MAP + POSITION' if dx<355 else 'POSITION ONLY','POSITION ONLY','','','SAVED MAP'][i-3],41,cream)
    a= .08+.58*p if i==0 else .66 if i in (3,4) else .19*ease((p-.45)/.55) if i==6 else .19+.81*ease(p*1.1)
    U,V=point(a)
    if i==4:
        for s in (-1,1):
            for z in (-1,1):
                r=113-53*u
                A,B=x+U*k+s*r,y+V*k+z*r
                d.line([(A-s*36,B),(A,B),(A,B-z*36)],ink,10)
    ping(d,x+U*k,y+V*k,t,round(29*k))
    if i==7 and p>.83:
        for j in range(7):
            b=pi+j*pi/6
            R=62+36*ease((p-.83)*6)
            d.line((x+U*k+R*cos(b),y+V*k+R*sin(b),x+U*k+(R+22)*cos(b),y+V*k+(R+22)*sin(b)),red,7)
    if i==0:
        # A crossed-out network meter pops off the screen and snaps into the status bar.
        f=ease((p-.14)*2.4)
        X=round(760+(x-160-760)*f)
        Y=round(475+(y-360-475)*f-16*sin(10*p)*(1-f))
        r=round(133-71*f)
        disk(d,X+7,Y+9,r,ink)
        disk(d,X,Y,r,cream,8)
        for j in range(4):
            h=r*(.26+.24*j)
            d.rectangle((X+r*(-.65+.36*j),Y+.54*r-h,X+r*(-.4+.36*j),Y+.54*r),ink)
        d.line((X-.66*r,Y-.65*r,X+.66*r,Y+.65*r),red,max(11,round(r*.19)))
    return im

def verify():
    assert len(beats)==len(stages)==len(shots)
    assert point(0)==path[0] and point(1)==path[-1]
    assert all(abs(x)<228 and abs(y)<262 for x,y in path)
    assert all((x-u)*(y-v)==0 for (x,y),(u,v) in zip(path,path[1:]))
    assert all(hypot(point((j+1)/100)[0]-point(j/100)[0],point((j+1)/100)[1]-point(j/100)[1])<8 for j in range(100))
    assert all(any(min(a,c)<=x<=max(a,c) and min(b,d)<=y<=max(b,d) for (a,b),(c,d) in zip(path,path[1:])) for x,y in [point(j/100) for j in range(101)])
