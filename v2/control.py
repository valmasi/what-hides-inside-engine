"""Control treatment. Original vector section on the production blueprint stock.

Coordinates in the cylinder view are relative to the crank axis, +Y up.
The driveline uses plan view with the nose at the top. Road view faces right.
"""
from math import cos, sin, pi, sqrt, hypot
from PIL import ImageDraw
from styles import sheet
from art import ease

INK, SHADOW, NAVY, STEEL = '#071932', '#123252', '#224d71', '#4789ac'
WHITE, ICE, AQUA, CYAN = '#fbfcf5', '#b5e8ff', '#56fdd8', '#43c8fc'
GOLD, HONEY, RED = '#ffc144', '#ffeb9c', '#ff6652'


class Section:
    """Draw in mechanism units, with clipping to the illustration window."""
    def __init__(self, im, x, y, scale):
        self.d = ImageDraw.Draw(im)
        self.x, self.y, self.s = x, y, scale

    def pt(self, x, y):
        return self.x + self.s*x, self.y - self.s*y

    def bar(self, x, y, u, v, col, size):
        self.d.line([self.pt(x, y), self.pt(u, v)], col, max(1, round(self.s*size)))

    def disk(self, x, y, r, col, edge=None, width=3):
        self.d.ellipse((*self.pt(x-r, y+r), *self.pt(x+r, y-r)), col, edge, width)

    def rect(self, x, y, u, v, col, edge=None, r=0, w=3):
        self.d.rounded_rectangle((*self.pt(min(x,u), max(y,v)), *self.pt(max(x,u), min(y,v))),
                                 int(self.s*r), col, edge, w)

    def poly(self, pts, col, edge=None, w=2):
        self.d.polygon([self.pt(*q) for q in pts], col, edge, w)

    def arrow(self, x, y, u, v, col, size=.14):
        length = hypot(u-x, v-y)
        a, b = (u-x)/length*size, (v-y)/length*size
        self.bar(x, y, u-a, v-b, col, .35*size)
        self.poly([(u,v), (u-a*1.55-b,v-b*1.55+a), (u-a*1.55+b,v-b*1.55-a)], col)


def radial(a, radius):
    return radius*sin(a), radius*cos(a)


def crank(m, a, x, y, h, centered, focus, t):
    # Flywheel web seen behind the crank, with cutouts and a balance weight.
    m.disk(0, 0, 1.01, SHADOW, ICE)
    m.disk(0, 0, .94, NAVY, STEEL)
    for k in range(12):
        b = a + pi*k/6
        m.disk(*radial(b,.67), .128, INK, STEEL, 2)
        m.bar(*radial(b,.88), *radial(b,.98), GOLD if k == 0 else ICE, .04)
    if focus:
        m.disk(0, 0, 1.04, None, GOLD, 6)
        for k in range(48):
            b = a + pi*k/24
            m.bar(*radial(b,1.03), *radial(b,1.105), HONEY, .075)
    if not centered:
        m.disk(0, 0, .72, None, GOLD, 3)
        m.bar(-x*.77, -y*.77, x, y, INK, .47)
        m.bar(-x*.77, -y*.77, x, y, STEEL, .395)
        m.disk(-x*.77, -y*.77, .225, STEEL, ICE)
    m.disk(0, 0, .195, INK, ICE)
    m.disk(0, 0, .108, SHADOW, WHITE)
    m.disk(0, 0, .032, WHITE)
    # Joint centres remain at the two ends of the same 2.2-unit rod.
    m.bar(0,h,x,y,INK,.274)
    m.bar(0,h,x,y,HONEY,.224)
    m.bar(0,h,x,y,'#db7020',.165)
    m.bar(0,h,x,y,GOLD,.106)
    m.disk(x,y,.246, INK, GOLD, 5)
    m.disk(x,y,.172, GOLD, HONEY)
    m.disk(x,y,.098, INK, WHITE)
    m.disk(x,y,.042, WHITE)
    if centered:
        for j in range(2):
            m.disk(0,0,.26+.3*((t*.83+j*.5)%1),None, HONEY, 3)


