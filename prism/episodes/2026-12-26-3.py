"""Winter sky in three inks. Straight incoming rays, thin refracting screen and a small receiver."""
from math import pi,tau,sin,cos,sqrt,hypot
from PIL import Image,ImageDraw
from art import ease,clamp,label
from styles import screen
from studio import view,metal,rod,ball,disc
engine='v2'
style='print'
lane='space'
subject='Atmospheric optics and spotting Sirius in the winter sky'
angle='seasonal'
signal_url='https://science.nasa.gov/solar-system/skywatching/skywatching-tips/whats-up-december-2026-skywatching-tips-from-nasa/'
signal_date='2026-12-01'
visual_hook='A brilliant star swells and shrinks above a sweeping lighthouse beam. Which light is actually changing on its way to us?'
hypothesis='An immediate moving sky puzzle followed by proof at the light collector will hold attention through a winter sky challenge.'
condition='Keep the incoming starlight and the opening fixed. Compare a still uniform layer with a moving uneven layer.'
consequence='Trace the belt of Orion to Sirius and recognise that its apparent changes in colour can come from our air.'
techniques=['coastal parallax push','match cut into a beam','macro orbit around the receiving aperture','matched replay','sky chart pullback']
query='Why do stars twinkle'
title='Why Do Stars Twinkle?'
alternatives=['What Makes That Star Flicker?', 'How Can Sirius Flash Red and Blue?']
description=('Why do stars twinkle? Moving pockets of air bend starlight, changing how much reaches your eye. Find Sirius below Orion’s Belt on a clear UK winter night and look for hints of colour. '
             'Original print art and 3D models with synthetic narration. Bends, colours and twinkling are exaggerated and slowed. The sky map is a guide, not to scale. #Sirius #Stargazing')
tags=['why stars flicker','Sirius flashing colours','atmospheric scintillation','how to find Sirius']
sources=['https://news.wisc.edu/curiosities-why-do-stars-appear-to-twinkle-in-the-night-sky/',
'https://math.ucr.edu/home/baez/physics/General/twinkle.html',
'https://chandra.cfa.harvard.edu/resources/faq/astrophysics/astrophysics-27.html',
'https://www.rmg.co.uk/stories/space-astronomy/what-was-bright-object-i-saw-sky-last-night',
'https://cranbornechase.org.uk/the-skies-of-the-hunter/',signal_url]
beats=[
 ('Why do stars twinkle?', ['Why do stars','twinkle?'],2.1),
 ('Moving air bends their light unevenly.', ['Moving air bends','starlight unevenly.'],3.05),
 ('So your eye gets more light, then less.', ['Your eye gets more','light, then less.'],3.1),
 ('Even the colour can change!', ['Even the colour','can change!'],2.5),
 ('Air bends different colours by different amounts.', ['Different colours','bend differently.'],3.15),
 ('One colour can reach you more than another.', ['More of one colour','can reach you.'],3.1),
 ('This little opening stands for your pupil.', ['This opening models','your pupil.'],3.1),
 ('Some rays slip right past it.', ['Some light misses.'],2.5),
 ('What if the air were still and even?', ['Try still, even air.'],3.3),
 ('Same light coming in. Steady light getting through.', ['Steady in.','Steady out.'],3.1),
 ('Now stir in warmer and cooler pockets.', ['Add moving pockets','of warmer and cooler air.'],3.05),
 ('More light gets through. Then less!', ['More, then less.','That’s the twinkle.'],2.9),
 ('Look low. You’re peering through more air.', ['Towards the horizon','Light crosses more air.'],3.15),
 ('That can make the colours easier to spot.', ['Colour changes can','stand out down low.'],3.05),
 ('Try this on a clear winter night in Britain.', ['UK winter sky','Find Orion.'],3.15),
 ('Find three stars in a row. Orion’s belt!', ['Orion’s Belt','Three stars in a row.'],3.1),
 ('Follow that line down and left to Sirius.', ['Down and left','to Sirius.'],3.1),
 ('See red or blue? That can be our air bending light!', ['Red or blue?','Air can bend the light!'],4.05)]
