"""Offline editorial review only. A passing result confers no publication authority."""
from pathlib import Path
import json, sys, hashlib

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
    if not digest or digest!=row['sha256']:raise ValueError('Wrong film')
    ideas=row['ideas']
    if len(ideas)<5:raise ValueError('Compare at least five ideas')
    totals={k:total(x,dict.fromkeys(IDEA,5)) for k,x in ideas.items()}
    choice=row['chosen']
    if totals[choice]<21 or min(ideas[choice].values())<4:raise ValueError('Topic held')
    if any(row['checks'].get(k) is not True for k in REQUIRED):raise ValueError('Manual hold')
    points=total(row['points'],WEIGHTS)
    if points<90:raise ValueError('Editorial score below 90')
    return points

if __name__=='__main__':
    if len(sys.argv)==1:
        print(json.dumps(template(),indent=2))
    else:
        from check import mechanics,video
        root=Path(__file__).resolve().parents[1]
        if any((root/p).exists() for p in ['PAUSE','prism/PAUSE']):sys.exit('Paused')
        target=Path(sys.argv[1])
        if target.name not in ['Piston-A-Blueprint.mp4','Piston-B-Studio.mp4','Piston-Recommended.mp4']:sys.exit('Wrong film')
        mechanics()
        video(target,False)
        points=score(json.loads(Path(sys.argv[2]).read_text()),hashlib.sha256(target.read_bytes()).hexdigest())
        print('Editorial assessment only',points,'/100. Prototype stays offline.')
