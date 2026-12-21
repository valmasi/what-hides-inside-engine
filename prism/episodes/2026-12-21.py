from art import *
from math import sin,cos,pi
title="Which sunset is on Mars? Look closely at the Sun"
sources=["https://www.jpl.nasa.gov/news/nasas-curiosity-rover-views-serene-sundown-on-mars/","https://pubmed.ncbi.nlm.nih.gov/24663457/"]
description="Make your pick before the reveal. These are original animated sky studies, not camera footage. The blue halo seen at Martian sunset comes from fine dust scattering blue light mostly forward. Colours and particle paths are illustrated for clarity. #Mars #Space"
beats=[
("Which sunset would you see on Mars?",["Which sunset","is on Mars?"],2.65),
("The fiery one, or the one with the blue glow?",["A or B?","Make your pick."],3.25),
("They call it the Red Planet because of rusty iron in the soil.",["Rust colours","the ground."],4.15),
("But watch the light just around the Sun.",["Look at the glow","around the Sun."],3.1),
("It's B. On Mars, that glow can turn blue.",["B is Mars.","A blue sunset."],3.6),
("So how does red dust give you blue light?",["Red dust.","Blue light. How?"],3.2),
("Imagine following sunlight as it hits a speck of dust.",["Sunlight hits","a dust grain."],3.65),
("The dust scatters red light over a wider angle.",["Red light spreads","more widely."],3.35),
("More of the blue light keeps going almost straight ahead.",["Blue stays closer","to straight ahead."],3.9),
("So the blue glow hugs the Sun, while the wider sky stays dusty pink.",["Blue near the Sun.","Pink farther away."],4.45),
("Even without the ground, the blue glow gives Mars away.",["No ground needed.","Blue gives it away."],3.35)]
stages=['hook','clue','clue','clue','reveal','test','why','why','why','proof','takeaway']
def scatter(blue):
    return [.145*j/4 if blue else .84*j/4 for j in [-4,-3,-2,-1,1,2,3,4]]
def verify():
    assert max(map(abs,scatter(True)))<min(map(abs,scatter(False)))
    assert all(cos(a)>.6 for a in scatter(True)+scatter(False))
    assert all(abs(sum(scatter(c)))<1e-7 for c in (True,False))
@lru_cache(None)
def sky(mars):
    # Long exposure gradients with a near-solar aureole and wisps of mineral haze.
    y,x=np.mgrid[-705:706,-740:741].astype('float32')
    stops=[-590,-340,-160,30,350,590]
    colors=([(24,23,50),(114,62,76),(200,106,89),(246,172,121),(164,66,51),(61,18,35)] if mars else
            [(16,17,55),(85,30,88),(222,57,52),(255,134,37),(255,89,29),(114,24,39)])
    base=np.stack([np.interp(y,stops,c) for c in zip(*colors)],axis=-1).astype('float32')
    rng=np.random.default_rng(912+mars)
    for w,h,amp in [(9,47,17),(24,172,9),(49,350,3)]:
        clouds=Image.fromarray(rng.normal(size=(h,w)).astype('float32')).resize((1481,1411),Image.Resampling.BICUBIC)
        base+=np.asarray(clouds)[:,:,None]*amp*(.42 if mars else 1)
    r=np.hypot(x,y)
    if mars:
        blend=np.exp(-(r/285)**2.6)[:,:,None]
        base=base*(1-blend)+np.array([39,130,239])*blend
        base+=np.exp(-(r/148)**2)[:,:,None]*[101,92,67]
    else:
        base+=np.exp(-(r/242)**2)[:,:,None]*[125,108,15]
    base+=np.exp(-r/65)[:,:,None]*[210,156,150]
    base+=rng.normal(0,2,x.shape)[:,:,None]
    return Image.fromarray(np.uint8(np.clip(base,0,255)))
