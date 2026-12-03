"""Blind voice test: same script, every British Kokoro voice, shuffled letters, private review page."""
import json
import random
import subprocess
import sys
from pathlib import Path

import soundfile as sf

sys.path.insert(0, ".")
from studio.narrate import SR, synth  # noqa: E402
from studio.storage import Gateway  # noqa: E402

SCRIPT = ("Inside every mechanical watch is a spring, wound tight, slowly letting go. A chain of gears divides that energy "
          "into steady, measured steps. At the heart of it, the escapement releases the gear train one tooth at a time, "
          "while the balance wheel swings back and forth, around four times a second in many modern movements. "
          "Each swing lets the hands creep forward. No battery, no chip, just physics, released in tiny, precise packets.")
VOICES = ["bf_alice", "bf_emma", "bf_isabella", "bf_lily", "bm_daniel", "bm_fable", "bm_george", "bm_lewis"]
run = sys.argv[1]
out = Path("build/voice-test")
out.mkdir(parents=True, exist_ok=True)
letters = list("ABCDEFGH")
random.Random(run).shuffle(letters)
key, gw = {}, Gateway()
for v, L in zip(VOICES, letters):
    audio, _ = synth(SCRIPT, v, 1.0)
    wav = out / f"voice-{L}.wav"
    sf.write(wav, audio, SR)
    mp3 = out / f"voice-{L}.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "160k", str(mp3)], check=True)
    gw.put(mp3, f"voice-test/{run}/voice-{L}.mp3")
    key[L] = {"voice": v, "seconds": round(len(audio) / SR, 1)}
(out / "key.json").write_text(json.dumps(key, indent=1))
gw.put(out / "key.json", f"voice-test-key/{run}/key.json")  # separate prefix: not shown on the review page
print(f"## Voice blind test\n\nListen to A-H, pick your favourite, then tell Claude the letter.\n\n**Private review link (7 days):** {gw.sign(f'voice-test/{run}')}")
