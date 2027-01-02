"""Make original, narrated vertical video. Preview mode produces a captions + score edition only."""
import sys, subprocess as sp, json, runpy, wave, math
from pathlib import Path
from plan import plan, duration_limits
from styles import subtitle
import numpy as np
from art import W,H,captions,Image, font
from urllib.parse import urlsplit
SR=24000
FPS=30
def soundtrack(length,starts,style):
    speed,transpose=dict(cinematic=(.375,1),paper=(.34375,1.335),blueprint=(.32,.89),print=(.30,1.12),block3d=(.3125,1.189))[style]
    rng=np.random.default_rng(832)
    mix=np.zeros(int(length*SR))
    def add(at,duration,hz,volume,decay,slide=0,noise=0):
        pos=round(SR*at)
        s=mix[pos:pos+round(duration*SR)]
        x=np.arange(len(s))/SR
        w=2*np.pi*(hz*x+slide*x*x*.5)
        env=np.minimum(1,x*120)*np.exp(-x*decay)*np.minimum(1,(duration-x)*16)
        s+=volume*env*(np.sin(w)+.22*np.sin(2.001*w)+noise*rng.normal(size=len(s)))
    for j,at in enumerate(np.arange(0,length,speed)):
        root=[110,82.407,98,73.416][(j//8)%4]*transpose
        if j%4==0:
            add(at,1.45,root,.041,1.8)
            add(at,.24,113,.062,19,-315)
        if j%2:
            add(at,.042,2100,.0045,71,50,2)
        if j%8 in [0,3,5,7]:
            add(at,.79,root*[4,6,8,9][(j//2)%4],.019,5.8)
    for j,at in enumerate(starts):
        add(at,.6,[880,659,988,440,659,1174,740,880,659][j%9],.031,7)
        if j in [2,5,7]:
            add(at-.33,.34,160,.018,1,1150,.34)
            add(at,1.1,55,.08,4)
    mix[-SR//3:]*=np.linspace(1,0,SR//3)
    return mix
def youthful_take(samples,stage):
    """Brighten only the narrator. Keep the score at its original pitch."""
    pitch={'hook':1.37,'reveal':1.36,'takeaway':1.34}.get(stage,1.32)
    tempo=1.085 if stage in ('hook','reveal') else 1.055
    rate=round(SR*pitch)
    filters=f'asetrate={rate},aresample={SR},atempo={tempo*SR/rate:.8f}'
    # Tail padding keeps the last consonant out of the time-stretcher boundary.
    src=np.pad(samples,(0,SR//6)).astype('<f4')
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-f','f32le',
                         '-ar',str(SR),'-ac','1','-i','pipe:0','-af',filters,
                         '-f','f32le','pipe:1'],input=src.tobytes(),timeout=15)
    out=np.frombuffer(data,dtype='<f4')
    if not np.isfinite(out).all() or len(out)<len(samples)*.85:
        raise ValueError('Check narrator audio')
    return out

def render(day,preview,*,pilot_renderer=None):
    if pilot_renderer is not None:
        from visuals.route import engine_for
        if engine_for(day) != pilot_renderer:
            raise ValueError('Pilot renderer does not match the assigned slot')
    if Path('PAUSE').exists() or Path('prism/PAUSE').exists():raise SystemExit('Paused')
    spec=plan(day)
    ep=runpy.run_path('prism/episodes/'+day+'.py')
    import hybrid
    v2=hybrid.enabled(ep,day)
    ep['verify']()
    assert ep['style']==spec['style'] and ep['lane']==spec['lane']
    assert 2<=len(ep['tags'])<=5 and len(set(ep['tags']))==len(ep['tags'])
    assert all(isinstance(t,str) and 2<=len(t)<=42 and not set('<>#,')&set(t) for t in ep['tags'])
    assert 18<=len(ep['title'])<=68 and '?' in ep['title'] and '#' not in ep['title']
    assert 90<=len(ep['description'])<=750 and ep['description'].count('#')<=2
    assert ep['query'].casefold() in ep['description'][:160].casefold() and len(ep['query'].split())>=2
    assert len(ep['hypothesis'].split())>=5
    beats=ep['beats']
    assert 6<=len(beats)<=22 and 18<=len(ep['title'])<=85
    assert len(set(urlsplit(s).netloc for s in ep['sources'] if s.startswith('https://')))>=2
    assert all(1<=len(lines)<=2 and all(font(49).getlength(line)<860 for line in lines) and 1.6<=floor<=5.4 for text,lines,floor in beats)
    if not preview:
        from voice import load
        voice=load()
    offsets=[0]
    takes=[]
    for text,lines,floor in beats:
        if preview: x=np.zeros(1)
        else:
            x,sr=voice.create(text,voice='bm_george',speed=1.04,lang='en-gb')
            assert sr==SR and np.isfinite(x).all()
            x=youthful_take(x,ep['stages'][len(takes)])
            active=np.where(np.abs(x)>.009)[0]
            x=x[max(0,active[0]-700):active[-1]+1200]
            assert .5<len(x)/SR<6.5 and np.std(x)>.006
            x=x*min(.79/np.max(abs(x)),.125/np.std(x))
        takes.append(x)
        offsets.append(offsets[-1]+math.ceil(max(floor,len(x)/SR+.23)*FPS))
    length=offsets[-1]/FPS
    from quality import story
    story(ep,[(b-a)/FPS for a,b in zip(offsets,offsets[1:])])
    low,high=duration_limits(day)
    if not low<=length<=high:
        raise ValueError(f'Expected {low}–{high}s, got {length:.2f}s')
    if low==50:
        if offsets[1]>3*FPS or offsets[2]>6*FPS or ep['stages'][1]!='clue':
            raise ValueError('Finish the question by 3s and the shot-two answer by 6s')
        if len(ep.get('shots',[]))!=len(beats):
            raise ValueError('Plan a shot for every beat')
    assert offsets[1]/FPS<=3.7 and offsets[ep['stages'].index('reveal')]/FPS<=11
    assert offsets[ep['stages'].index('why')]/FPS<=16
    assert sum(1 for s in ep['stages'] if s=='why')>=2
    if v2:hybrid.check(ep,offsets,FPS,None if preview else takes)
    scene=ep['scene']
    if spec['style']=='block3d':
        from block3d import Renderer
        if offsets[1]>3*FPS or offsets[2]>6*FPS:
            raise ValueError('3D question and answer need to finish by 3s and 6s')
        if pilot_renderer is None:
            renderer=Renderer()
            def scene(t,i,p,length):
                return renderer.draw(ep['scene'](t,i,p,length))
        else:
            from visuals.backend import Batch
            batch=Batch(pilot_renderer,ep['scene'],offsets,FPS)
            def scene(t,i,p,length):
                return batch.frame(offsets[i]+round(p*(offsets[i+1]-offsets[i])))
    elif v2:
        def scene(t,i,p,length):
            return hybrid.picture(ep['scene'](t,i,p,length),ep['views'][i])
    mix=soundtrack(length,[n/FPS for n in offsets[:-1]],spec["style"])*(1.8 if preview else 1)
    if v2:hybrid.sound(mix,ep,offsets,FPS,SR,takes,preview)
    for a,x in zip(offsets,takes):
        pos=a*SR//FPS+1200
        mix[pos:pos+len(x)]+=x
    assert .025<np.max(abs(mix))<1.2
    with wave.open('score.wav','wb') as out:
        out.setparams((1,2,SR,0,'NONE','not compressed'))
        out.writeframes((np.tanh(mix)*31500).astype('<i2').tobytes())
    output='preview.mp4' if preview else 'short.mp4'
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x1920','-framerate',str(FPS),'-i','pipe:0','-i','score.wav','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','veryfast','-threads','4','-c:a','aac','-b:a','160k','-ar','48000','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-movflags','+faststart',output]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    for i,(_,lines,_) in enumerate(beats):
        start,end=offsets[i:i+2]
        samples=[]
        for n in range(start,end):
            p=(n-start)/(end-start)
            im=scene(n/FPS,i,p,length)
            assert im.mode=='RGB' and im.size==(W,H)
            if n%10==0:
                px=np.asarray(im.resize((90,160)),dtype=float)[25:109,:,:]
                assert np.std(px)>6 and np.max(px)>105
                samples.append(px)
            if v2:hybrid.overlay(im,i,p,ep['views'],lines,spec['style'])
            else:subtitle(im,lines,p,spec['style'])
            proc.stdin.write(im.tobytes())
        if i==0:
            assert max(np.mean(abs(s-samples[0])) for s in samples[1:4])>1.2,'Opening needs immediate movement'
        assert max(np.mean(abs(s-samples[0])) for s in samples)>.25,'static shot'
    proc.stdin.close()
    assert proc.wait()==0
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',output]))['streams']
    v,a=streams
    assert (v['width'],v['height'],v['codec_name'],a['codec_name'])==(1080,1920,'h264','aac')
    assert int(v['nb_frames'])==offsets[-1] and abs(float(a['duration'])-length)<.15
    sp.run(['ffmpeg','-v','error','-xerror','-i',output,'-f','null','-'],check=True)
    print('QA passed',len(beats),'shots',length,'seconds',flush=True)
    if not preview:
        metadata={k:ep[k] for k in ['title','description','sources','tags','style','lane','query','hypothesis']}|{'day':day,'duration':length}
        if v2:
            metadata.update(hybrid.record(ep,offsets,FPS,takes,SR))
            from audio_gate import required
            if required(day):metadata['narration_script']=[spoken for spoken,_,_ in beats]
        if pilot_renderer is not None:
            metadata['visual_renderer']=pilot_renderer
            metadata['pilot_only']=True
        Path('meta.json').write_text(json.dumps(metadata))
if __name__=='__main__':render(sys.argv[1],'--preview' in sys.argv)
