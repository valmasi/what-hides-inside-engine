"""Fold-out winter skyline and a phone, with a simplified model of highlight clipping."""
from math import sin,cos,tau,pi
from PIL import Image,ImageDraw
from art import label,clamp,ease
from styles import sheet,cut
from studio import view,metal,brick,disc

engine='v2'
style='paper'
lane='space'
angle='timely'
signal_url='https://www.metoffice.gov.uk/blog/2026/cold-moon-2026-will-you-see-the-biggest-supermoon-of-the-year'
signal_date='2026-12-24'
subject='Phone cameras and the full Moon • exposure and lost detail'
visual_hook='A moving phone wipes the patterns off a detailed Moon while the rooftops stay bright.'
condition='Same enlarged view and focus. Lower only the camera exposure before capture.'
consequence='Preview a darker exposure to keep lunar markings, accepting that roofs may turn to silhouettes.'
techniques=['moving paper mask','macro lens push-in','matched exposure replay','foreground parallax']
hypothesis='A moving choice between blank and textured Moons plus early visual proof will keep viewers watching through the explanation.'
title='Why Do Moon Photos Turn White?'
alternatives=['How Can I Photograph the Moon on My Phone?', 'Why Does a Darker Shot Show More of the Moon?']
query='Why do Moon photos turn white'
description=('Why do Moon photos turn white? Too much exposure can erase the contrast between bright and dark lunar patches. Try lowering exposure before you shoot. '
             'Original paper animation and 3D models with synthetic narration. Enlarged Moon, simplified camera controls and pixel model. #MoonPhotography #PhonePhotography')
tags=['moon looks like a white blob','how to photograph the moon','phone camera exposure','overexposed moon']
sources=['https://science.nasa.gov/moon/photography-guide/',
         'https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/how-to-photograph-the-moon',
         'https://science.nasa.gov/solar-system/moon/how-to-photograph-the-moon/',
         'https://helpx.adobe.com/camera-raw/desktop/using/make-color-tonal-adjustments-camera.html',
         'https://support.apple.com/en-gb/guide/iphone/iph3dc593597/27/ios/27']
beats=[
 ('Why do Moon photos turn white?', ['Why do Moon photos','turn white?'],2.45),
 ('Too much exposure washes out detail.', ['Too much exposure','washes out detail.'],2.95),
 ('The camera faces a dark sky.', ['A camera facing','a dark sky.'],2.7),
 ('But the Moon is in sunlight!', ['The Moon reflects','sunlight!'],2.95),
 ('Brighten those rooftops. Watch the Moon.', ['Brighten the roofs.','Watch the Moon.'],2.95),
 ('Even the dark patches disappear.', ['Even the dark patches','disappear.'],2.8),
 ('Look closer. Each tiny square is a pixel.', ['Each little square','is a pixel.'],3.35),
 ('Pick two. One light, one dark.', ['Two pixels.','Two shades.'],3.0),
 ('White is the brightest each can go.', ['White is the limit','for each pixel.'],3.0),
 ('If both hit white, the difference vanishes.', ['Both hit white.','No contrast left.'],3.35),
 ('Same shot. This time, lower the exposure.', ['Same shot.','Lower exposure.'],3.15),
 ('Now those shades stay apart.', ['Two shades again.','Detail returns.'],2.7),
 ('The catch? Those roofs can go dark.', ['The trade-off?','Darker rooftops.'],3.0),
 ('Try this before you take the photo.', ['Before you shoot…'],2.8),
 ('On many phones, tap the Moon to focus.', ['Tap the Moon to focus','on supported phones.'],3.25),
 ('Find the exposure control. Slide it down.', ['Lower exposure','in the camera.'],3.35),
 ('Watch for grey patches on the Moon.', ['Look for grey patches','in the preview.'],2.95),
 ('Now shoot! Dark rooftops can frame a Moon full of detail.', ['Dark roofs can frame','a detailed Moon.'],4.4)]
stages=['hook','clue','clue','reveal']+['why']*13+['takeaway']
shots=['Phone masks the Moon','Exposure control wipes out markings','Dolly into a handset camera',
       'Sunlight returns from the Moon','Town lights rise with exposure','Macro on disappearing lunar plains',
       'Orbit a raised pixel mosaic','Lift a pair from the grid','Light tile reaches white first',
       'Darker tile catches up','Replay with exposure reduced','Reassemble the mosaic','Match bright and dim rooftops',
       'Circle shutter on the phone','Focus corners converge','Drag the exposure marker down',
       'Inspect the markings','Tap the shutter and lift out the finished print']
