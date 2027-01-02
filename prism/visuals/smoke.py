"""Actual engine renderer smoke test; no upload, authentication or narration."""
import sys, time, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from block3d import box,stage
from backend import Batch
from route import engine_for
from math import sin,cos,pi
assert engine_for('2026-12-30-2')=='cpp'
assert engine_for('2026-12-31-2')=='three-remotion'
assert engine_for('2026-12-31-3')=='godot'
assert engine_for('2027-03-28-2')=='three-remotion'
assert engine_for('2027-10-31-3')=='godot'
def scene(t,i,p,length):
    # Original toy conveyor demonstration. Clear overlap, floor contact and action.
    boxes=[box((0,.25,0),(5,.5,2.8),(30,190,180)),
           box((0,.58,0),(4.8,.14,2.3),(8,55,92))]
    for j in range(7):
        boxes.append(box((-2.0+j*.66,.72,0),(.50,.15,2.1),(66,231,226)))
    x=-1.9+3.8*p
    boxes += [box((x,1.27,0),(1.05,1.02,1.05),(255,174,34),(0,p*pi,0)),
              box((x,1.86,0),(.48,.18,.48),(255,85,100)),
              box((-.25,1.8,-1.2),(.3,3.5,.3),(80,92,212)),
              box((1.7,1.8,-1.2),(.3,3.5,.3),(80,92,212)),
              box((.7,3.25,-1.2),(2.3,.3,.3),(80,92,212))]
    a=.15+.25*sin(t)
    return stage(boxes,(7*sin(a),4,7*cos(a)),(0,1,0),1150,
      sky=(40,111,221),horizon=(142,236,251),ground=(55,163,189))
engine=sys.argv[1]
begin=time.monotonic()
b=Batch(engine,scene,[0,90],30)
ims=[b.frame(i) for i in (0,30,60,89)]
assert all(im.size==(1080,1920) and im.mode=='RGB' for im in ims)
px=[np.asarray(im.resize((90,160)),dtype=float) for im in ims]
assert min(np.std(im) for im in px)>15
assert max(np.mean(abs(im-px[0])) for im in px[1:])>2,'No movement'
# Contact sheet and genuine, full playback for inspection.
sheet=Image.new('RGB',(540*4,960))
for i,im in enumerate(ims):sheet.paste(im.resize((540,960)),(540*i,0))
sheet.save('engine-stills.jpg',quality=90)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',str(b.out/'%06d.jpg'),'-c:v','libx264','-pix_fmt','yuv420p','engine-smoke.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-i','engine-smoke.mp4','-f','null','-'],check=True)
print('PASS',engine,'actual frames and video',round(time.monotonic()-begin,1),'s')
