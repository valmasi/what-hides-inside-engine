"""Blender Cycles, metre-independent Z-up miniatures. Render only data, never episode scripts."""
import bpy as b
from mathutils import Vector
import random, math, json, sys, os
from pathlib import Path
from math import radians as rad
from functools import lru_cache

@lru_cache(None)
def material(col):
    glow=col.startswith('+')
    col=col.lstrip('+')
    mat=b.data.materials.new(col)
    mat.use_nodes=True
    tree=mat.node_tree
    rgb=tuple((x/255)**2.2 for x in bytes.fromhex(col))+(1,)
    surface=tree.nodes.get('Principled BSDF')
    surface.inputs['Base Color'].default_value=rgb
    surface.inputs['Roughness'].default_value=.48
    surface.inputs['Specular IOR Level'].default_value=.18
    if glow:
        surface.inputs['Emission Color'].default_value=rgb
        surface.inputs['Emission Strength'].default_value=2
    if col in ('b3472e','214965','bb703d','bc4c34','276c6a','d5b264','def0da','32613e'):
        wave=tree.nodes.new('ShaderNodeTexWave')
        wave.bands_direction='Y'
        wave.inputs['Scale'].default_value=5
        rib=tree.nodes.new('ShaderNodeBump')
        rib.inputs['Strength'].default_value=.42
        rib.inputs['Distance'].default_value=.005
        tree.links.new(wave.outputs['Fac'],rib.inputs['Height'])
        tree.links.new(rib.outputs[0],surface.inputs['Normal'])
    if col in ('166278','104456','ebbc82','bd8758'):
        noise=tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=2.8 if col.startswith('1') else 1.3
        bump=tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.34
        bump.inputs['Distance'].default_value=.043
        tree.links.new(tree.nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs['Vector'])
        tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],surface.inputs['Normal'])
    return mat

def add(name,data,xyz,parent=None,angle=0):
    o=b.data.objects.new(name,data)
    scene.collection.objects.link(o)
    o.parent=parent
    o.location=xyz
    o.rotation_euler.z=rad(angle)
    return o

