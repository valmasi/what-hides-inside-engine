"""Package the rendered cycle and save its review and editable source privately."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from studio.storage import Gateway

out = Path("build/fitness-3d")
front, side = (out / view / "frame-%04d.png" for view in ("front", "side"))
video = out / "quest-fit-3d-march.mp4"
subprocess.run([
    "ffmpeg", "-hide_banner", "-v", "error", "-y",
    "-stream_loop", "-1", "-framerate", "30", "-start_number", "1", "-i", str(front),
    "-stream_loop", "-1", "-framerate", "30", "-start_number", "1", "-i", str(side),
    "-stream_loop", "-1", "-i", "assets/music/bright-pop.mp3",
    "-filter_complex", "[0:v][1:v]hstack=inputs=2,drawbox=x=599:y=0:w=2:h=ih:color=0x8b653d:t=fill,"
    "drawtext=text='FRONT':x=24:y=24:fontsize=22:fontcolor=white,"
    "drawtext=text='SIDE':x=624:y=24:fontsize=22:fontcolor=white",
    "-map", "2:a:0", "-t", "12", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
    "-af", "volume=0.6,loudnorm=I=-16:TP=-2:LRA=7", "-c:a", "aac", "-b:a", "160k",
    "-movflags", "+faststart", str(video)
], check=True)
probe = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)
]))
v = next(s for s in probe["streams"] if s["codec_type"] == "video")
assert (v["width"], v["height"], v["r_frame_rate"]) == (1200, 720, "30/1")
assert int(v["nb_frames"]) == 360 and any(s["codec_type"] == "audio" for s in probe["streams"])
assert abs(float(probe["format"]["duration"])-12)<.1

g = Gateway()
run_id = os.environ["GITHUB_RUN_ID"]
prefix = "fitness/3d-march/" + run_id
files = [video, out/"motion-qa.json"]
for view in ("front", "side"):
    p = out/f"{view}-peak.png"
    p.write_bytes((out/view/"frame-0011.png").read_bytes())
    files.append(p)
objects = [g.put(path, prefix+"/"+path.name) for path in files]
source = out/"quest-fit-march.blend"
project = g.put(source, "fitness/3d-source/"+run_id+"/quest-fit-march.blend")
record = {
    "type":"3d-skinned-march",
    "run":run_id,
    "supersedes":"47580993135",
    "review_url":g.sign(prefix),
    "sha256":hashlib.sha256(video.read_bytes()).hexdigest(),
    "duration_seconds":12,
    "source":project,
    "objects":objects,
    "motion_qa":json.loads((out/"motion-qa.json").read_text()),
    "release_ready":False,
}
target = Path("private/records/fitness")/f"motion-{run_id}.json"
target.parent.mkdir(parents=True,exist_ok=True)
target.write_text(json.dumps(record,indent=2)+"\n")
print("Private 3D motion review and editable Blender source stored.")
