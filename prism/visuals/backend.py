"""Batch actual 3D frames without changing the narrator, captions or master encoder."""
import json, os, shutil, subprocess, time
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent

def validate(scene):
    camera, boxes=scene
    cam=np.asarray(camera,dtype=float)
    data=np.asarray(boxes,dtype=float)
    if cam.shape!=(16,) or data.ndim!=2 or data.shape[1]!=12 or not 1<=len(data)<=512:
        raise ValueError('Invalid authored geometry')
    if not np.isfinite(cam).all() or not np.isfinite(data).all() or np.max(abs(cam))>5000 or np.max(abs(data))>1000:
        raise ValueError('Invalid geometry values')
    if cam[1]<=0 or not 100<=cam[6]<=4000 or np.hypot(cam[0]-cam[3],cam[2]-cam[5])<.01 or np.min(data[:,3:6])<.001:
        raise ValueError('Invalid camera or dimensions')
    if np.min(data[:,9:])<0 or np.max(data[:,9:])>255 or np.min(cam[7:])<0 or np.max(cam[7:])>255:
        raise ValueError('Invalid colour')
    return [cam.tolist(),data.tolist()]

class Batch:
    def __init__(self, engine, scene, offsets, fps):
        if engine not in ('three-remotion','godot'): raise ValueError('Unknown engine')
        self.temp=TemporaryDirectory(prefix='diary-visual-')
        base=Path(self.temp.name)
        self.out=base/'frames'; self.out.mkdir()
        inputs=base/'input'; inputs.mkdir()
        source=inputs/'frames.json'
        with source.open('w') as f:
            f.write('[')
            for i,(a,b) in enumerate(zip(offsets,offsets[1:])):
                for n in range(a,b):
                    if n:f.write(',')
                    json.dump(validate(scene(n/fps,i,(n-a)/(b-a),offsets[-1]/fps)),f,separators=(',',':'),allow_nan=False)
            f.write(']')
        start=time.monotonic()
        if engine=='three-remotion':
            cmd=['node',str(ROOT/'render.mjs'),str(source),str(self.out)]
        else:
            exe=os.environ.get('DIARY_GODOT') or shutil.which('godot4') or shutil.which('godot')
            if not exe:raise RuntimeError('Godot binary unavailable')
            cmd=[exe,'--path',str(ROOT/'godot'),'--script','render.gd','--rendering-method','gl_compatibility','--disable-vsync','--fixed-fps',str(fps),'--',str(source),str(self.out)]
            if not os.environ.get('DISPLAY'):
                cmd=['xvfb-run','-a','-s','-screen 0 1080x1920x24',*cmd]
        subprocess.run(cmd,check=True,timeout=780,env={**os.environ,'LIBGL_ALWAYS_SOFTWARE':'1'})
        self.total=offsets[-1]
        if set(p.name for p in self.out.iterdir()) != {f'{n:06d}.jpg' for n in range(self.total)}:
            raise ValueError('Renderer returned incomplete frames')
        print(engine,'frames',self.total,'render seconds',round(time.monotonic()-start,1),flush=True)

    def frame(self,n):
        if not 0<=n<self.total: raise IndexError(n)
        with Image.open(self.out/f'{n:06d}.jpg') as im:
            if im.size!=(1080,1920): raise ValueError(f'Wrong source resolution: {im.size}')
            return im.convert('RGB')
