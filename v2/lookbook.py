"""Short visual experiments for the same power stroke. Deliberately silent."""
from play import *
from block3d import Renderer,box,stage
from math import sin,cos,sqrt,pi

def blocks(p,a):
    x=.72*sin(a)
    y=.72*cos(a)
    h=y+sqrt(2.2**2-x*x)
    tin=(176,211,240)
    coal=(32,53,87)
    yellow=(255,178,33)
    flame=(255,78,34)
    parts=[]
    def cub(x,y,z,sx,sy,sz,col,r=0):
        parts.append(box((x,1.18+y,z),(sx,sy,sz),col,(0,0,r)))
    cub(0,-.99,-.23,3,.18,1.9,coal)
    cub(0,1.35,-.87,1.82,4.56,.17,coal)
    for side in [-1,1]:
        cub(side*.89,2.35,0,.16,2.6,1.54,tin)
        for k in range(10):cub(side*1.06,1.29+k*.23,0,.20,.084,1.52,coal)
        cub(side*.42,3.605,0,.45,.08,.62,(25,206,224) if side<0 else flame)
        cub(side*.42,3.98,0,.102,.72,.12,tin)
    cub(0,3.78,0,2.28,.26,1.44,coal)
    cub(0,3.97,0,.16,.79,.31,tin)
    cub(0,h+.15,0,1.56,.78,1.41,(65,166,229))
    for off in [.28,.406]:cub(0,h+off,.01,1.58,.062,1.47,tin)
    cub(0,h,.72,.23,.23,.09,yellow)
    cub(x*.5,(y+h)*.5,0,.248,2.2,.34,yellow,math.atan2(x,h-y))
    cub(x*.5,y*.5,-.22,.367,.934,.24,tin,-a)
    cub(0,0,-.4,.31,.31,.96,coal)
    cub(x,y,.055,.37,.37,.55,yellow,-a)
    cub(x,y,.34,.154,.154,.054,coal,-a)
    d=3.519-h-.54
    cub(0,3.519-d/2,-.36,1.52,d,.21,flame)
    for k in range(45):
        u=(k%9-4)*.155
        v=(k//9+.5)*d/5
        cub(u,3.519-v,.06+.14*cos(k*67),.10,min(.087,d*.14),.103,
            (255,241,122) if sin(7*p+k*80)>.12 else yellow,0)
    return stage(parts,(3.1-4.3*p,4.27,8.3),(0,2.94,0),1390,
                 sky=(17,44,92),horizon=(40,104,163),ground=(19,42,87))

@lru_cache
def block_engine():return Renderer()

def vector(p,a):
    im=Image.new('RGB',(1080,1920),'#faf0d6')
    dr=ImageDraw.Draw(im)
    ink='#132533'
    y=.72*cos(a)+sqrt(2.2**2-(.72*sin(a))**2)
    base=round(442+349*(2.92-y))
    dr.rounded_rectangle((175,269,841,1180),60,ink)
    dr.rectangle((210,389,807,base),'#fa582e')
    for j in range(28):
        x=255+84*(j%7)
        z=386+((j//7+.5)/4)*(base-386)
        r=6+4*sin(j*31+p*5)
        dr.ellipse((x-r,z-r,x+r,z+r),'#ffd670')
    dr.rectangle((210,base,807,base+220),'#39c5bf')
    for off in [29,57]:dr.rectangle((210,base+off,807,base+off+12),ink)
    for x in [343,672]:
        dr.rectangle((x-19,235,x+19,390),ink)
        dr.rectangle((x-66,352,x+66,390),'#ffba36')
    dr.rectangle((485,211,531,397),'#fff8d5',ink,7)
    if p<.28:dr.polygon([(505,389),(453,420),(510,427),(482,base-6),(576,407),(535,409),(544,389)],'white')
    for x in (370,508,646):
        z=base+129
        dr.polygon([(x-15,z-34),(x+15,z-34),(x+15,z+2),(x+48,z+2),(x,z+51),(x-48,z+2),(x-15,z+2)],ink)
    return im

def micro(p,a):
    # A conceptual magnification of the gas. No implied individual molecules or speeds.
    im=Image.new('RGB',(1080,1920),'#171123')
    dr=ImageDraw.Draw(im,'RGBA')
    base=466+428*(2.92-(.72*cos(a)+sqrt(2.2**2-(.72*sin(a))**2)))
    for j in range(26):
        dr.rectangle((0,334+j*(base-334)/26,1080,334+(j+1)*(base-334)/26),(75+int(55*sin(p*4)),21+j,42))
    for k in range(155):
        r=3+31*(k/155)**3
        x=540+495*sin(k*23.44+p*(1.4+k%3))
        y=343+r+(.5+.48*cos(k*37.13+7*p))*(base-354-2*r)
        color=(255,131,43) if k%3 else (255,223,119)
        for s,b in [(1.8,13),(1.24,53),(1,197)]:
            dr.ellipse((x-s*r,y-s*r,x+s*r,y+s*r),(*color,b))
        dr.ellipse((x-r*.68,y-r*.73,x+.08*r,y+.08*r),(255,255,208,190))
    dr.rectangle((0,base,1080,base+92),'#806171')
    dr.rectangle((0,base,1080,base+13),'#ffc39a')
    dr.rectangle((0,base+103,1080,base+130),'#816670')
    return im

def sample(k,n):
    i,p,a=clock(n)
    if k<2:im=picture(n,'AB'[k],True)
    elif k==2:im=micro(p,a)
    elif k==3:im=vector(p,a)
    else:im=block_engine().draw(blocks(p,a))
    return im.crop((0,199,1080,1279)).resize((480,480),Image.Resampling.LANCZOS)

if __name__=='__main__':
    dest=Path(sys.argv[1])
    if (HERE.parent/'PAUSE').exists() or (HERE.parent/'prism/PAUSE').exists():sys.exit('Paused')
    names=['Blueprint','Studio 3D','Gas close-up','Graphic','Block 3D']
    # Collect isolated scene costs separately from composition / encoding.
    times=np.zeros(5)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1440x1104','-r','30','-i','-',
        '-an','-pix_fmt','yuv420p','-threads','4','-c:v','libx264','-crf','16','-preset','veryfast','-movflags','+faststart',str(dest/'Piston-Five-Styles.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for n in range(cuts[8],cuts[9]):
            board=Image.new('RGB',(1440,1104),'#09111d')
            d=ImageDraw.Draw(board)
            d.text((40,170),'03  /  POWER',font=font(30,True),fill='#ffbe58')
            d.text((40,224),'One stroke.',font=font(62),fill='white')
            d.text((40,301),'Five views.',font=font(62),fill='white')
            d.text((40,428),'Simplified • slow motion',font=font(25),fill='#adc9df')
            for k,label in enumerate(names):
                x=(k+1)%3*480
                y=(k+1)//3*552
                start=time.perf_counter()
                tile=sample(k,n)
                times[k]+=time.perf_counter()-start
                board.paste(tile,(x,y))
                d.text((x+240,y+514),label,font=font(30),fill='#f0f1fe',anchor='mm')
            proc.stdin.write(board.tobytes())
            if n==cuts[8]+73:board.save('styles.jpg',quality=94)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('lookbook')
    print(dict(zip(names,times.round(3).tolist())))
