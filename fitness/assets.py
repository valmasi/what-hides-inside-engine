"""Validate reviewed movement assets and build a cloud FFmpeg assembly command."""
import hashlib, json, subprocess
from pathlib import Path

MOVES = {"march", "step-touch", "heel-dig", "knee-lift", "mini-squat"}

def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()

def approved_asset(root, move, entry):
    if move not in MOVES: raise ValueError("Unknown movement")
    base = Path(root).resolve()
    path = (base / entry["file"]).resolve()
    if not path.is_relative_to(base): raise ValueError("Asset escapes library")
    if not path.is_file() or digest(path) != entry["sha256"]:
        raise ValueError("Missing or changed asset")
    checks = entry.get("reviews", {})
    for check in ("rights", "exercise_form", "visual_quality"):
        review = checks.get(check, {})
        if review.get("sha256") != entry["sha256"] or review.get("approved") is not True:
            raise ValueError("Missing hash-bound review: " + check)
        if not review.get("reviewer") or review["reviewer"] == entry.get("producer"):
            raise ValueError("Independent reviewer required")
    return path

def assemble(job, library, root, output, ffmpeg="ffmpeg"):
    """Repeat already reviewed cycles only; never synthesise unknown exercise form."""
    sources = [approved_asset(root, m, library[m]) for m in job["moves"]]
    if job["kind"] != "routine": raise ValueError("Portrait Short needs its own composition")
    cmd=[ffmpeg,"-y"]
    for path in sources: cmd += ["-stream_loop","-1","-i",str(path)]
    filters=[]
    for i in range(len(sources)):
        filters += [f"[{i}:v]trim=duration=45,setpts=PTS-STARTPTS,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,setsar=1[w{i}]",
            f"color=c=0x171b39:s=1920x1080:r=30:d=15,drawtext=text='Recovery - breathe at your pace':fontcolor=white:fontsize=48:x=(w-tw)/2:y=(h-th)/2[r{i}]"]
    inputs="".join(f"[w{i}][r{i}]" for i in range(len(sources)))
    filters += [inputs+f"concat=n={len(sources)*2}:v=1:a=0[out]"]
    cmd += ["-filter_complex",";".join(filters),"-map","[out]","-an","-c:v","libx264",
        "-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
    return cmd

if __name__ == "__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--job",required=True); p.add_argument("--library",required=True)
    p.add_argument("--root",required=True); p.add_argument("--output",required=True)
    p.add_argument("--execute",action="store_true")
    a=p.parse_args()
    cmd=assemble(json.loads(Path(a.job).read_text()),json.loads(Path(a.library).read_text()),
                 a.root,a.output)
    if a.execute: subprocess.run(cmd,check=True)
    else: print(json.dumps(cmd))
