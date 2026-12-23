"""Pure geometry descriptions. Only the renderer loads the native implementation."""
from typing import NamedTuple

class Frame(NamedTuple):
    camera: tuple
    parts: tuple
    warm: bool

def view(parts,target=(0,0,0),yaw=0,pitch=0,distance=9,scale=190,warm=False):
    """Y up. Radians. Scale is pixels per unit at the target."""
    return Frame((*target,yaw,pitch,distance,scale),tuple(parts),warm)

def metal(rgb,shine=.65,glow=0):
    return (*rgb,shine,glow)

def disc(center,axis,radius,depth,material,hole=0):
    return (0,*center,*axis,radius,depth,hole,*material)

def rod(a,b,radius,material):
    return (1,*a,*b,radius,0,0,*material)

def brick(center,size,material,angle=0):
    return (2,*center,*size,angle,0,0,*material)

def ball(center,radius,material):
    return (3,*center,0,0,0,radius,0,0,*material)