def cylinder(m, t, phase, h, show_motion):
    stroke = int(phase)
    u = phase-stroke
    top = h+.54
    color = (AQUA,CYAN,GOLD,'#ffb990')[stroke]
    # Port ducts and poppets, timed to the ideal four-stroke cycle.
    for side in (-1,1):
        q = side*.56
        intake = side < 0
        active = stroke == (0 if intake else 3)
        valve = 3.65 - (.31*sin(u*pi) if active else 0)
        m.rect(1.21*side,1.28,side*1.38,3.72,SHADOW,STEEL,.035)
        for k in range(10):
            v = 1.35+k*.236
            m.rect(1.15*side,v,1.52*side,v+.055,STEEL,ICE,.022,1)
        m.rect(.96*side,1.15,1.21*side,3.79,NAVY,ICE,.04)
        for k in range(16):
            v = 1.23+k*.145
            m.bar(1*side,v,1.175*side,v+.105,STEEL,.021)
        m.rect(.24*side,3.65,1.43*side,4.14,SHADOW,STEEL,.065)
        m.rect(q-.16,3.63,q+.16,4.05,INK)
        m.rect(q,3.76,side*2.25,4.05,INK)
        for v in (3.76,4.05):
            m.bar(q+.16*side,v,2.25*side,v,ICE,.03)
        m.bar(q, valve, q, valve+.63, ICE, .065)
        if active:
            for k in range(6):
                j = (t*1.4+k/6)%1
                j = j if intake else 1-j
                x = (2.24-min(j,.8)*1.96)*side
                y = 3.9-.31*max(0,(j-.8)*5)
                m.disk(x,y,.04,color)
        m.rect(q-.2,valve-.02,q+.2,valve+.055,color if active else STEEL,WHITE,.023,2)
    m.rect(-.26,3.65,.26,4.13,SHADOW,ICE,.025)
    m.rect(-.095,3.66,.095,4.24,ICE,WHITE,.025)
    for k in range(4):
        m.bar(-.13,3.88+k*.07,.13,3.88+k*.07,STEEL,.036)
    if stroke == 2 and u < .2:
        m.poly([(-.02,3.69),(-.12,3.57),(-.015,3.59),(-.05,3.48),(.11,3.62),(.016,3.60),(.06,3.69)], WHITE)
    # Gas dots stay inside the shrinking chamber as the piston travels.
    for k in range(68):
        if (stroke == 0 and k>68*u) or (stroke == 3 and k>68*(1-u)):
            continue
        x = .855*sin(k*7.3 + t*.97)
        high = 3.58
        if stroke==3 and abs(x-.56)<.25:
            high = min(high, valve-.06)
        if stroke==0 and abs(x+.56)<.25:
            high = min(high,3.59-.31*sin(u*pi))
        y = top+.038+(high-top-.038)*(.5+.48*cos(k*4.8+t*2.3))
        m.disk(x,y,.023 if stroke!=2 else .032,RED if stroke==2 and k%3==0 else color)
    m.rect(-.935,h-.263,.935,top,'#2777a0',ICE,.065)
    m.rect(-.884,h-.203,.884,top-.08,CYAN,None,.055)
    m.rect(-.655,h-.195,-.454,top-.065,ICE,None,.021)
    m.rect(.49,h-.174,.84,top-.099,'#2475a1',None,.03)
    for k in range(3):
        m.rect(-.94,top-.13-k*.083,.94,top-.086-k*.083,INK,WHITE,.011,1)
    m.disk(0,h,.185,INK,WHITE)
    m.disk(0,h,.095,GOLD,HONEY)
    m.disk(0,h,.04,INK)
    if show_motion and abs(sin(phase*pi))>.15:
        dy = -.315 if stroke in (0,2) else .315
        m.arrow(1.86,h+.14-dy,1.86,h+.14+dy,color,.133)


def mechanism(im,t,i,p,theta):
    z = ease(p)
    centered = i==4
    a = 0 if centered else theta
    x, y = (0,0) if centered else radial(a,.72)
    h = y+sqrt(2.2**2-x*x)
    if i in (2,3,4):
        s = (222+68*z if i==2 else 303-20*z if i==3 else 246-47*z)
        m = Section(im,410,580,s)
    elif i in (6,7,8,9):
        s = 226 + 23*(z if i%2==0 else 1-z)
        m = Section(im,410,4.32*s+40,s)
    elif i==11:
        m = Section(im,410,590,250+28*z)
    else:
        s = {0: 162+9*z, 1: 171+18*z, 5: 190-23*z, 10: 164+4*z}[i]
        m = Section(im,410,745-.67*max(0,s-171),s)
    phase = (a/pi)%4
    if int(phase)==2:
        m.rect(-.94,h+.54,.94,3.65,'#6e2f35')
    crank(m,a,x,y,h,centered,i==11,t)
    cylinder(m,t,phase,h,i!=10)
    if i==0 and p < .34:
        # A split shell exposes the already moving piston.
        shift = ease(p/.34)*2.67+.17
        for side in (-1,1):
            m.rect(shift*side,1.22,(shift+1.4)*side,3.71,NAVY,ICE,.06)
            for k in range(9):
                y0=1.33+k*.264
                m.rect((shift+.1)*side,y0,(shift+1.32)*side,y0+.083,STEEL,ICE,.032,2)
    if i==4:
        m.arrow(.0,1.57,.0,.55,RED,.162)
    if i in (2,3,5):
        for k in range(32):
            b = a-k*.073
            m.disk(*radial(b,.72), .038-.00095*k, HONEY)
    if i==10:
        # Two concentric progress paths, one complete cycle.
        for j in range(2):
            x=1.79
            y=2.92-j*.94
            m.disk(x,y,.348,SHADOW,STEEL)
            progress = min(1,max(0,phase*.5-j))
            if progress>0:
                m.d.arc((*m.pt(x-.348,y+.348),*m.pt(x+.348,y-.348)), -90,-90+360*progress,
                        AQUA if j==0 else GOLD,10)
            for k in range(j+1):
                m.bar(x+(k-.5*j)*.13,y-.095,x+(k-.5*j)*.13,y+.095,WHITE,.052)