@lru_cache(None)
def hills(mars,k):
    rng=np.random.default_rng(k+7*int(mars))
    w=1820
    x=np.arange(w)
    v=np.zeros(w)
    for n,a in ((8,22),(23,11),(85,4),(400,1.8)):
        v+=np.interp(x,np.linspace(0,w,n),rng.normal(size=n))*a
    v+=np.sin(x*.006+k)*16
    if mars:
        for centre,rad,h in [(500,105,92),(362,53,56),(1320,185,65),(1470,65,53)]:
            v-=h*np.clip((rad-abs(x-centre))*.04,0,1)*(.5 if k==0 else 1)
    v-=np.abs(x-900)*.10
    if k==2:v-=.125*np.abs(x-900)
    a=Image.new('RGBA',(w,1040))
    d=ImageDraw.Draw(a)
    palettes=[[(185,74,69),(95,34,59),(41,21,46),(16,14,31)],[(175,86,72),(115,48,47),(74,30,36),(29,17,31)]]
    c=palettes[int(mars)][k]
    top=230+v.astype(int)
    d.polygon([(int(j),int(z)) for j,z in enumerate(top)]+[(w,1040),(0,1040)],fill=c)
    for j in range(0,w,2):
        z=int(top[j])
        dx=int(12*sin(j*.051)+22)
        shade=1+.22*sin(j*.06)+.12*sin(j*.48)+.14*cos(j*.019)
        d.line((j,z,j-dx,z+int(95+24*cos(j*.051))),fill=tuple(int(b*shade) for b in c),width=3)
    return a
def landscape(mars,t,height=520,drop=0,pan=0,hide=0):
    x=round(500+32*sin(.52*t)+pan)
    y=round(height*.52+drop)
    im=sky(mars).crop((740-x,705-y,1820-x,705-y+height))
    d=ImageDraw.Draw(im,'RGBA')
    radius=42 if height<=550 else 56
    for w,power in [(27,18),(12,44),(4,65),(0,255)]:
        r=radius+w
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,246,power))
    for k in range(4):
        offset=round(-375+(27+34*k)*sin(.35*t+.19*k))
        level=round(height*.52+117+k*(38 if height<600 else 54)-230+hide)
        a=hills(mars,k)
        im.paste(a,(offset,level),a)
    return im

def tag(im,x,y,txt,c):
    d=ImageDraw.Draw(im)
    w=round(font(43,True).getlength(txt)/2)+29
    d.rounded_rectangle((x-w,y-37,x+w,y+37),19,fill='#0a1123',outline=c,width=3)
    label(im,x,y-2,txt,43,c,570,True)

@lru_cache(None)
def planet():
    # Sphere with multi-scale dust deposits, eroded canyons and crater rims.
    v,u=np.mgrid[-470:470,-470:470].astype('float32')/387
    radius=u*u+v*v
    z=np.sqrt(np.maximum(0,1-radius))
    rng=np.random.default_rng(623)
    dust=np.zeros_like(z)
    for n,amt in [(9,.34),(28,.15),(75,.10),(232,.06),(640,.035)]:
        m=rng.normal(size=(n,n)).astype('float32')
        dust+=amt*np.asarray(Image.fromarray(m).resize((940,940),Image.Resampling.BICUBIC))
    for j in range(98):
        x,y=rng.random(2)*1.8-.9
        size=rng.uniform(.008,.068)
        i,h=int(y*387+470),int(x*387+470)
        area=np.s_[i-37:i+38,h-37:h+38]
        dist=np.hypot(v[area]-y,u[area]-x)/size
        dust[area]+=.22*np.exp(-((dist-1)*6)**2)-.21*np.exp(-(dist**4))
    for j in range(4):
        dust-=.8*np.exp(-((v-.15-.044*np.sin(5*u+1)-.018*j-.02*np.sin(35*u+j)-.015*dust)/.016)**2-(u/.46)**4)
    light=np.maximum(.025,.41*z-.68*u-.49*v)**.75
    base=np.array([215,87,48])+dust[:,:,None]*[71,59,40]
    rgb=light[:,:,None]*base+[11,9,21]
    rgb+=np.exp(-z*8)[:,:,None]*[105,66,36]*light[:,:,None]
    glow=np.exp(-np.maximum(0,np.sqrt(radius)-1)*25)
    rgb[radius>1]=[255,93,44]
    alpha=np.where(radius<1,255,67*glow)
    return Image.fromarray(np.clip(np.dstack([rgb,alpha]),0,255).astype('uint8'))
@lru_cache(None)
def grain():
    a=Image.new('RGBA',(294,294))
    d=ImageDraw.Draw(a)
    rng=np.random.default_rng(42)
    points=[]
    for n in range(17):
        angle=2*pi*n/17
        r=rng.uniform(86,123)
        points.append((147+r*cos(angle),147+r*sin(angle)))
    for n,(x,y) in enumerate(points):
        a1,b=points[(n+1)%17]
        k=.67-.31*cos(n*2*pi/17)-.1*sin(n*2*pi/17)
        d.polygon([(x,y),(a1,b),(138,140)],tuple(int(z*k) for z in [246,118,64]))
    for n in range(160):
        x,y=rng.normal(147,34,2)
        r=rng.uniform(1,4)
        if (x-147)**2+(y-147)**2<84**2:d.ellipse((x-r,y-r,x+r,y+r),fill=(113,53,38,200))
    return a
