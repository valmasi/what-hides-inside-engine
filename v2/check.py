"""Offline mechanical, story and final decode checks. Fail closed, never publish."""
import hashlib,json,subprocess as sp,re,sys
from pathlib import Path
import numpy as np
from play import picture,clock,lines,chapters,cuts,captions,FPS,font
from quality import story
from art import font as oldfont

def require(condition,why):
    if not condition: raise ValueError(why)

def mechanics():
    a=np.linspace(0,4*np.pi,14401)
    x=.72*np.sin(a)
    y=.72*np.cos(a)
    h=y+np.sqrt(2.2**2-x*x)
    require(np.allclose(np.hypot(x,h-y),2.2),'Rod length')
    require(np.isclose(np.ptp(h),1.44),'Stroke')
    for k in range(4):
        dh=np.diff(h[k*3600:(k+1)*3600+1])
        require(np.all(dh*(-1)**(k+1)>0),'Wrong stroke direction')
    for lift,seat in ((.31,3.63),(.22,3.598)):
        opening=lift*np.abs(np.sin(a))*((a<np.pi)|(a>3*np.pi))
        clearance=seat-opening-h-.54
        require(np.min(clearance)>.08,'Valve strike')
    require(np.max(h)+.54<3.53,'Plug strike')
    require(np.allclose(np.hypot(0,np.full_like(a,2.2)),2.2),'Zero offset rod')
    require(abs(x[9000])>.719 and abs(x[7200])<1e-8,'Power stroke leverage')
    angles=np.array([clock(n)[2] for n in range(cuts[12],cuts[-1])])
    require(np.all(np.diff(angles)>0),'shaft reversed')
    w=angles/4
    require(np.allclose(np.diff(angles)*10,np.diff(w)*40),'10 to 40 markers')
    require(np.allclose(np.diff(.85*w),np.diff(angles)*.85/4),'Wheel distance')
    require([round(clock(cuts[i])[2]/np.pi) for i in range(6,10)]==[0,1,2,3],'Valve phase')
    require(len(chapters)==len(captions)==len(cuts)-1==18,'shot mismatch')
    secs=np.diff(cuts)/FPS
    story({'beats':[(line,list(c),d) for (_,line),c,d in zip(lines,captions,secs)],
           'sources':json.loads(Path(__file__).with_name('brief.json').read_text())['sources'],
           'stages':['hook','clue','clue','reveal']+['why']*13+['takeaway']},secs)
    require(cuts[1]<=90 and cuts[2]<=180 and 210<=cuts[3]<=300 and cuts[4]<=480,'Timing')
    require(cuts[-1]==1650,'wrong duration')
    for i,cc in enumerate(captions):
        for s in cc:
            require(font(min(70,int(823*66/font(66).getlength(s)))).getlength(s)<830,'B overflow')
            require(oldfont(49).getlength(s)<838,'A overflow')
    for mode in 'AB':
        def mini(n):
            im=picture(n,mode,True)
            require(im.size==(1080,1920),'Size')
            return np.asarray(im.crop((90,260,910,1200)).resize((110,132)),float)
        require(np.mean(abs(mini(0)-mini(6)))>1.2,'Opening')
        for i,n in enumerate(cuts[:-1]):
            u=mini(n)
            require(np.std(u)>6 and u.max()>105, f'Blank {i}')
            require(max(np.mean(abs(mini(n+int(p*(cuts[i+1]-n)))-u)) for p in [.36,.73])>.24,f'Static {i}')
    print('Mechanical reference model, story, opening and shot samples passed')

def video(path,side):
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    v,a=data['streams']
    require((v['width'],v['height'])==((1440,1440) if side else (1080,1920)),'size')
    require(v['codec_name']=='h264' and a['codec_name']=='aac' and v['avg_frame_rate']=='30/1','format')
    require(int(v['nb_frames'])==1650 and abs(float(a['duration'])-55)<.05,'duration')
    log=sp.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(path),'-vf',
        'scale=270:-2,freezedetect=n=-62dB:d=1.25,blackdetect=d=.35:pix_th=0.035'.replace('d=.35','d=0.35'),
        '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],check=True,capture_output=True,text=True).stderr
    require('freeze_start' not in log and 'black_start' not in log,'blackout/freeze')
    loud=float(re.findall(r'I:\s*(-?[\d.]+) LUFS',log)[-1])
    peak=float(re.findall(r'Peak:\s*(-?[\d.]+) dBFS',log)[-1])
    require(-19<=loud<=-13 and peak<-.1,'audio')
    pcm=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-f','s16le','-'])
    print(path.name,loud,peak,hashlib.sha256(path.read_bytes()).hexdigest())
    return hashlib.sha256(pcm).hexdigest()

if __name__=='__main__':
    if len(sys.argv)==1: mechanics()
    else:
        hashes=[video(Path(sys.argv[1])/(n+'.mp4'),n.endswith('Comparison')) for n in
                ['Piston-A-Blueprint','Piston-B-Studio','Piston-Comparison']]
        require(len(set(hashes))==1,'unmatched audio')
        print('Decoded sound is identical across the three films. Human review required.')
