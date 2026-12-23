"""Offline 48 kHz stereo mixing for the piston edit. Use private approved inputs only."""
from pathlib import Path
import sys, subprocess, tempfile
import numpy as np
from scipy.io.wavfile import read, write
root=Path(__file__).resolve().parents[1]
if any((root/p).exists() for p in ['PAUSE','prism/PAUSE']):sys.exit('Paused')
voice,score,machine,road,destination=map(lambda p: Path(p).resolve(),sys.argv[1:])
if destination.is_relative_to(root) or destination.exists():sys.exit('Use new private output outside checkout')
sr=48000
def track(path,seconds):
    rate,raw=read(path)
    if rate!=sr or raw.ndim!=2 or raw.shape[1]!=2 or raw.dtype!=np.int16 or len(raw)<round(sr*seconds):
        raise ValueError('Need full 48 kHz stereo signed 16-bit WAV')
    if seconds==55 and len(raw)!=sr*55:raise ValueError('Voice and score must fit the timeline')
    return raw.astype('float64')/32768
track(voice,55)
bed,fx,fx2=track(score,55),track(machine,13.9),track(road,8.44)
db=lambda x:10**(x/20.)
def cue(source,start,end,at,gain,fade=.02):
    x=source[round(start*sr):round(end*sr)].copy()*db(gain)
    r=round(fade*sr)
    x[:r]*=np.linspace(0.,1.,r).reshape(-1,1)
    x[-r:]*=np.linspace(1.,0.,r).reshape(-1,1)
    bed[round(at*sr):round(at*sr)+len(x)]+=x
bed*=db(-10.2)
cue(fx,.68,2.6,0,-.5,.09)
cue(fx,3.2,3.64,5.8,3)
cue(fx,7.1,7.55,11.25,-11)
cue(fx,3.2,3.64,15,5)
cue(fx,7.1,7.55,21.76,-13)
cue(fx,7.1,7.55,25.17,-10)
cue(fx2,0,.53,25.24,-11)
cue(fx2,0,.53,33.58,-13)
cue(fx,13.,13.9,37.86,10)
cue(fx,7.1,7.55,38.44,-11)
cue(fx,3.2,3.64,44.4,1)
cue(fx2,2.54,8.44,49.08,-1,.2)


filters=('[0:a]highpass=f=76,volume=12.75dB,acompressor=threshold=0.36:ratio=2.2:attack=5:release=90:makeup=1.04[sp];'
         '[sp][1:a]amix=inputs=2:normalize=0,alimiter=limit=.764:attack=4:release=70:level=0:latency=1')
with tempfile.TemporaryDirectory() as td:
    bedfile=Path(td)/'bed.wav'
    write(bedfile,sr,bed.astype('float32'))
    subprocess.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(voice),'-i',str(bedfile),
                    '-filter_complex',filters,'-ar','48000','-c:a','pcm_s16le',str(destination)],check=True)