def diagram(im,t,i,p):
    d=ImageDraw.Draw(im,'RGBA')
    x,y=352,800
    d.line((0,y,960,y),fill=(206,216,251,85),width=3)
    for k in range(-2,3):
        off=k*12
        d.line((0,y+off,x,y+off),fill=(255,226,175,64),width=4)
        sx=round((t*392+k*79)%350)
        d.line((sx-58,y+off,sx,y+off),fill=(255,237,188,250),width=6)
    for blue in (False,True):
        intensity=(.28 if i==8 else 1) if not blue else (.14 if i==7 else 1)
        reach=ease((p-.18)*1.9) if i==6 else 1
        col=(51,190,255) if blue else (255,95,50)
        for j,angle in enumerate(scatter(blue)):
            length=562*reach
            def pt(l):return (x+l*cos(angle),y+l*sin(angle))
            for w,c in [(18,18),(8,33),(3,132)]:
                d.line([pt(0),pt(length)],fill=(*col,int(c*intensity)),width=w)
            z=(t*398+71*j)%562
            if z<length:
                d.line([pt(z-41),pt(z)],fill=(*col,int(244*intensity)),width=7)
                xx,yy=pt(z)
                d.ellipse((xx-6,yy-6,xx+6,yy+6),fill=(*col,int(255*intensity)))
    a=grain().rotate(-6*t,Image.Resampling.BICUBIC)
    im.paste(a,(x-147,y-147),a)
    if i==6:
        label(im,x,594,'DUST',43,gold,300,True)
        d.line((x,630,x,676),fill=gold,width=3)
    if i==7:tag(im,784,392,'WIDE','#ff9167')
    if i==8:tag(im,760,640,'NARROW','#74e3ff')
    label(im,502,1220,'LIGHT PATHS  /  ILLUSTRATION',30,'#afbcd3',803,True)
def scene(t,i,p,total):
    im=canvas(t)
    d=ImageDraw.Draw(im,'RGBA')
    b=i+p
    if i in (0,1,3,10):
        hide=int(475*ease(p*1.8)) if i==10 else 0
        for k in (0,1):
            yy=153+k*546
            a=landscape(k,t,535,6+round(22*sin(.79*t)),0,hide)
            im.paste(a,(0,yy))
            tag(im,134,yy+81,'AB'[k],ice)
            if i==3:
                x=round(500+32*sin(.52*t))
                y=yy+round(535*.52+6+round(22*sin(.79*t)))
                r=int(194-42*ease(p))
                for j in range(4):
                    d.arc((x-r,y-r,x+r,y+r),j*90+30*t,j*90+30*t+37,fill=(255,255,255,212),width=5)
        if i==1:
            d.rounded_rectangle((110,1264,900,1273),4,fill='#40506a')
            d.rounded_rectangle((110,1264,119+int(781*(1-p)),1273),4,fill=mint)
    elif i==2:
        a=planet().rotate(11-19*p,Image.Resampling.BILINEAR)
        z=round(763+282*ease(p))
        a=a.resize((z,z),Image.Resampling.BILINEAR)
        im.paste(a,(500-z//2,803-z//2),a)
        label(im,508,252,'THE RED PLANET',61,'#ffad87',831,True)
    elif i in (4,5,9):
        n=p if i==4 else p+1 if i==5 else 1.3*p
        a=landscape(1,t,1050,-35+int(46*n),int(69*sin(.6*t)))
        im.paste(a,(0,168))
        tag(im,262,270,'B  /  MARS',mint)
        if i==5:
            for j,(u,v,z,a) in enumerate(stars[:69]):
                x=int((u*1320-112*t)%1320-96)
                y=int(388+v*786+45*sin(t+z*8))
                r=int((5+z*20)*ease(p*2))
                if r:ball(im,x,y,r,AMBER,.27+.54*z)
            r=int(220*ease((p-.40)*1.68))+4
            if r>20:
                g=grain().resize((2*r,2*r),Image.Resampling.BILINEAR)
                im.paste(g,(494-r,773-r),g)
        if i==9:
            x=round(500+32*sin(.52*t)+int(69*sin(.6*t)))
            y=168+round(1050*.52-35+int(46*n))
            ring=146+int(15*sin(t*4))
            d.arc((x-ring,y-ring,x+ring,y+ring),0,360*ease(p*3),fill=(208,248,255,203),width=4)
    else:
        label(im,506,254,'SUNLIGHT  ×  DUST',55,ice,845,True)
        diagram(im,t,i,p)
    return im