@lru_cache(None)
def mesh(kind,dims,col):
    x,y,z=[a*.5 for a in dims]
    if kind=='box': p=[(-x,-y),(x,-y),(x,y),(-x,y)]
    elif kind=='hull': p=[(-x*.8,-y),(x*.8,-y),(x,-y*.87),(x,y*.78),(x*.75,y*.91),(0,y),(-x*.75,y*.91),(-x,y*.78),(-x,-y*.87)]
    elif kind=='cyl': p=[(x*math.cos(i*math.pi/16),y*math.sin(i*math.pi/16)) for i in range(32)]
    else: raise ValueError('shape')
    n=len(p)
    verts=[(a,c,h) for h in (-z,z) for a,c in p]
    faces=[list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    m=b.data.meshes.new(kind)
    m.from_pydata(verts,[],faces)
    m.materials.append(material(col))
    m.update()
    return m

def box(parent,pos,size,col,kind='box',angle=0):
    return add(kind,mesh(kind,tuple(size),col),pos,parent,angle)

def ship(parent,small=False):
    rng=random.Random(92)
    box(parent,(0,0,.12),(1.5,10,.45),'08433e','hull')
    box(parent,(0,0,.033),(1.52,10.02,.13),'b0472f','hull')
    box(parent,(0,0,.36),(1.5,10,.06),'c8af77','hull')
    if not small:
        for row in range(-7,8):
            if row in (-6,3): continue
            for j in range(-3,4):
                h=rng.choice([.31,.38,.39,.46])
                box(parent,(j*.197,row*.57,.39+h/2),(.189,.54,h),rng.choice(['b3472e','214965','bb703d','bc4c34','276c6a','d5b264','def0da','32613e']))
        for y in [4.51,-4.68]:
            for x in (-.28,.28):
                box(parent,(x,y,.446),(.23,.21,.13),'4c5c64','cyl')
                box(parent,(x,y,.52),(.17,.17,.03),'e4ded1','cyl')
        for y in [-3.43,1.71]:
            box(parent,(0,y,.77),(.99,.48,.80),'dfd9bf')
            box(parent,(0,y,1.14),(1.44,.46,.12),'163245')
            box(parent,(0,y,1.22),(1.48,.51,.05),'f5efd5')
            for h in (.57,.73,.89,1.04):
                for j in range(-3,4):
                    box(parent,(j*.124,y+.244,h),(.066,.02,.044),'1c3341')
                    box(parent,(j*.124,y-.244,h),(.066,.02,.044),'1c3341')
            box(parent,(0,y,1.36),(.025,.025,.3),'e2dcc6')
    else:
        for k in range(-3,5):
            box(parent,(0,k*.91,.58),(1.23,.88,.48),'b2553d')
            box(parent,(0,k*.91,.86),(.65,.045,.07),'d4d3bd')
        box(parent,(0,.31,.88),(.085,7.2,.08),'dfd9bf')
        box(parent,(0,-3.6,1),(1.26,.54,.68),'efe3c9')

def tug(parent):
    box(parent,(0,0,.08),(.43,1.03,.24),'142736','hull')
    box(parent,(0,0,.22),(.44,1.03,.08),'e66332','hull')
    box(parent,(0,.08,.34),(.29,.41,.17),'e4e4dc')
    box(parent,(0,.1,.45),(.34,.34,.08),'132339')
    box(parent,(0,.1,.51),(.35,.35,.05),'fcaa42')
    box(parent,(0,0,.69),(.022,.022,.34),'eeeedd')

def build(data,framecount,preview,width):
    global scene
    material.cache_clear()
    mesh.cache_clear()
    b.ops.wm.read_factory_settings(use_empty=True)
    scene=b.context.scene
    r=scene.render
    r.engine='CYCLES'
    r.resolution_x=width
    r.resolution_y=round(width*16/9)
    r.resolution_percentage=100
    r.fps=24
    r.image_settings.file_format='PNG'
    r.image_settings.compression=10
    r.use_persistent_data=True
    scene.cycles.samples=3 if preview else 4
    scene.cycles.use_denoising=not preview
    scene.cycles.max_bounces=1
    scene.cycles.use_animated_seed=False
    scene.world=b.data.worlds.new('Cool fill')
    scene.world.color=(.48,.59,.76)
    scene.view_settings.look='AgX - Medium High Contrast'
    sun=b.data.lights.new('Afternoon','SUN')
    sun.energy=5.8
    sun.color=(1,.81,.58)
    sun.angle=rad(4)
    add('Sun',sun,(2,4,12)).rotation_euler=(rad(47),rad(-38),rad(12))
    for spec in data:
        kind,pos,size,col,angle,*rest=spec
        o=add(kind,None,pos,None,angle)
        if kind in ('ship','boat','tug'):
            if kind=='tug': tug(o)
            else: ship(o,kind=='boat')
            o.scale=size
        elif kind in ('box','cyl','hull'):
            box(o,(0,0,0),size,col,kind)
        elif kind=='type':
            font=b.data.curves.new('Type','FONT')
            font.body=col
            font.size=size[0]
            font.align_x='CENTER'
            font.align_y='CENTER'
            font.extrude=.006
            font.materials.append(material('+ffd27d'))
            add('Label',font,(0,0,0),o)
        else: raise ValueError('set object')
        if rest:
            end=rest[0]
            for f,xyz,a in [(1,pos,angle),(framecount,end[:3],end[3])]:
                o.location=xyz
                o.rotation_euler.z=rad(a)
                for key in ('location','rotation_euler'):o.keyframe_insert(key,frame=f)
    cam=add('Camera',b.data.cameras.new('Lens'),(0,0,1))
    scene.camera=cam
    cam.data.clip_end=1500
    cam.data.clip_start=.015
    return cam

def shot(beat,sets,n,start,path,preview=False,width=720):
    elements=[]
    for spec in sets[beat['set']]:
        if isinstance(spec,str): elements.extend(sets[spec])
        else: elements.append(spec)
    cam=build(elements,n,preview,width)
    for index,v in enumerate(beat['views']):
        eye,aim=Vector(v[:3]),Vector(v[3:6])
        delta=eye-aim
        cross=Vector((-delta.y,delta.x,0))
        if cross.length<.01: cross=Vector((delta.length*.32,0,0))
        lo,hi=(1,n//2) if not index else (n//2+1,n)
        for f,k in [(lo,-1),(hi,1)]:
            cam.location=aim+delta*(1-.077*k)+cross*(.096*k)
            cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=v[6]
            cam.data.dof.use_dof=True
            cam.data.dof.focus_distance=(aim-cam.location).length
            cam.data.dof.aperture_fstop=1.8 if delta.length<6 else 5.6
            for key in ('location','rotation_euler'): cam.keyframe_insert(key,frame=f)
            for key in ('lens','dof.focus_distance'):cam.data.keyframe_insert(key,frame=f)
    for obj in (cam,cam.data):
        for fc in obj.animation_data.action.fcurves:
            for p in fc.keyframe_points: p.interpolation='LINEAR'
    for f in ([n//4,3*n//4] if preview else range(1,n+1)):
        scene.frame_set(f)
        scene.render.filepath=str(path/f'{start+f-1:05}.png')
        b.ops.render.render(write_still=True)

def render(edition,out,counts,preview=False,width=720):
    out=Path(out).resolve()
    out.mkdir(exist_ok=True,parents=True)
    offset=0
    for i,(beat,n) in enumerate(zip(edition['beats'],counts)):
        if not preview or os.getenv('VIEWS','all')=='all' or str(i+1) in os.getenv('VIEWS').split(','):
            shot(beat,edition['sets'],n,offset,out,preview,width)
        offset+=n

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    d=json.loads(Path(args[0]).read_text())
    render(d,args[1],[100]*len(d['beats']),True,int(args[2]) if len(args)>2 else 270)
