"""Music lab: upbeat instrumental beds from ACE-Step 1.5 (MIT; model card: generated music may be used commercially),
run on a CPU runner with the language-model planner off (DiT only, turbo, 8 steps).

    python lab/music_lab.py <ace-step checkout> <run_id> [seconds]

Uploads music-lab/<run>/<NN>-<label>.mp3 to R2 with a JSON of prompts, seeds and compute time.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

TRACKS = [
    ("bright-pop", 120, "C Major", "upbeat energetic electronic pop instrumental, bright synth plucks, punchy drums, groovy bass, "
                                   "positive and curious mood, modern YouTube explainer background music, no vocals"),
    ("funky-bounce", 112, "G Major", "playful funky instrumental, slap bass, hand claps, bright brass stabs and marimba, "
                                     "cheerful and bouncy, feel-good, no vocals"),
    ("uplifting-drive", 124, "D Major", "uplifting indie electronic instrumental, driving four-on-the-floor beat, shimmering guitars "
                                        "and synth arpeggios, optimistic and energetic, no vocals"),
]


def main():
    ace, run = Path(sys.argv[1]).resolve(), sys.argv[2]
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 60
    sys.path.insert(0, str(ace))
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    from studio.storage import Gateway

    out = Path("build/music-lab").resolve()
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    dit = AceStepHandler()
    status = dit.initialize_service(project_root=str(ace), config_path="acestep-v15-turbo", device="cpu")
    print("init:", str(status)[:300], f"({time.time() - t0:.0f}s)", flush=True)
    llm = LLMHandler()  # not initialised: planner off (pure DiT mode)
    gw, results = Gateway(), []
    for n, (label, bpm, key, caption) in enumerate(TRACKS, 1):
        t = time.time()
        params = GenerationParams(task_type="text2music", caption=caption, instrumental=True, lyrics="[Instrumental]",
                                  duration=seconds, bpm=bpm, keyscale=key, inference_steps=8, shift=3.0, seed=1000 + n,
                                  thinking=False)
        res = generate_music(dit, llm, params, GenerationConfig(batch_size=1, audio_format="wav"), save_dir=str(out / label))
        if not getattr(res, "success", False) or not res.audios:
            print(f"{label}: FAILED {getattr(res, 'error', res)}"[:400], flush=True)
            continue
        src = Path(res.audios[0]["path"])
        mp3 = out / f"{n:02d}-{label}.mp3"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "192k",
                        str(mp3)], check=True)
        gw.put(mp3, f"music-lab/{run}/{mp3.name}")
        r = {"file": mp3.name, "label": label, "bpm": bpm, "key": key, "caption": caption, "seed": 1000 + n,
             "seconds": seconds, "compute_s": round(time.time() - t, 1)}
        results.append(r)
        print(json.dumps(r), flush=True)
    (out / "music.json").write_text(json.dumps(results, indent=1))
    gw.put(out / "music.json", f"music-lab-meta/{run}/music.json")
    if not results:
        raise SystemExit("No track generated.")


if __name__ == "__main__":
    main()