views=['studio' if i in (2,6,11) else 'style' for i in range(18)]
cues={2:'air',3:'spark',7:'tick',10:'turn',17:'tick'}
ink='#191733'
sky='#193160'
gold='#ffcb52'
aqua='#79f1e4'
red='#f05c44'
paper='#fff2cf'
def dot(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),c)
def val(v,k):
    return min(255,round(v*k))
def tone(v,k):
    a=val(v,k)
    return (a,a,a)
def lit(rgb,k):
    return tuple(val(a,k) for a in rgb)
def luna(im,x,y,r,k):
    d=ImageDraw.Draw(im)
    dot(d,x+3,y+9,r,ink)
    dot(d,x,y,r,tone(220,k))
    # Invented markings to demonstrate tonal contrast, not lunar cartography.
    for xx,yy,a,b in [(-.35,-.26,.39,109),(-.46,.08,.31,109),(-.25,.24,.21,109),
                      (.18,-.25,.19,129),(.43,-.34,.22,109),(.6,-.06,.14,129),
                      (.27,.06,.12,129),(-.1,-.57,.13,109),(-.61,.44,.09,160)]:
        dot(d,x+r*xx,y+r*yy,r*a,tone(b,k))
    for j in range(27):
        ang=j*2.4
        u=.83*r*(j/27)**.5
        xx=x+cos(ang)*u
        yy=y+sin(ang)*u
        q=r*(.023+.04*(j%5)/5)
        dot(d,xx,yy,q,tone(166,k))
        dot(d,xx+q*.33,yy+q*.38,q*.74,tone(208,k))
    for j in range(11):
        a=j*tau/11
        u=r*(.13+.21*sin(3*j)**2)
        d.line((x-.11*r,y+.55*r,x-.11*r+cos(a)*u,y+.55*r+sin(a)*u),tone(231,k),max(1,int(r*.009)))
    dot(d,x-.11*r,y+.55*r,r*.061,tone(245,k))
def star(d,x,y,r,c):
    d.polygon([(x+cos(i*pi/4)*(r if i%2==0 else r*.27),y+sin(i*pi/4)*(r if i%2==0 else r*.27)) for i in range(8)],c)
def theatre():
    b=sheet(style)
    cut(b,[(54,230),(957,216),(981,1229),(43,1242)],ink,12)
    d=ImageDraw.Draw(b)
    d.rounded_rectangle((68,245,946,1212),34,fill=sky)
    for j in range(47):
        star(d,98+j*157%810,272+j*97%719,4+j%11,['#8bb9da',paper,gold][j%3])
    return b
back=theatre()
def roofs(im,k,u,drop=0):
    d=ImageDraw.Draw(im)
    for row in range(2):
        for j in range(10):
            x=66+125*j-round(48*u*(row+1))-62
            y=round(937+65*sin(j*3.8)+row*137+drop)
            if x<61 or x+120>951:continue
            c=lit([(19,34,49),(13,14,26)][row],k)
            d.rectangle((x,y,x+118,1212),fill=c)
            d.rectangle((x+78,y-64,x+95,y),fill=c)
            d.polygon([(x-6,y),(x+55,y-74),(x+123,y)],c)
            d.line([(x-6,y),(x+55,y-74),(x+123,y)],lit((58,71,81),k),7)
            for m in range(3):
                for n in range(2):
                    if (j+m+n)%3:
                        l=x+13+33*m
                        z=y+22+48*n
                        d.rectangle((l,z,l+19,z+28),lit((94,62,28),k))
                        d.line((l+9,z,l+9,z+28),c,3)
def slider(d,x,y,k):
    yy=y+123-246*clamp((k-.86)/1.75)
    d.line((x,y-140,x,y+140),paper,6)
    dot(d,x,yy,34,ink)
    dot(d,x,yy,17,gold)
    for j in range(8):
        a=j*tau/8
        d.line((x+22*cos(a),yy+22*sin(a),x+29*cos(a),yy+29*sin(a)),gold,4)
