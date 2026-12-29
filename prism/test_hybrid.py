"""No network, no channel credentials, no upload. Run from the repository root."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,json
import numpy as np
import hybrid,studio_render
from studio import disc,brick,ball,rod,metal,view
from v2_review import score,template,WEIGHTS,IDEA,REQUIRED,evaluate
from plan import plan
from styles import sheet

def rejects(fn,*args):
    try:fn(*args)
    except (ValueError,KeyError,TypeError):return
    raise AssertionError('Bad input passed')

def tests():
    assert not hybrid.enabled({},'2026-12-23-1')
    for key in ('2026-12-23-2','2026-12-23-5','2026-12-24-1'):
        rejects(hybrid.enabled,{},key)
        assert hybrid.enabled({'engine':'v2'},key)
    rejects(hybrid.enabled,{'engine':'typo'},'2026-12-23-1')
    material=metal((219,153,41))
    blue=metal((16,147,230))
    disk=disc((0,0,0),(0,0,1),1.7,.25,material,.96)
    sphere=ball((0,0,0),.65,blue)
    parts=[disk,sphere,rod((-1,-1,0),(1,1,0),.07,material),brick((0,-1,0),(2,.4,.4),blue,.1)]
    for bad in (view([]),view([disk]*193),view([sphere],distance=1),view([sphere],pitch=float('nan')),
                view([ball((0,0,8.8),.7,blue)]),view([disc((0,0,0),(0,0,0),2,.4,blue)]),
                view([brick((0,0,0),(1,-1,1),blue)]),view([rod((0,0,0),(0,0,0),1,blue)]),
                view([ball((0,0,0),1,metal((256,22,33)))]),view([sphere[:-1]])):
        rejects(studio_render.draw,bad)
    f=hybrid.picture(view(parts),'studio')
    assert f.mode=='RGB' and f.size==(1080,1920)
    assert f.tobytes()!=hybrid.picture(view(parts,yaw=.4),'studio').tobytes()
    for pair in ([sphere,disk],[disk,sphere]):
        r,g,b=studio_render.draw(view(pair)).getpixel((510,740))
        assert b>r
    rejects(hybrid.picture,f,'studio')
    rejects(hybrid.picture,view(parts),'style')
    digest='1'*64
    valid=dict(sha256=digest,chosen='2',ideas={str(i):dict.fromkeys(IDEA,5) for i in range(5)},
               points=WEIGHTS,checks=dict.fromkeys(REQUIRED,True))
    assert score(valid,digest)==100
    assert score(dict(valid,points=dict(WEIGHTS,visual=15)),digest)==90
    for bad in [template(),dict(valid,sha256='y'),dict(valid,checks={}),
                dict(valid,checks=dict(valid['checks'],sync=False)),dict(valid,points=dict(WEIGHTS,visual=14)),
                dict(valid,ideas={**valid['ideas'],'2':dict.fromkeys(IDEA,4)}),
                dict(valid,ideas={**valid['ideas'],'2':dict(valid['ideas']['2'],proof=3)})]:
        rejects(score,bad,digest)
    cuts=[0,75,171]+list(range(249,1600,90))
    assert len(cuts)==19
    samples=[np.zeros(24000) for _ in range(18)]
    for key in [f'{date}-{slot}' for date in ('2026-12-24','2026-12-28','2026-12-30') for slot in range(1,6)]:
        spec=plan(key)
        views=['block3d']*18 if spec['style']=='block3d' else ['studio','style','studio']+['style']*15
        ep=dict(**spec,views=views,shots=['Sample']*18,beats=[0]*18,angle='evergreen',subject='test',
                visual_hook='turn',condition='offset',consequence='motion',techniques=['tracking','section'],
                stages=['hook','clue','clue','reveal']+['why']*13+['takeaway'],query='turn',
                title='How does it turn?',description='Synthetic narration. #Test',cues={0:'air',3:'tick'})
        hybrid.check(ep,cuts,30,samples)
        rejects(hybrid.check,dict(ep,views=['style']*18),cuts,30)
        if spec['style']=='block3d':
            rejects(hybrid.check,dict(ep,views=['block3d']*17+['studio']),cuts,30)
        else:
            rejects(hybrid.check,dict(ep,views=['style']*9+['studio']*9),cuts,30)
            rejects(hybrid.check,dict(ep,views=['style','studio']+['style']*8+['studio']*8),cuts,30)
        rejects(hybrid.check,ep,[0,75,181]+cuts[3:],30)
        rejects(hybrid.check,dict(ep,description='No disclosure'),cuts,30)
        rejects(hybrid.check,ep,cuts,30,[np.zeros(75000)]+samples[1:])
        im=sheet(ep['style'])
        hybrid.overlay(im,1,.2,views,['Why?','Explanation'],ep['style'])
        track=np.zeros(cuts[-1]*800)
        hybrid.sound(track,ep,cuts,30,24000,samples,False)
        assert .001<np.max(abs(track))<.1
        with TemporaryDirectory() as td:
            folder=Path(td)
            fixture=b'0000ftyp'+bytes(110000)
            (folder/'short.mp4').write_bytes(fixture)
            sha=hashlib.sha256(fixture).hexdigest()
            data=dict(day=key,file='mydiary-'+key+'.mp4',sha256=sha,duration=cuts[-1]/30,
                      **spec,**hybrid.record(ep,cuts,30,samples,24000))
            raw=json.dumps(data).encode()
            (folder/'meta.json').write_bytes(raw)
            form=dict(valid,sha256=sha)
            from audio_gate import required, CHECKS, MODEL, VERSION
            if required(key):
                rejects(evaluate,folder,key,form)
                proof=dict(version=VERSION,status='passed',model=MODEL,day=key,
                           master_sha256=sha,meta_sha256=hashlib.sha256(raw).hexdigest(),
                           asr_wer=.02,audio_wer=.05,checks=dict.fromkeys(CHECKS,True))
                (folder/'audio_review.json').write_text(json.dumps(proof))
            assert evaluate(folder,key,form)==(100,hashlib.sha256(raw).hexdigest())
            if spec['style']=='block3d':
                (folder/'meta.json').write_text(json.dumps(dict(data,views=['block3d']*17+['studio'])))
                rejects(evaluate,folder,key,form)
                (folder/'meta.json').write_bytes(raw)
            (folder/'short.mp4').write_bytes(b'changed')
            rejects(evaluate,folder,key,form)
    print('V2 passed mesh, mixed-mode, timing, cue, private score and artifact checks across historical styles and all-native block3d slots')

if __name__=='__main__':tests()
