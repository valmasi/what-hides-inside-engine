"""No credentials or uploads here. Only release validated masters for editorial review."""
import hashlib,json,os,re,subprocess,sys,shutil
from pathlib import Path
from urllib.parse import urlparse

def require(ok,why):
    if not ok: raise ValueError(why)

def story(ep,duration):
    beats=ep['beats']
    stages=ep['stages']
    require(len(beats)==len(stages),'Each shot needs a story role')
    require(stages[0]=='hook' and stages[-1]=='takeaway','Missing hook or final takeaway')
    require('?' in beats[0][0] and '?' in ' '.join(beats[0][1]),'Ask the opening question out loud and on screen')
    require(duration[0]<=4.8,'Opening runs too long')
    clues=[i for i,s in enumerate(stages) if s=='clue']
    require(len(clues)>=2 and 0<clues[0]<clues[1]<stages.index('reveal')<stages.index('why')<len(stages)-1,'Need two clues before the reveal, then a visible explanation')
    require(sum(duration[:stages.index('reveal')])<=sum(duration)*.76,'Leave time to explain the reveal')
    require(len({urlparse(s).hostname.lower().removeprefix('www.') for s in ep['sources'] if s.startswith('https://')})>=2,'Need two distinct source hosts')
    seen=set()
    for (_,lines,_),seconds in zip(beats,duration):
        phrase=' '.join(lines).strip().casefold()
        require(phrase and phrase not in seen and len(phrase)<=seconds*19,'Missing, repeated or too fast caption: '+phrase)
        seen.add(phrase)

def master(day,name):
    meta=json.loads(Path('meta.json').read_text())
    require(meta['day']==day and name in ('mydiary-'+day,'calibration-do-not-post'),'Release date mismatch')
    f=Path('short.mp4')
    check=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',str(f),'-vf','scale=270:480,freezedetect=n=-48dB:d=1.25,blackdetect=d=0.35:pix_th=0.035','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,text=True,check=True)
    log=check.stderr
    require('freeze_start' not in log and 'black_start' not in log,'Frozen or black frames')
    loud=float(re.findall(r'I:\s*(-?[\d.]+) LUFS',log)[-1])
    peak=float(re.findall(r'Peak:\s*(-?[\d.]+) dBFS',log)[-1])
    require(-19<=loud<=-13 and peak<-.1,'Check loudness or clipping')
    digest=hashlib.sha256(f.read_bytes()).hexdigest()
    meta.update(sha256=digest,file=name+'.mp4',lufs=loud,peak=peak)
    Path('meta.json').write_text(json.dumps(meta))
    shutil.copyfile(f,name+'.mp4')
    print('Checked video and audio',name,loud,peak,digest)
if __name__=='__main__':master(*sys.argv[1:])