def phone(im,cx,k,u,focus=0,adjust=False):
    d=ImageDraw.Draw(im)
    x=round(cx)
    box=(x-269,280,x+269,1193)
    mask=Image.new('L',(538,913))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,537,912),54,fill=255)
    plate=back.copy()
    ImageDraw.Draw(plate).rectangle((946,257,1079,1193),fill=sky)
    luna(plate,500,654,173,k)
    roofs(plate,k,u)
    im.paste(plate.crop(box),(x-269,280),mask)
    d.rounded_rectangle((x-293,255,x+293,1220),72,outline=ink,width=30)
    d.rounded_rectangle((x-291,257,x+291,1218),70,outline='#e17042',width=9)
    d.rounded_rectangle((x-69,291,x+69,318),13,fill=ink)
    dot(d,x,1118,56,ink)
    dot(d,x,1118,48,paper)
    dot(d,x,1118,40,ink)
    dot(d,x,1118,34,paper)
    if focus:
        r=187+41*(1-ease(focus*2))
        for a in (-1,1):
            for b in (-1,1):
                xx,yy=500+r*a,654+r*b
                d.line([(xx-42*a,yy),(xx,yy),(xx,yy-42*b)],gold,8)
    if adjust:slider(d,727,654,k)
def moonshot(im,k,u):
    luna(im,500,623,218,k)
    roofs(im,k,u)
def native(i,p):
    navy=metal((26,44,68),.43,.18)
    steel=metal((255,137,52),.55,.14)
    glass=metal((29,126,162),.68,.2)
    if i==2:
        parts=[brick((0,0,0),(2.14,3.76,.23),steel),brick((0,0,.136),(2.06,3.68,.042),navy),
               brick((-.27,1.02,.20),(1.38,1.36,.086),steel)]
        for x,y in [(-.58,1.34),(-.58,.71),(.057,1.02)]:
            for z,r,h,c in [(.29,.304,.094,navy),(.35,.235,.026,glass),(.373,.12,.02,navy)]:
                parts.append(disc((x,y,z),(0,0,1),r,h,c))
        parts.append(disc((.054,1.47,.254),(0,0,1),.094,.022,metal((255,242,184),.3,.66)))
        u=ease(p)
        return view(parts,target=(-.58*u,1.34*u,.38*u),yaw=.66-.78*p,pitch=.18-.23*p,scale=202+472*u)
    parts=[]
    for j in range(9):
        for m in range(9):
            a,b=j-4,m-4
            if a*a+b*b>18:continue
            shade=109 if (a+1)**2+(b-1)**2<5 or (a-2)**2+(b-2)**2<2 else 220
            x,y=.394*a,.394*b
            z=.09*sin(j+p*5+m)*sin(pi*p) if i==6 else .37*(1-ease(p))*cos(m+j)
            if i==6 and b==0 and a in (0,1):z=.88*ease(p)
            k=1 if i==6 else 2.62-1.62*ease(p*1.6)
            parts.append(brick((x,y,z),(.374,.374,.18),metal(tone(shade,k),.025,.40)))
    return view(parts,yaw=(.73-.95*p if i==6 else -.55+.64*p),pitch=.23*sin(p*pi),distance=10,scale=184+40*(p if i==6 else 1-p))
def samples(im,i,p):
    d=ImageDraw.Draw(im)
    u=ease(p)
    k=[1,1+.6*u,1.6+1.02*u,2.62-1.62*u][i-7]
    label(im,500,335,['TWO PIXELS','BRIGHTER','TOO BRIGHT','LOWER EXPOSURE'][i-7],49,gold)
    for j,v in enumerate((109,220)):
        x=320+360*j
        y=632+(1-u)*75 if i==7 else 632
        d.rounded_rectangle((x-148,y-148,x+148,y+148),25,fill=ink,outline=aqua,width=7)
        d.rectangle((x-124,y-124,x+124,y+124),tone(v,k))
        d.rounded_rectangle((x-146,886,x+146,951),18,fill=ink)
        d.rounded_rectangle((x-137,895,x-137+round(274*val(v,k)/255),942),12,fill=gold)
        d.line((x+137,867,x+137,971),paper,6)
    if i==7:
        for j in range(3):
            a=180+260*j
            star(d,a,1060,12+10*sin(p*5+j),aqua)
    else:
        d.line((187,1088,809,1088),paper,7)
        dot(d,187+(k-1)*622/1.62,1088,27,red)
        label(im,145,1080,'−',51,paper)
        label(im,852,1080,'+',51,paper)
