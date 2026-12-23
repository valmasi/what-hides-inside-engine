"""Renderer-only entry point. Validate all numeric scene data before native calls."""
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image
from studio import Frame

@lru_cache(maxsize=1)
def backend():
    with TemporaryDirectory() as tmp:
        target=tmp+'/scene.so'
        subprocess.run(['g++','-O3','-std=c++17','-fPIC','-shared',
                        str(Path(__file__).with_name('studio.cpp')),'-o',target],check=True,timeout=90)
        fn=ct.CDLL(target).paint_scene
    floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
    fn.argtypes=[np.ctypeslib.ndpointer(dtype=np.uint8,flags='C_CONTIGUOUS'),floats,floats,ct.c_int,ct.c_int]
    fn.restype=ct.c_int
    return fn

def draw(frame):
    if not isinstance(frame,Frame) or type(frame.warm)!=bool or not 1<=len(frame.parts)<=192:
        raise ValueError('Expected 1 to 192 parts')
    c=np.ascontiguousarray(frame.camera,dtype=np.float32)
    q=np.ascontiguousarray(frame.parts,dtype=np.float32)
    if c.shape!=(7,) or q.shape!=(len(frame.parts),15) or not np.all(np.abs(c)<=2000) or not np.all(np.abs(q)<=500):
        raise ValueError('Invalid camera or mesh data')
    if not (2<=c[5]<=100 and 10<=c[6]<=1200 and abs(c[4])<=1.55 and abs(c[3])<=500):
        raise ValueError('Invalid perspective')
    k=q[:,0]
    if not (np.isin(k,[0,1,2,3]).all() and (q[:,10:]>=0).all() and (q[:,10:13]<=255).all() and (q[:,13:]<=1).all()):
        raise ValueError('Invalid material or shape')
    norm=lambda x: np.linalg.norm(x,axis=1)
    a,v,r=q[:,1:4],q[:,4:7],q[:,7]
    disk,rod,box=k==0,k==1,k==2
    if ((r[~box]<.001).any() or (v[box]<.001).any() or (norm(a-v)[rod]<.001).any()
        or (norm(v)[disk]<.001).any() or (q[disk,8]<.001).any() or (q[disk,9]<0).any()
        or (q[disk,9]>=r[disk]).any()):
        raise ValueError('Degenerate shape')
    # Reject even partially clipped near-plane geometry before projection.
    direction=np.array([np.sin(c[3])*np.cos(c[4]),np.sin(c[4]),np.cos(c[3])*np.cos(c[4])])
    extent=np.where(box,norm(v)*.5,np.where(disk,np.hypot(r,q[:,8]*.5),r))
    near=(a-c[:3])@direction
    near[rod]=np.maximum(near[rod],(v[rod]-c[:3])@direction)
    if (near+extent>=c[5]-.2).any():raise ValueError('Part too close to camera')
    pixels=np.empty((1400,1080,3),dtype=np.uint8)
    if backend()(pixels,c,q,len(q),int(frame.warm)):raise ValueError('V2 draw failed')
    im=Image.new('RGB',(1080,1920),(6,13,23))
    im.paste(Image.fromarray(pixels))
    return im