def driveline(im,t,i,p,theta):
    """Schematic plan. Shaft stripes mark rotations. Enclosed gears show path only."""
    zoom = ((1.66,1.39),(1.27,1.02),(1.5,1.35),(1.2,1.05))[i-12]
    z = ease(p)
    s = zoom[0]+z*(zoom[1]-zoom[0])
    focus = (290+65*z,405+64*z,678+41*z,596-107*z)[i-12]
    d = ImageDraw.Draw(im)

    def pt(x,y):
        return 410+s*x,470+(y-focus)*s

    def box(x,y,u,v,c,e=None,r=0,w=3):
        x,u = sorted((x,u))
        d.rounded_rectangle((*pt(x,y),*pt(u,v)),int(s*r),c,e,w)

    def line(x,y,u,v,c,w):
        d.line([pt(x,y),pt(u,v)],c,max(1,int(w*s)))

    def bands(y,u,r,c,edge):
        box(-r,y,r,u,c,edge,4)
        for j in range(5):
            a = theta+2*j*pi/5
            if cos(a)>0:
                x = (r-3)*sin(a)
                line(x,y+3,x,u-3,edge,3*cos(a))

    # A quiet chassis silhouette gives each macro shot a common orientation.
    box(-190,40,190,870,SHADOW,STEEL,83)
    for side in (-1,1):
        line(158*side,283,158*side,611,NAVY,16)
        for y in (182,726):
            x = 194*side
            box(x-39,y-92,x+39,y+92,INK,ICE if y==726 else STEEL,15)
            for k in range(13):
                off=(k*15+(-theta/4*91)%15)-90
                if off<80:
                    col = GOLD if y==726 and i==15 else STEEL
                    line(x-31,y+off,x,y+off+7,col,3)
                    line(x+31,y+off,x,y+off+7,col,3)
    box(-103,75,103,237,NAVY,ICE,16)
    for side in (-1,1):
        for k in range(5):
            box(36*side,98+k*24,112*side,113+k*24,STEEL,ICE,5,1)
    bands(88,239,25,STEEL,ICE)
    # Flywheel and clutch are engaged. All input shaft markings track theta.
    bands(231,256,100, '#996235', GOLD)
    bands(256,273,83, '#28879a', AQUA)
    bands(273,287,86, '#996235', GOLD)
    bands(287,326,21,STEEL,ICE)
    box(-74,319,74,456,NAVY,ICE,21)
    box(-61,335,61,438,SHADOW,STEEL,14)
    bands(308,464,21,'#a56228',GOLD)
    bands(350,422,34,'#9b5e21',HONEY)
    for y in (355,408):
        box(-42,y,42,y+8,STEEL,ICE,3)
    bands(464,668,16, '#1e789f', AQUA)
    for y in (470,646):
        box(-25,y,25,y+20,NAVY,ICE,8)
    for side in (-1,1):
        box(54*side,711,157*side,741,'#a56327',HONEY,4)
        for j in range(5):
            a = theta/4 + 2*j*pi/5
            if cos(a)>0:
                y = 726-12*sin(a)
                line(60*side,y,151*side,y,GOLD,3*cos(a))
    box(-78,664,78,796,NAVY,ICE,44)
    box(-62,677,62,777,INK,STEEL,34)
    # Highlight the route through the housing, without fictitious gear teeth.
    line(0,663,0,726,AQUA,10)
    for side in (-1,1):
        line(0,726,side*77,726,GOLD,10)
        line(side*39,713,side*53,726,GOLD,6)
        line(side*39,739,side*53,726,GOLD,6)
    d.ellipse((*pt(-17,709),*pt(17,743)),GOLD,HONEY,3)
    y0,y1,r = [(231,287,105),(312,608,81),(649,806,86),(626,825,239)][i-12]
    for side in (-1,1):
        a = (r+13+4*sin(5*t))*side
        for y,b in ((y0-7,16),(y1+7,-16)):
            line(a,y,a,y+b,WHITE,3)
            line(a,y,a-side*13,y,WHITE,3)
    for k in range(4):
        y = (t*172+113*k)%452+275
        line(0,y-16,0,y,WHITE,4)
        if y>693:
            for side in (-1,1):
                x = side*(y-693)*4
                line(x,726,x+side*10,726,WHITE,5)


