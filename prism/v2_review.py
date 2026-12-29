"""Offline editorial review only. A passing result confers no publication authority."""
from pathlib import Path
import json, sys, hashlib, re

WEIGHTS = dict(visual=25, opening=15, science=15, story=15, motion=10,
               sound=10, retention_design=5, search=5)
IDEA = ('surprise', 'clarity', 'proof', 'novelty', 'payoff')
REQUIRED = ('full_playback','intelligible','pronunciation','safe_captions','sync',
            'answer_by_six_spoken_and_muted','subject_in_one_second','camera_variety',
            'checked_sources','accurate_geometry','no_unintended_intersections',
            'no_missing_assets','useful_consequence','changed_condition','original_rights',
            'general_audience','synthetic_disclosure','no_added_cost')

def template():
    return dict(sha256=None, ideas={str(i):dict.fromkeys(IDEA) for i in range(1,6)},
                chosen=None, points=dict.fromkeys(WEIGHTS), checks=dict.fromkeys(REQUIRED))

def score(row, digest):
    def total(points,limits):
        if set(points)!=set(limits) or not all(type(points[k]) is int and 0<=points[k]<=v
                                               for k,v in limits.items()):
            raise ValueError('Incomplete or invalid assessment')
        return sum(points.values())
    if not re.fullmatch(r'[0-9a-f]{64}',digest) or digest!=row['sha256']:raise ValueError('Wrong film')
    ideas=row['ideas']
    if len({key.strip().casefold() for key in ideas if key.strip()})<5:raise ValueError('Compare at least five ideas')
    totals={k:total(x,dict.fromkeys(IDEA,5)) for k,x in ideas.items()}
    choice=row['chosen']
    if not choice.strip() or totals[choice]<21 or min(ideas[choice].values())<4:raise ValueError('Topic held')
    if any(row['checks'].get(k) is not True for k in REQUIRED):raise ValueError('Manual hold')
    points=total(row['points'],WEIGHTS)
    if points<90:raise ValueError('Editorial score below 90')
    return points

def evaluate(folder,key,form):
    from plan import plan
    spec=plan(key)
    data=(folder/'meta.json').read_bytes()
    meta=json.loads(data)
    sha=hashlib.sha256((folder/'short.mp4').read_bytes()).hexdigest()
    if (meta.get('engine')!='v2' or meta['day']!=key or meta['file']!='mydiary-'+key+'.mp4'
        or meta['style']!=spec['style'] or meta['lane']!=spec['lane'] or meta['sha256']!=sha
        or meta['audience']!='general' or meta['narration']!='synthetic'):
        raise ValueError('Wrong artifact')
    cuts=meta['start_frames']
    speech=meta['speech_ends']
    views=meta['views']
    if not (len(cuts)==len(speech)+1==len(views)+1 and 15<=len(views)<=22
            and cuts[0]==0 and cuts[1]<=90 and cuts[2]<=180 and 210<=cuts[3]<=300
            and 50<=meta['duration']==cuts[-1]/30<=59
            and all(a/30<t<=b/30 for a,t,b in zip(cuts,speech,cuts[1:]))):
        raise ValueError('Bad narration or shot timing')
    if spec['style']=='block3d':
        if set(views)!={'block3d'}:raise ValueError('Flat shot in block cut')
    elif not (set(views)=={'style','studio'} and 'studio' in views[:3] and 'style' in views[3:-1]
              and 2<=views.count('studio')<=len(views)//2
              and 2*sum(b-a for a,b,v in zip(cuts,cuts[1:],views) if v=='studio')<=cuts[-1]):
        raise ValueError('Expected hybrid cut')
    from audio_gate import verify as verify_audio
    verify_audio(folder,key)
    points=score(form,sha)
    return points,hashlib.sha256(data).hexdigest()

if __name__=='__main__':
    if len(sys.argv)==1:
        print(json.dumps(template(),indent=2))
    else:
        root=Path(__file__).resolve().parents[1]
        if any((root/p).exists() for p in ['PAUSE','prism/PAUSE']):sys.exit('Paused')
        points,digest=evaluate(Path(sys.argv[1]),sys.argv[2],json.loads(Path(sys.argv[3]).read_text()))
        print('Private editorial score',points,'/100. Raw metadata SHA256',digest)
        print('Check live channel, PAUSE, slot, exact run and duplicates separately. No review written.')
