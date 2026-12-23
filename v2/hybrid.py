"""Optional hybrid edit. Reuse the two reviewed films and check both sides of each cut."""
from pathlib import Path
import subprocess as sp
import sys
from check import video
from story import cuts

def edit(directory):
    root=Path(__file__).resolve().parents[1]
    if any((root/p).exists() for p in ['PAUSE','prism/PAUSE']):sys.exit('Paused')
    if directory.is_relative_to(root):sys.exit('Private scratch required')
    a,b,out=[directory/('Piston-'+x+'.mp4') for x in ('A-Blueprint','B-Studio','Recommended')]
    if out.exists():sys.exit('Choose a fresh destination')
    expected=video(b,False)
    if video(a,False)!=expected:raise ValueError('Different soundtracks')
    first,last=cuts[3],cuts[6]-1
    effect=f"[0:v][1:v]overlay=enable='between(n,{first},{last})':format=yuv420[v]"
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-i',str(b),'-i',str(a),
            '-filter_complex',effect,'-map','[v]','-map','0:a','-c:v','libx264','-threads','4',
            '-preset','veryfast','-crf','15','-c:a','copy','-movflags','+faststart','-n',str(out)],check=True)
    if video(out,False)!=expected:raise ValueError('Hybrid sound mismatch')
    print('Inspect both cuts and all playback in the private export.')

if __name__=='__main__':edit(Path(sys.argv[1]).resolve())
