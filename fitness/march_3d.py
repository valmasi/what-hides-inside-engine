"""Daily Quest Fit. Build and bake a reusable Blender march from a skinned CC0 base."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

FPS, FRAMES = 30, 42
OUT = Path("build/fitness-3d").resolve()
ASSET_SHA = "a466828c67a4acc9b2413212ce6d9cde235e3aed9b675680c14fd9673858f118"
UP = Vector((0, 0, 1))


def unit(v):
    if v.length < 1e-8:
        raise ValueError("Degenerate direction")
    return v.normalized()


def solve_knee(hip, foot, upper, lower, forward):
    """Circle intersection for a fixed-length limb, with a forward knee pole."""
    axis = unit(foot - hip)
    distance = (foot - hip).length
    if not abs(upper - lower) + 1e-6 < distance < upper + lower - 1e-6:
        raise ValueError(f"Unreachable foot goal: {distance:.5f} versus {upper+lower:.5f}")
    along = (upper**2 - lower**2 + distance**2) / (2 * distance)
    pole = unit(forward - axis * forward.dot(axis))
    return hip + along * axis + math.sqrt(max(0, upper**2 - along**2)) * pole


def material(name, color, roughness=.58, metal=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    return mat


def sphere(name, center, axis, radii, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = unit(axis).to_track_quat("Z", "Y")
    obj.scale = radii
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def attach(obj, rig, joint):
    bpy.context.view_layer.update()
    saved_world = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = joint
    bpy.context.view_layer.update()
    obj.matrix_world = saved_world
    bpy.context.view_layer.update()
    if max((obj.matrix_world[i][j]-saved_world[i][j]).__abs__()
           for i in range(4) for j in range(4)) > 0.0001:
        raise ValueError(f"Attachment changed authored transform: {obj.name}")


def build(asset):
    if hashlib.sha256(asset.read_bytes()).hexdigest() != ASSET_SHA:
        raise ValueError("CC0 source checksum mismatch")
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(asset))
    rig = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    rig.animation_data_clear()
    for mesh in meshes:
        mesh.animation_data_clear()
    joints = rig.pose.bones
    rest = {b.name: b.bone.matrix_local.copy() for b in joints}
    world = rig.matrix_world.copy()
    basis = world.to_3x3()
    inv = basis.inverted()
    points = {name: world @ m.translation for name, m in rest.items()}
    forward = points["ball_l"] - points["foot_l"]
    forward.z = 0
    forward = unit(forward)
    lateral = points["thigh_l"] - points["thigh_r"]
    lateral.z = 0
    lateral = unit(lateral)
    all_points = [obj.matrix_world @ v.co for obj in meshes for v in obj.data.vertices]
    ground = min(p.z for p in all_points)
    height = max(p.z for p in all_points) - ground
    if not .5 < height < 4:
        raise ValueError(f"Unexpected model height: {height:.3f}")
    center = points["pelvis"].copy()
    center.z = ground
    print(f"Rig: {len(joints)} joints, height {height:.3f}, forward {tuple(forward)}", flush=True)

    teal = material("Quest teal vest", (.009, .072, .081))
    dark = material("Charcoal training trousers", (.026, .031, .041))
    copper = material("Copper trim", (.43, .16, .035), .36, .28)
    shoe = material("Teal trainers", (.016, .047, .053))
    sole = material("Trainer soles", (.09, .075, .063))
    hair = material("Espresso quiff", (.045, .019, .010), .42)
    highlight = material("Silver temple streak", (.25, .27, .29), .42)
    waist_z = points["pelvis"].z + .042 * height
    neck_z = points["neck_01"].z
    foot_z = points["foot_l"].z
    chest_x = abs((points["upperarm_l"] - center).dot(lateral))
    for obj in meshes:
        slots = (teal, dark, copper, shoe, sole)
        initial = len(obj.data.materials)
        for mat in slots:
            obj.data.materials.append(mat)
        for f in obj.data.polygons:
            p = obj.matrix_world @ f.center
            dx = abs((p - center).dot(lateral))
            if p.z < ground + .012 * height:
                f.material_index = initial + 4
            elif p.z < foot_z + .017 * height:
                f.material_index = initial + 3
            elif p.z < waist_z:
                f.material_index = initial + 1
            elif dx < chest_x * .90 and p.z < neck_z - .010 * height:
                # Copper zipper follows the middle of the front of the vest.
                is_zip = dx < .008 * height and (p - center).dot(forward) > .045 * height
                f.material_index = initial + (2 if is_zip else 0)

    head_center = points["Head"].copy()
    head_center.z = ground + .937 * height
    sphere("Hair cap", head_center - .013 * height * forward, UP,
           (.066 * height, .068 * height, .061 * height), hair)
    attach(bpy.context.object, rig, "Head")
    for i in range(7):
        x = (i - 3) * .014 * height
        p = head_center + x * lateral + (.015 - abs(i-3)*.003) * height * forward + .040 * height * UP
        obj = sphere(f"Swept lock {i+1}", p, .85*lateral - .4*forward + .45*UP,
                     (.017*height, .012*height, (.036-abs(i-3)*.002)*height),
                     highlight if i == 1 else hair)
        attach(obj, rig, "Head")

    def update():
        bpy.context.view_layer.update()

    def position(name):
        return world @ joints[name].head

    def aim(name, child, world_goal):
        bone = joints[name]
        transform = bone.matrix.copy()
        joint = transform.translation.copy()
        source = joints[child].head - joint
        target = inv @ (world_goal - position(name))
        rotation = unit(source).rotation_difference(unit(target))
        rotated = rotation.to_matrix().to_4x4() @ transform
        rotated.translation = joint
        bone.matrix = rotated
        update()

    def spin(name, axis, radians):
        bone = joints[name]
        transform = bone.matrix.copy()
        rotated = Quaternion(unit(inv @ axis), radians).to_matrix().to_4x4() @ transform
        rotated.translation = transform.translation
        bone.matrix = rotated
        update()

    leg = {}
    for side in ("l", "r"):
        hip, knee, ankle = (points[f"{n}_{side}"] for n in ("thigh", "calf", "foot"))
        leg[side] = (ankle, (hip-knee).length, (knee-ankle).length)
    metrics = {"ankle_error_m": 0.0, "planted_drift_m": 0.0, "limb_length_error_m":0.0,
               "wrist_max_step_m":0.0, "validated_frames":FRAMES}
    samples = []
    previous_hand = {}
    for frame in range(1, FRAMES+2):
        phase = (frame-1)/FRAMES
        circle = phase * math.tau
        for bone in joints:
            bone.rotation_mode = "QUATERNION"
            bone.matrix_basis = Matrix.Identity(4)
        update()
        pelvis = joints["pelvis"].matrix.copy()
        pelvis.translation += inv @ (
            -.036*height*math.sin(circle)*lateral
            - (.029+.007*math.cos(2*circle))*height*UP
            + .012*height*forward)
        joints["pelvis"].matrix = pelvis
        update()
        spin("spine_02", UP, math.radians(5)*math.sin(circle))
        spin("spine_03", forward, math.radians(2)*math.sin(circle))
        spin("Head", UP, -math.radians(5)*math.sin(circle))
        row = {}
        for index, side in enumerate(("l","r")):
            p = (phase + .5*index) % 1
            swing = math.sin(math.pi * p / .46)**2 if p < .46 else 0
            drive = math.sin(circle + index*math.pi)
            sign = 1 if index == 0 else -1
            # Both starting and finishing derivatives of the step are zero at contact.
            foot, upper, lower = leg[side]
            goal = foot + swing * height * (.108*UP + .082*forward)
            thigh, calf, ankle = (f"{n}_{side}" for n in ("thigh", "calf", "foot"))
            hip = position(thigh)
            knee = solve_knee(hip, goal, upper, lower, forward)
            aim(thigh, calf, knee)
            aim(calf, ankle, goal)
            foot_matrix = rest[ankle].copy()
            foot_matrix.translation = joints[ankle].head.copy()
            joints[ankle].matrix = foot_matrix
            update()
            error = (position(ankle)-goal).length
            metrics["ankle_error_m"] = max(metrics["ankle_error_m"],error)
            if swing < 1e-9:
                metrics["planted_drift_m"] = max(metrics["planted_drift_m"],(position(ankle)-foot).length)
            residual = abs((position(ankle)-position(calf)).length-lower)
            metrics["limb_length_error_m"] = max(metrics["limb_length_error_m"],residual)

            shoulder, elbow, wrist = (f"{n}_{side}" for n in ("upperarm","lowerarm","hand"))
            theta = math.radians(4 - 23*drive)
            flex = math.radians(30 - 13*drive)
            upper_dir = unit(math.sin(theta)*forward - math.cos(theta)*UP + sign*.13*lateral)
            lower_dir = unit(math.sin(theta+flex)*forward - math.cos(theta+flex)*UP - sign*.13*lateral)
            aim(shoulder, elbow, position(shoulder)+upper_dir)
            aim(elbow, wrist, position(elbow)+lower_dir)
            index_bone = f"index_01_{side}"
            pinky_bone = f"pinky_01_{side}"
            # Keep the hand inline with the forearm while checking each real finger is present.
            across = unit(position(index_bone) - position(pinky_bone))
            knuckle = (position(index_bone)+position(pinky_bone))*.5
            palm_axis = unit(knuckle-position(wrist))
            spin(wrist, across, math.radians(3)*drive)
            # Fixed anatomical grip. Roll each finger joint towards the palm's tangent plane.
            normal = unit(palm_axis.cross(across)) * sign
            # Imported palm faces approximately toward the thigh in this relaxed march.
            if normal.dot(-sign*lateral) < 0:
                normal.negate()
            for finger in ("index","middle","ring","pinky"):
                for j, degrees in enumerate((17, 22, 12), start=1):
                    name = f"{finger}_{j:02d}_{side}"
                    bone = joints[name]
                    if bone.children:
                        ray = unit(position(bone.children[0].name)-position(name))
                        axis = ray.cross(normal)
                        if axis.length > .05:
                            spin(name, axis, math.radians(degrees))

            hand_pos = position(wrist)
            if side in previous_hand:
                metrics["wrist_max_step_m"] = max(metrics["wrist_max_step_m"],
                                                  (hand_pos-previous_hand[side]).length)
            previous_hand[side] = hand_pos.copy()
            row[side] = {"ankle": list(position(ankle)), "wrist": list(hand_pos), "planted": swing < 1e-9}
        for bone in joints:
            bone.keyframe_insert("location",frame=frame,group=bone.name)
            bone.keyframe_insert("rotation_quaternion",frame=frame,group=bone.name)
            bone.keyframe_insert("scale",frame=frame,group=bone.name)
        samples.append(row)
    seam = max((Vector(samples[0][side][joint])-Vector(samples[-1][side][joint])).length
               for side in ("l","r") for joint in ("ankle","wrist"))
    metrics["loop_seam_m"] = seam
    assert metrics["ankle_error_m"] < .004, metrics
    assert metrics["planted_drift_m"] < .004, metrics
    assert metrics["limb_length_error_m"] < .004, metrics
    assert seam < .001 and metrics["wrist_max_step_m"] < .06, metrics
    print(f"Motion QA: {metrics}", flush=True)
    (OUT/"motion-qa.json").write_text(json.dumps(metrics, indent=2)+"\n")
    action = rig.animation_data.action
    action.name = "Quest Fit / grounded march / 42 frame cycle"
    if hasattr(action,"fcurves"):
        for curve in action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "LINEAR"
            curve.modifiers.new("CYCLES")

    scene = bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.samples=6
    scene.cycles.max_bounces=3
    scene.cycles.diffuse_bounces=1
    scene.cycles.glossy_bounces=1
    scene.render.use_persistent_data=True
    scene.cycles.use_denoising=True
    scene.render.threads_mode="FIXED"
    scene.render.threads=4
    scene.render.resolution_x=600
    scene.render.resolution_y=720
    scene.render.resolution_percentage=100
    scene.render.fps=FPS
    scene.frame_start, scene.frame_end = 1, FRAMES
    scene.render.image_settings.file_format = "PNG"
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.040,.063,.081,1)
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.42
    floor=material("Studio dark teal",(.014,.037,.047),.66)
    platform=material("Platform",(.035,.084,.097),.54)
    bpy.ops.mesh.primitive_plane_add(size=200, location=center-.04*height*UP)
    bpy.context.object.data.materials.append(floor)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=.61*height,depth=.042*height,
                                          location=center-.0211*height*UP)
    bpy.context.object.data.materials.append(platform)
    bpy.ops.mesh.primitive_torus_add(major_segments=80,minor_segments=8,major_radius=.57*height,
        minor_radius=.0015*height,location=center+.001*height*UP)
    bpy.context.object.data.materials.append(copper)
    target = center + .515*height*UP
    for name, x, y, z, watts, size, tint in [
        ("Key",-.9,1.35,1.6,550,1.55,(1,.84,.67)),
        ("Fill",1.2,.65,.95,390,1.6,(.56,.83,1)),
        ("Rim",.35,-1.0,1.35,720,1.25,(1,.65,.36))]:
        pos=center+height*(x*lateral+y*forward+z*UP)
        bpy.ops.object.light_add(type="AREA",location=pos)
        obj=bpy.context.object
        obj.name=name
        obj.rotation_euler=(target-pos).to_track_quat("-Z","Y").to_euler()
        obj.data.energy=watts*height*height/3
        obj.data.shape="DISK"
        obj.data.size=size*height
        obj.data.color=tint
    for name, deg in [("front",12),("side",84)]:
        a=math.radians(deg)
        pos=target+height*2.8*(math.cos(a)*forward+math.sin(a)*lateral)+.035*height*UP
        bpy.ops.object.camera_add(location=pos)
        cam=bpy.context.object
        cam.name=f"Quest Fit {name}"
        cam.rotation_euler=(target-pos).to_track_quat("-Z","Y").to_euler()
        cam.data.type="ORTHO"
        cam.data.ortho_scale=1.24*height
        scene.camera=cam
    scene.frame_set(11)
    bpy.context.view_layer.update()
    for obj in scene.objects:
        if obj.name == "Hair cap" or obj.name.startswith("Swept lock"):
            if max(obj.dimensions) > .20 * height:
                raise ValueError(f"Hair mesh out of proportion at render pose: {obj.name}")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"quest-fit-march.blend"))

    for name in ("front","side"):
        scene.camera=bpy.data.objects[f"Quest Fit {name}"]
        prefix=OUT/name
        prefix.mkdir(exist_ok=True)
        scene.render.filepath=str(prefix/"frame-")
        bpy.ops.render.render(animation=True)


if __name__=="__main__":
    build(Path(sys.argv[sys.argv.index("--")+1]))