stages=['hook','clue','clue','reveal']+['why']*13+['takeaway']
views=['studio' if i in (2,6,7) else 'style' for i in range(18)]
shots=['Push over breakers towards a pulsing star','Slice through flowing air','Orbit the gold aperture','Star changes tint over lantern','Magnify the split beam','Track amber through a moving layer','Tilt towards the pupil model','Skim the rim as rays spread','Smooth the air','Hold an even beam','Restore the moving layer','Compare rays inside the opening','Sweep a sight line to the horizon','Low star over headland','Pull back to winter chart','Isolate the belt','Extend a dashed guide to Sirius','Close on its changing colour']
cues={0:'air',3:'spark',6:'turn',10:'pulse',15:'tick',17:'spark'}
ink='#1b1734'
wine='#4e2453'
blue='#204785'
sea='#008b9a'
aqua='#77f4dd'
paper='#ffedc2'
sun='#ffbb39'
red='#ff5938'
cyan='#66cfff'
def oval(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),c)
def tint(c1,c2,q):
    return tuple(round(a+(b-a)*q) for a,b in zip(c1,c2))
def field():
    im=Image.new('RGB',(1080,1920),ink)
    d=ImageDraw.Draw(im)
    for y in range(1330):
        d.line((0,y,1080,y),tint((18,16,50),(49,64,129),y/1330))
    for y in range(0,1320,18):
        for x in range((y//18)%2*9,1080,18):
            oval(d,x,y,1+2*y/1320,'#161b44')
    return im
base=field()
def flare(d,x,y,r,c,twist=0):
    for j in range(28):
        a=j*tau/28
        z=r*(1.08+.07*sin(j*7))
        oval(d,x+z*cos(a),y+z*sin(a),r*.017,c)
    for rot,size,col in [(pi/4,.68,c),(0,1,c),(0,.67,paper)]:
        pts=[]
        for j in range(8):
            a=twist+rot+j*pi/4
            z=r*size*(.19 if j%2 else 1)
            pts.append((x+z*cos(a),y+z*sin(a)))
        d.polygon(pts,col)
    oval(d,x,y,r*.112,'#ffffff')
def light(q):
    return tint((255,93,58),(76,205,255),.5+.5*cos(q*9))
def tw(q):
    return .72+.21*sin(8*q)+.06*sin(13*q+.8)
def coast(i,p):
    im=base.copy()
    d=ImageDraw.Draw(im)
    for j in range(95):
        x=(j*163+23*p)%1080
        y=244+(j*89)%702
        if hypot(x-405,y-545)>267:oval(d,x,y,1+j%4,paper)
    for j in range(3):
        x=-68+j*442+48*p*(j+1)
        y=890-j*54
        d.polygon([(x-280,y),(x+25,y-10),(x+120,y-39),(x+302,y),(x-280,y+14)],wine)
    if i in (0,3,13,17):
        x,y=(382-33*p,526-36*p) if i!=13 else (337+28*p,738-32*p)
        r=(238+34*p if i==0 else 213 if i==13 else 277)*tw(1.43*p+.22*i)
        flare(d,x,y,r,sun if i==0 else light(p+i*.1),.15*sin(5*p))
    d.rectangle((0,1015,1080,1920),sea)
    for j in range(8):
        y=1020+j*38
        x=-200+(72+14*j)*p
        pts=[(x+k*8,y+13*sin(k*.39+j)) for k in range(175)]
        d.polygon(pts+[(1240,y+120),(-250,y+120)],blue if j%2 else ink)
        d.line(pts,fill=aqua if j%2 else sea,width=6)
    for j in range(12):
        x=180+41*(j%5)+51*sin(8*p+j)
        d.line((x,1037+15*j,x+94,1037+15*j),sun,6)
    x=782-74*p
    y=1052
    s=.93+.17*p
    def poly(pts,c):
        screen(im,[(x+a*s,y+b*s) for a,b in pts],c,6)
    if i not in (14,15,16):
        beam=ImageDraw.Draw(im,'RGBA')
        y0=y-323*s
        by=y0+117+80*sin(5*p)
        if i!=13:beam.polygon([(x,y0-18),(0,by-60),(0,by+70),(x,y0+20)],(255,190,59,84))
        poly([(-88,0),(-49,-270),(49,-270),(88,0)],paper)
        for j in range(2):
            top=-237+112*j
            w=88+top*.144
            poly([(-w,top),(w,top),(w+7,top+49),(-w-7,top+49)],red)
        poly([(-68,-275),(-68,-294),(68,-294),(68,-275)],sea)
        poly([(-46,-294),(-46,-353),(46,-353),(46,-294)],sun)
        poly([(-64,-354),(0,-411),(64,-354)],red)
        oval(d,x,y0,18,paper)
        d.rectangle((x-19,y-56,x+19,y),ink)
    d.polygon([(440,1195),(588,1077),(653,1038),(872,1031),(1000,952),(1080,962),(1080,1230)],ink)
    if i in (14,15,16):
        # Stylised UK southern view: Betelgeuse at upper left, Rigel at lower right.
        focus=ease(p) if i==14 else 1
        def xy(x,y):return (507+(x-507)*(1.16-.16*focus),580+(y-580)*(1.16-.16*focus))
        for x0,y0,r,c in [(465,318,32,red),(798,374,23,paper),(491,731,23,paper),(813,807,33,cyan),(650,288,13,paper),(614,682,13,paper),(603,723,11,paper)]:
            flare(d,*xy(x0,y0),r,c)
        for j in range(3):
            xx,yy=xy(573+j*69,590-j*52)
            flare(d,xx,yy,26+17*sin(pi*clamp(p*3-j)) if i==15 else 25,paper)
            if i==15 and p*3>=j: d.ellipse((xx-40,yy-40,xx+40,yy+40),outline=sun,width=4)
        xx,yy=xy(218,858)
        flare(d,xx,yy,(50+50*(i==16)*ease(p))*tw(p),light(p))
        if i==16:
            for j in range(round(10*ease(1.5*p))):
                d.line((540-j*25,615+j*18.9,525-j*25,626+j*18.9),sun,8)
            if p>.45:label(im,220,962,'SIRIUS',46,paper)
        label(im,247,287,'SKY GUIDE',37,aqua)
    return im
def spread(i,p):
    if i in (8,9):return 1.
    if i in (7,11):return .49+1.03*ease(p)
    if i==10:return 1-.51*ease(p)*sin(2*pi*p+pi/2)
    if i==2:return .49+1.03*ease(p)
    return 1+.52*sin(p*8+.4)
def path(x,k):
    return [(x,0),(x,.44),(x*k,1)]
def lens(i,p):
    parts=[]
    metalwork=metal((249,163,36),.78,.1)
    gleam=metal((255,196,53),.18,.76)
    ice=metal((70,239,250),.28,.7)
    iris=metal((30,137,157),.32,.28)
    parts.append(disc((0,-1.53,0),(0,1,0),1.66,.10,iris,.66))
    parts.append(disc((0,-1.46,0),(0,1,0),.76,.04,metalwork,.66))
    k=spread(i,p)
    for j in range(-3,4):
        x=j*.28
        line=[(u,1.94-3.345*v,0) for u,v in path(x,k)]
        for a,b in zip(line,line[1:]):parts.append(rod(a,b,.019,gleam))
        parts.append(ball(line[1],.045,ice))
        q=.974*((p*2+.09*j)%1)
        u=x*(1+(k-1)*max(0,(q-.44)/.56))
        parts.append(ball((u,1.94-3.345*q,0),.067,gleam))
    if i==6:return view(parts,target=(0,-.87,0),yaw=-.65+.8*p,pitch=.86-.29*p,distance=9,scale=202+34*p)
    return view(parts,yaw=.52-.76*p,pitch=.23+.24*p,distance=10,scale=191+17*p,warm=True)
def flow(i,p):
    im=base.copy()
    d=ImageDraw.Draw(im)
    k=spread(i,p)
    if i==4:
        label(im,505,301,'COLOUR MODEL',40,paper)
        for j in range(4):
            y=596+j*48
            pts=[(x,y+24*sin(x*.01+p*6+j*.5)) for x in range(0,1081,12)]
            d.polygon(pts+[(1080,y+100),(0,y+100)],[blue,sea,blue,wine][j])
        for j,c in enumerate([red,sun,aqua,cyan]):
            a=(360,388)
            b=(400,646)
            end=(517+j*98+32*sin(p*5),1100)
            d.line((a,b,end),c,13)
            q=p*1.92%1
            oval(d,b[0]+q*(end[0]-b[0]),646+q*454,17,c)
        d.line((a,b),paper,18)
        flare(d,*a,69,paper)
        return im
    label(im,505,297,('MOVING AIR' if i==1 else 'EVEN AIR' if i in (8,9) else 'SLOW MOTION MODEL'),41,paper)
    for j in range(4):
        y=570+j*51
        shift=0 if i in (8,9) else 22
        pts=[(x,y+shift*sin(.012*x+6*p+j*.8)) for x in range(0,1082,9)]
        d.polygon(pts+[(1080,y+94),(0,y+94)],[blue,sea,blue,wine][j] if shift else blue)
        d.line(pts,aqua if j%2==0 else red,5)
    if i in (1,10):
        for j in range(14):
            x=(83*j+216*p*(1-2*(j%2)))%1080
            y=609+(j%3)*54+19*sin(.012*x+6*p)
            oval(d,x,y,8,red if j%2 else aqua)
    # The receiver opening subtends 0.66 units on either side of centre.
    for j in range(-3,4):
        x=j*.28
        pts=[(505+271*u,385+718*v) for u,v in path(x,k)]
        d.line(pts,ink,17)
        d.line(pts,sun,10)
        for n in range(3):
            q=(n/3+p*1.31+j*.017)%1
            xx=505+271*x*(1+(k-1)*max(0,(q-.44)/.56))
            oval(d,xx,385+718*q,15,paper)
        if abs(x*k)<.66:
            d.line((pts[-1],(pts[-1][0],1162)),paper,9)
    for j in (-1,1):
        x=505+j*271*.66
        z=x+211*j
        d.rounded_rectangle((min(x,z),1104,max(x,z),1146),12,fill=sea,outline=aqua,width=5)
        d.line((x,1104,x,1146),sun,9)
    if i in (9,11):
        count=sum(abs(j*.28*k)<.66 for j in range(-3,4))
        for j in range(7):
            x=505+(j-3)*39
            oval(d,x,1203,12,sun if j<count else blue)
    return im
def length(a):
    return sqrt(484**2-(345*sin(a))**2)-345*cos(a)
def low(p):
    im=base.copy()
    d=ImageDraw.Draw(im)
    x,y=265,1165
    for r,c in [(484,blue),(447,'#15618b'),(404,sea),(345,ink)]:
        oval(d,x,y,r,c)
    a=ease(p)*1.455
    for a0,c in [(0,paper),(a,sun)]:
        sx,sy=sin(a0),-cos(a0)
        l=length(a0)
        d.line(((265,820),(265+538*sx,820+538*sy)),c,5)
        d.line(((265,820),(265+l*sx,820+l*sy)),c,17)
        flare(d,265+538*sx,820+538*sy,51,c)
    oval(d,265,820,19,paper)
    label(im,496,966,'EARTH',43,paper)
    d.rounded_rectangle((101,733,205,798),14,fill=ink)
    label(im,153,765,'AIR',43,paper)
    return im
def scene(t,i,p,length):
    if views[i]=='studio':return lens(i,p)
    if i==12:return low(p)
    if i in (0,3,13,14,15,16,17):return coast(i,p)
    return flow(i,p)
def verify():
    assert len(beats)==len(views)==len(stages)==len(shots)
    for j in range(-3,4):
        x=.28*j
        assert all(abs(u-x)<1e-9 for u,v in path(x,1))
    for n in range(101):
        p=n/100
        a=ease(p)*1.455
        l=length(a)
        assert 139-1e-6<=l<340
        assert 517+32*sin(p*5)-400 > 454*40/258
        assert 265+538*sin(a)-59>205
        assert abs(hypot(l*sin(a),345+l*cos(a))-484)<1.e-7
        for i in (1,2,5,6,7,8,9,10,11):
            k=spread(i,p)
            assert .47<k<1.53 and k*.84<1.66
            assert path(.84,k)[-1][0]==.84*k
            if i in (2,6,7):
                m=lens(i,p)
                assert len(m.parts)==30 and m.camera[5]>=9
    assert all(345<hypot(x-265,y-1165)<484 for x in (101,205) for y in (733,798))
    count=lambda i,p:sum(abs(j*.28*spread(i,p))<.66 for j in range(-3,4))
    assert count(11,0)==7 and count(11,1)==3 and count(9,0)==count(9,1)==5
    assert abs((858-590)/(573-218)-52/69)<.005
