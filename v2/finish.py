"""Private delivery, never reads a token or creates publish metadata."""
import subprocess as sp,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

def run(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-y',*args,'-movflags','+faststart',str(destination/name)],check=True)

destination=Path(sys.argv[1])
destination.mkdir(parents=True,exist_ok=True)
path=Path(__file__).resolve().parents[1]
if any((path/p).exists() for p in ['PAUSE','prism/PAUSE']):raise SystemExit('Paused')
sound=Path(sys.argv[2] if len(sys.argv)>2 else 'mix.wav')
for key,name in [('A','Piston-A-Blueprint.mp4'),('B','Piston-B-Studio.mp4')]:
    run('-i',key+'-picture.mp4','-i',str(sound),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000')
slate=Image.new('RGB',(1440,1440),'#060d17')
d=ImageDraw.Draw(slate)
f='/usr/share/fonts/truetype/dejavu/DejaVuSans'
for x,code,label in [(360,'A','BLUEPRINT'),(1080,'B','STUDIO 3D')]:
    d.text((x,48),code+'   /   '+label,font=ImageFont.truetype(f+'-Bold.ttf',32),fill='#ffbe58' if code=='B' else '#76e4ff',anchor='mm')
d.text((720,1398),'MY DIARY     /     PISTON STUDY     /     SAME AUDIO & TIMING',fill='#c2d7e2',font=ImageFont.truetype(f+'Mono-Bold.ttf',20),anchor='mm')
slate.save('plate.png')
name='Piston-Comparison.mp4'
run('-i','A-picture.mp4','-i','B-picture.mp4','-i','plate.png','-i',str(destination/'Piston-A-Blueprint.mp4'),
    '-filter_complex','[0:v]scale=720:1280:flags=lanczos[a];[1:v]scale=720:1280:flags=lanczos[b];[a][b]hstack[p];[p]pad=1440:1440:0:80[padded];[2:v]crop=1440:80:0:0[h];[2:v]crop=1440:80:0:1360[f];[padded][h]overlay=0:0[q];[q][f]overlay=0:1360[v]',
    '-map','[v]','-map','3:a','-pix_fmt','yuv420p','-c:a','copy','-c:v','libx264','-preset','veryfast','-threads','4','-crf','17')
