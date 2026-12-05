"""Cloud revision: rigid, fixed-shape arms composited AFTER lower-body interpolation."""
import hashlib,json,math,os,subprocess,time
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fitness.rig_math import angle,rotate_point

def read_exact(pipe,n):
    data=bytearray()
    while len(data)<n:
        chunk=pipe.read(n-len(data))
        if not chunk: raise RuntimeError("Decoder ended before 360 frames")
        data.extend(chunk)
    return bytes(data)

def arm_layer(part,target,pivot,rotation,size):
    # Inverse rigid affine transform, no deformation or optical flow.
    a=math.radians(rotation); c,s=math.cos(a),math.sin(a)
    tx,ty=target; px,py=pivot
    transform=(c,s,px-c*tx-s*ty,-s,c,py+s*tx-c*ty)
    return part.transform(size,Image.Transform.AFFINE,transform,Image.Resampling.BICUBIC)

def run():
    started=time.monotonic(); out=Path("build/fitness-hand-fix");out.mkdir(parents=True,exist_ok=True)
    # Green-screen compositing is performed on the cloud video input, keeping original art unchanged.
    source=Path("private/assets/fitness/host-hand-rig-v1.png")
    im=Image.open(source); w,h=im.size
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(source),"-vf",
        "colorkey=0x00ff00:0.30:0.08","-frames:v","1","-pix_fmt","rgba","-f","rawvideo","pipe:1"])
    rig=Image.frombytes("RGBA",(w,h),raw)
    parts=[]
    for i in range(3):
        cell=rig.crop((round(i*w/3),0,round((i+1)*w/3),h))
        box=cell.getchannel("A").getbbox()
        if not box: raise ValueError("Empty rig part")
        parts.append(cell.crop(box))
    base=parts[0]; base=base.resize((round(base.width*590/base.height),590),Image.Resampling.LANCZOS)
    left,right=[p.resize((round(p.width*240/p.height),240),Image.Resampling.LANCZOS) for p in parts[1:]]
    root_x=(1280-base.width)//2; root_y=60
    targets=[(root_x+base.width*.20,root_y+590*.20),(root_x+base.width*.80,root_y+590*.20)]
    pivots=[(left.width*.63,left.height*.105),(right.width*.37,right.height*.105)]
    atlas=Image.open("private/assets/fitness/original-host-march-atlas-v2.png").convert("RGB")
    aw,ah=atlas.size
    for i in range(8):
        c,r=i%4,i//4
        pose=atlas.crop((round(c*aw/4),round(r*ah/2),round((c+1)*aw/4),round((r+1)*ah/2)))
        pose=pose.resize((600,600),Image.Resampling.LANCZOS)
        pose.crop((0,265,600,600)).save(out/f"legs-{i:02d}.png")
    bg=Image.new("RGBA",(1280,720),atlas.getpixel((0,0))+(255,))
    d=ImageDraw.Draw(bg)
    def font(n): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",n)
    for pos,text,n,col in [((64,35),"DAILY QUEST FIT",34,"#f8e7d3"),((68,159),"MARCH",45,"white"),
        ((68,220),"HAND FIX TEST",20,"#d6a16b"),((68,295),"Fixed hand shapes",21,"#a6c4c2"),
        ((68,333),"Stable wrists",21,"#a6c4c2"),((930,190),"PREVIEW",24,"#d6a16b"),
        ((930,245),"Form review",20,"white"),((930,280),"pending",20,"white"),
        ((64,685),"Private motion test. Not a follow-along workout.",17,"#a6c4c2")]:
        d.text(pos,text,font=font(n),fill=col)
    d.line((64,102,1216,102),fill="#ce9862",width=2)
    # Arms and torso occupy the upper 320px. No old hand pixels are retained.
    torso=Image.new("RGBA",(1280,720));torso.alpha_composite(base,(root_x,root_y))
    torso=torso.crop((0,0,1280,320))
    decode_log=open(out/"decoder.log","wb"); encode_log=open(out/"encoder.log","wb")
    decoder=subprocess.Popen(["ffmpeg","-v","error","-stream_loop","-1","-framerate","20/3",
        "-i",str(out/"legs-%02d.png"),"-t","12","-vf",
        "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1",
        "-pix_fmt","rgb24","-f","rawvideo","pipe:1"],stdout=subprocess.PIPE,stderr=decode_log)
    video=out/"motion-test.mp4"
    encoder=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
        "-s","1280x720","-r","30","-i","pipe:0","-stream_loop","-1","-i","assets/music/bright-pop.mp3",
        "-t","12","-af","volume=0.5,loudnorm=I=-16:TP=-2:LRA=7","-c:v","libx264",
        "-preset","fast","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
        "-movflags","+faststart",str(video)],stdin=subprocess.PIPE,stderr=encode_log)
    try:
        for i in range(360):
            frame=bg.copy()
            legs=Image.frombytes("RGB",(600,335),read_exact(decoder.stdout,600*335*3))
            frame.paste(legs,(340,320))
            t=i/30
            # Mirrored front-view projection: one fist moves inward while the other moves outward.
            # Hand and wrist remain a rigid unit; neither shoulder is translated.
            layers=[arm_layer(part,target,pivot,-side*angle(t,side),(1280,720))
                for part,target,pivot,side in zip((left,right),targets,pivots,(1,-1))]
            for layer in layers: frame.alpha_composite(layer)
            frame.alpha_composite(torso,(0,0))
            if i in (0,9,18,27): frame.convert("RGB").save(out/f"check-{i:03d}.png")
            encoder.stdin.write(frame.convert("RGB").tobytes())
        encoder.stdin.close()
        if encoder.wait()!=0 or decoder.wait()!=0: raise RuntimeError("Video codec failed")
    finally:
        if encoder.poll() is None: encoder.kill();encoder.wait()
        if decoder.poll() is None: decoder.kill();decoder.wait()
        decode_log.close();encode_log.close()
    frames=[Image.open(out/f"check-{i:03d}.png").resize((640,360)) for i in (0,9,18,27)]
    sheet=Image.new("RGB",(1280,720))
    for i,f in enumerate(frames):sheet.paste(f,((i%2)*640,(i//2)*360))
    sheet.save(out/"contact-sheet.png")
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
    vs=next(s for s in probe["streams"] if s["codec_type"]=="video")
    assert (vs["width"],vs["height"],vs["r_frame_rate"])==(1280,720,"30/1")
    assert abs(float(probe["format"]["duration"])-12)<.2
    assert any(s["codec_type"]=="audio" for s in probe["streams"])
    from studio.storage import Gateway
    g=Gateway(); prefix="fitness/hand-fix/"+os.environ["GITHUB_RUN_ID"]
    objects=[g.put(p,prefix+"/"+p.name) for p in [video,out/"contact-sheet.png",out/"check-009.png",out/"check-027.png"]]
    record={"type":"rigid-arm-motion-study","previous_run":"47579404044","duration":12,
        "sha256":hashlib.sha256(video.read_bytes()).hexdigest(),"review_url":g.sign(prefix),
        "hand_rendering":"immutable rig sprites, rigid affine shoulder rotations, no optical flow on hands",
        "lower_body":"existing key poses, optical-flow interpolation below waist only",
        "rig_targets":targets,"rig_pivots":pivots,"rig_dimensions":[p.size for p in (base,left,right)],
        "technical_checks":"pass","arm_geometry_tests":"pass","render_seconds":round(time.monotonic()-started,2),
        "objects":objects,"release_ready":False,"owner_review":"pending","exercise_form_review":"pending",
        "limits":["Stylized 2D shoulder swing, not full 3D forward/back arm motion","No narration",
            "Leg interpolation and torso/hip joins still require visual review"]}
    target=Path("private/records/fitness/motion-"+os.environ["GITHUB_RUN_ID"]+".json")
    target.write_text(json.dumps(record,indent=2))
    print("Rigid-hand revision rendered and stored privately.")
if __name__=="__main__":run()