def scene(t,i,p,length):
    if views[i]=='studio':return native(i,p)
    im=back.copy()
    d=ImageDraw.Draw(im)
    u=ease(p)
    if i==0:
        roofs(im,1,0)
        luna(im,500,654,173,1)
        phone(im,780-280*ease(.08+p*1.36),2.62,0)
    elif i==1:
        k=1+1.62*ease(1.48*p)
        phone(im,500,k,0,adjust=True)
    elif i==3:
        sun=241-12*u
        for j in range(14):
            a=tau*j/14+.25*p
            d.line((sun+107*cos(a),694+107*sin(a),sun+136*cos(a),694+136*sin(a)),gold,12)
        dot(d,sun,694,91,'#ff873b')
        dot(d,sun-7,686,84,gold)
        for j in (-1,0,1):
            y=641+j*47
            x=397+157*((p*1.8+j*.23)%1)
            d.line((x-37,y,x,y),gold,9)
            d.polygon([(x+18,y),(x,y-14),(x,y+14)],gold)
        luna(im,745,694,145+20*u,1)
        # Direction schematic. Reflected light travels back towards an observer.
        x=619-278*((p*1.85)%1)
        y=793+(619-x)*.55
        d.line((x+45,y-25,x,y),aqua,10)
        d.polygon([(x-14,y+9),(x+15,y+14),(x-1,y-16)],aqua)
        label(im,500,344,'SUNLIGHT  →  MOON',47,gold)
        label(im,500,1088,'REFLECTED LIGHT',45,aqua)
    elif i in (4,12):
        k=1+1.62*u if i==4 else 2.62-1.62*u
        moonshot(im,k,0)
        slider(d,821,690,k)
    elif i==5:
        luna(im,502,724,278+107*u,1+1.62*ease(1.48*p))
    elif i in (7,8,9,10):samples(im,i,p)
    elif i in (13,14,15,16):
        k=2.62 if i<15 else 2.62-1.62*u if i==15 else 1
        phone(im,500,k,0,p+.001 if i==14 else 1 if i>14 else 0,i>=15)
        if i==13:
            r=round(75+18*sin(p*9))
            d.arc((500-r,1118-r,500+r,1118+r),-90,-90+356*ease(p*1.35),gold,11)
            for j in (-1,1):
                x=500+j*(188+55*sin(p*5))
                star(d,x,408,28,gold)
        if i==14:
            r=round(28+97*u)
            d.ellipse((500-r,654-r,500+r,654+r),outline=red,width=10)
        if i==16:
            # Follow the contrast boundary with a real magnified crop.
            x=round(435+128*p)
            y=round(619+60*sin(1.4*pi*p))
            r=round(78+56*sin(pi*p))
            q=round(r*.48)
            patch=im.crop((x-q,y-q,x+q,y+q)).resize((2*r,2*r),Image.Resampling.BICUBIC)
            mask=Image.new('L',patch.size)
            ImageDraw.Draw(mask).ellipse((0,0,2*r-1,2*r-1),255)
            d.line((x,y,x+r+46,y+r+46),ink,44)
            d.line((x,y,x+r+46,y+r+46),red,28)
            im.paste(patch,(x-r,y-r),mask)
            d.ellipse((x-r,y-r,x+r,y+r),outline=ink,width=14)
            d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),outline=gold,width=8)
    elif i==17:
        phone(im,500,1,0,1,True)
        if p<.14:
            dot(d,500,1118,31-16*sin(p/.14*pi),red)
        else:
            w=ease((p-.14)*1.23)
            r=round(235+58*w)
            y=round(782-58*w)
            h=round((r-17)*1.59)
            cut(im,[(500-r,y-h-15),(500+r,y-h-15),(500+r,y+h+52),(500-r,y+h+52)],paper,15)
            snap=back.copy()
            luna(snap,500,654,173,1)
            roofs(snap,1,0)
            im.paste(snap.crop((231,325,769,1180)).resize((2*r-34,2*h)),(517-r,y-h))
    return im
def verify():
    assert 50<=sum(b[2] for b in beats)<=57 and len(beats)==len(views)==len(shots)==18
    assert val(109,2.62)==val(220,2.62)==255 and val(109,1)<val(220,1)<255
    assert val(19,1)<val(19,2.62)
    for m in range(101):
        p=m/100
        k=1+1.62*p
        assert val(109,k)<=val(220,k)<=255
        for i in (2,6,11):
            frame=native(i,p)
            assert all(abs(q[3])<1 for q in frame.parts)
            if i!=2:
                coords=[q[1:3] for q in frame.parts]
                assert min(max(abs(x-a),abs(y-b)) for x,y in coords for a,b in coords if (a,b)!=(x,y))>.374