def wheel(d,x,y,r,a):
    def disc(rr,c,e=None,n=2):
        d.ellipse((x-rr,y-rr,x+rr,y+rr),c,e,n)

    def at(b,k):
        return x+k*r*sin(b),y-k*r*cos(b)

    disc(r,INK,ICE,3)
    disc(.91*r,SHADOW,STEEL)
    disc(.71*r,INK,WHITE,4)
    disc(.58*r,NAVY,STEEL)
    for j in range(36):
        b = a+j*pi/18
        d.line([at(b,.925),at(b,.99)],GOLD if j==0 else STEEL, max(2,int(.053*r)))
    for j in range(6):
        b = a+j*pi/3
        d.polygon([at(b-.30,.15),at(b-.12,.63),at(b+.15,.63),at(b+.30,.15)],
                  GOLD if j==0 else ICE)
    disc(.23*r,INK,WHITE,3)
    disc(.119*r,GOLD)


def rolling(im,t,i,p,a):
    d = ImageDraw.Draw(im)
    close = i==16
    r = 228 if close else 77
    x,y = (410,438) if close else (208,621)
    ground=y+r
    # Road motion follows r × angle, so the contact patch does not skate.
    d.rectangle((0,ground,820,ground+109),SHADOW)
    for j in range(-2,15):
        u = (j*1.6-(a%1.6))*r
        d.line((u,ground+64,u+r*.98,ground+64),STEEL,8)
    d.line((0,ground,820,ground),ICE,5)
    if close:
        wheel(d,x,y,r,a)
        m = Section(im,410,ground,1)
        m.arrow(83,-52,-(214+28*sin(5*t)),-52,GOLD,26)
        return
    for k in range(13):
        u = (k*90-a*r*.25)%1160-160
        h = 188+138*sin(k*23.6)
        d.rectangle((u,ground-h,u+69,ground-3),NAVY)
        for v in range(1,int(h//45)):
            d.line((u+9,ground-v*39,u+53,ground-v*39),STEEL,5)
    # A tracking shot of the same rear-driven layout.
    body=[(46,590),(54,509),(162,494),(292,397),(463,397),(583,487),
          (714,508),(780,554),(784,614),(733,639),(87,638)]
    d.polygon(body,CYAN,ICE,5)
    d.polygon([(89,533),(163,504),(579,503),(736,541),(614,526)],ICE)
    d.polygon([(184,490),(303,412),(450,412),(550,490)],INK,WHITE,3)
    d.polygon([(218,479),(307,421),(359,421),(359,479)],NAVY)
    d.polygon([(378,479),(378,421),(443,421),(524,479)],STEEL)
    d.line((367,515,367,618,526,618,560,510),NAVY,4)
    d.rounded_rectangle((390,534,437,544),4,INK)
    d.polygon([(698,531),(737,535),(768,559),(705,553)],HONEY,WHITE,3)
    d.rounded_rectangle((54,530,109,559),9,RED,WHITE,2)
    d.line((75,622,751,622),INK,14)
    for xx in (x,624):
        d.pieslice((xx-r-12,y-r-12,xx+r+12,y+r+12),180,360,SHADOW,ICE,4)
        wheel(d,xx,y,r,a)
    m = Section(im,410,ground,1)
    m.arrow(-261,21,175+110*ease(p),21,AQUA,22)


def frame(t,i,p,theta):
    """Production-style RGB plate only. Titles, audio and captions are shared."""
    im = sheet('blueprint')
    bounds = (90,260,910,1200)
    crop = im.crop(bounds)
    if i < 12:
        mechanism(crop,t,i,p,theta)
    elif i < 16:
        driveline(crop,t,i,p,theta)
    else:
        rolling(crop,t,i,p,theta/4)
    im.paste(crop,bounds)
    return im
