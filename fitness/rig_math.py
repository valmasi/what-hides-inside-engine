"""Rigid arm geometry: each wrist and fist remains part of one immutable arm."""
import math
CYCLE=1.2
def angle(t,side):
    return side*8.0*math.sin(2*math.pi*t/CYCLE)
def rotate_point(point,pivot,degrees):
    a=math.radians(degrees); c,s=math.cos(a),math.sin(a)
    x,y=point[0]-pivot[0],point[1]-pivot[1]
    return (pivot[0]+c*x-s*y,pivot[1]+s*x+c*y)
