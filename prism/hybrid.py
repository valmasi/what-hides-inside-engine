"""My Diary V2. Keep authored style and native inserts on a single speech clock."""
import math
import re
import numpy as np
from PIL import Image,ImageDraw
from art import font

def enabled(ep,key):
    # Older masters stay reproducible. Roll back the integration as a unit.
    if 'engine' not in ep:
        if key[:10]>'2026-12-23' or (key[:10]=='2026-12-23' and key[-1]!='1'):
            raise ValueError('V2 is required for new episodes')
        return False
    if ep['engine']!='v2':raise ValueError('Unknown renderer')
    return True

def check(ep,offsets,fps,takes=None):
    n=len(ep['beats'])
    views=ep['views']
    if not 15<=n<=22 or len(views)!=n or len(ep['shots'])!=n or not all(isinstance(s,str) and s.strip() for s in ep['shots']):
        raise ValueError('Provide 15–22 purposeful shots with matching views')
    if not isinstance(views,(list,tuple)):raise ValueError('Expected a list of views')
    if ep['style']=='block3d':
        if list(views)!=['block3d']*n:raise ValueError('Every block3d episode requires native blocks in every shot')
    elif not (set(views)=={'studio','style'} and 2<=views.count('studio')<=(n//2)
              and 'studio' in views[:3] and 'style' in views[3:-1]):
        raise ValueError('Use the assigned style for at least half the film and include an early 3D shot')
    if ep['style']!='block3d':
        studio_frames=sum(b-a for a,b,k in zip(offsets,offsets[1:],views) if k=='studio')
        if 2*studio_frames>offsets[-1]:raise ValueError('Keep at least half the running time in the assigned style')
    if (ep['stages'][:4]!=['hook','clue','clue','reveal'] or not 7*fps<=offsets[3]<=10*fps
        or offsets[1]>3*fps or offsets[2]>6*fps or offsets[ep['stages'].index('why')]>16*fps):
        raise ValueError('Check opening, early answer, discovery and explanation timing')
    if not 50*fps<=offsets[-1]<=59*fps:raise ValueError('V2 duration')
    if takes is not None:
        for i,take in enumerate(takes):
            if len(take)/24000+.05>(offsets[i+1]-offsets[i])/fps:raise ValueError('Voice crosses cut')
    if ep.get('angle') not in ('evergreen','seasonal','timely') or not all(ep.get(k) for k in
        ('subject','visual_hook','condition','consequence','techniques')):
        raise ValueError('Missing topic, opening, changed condition, payoff or film techniques')
    if len(set(ep['techniques']))<2 or isinstance(ep['techniques'],str):raise ValueError('Need two film techniques')
    if ep['angle']!='evergreen' and not (ep.get('signal_url','').startswith('https://') and ep.get('signal_date')):
        raise ValueError('Need public dated interest evidence')
    if ep['query'].casefold().rstrip('?') not in ep['title'].casefold():raise ValueError('Align the title and query')
    if not re.search(r'(?i)synthetic (?:voice|narration)',ep['description']):raise ValueError('Disclose synthetic narration')
    tags=re.findall(r'(?<!\S)#[A-Za-z0-9]+',ep['description'])
    if not 1<=len(tags)<=2 or '#shorts' in [s.lower() for s in tags] or not ep['description'].rstrip().endswith(tags[-1]):
        raise ValueError('End with specific topic hashtags. Shorts is automatic')
    cues=ep.get('cues',{})
    if not isinstance(cues,dict) or len(cues)>6 or any(type(i)!=int or not 0<=i<n or cue not in
        ('tick','air','pulse','spark','turn') for i,cue in cues.items()):
        raise ValueError('Invalid sound cue')

def picture(raw,view):
    if view=='studio':
        from studio_render import draw
        return draw(raw)
    if view!='style' or not isinstance(raw,Image.Image):
        raise ValueError('Shot does not match declared rendering mode')
    return raw

def overlay(im,i,p,views,lines,style):
    from styles import subtitle
    draw=ImageDraw.Draw(im)
    # One quiet progress line. No competing headers over a moving subject.
    x=94
    w=802
    draw.rounded_rectangle((x,185,x+w,193),4,fill='#344259')
    done=round(w*(i+p)/len(views))
    if done>=2:draw.rectangle((x,185,x+done,193),fill='#ffb744')
    if views[i]=='studio':
        for j,line in enumerate(lines):
            size=68
            while size>48 and font(size).getlength(line)>822:size-=1
            if font(size).getlength(line)>832:raise ValueError('Subtitle too wide')
            draw.text((505,1348+j*86),line,anchor='mm',font=font(size),fill=('#fffafa','#ffc15b')[j])
    else:
        if style in ('cinematic','blueprint'):
            draw.rounded_rectangle((66,1285,951,1502),16,fill='#081426')
        subtitle(im,lines,p,style)

def sound(mix,ep,offsets,fps,sr,takes,preview):
    # Quiet, bounded, original synthesis. Every cue is tied to a shot cut.
    rng=np.random.default_rng(921)
    for i,name in ep.get('cues',{}).items():
        dur,hz,change,noise={'tick':(.095,1650,-1350,.18),'air':(.34,155,280,.64),
                             'pulse':(.32,184,-90,.04),'spark':(.21,945,620,.12),
                             'turn':(.26,342,-128,.07)}[name]
        at=offsets[i]*sr//fps
        t=np.arange(round(dur*sr))/sr
        env=np.minimum(t/.008,1)*np.exp(-6*t/dur)*np.minimum(1,(dur-t)/.012)
        wave=np.sin(math.tau*(hz*t+.5*change*t*t/dur))
        wave+=noise*np.convolve(rng.normal(size=len(t)),np.ones(4)/4,'same')
        mix[at:at+len(t)]+=.037*env*wave
    if not preview:
        for start,take in zip(offsets,takes):
            at=start*sr//fps+1200
            end=at+len(take)
            a=max(0,at-int(.05*sr))
            b=min(len(mix),end+int(.14*sr))
            mix[a:at]*=np.linspace(1,.53,at-a)
            mix[at:end]*=.53
            mix[end:b]*=np.linspace(.53,1,b-end)

def record(ep,offsets,fps,takes,sr):
    return dict(engine='v2',views=ep['views'],start_frames=offsets,
                speech_ends=[round(n/fps+.05+len(t)/sr,4) for n,t in zip(offsets,takes)],
                subject=ep['subject'],angle=ep['angle'],narration='synthetic',audience='general')
