"""Cloud-only eight-key-pose animation study, deliberately not a release workout."""
import hashlib, json, os, subprocess, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def run():
    started=time.monotonic()
    out=Path("build/fitness-motion"); out.mkdir(parents=True,exist_ok=True)
    source=Path("private/assets/fitness/original-host-march-atlas-v1.png")
    atlas=Image.open(source).convert("RGBA")
    if atlas.getextrema()[3][0] == 255: raise ValueError("Atlas has no transparency")
    w,h=atlas.size
    def font(size):
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",size)
    bg=Image.new("RGB",(1280,720))
    d=ImageDraw.Draw(bg)
    for y in range(720):
        f=y/720
        d.line((0,y,1280,y), fill=(int(9+10*f),int(27+13*f),int(34+13*f)))
    d.ellipse((340,615,940,680),fill="#193d42",outline="#54817d",width=2)
    d.line((64,102,1216,102), fill="#ce9862",width=2)
    d.text((64,35),"DAILY QUEST FIT",font=font(34),fill="#f8e7d3")
    d.text((68,159),"MARCH",font=font(45),fill="#ffffff")
    d.text((68,220),"MOTION STUDY",font=font(20),fill="#d6a16b")
    for y,text in [(295,"Original host"),(333,"8 key poses"),(371,"100 steps/min*")]:
        d.text((68,y),text,font=font(21),fill="#a6c4c2")
    d.text((930,189),"PREVIEW",font=font(24),fill="#d6a16b")
    d.text((930,240),"Form review",font=font(20),fill="#ffffff")
    d.text((930,275),"pending",font=font(20),fill="#ffffff")
    d.text((64,685),"*Timing target only. Not a follow-along workout.",font=font(17),fill="#a6c4c2")
    for i in range(8):
        c,r=i%4,i//4
        pose=atlas.crop((round(c*w/4),round(r*h/2),round((c+1)*w/4),round((r+1)*h/2)))
        pose=pose.resize((600,600),Image.Resampling.LANCZOS)
        frame=bg.copy().convert("RGBA")
        frame.alpha_composite(pose,(340,55))
        frame.convert("RGB").save(out/f"pose-{i:02d}.png")
    video=out/"motion-test.mp4"
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y",
        "-stream_loop","-1","-framerate","20/3","-i",str(out/"pose-%02d.png"),
        "-stream_loop","-1","-i","assets/music/bright-pop.mp3",
        "-t","12","-vf","fps=30","-af","volume=0.5,loudnorm=I=-16:TP=-2:LRA=7",
        "-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","192k","-movflags","+faststart",str(video)],check=True)
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
        "-show_format","-of","json",str(video)]))
    stream=next(s for s in probe["streams"] if s["codec_type"]=="video")
    assert stream["width"]==1280 and stream["height"]==720
    assert stream["r_frame_rate"]=="30/1"
    assert abs(float(probe["format"]["duration"])-12)<0.2
    assert any(s["codec_type"]=="audio" for s in probe["streams"])
    from studio.storage import Gateway
    gateway=Gateway()
    prefix="fitness/motion-study/"+os.environ["GITHUB_RUN_ID"]
    stored=[]
    for path in [video,out/"pose-02.png",out/"pose-06.png"]:
        stored.append(gateway.put(path,prefix+"/"+path.name))
    digest=hashlib.sha256(video.read_bytes()).hexdigest()
    record={"type":"key-pose-motion-study","sha256":digest,"duration":12,
        "width":1280,"height":720,"container_fps":30,"unique_key_poses":8,
        "cycle_seconds":1.2,"voice":None,"music":"bright-pop","render_seconds":round(time.monotonic()-started,2),
        "technical_checks":"pass","exercise_form_review":"pending","owner_review":"pending",
        "release_ready":False,"objects":stored,
        "video_url":gateway.sign(prefix+"/motion-test.mp4"),
        "frame_urls":[gateway.sign(prefix+"/pose-02.png"),gateway.sign(prefix+"/pose-06.png")],
        "limits":["8-key-pose study, not smooth final rig animation","No narration",
            "AI key-pose anatomy and grounded feet need independent review",
            "Atlas may have edge artifacts; final cleanup required"]}
    target=Path("private/records/fitness/motion-"+os.environ["GITHUB_RUN_ID"]+".json")
    target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(record,indent=2))
    print("Private motion-study record stored. Release remains blocked.")

if __name__=="__main__": run()
