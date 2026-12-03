"""Voice lab: the same energetic 30-second script in several open-source voices, for the owner to compare.

    python lab/voice_lab.py chatterbox <run_id>   # Chatterbox (MIT), built-in voice, expressive settings
    python lab/voice_lab.py qwen <run_id>         # Qwen3-TTS (Apache-2.0): preset English speakers + designed voices

Each sample goes to R2 as voice-lab/<run>/<NN>-<label>.mp3 (private; the summary job signs a review link).
Timings (seconds of compute per second of audio) are written to voice-lab/<run>/<family>.json so the
production choice can account for CPU cost. No real person's voice is cloned: only built-in or text-designed voices.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SCRIPT = [
    "Tap your card, and in less than half a second, a tiny radio conversation happens.",
    "But wait. Your card has no battery! So where does the power come from?",
    "The reader! Its antenna fills the air with a magnetic field, and a coil hidden in your card soaks up just enough energy to wake its chip.",
    "Then the chip answers with a one-time code that can never be used again.",
    "That's why a copied code is useless. Pretty clever for a piece of plastic, right?",
]
STYLE = ("Energetic, upbeat and friendly, like an enthusiastic science YouTuber talking to a curious friend. "
         "Smiling tone, lively pace, natural rises and falls, real excitement on the surprising moments.")
DESIGNS = {
    "british-man-designed": "A warm, energetic young British man in his late twenties with a clear, friendly London accent. "
                            "Enthusiastic science explainer, bright smiling tone, lively but clear pace, natural rises and "
                            "falls, sounds genuinely excited to share something surprising.",
    "british-woman-designed": "A bright, upbeat young British woman in her late twenties with a clear, friendly southern English "
                              "accent. Enthusiastic science explainer, warm smiling tone, lively but clear pace, expressive "
                              "intonation, sounds genuinely delighted by surprising facts.",
}
OUT = Path("build/voice-lab")


def save(label: str, chunks: list[np.ndarray], sr: int, n: int, compute_s: float, results: list):
    gap = np.zeros(int(sr * 0.18), dtype=np.float32)
    audio = np.concatenate([np.concatenate([c.astype(np.float32).reshape(-1), gap]) for c in chunks])
    audio = audio / max(1e-6, float(np.abs(audio).max())) * 0.89
    OUT.mkdir(parents=True, exist_ok=True)
    wav, mp3 = OUT / f"{n:02d}-{label}.wav", OUT / f"{n:02d}-{label}.mp3"
    sf.write(wav, audio, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5",
                    "-b:a", "160k", str(mp3)], check=True)
    secs = len(audio) / sr
    results.append({"file": mp3.name, "label": label, "audio_s": round(secs, 1), "compute_s": round(compute_s, 1),
                    "x_realtime": round(compute_s / secs, 2)})
    print(f"{mp3.name}: {secs:.1f}s audio in {compute_s:.0f}s compute", flush=True)


def chatterbox(results):
    import torch
    from chatterbox.tts import ChatterboxTTS

    torch.set_num_threads(os.cpu_count() or 4)
    m = ChatterboxTTS.from_pretrained(device="cpu")
    for n, (label, ex, cfg) in enumerate([("chatterbox-lively", 0.7, 0.3), ("chatterbox-very-lively", 0.9, 0.35)], 1):
        t = time.time()
        chunks = [m.generate(s, exaggeration=ex, cfg_weight=cfg).squeeze(0).numpy() for s in SCRIPT]
        save(label, chunks, m.sr, n, time.time() - t, results)


def qwen(results):
    import torch
    from qwen_tts import Qwen3TTSModel

    torch.set_num_threads(os.cpu_count() or 4)
    n = 10
    cv = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cpu", dtype=torch.float32)
    for spk in ("Ryan", "Aiden"):
        t = time.time()
        wavs, sr = cv.generate_custom_voice(text=SCRIPT, language=["English"] * len(SCRIPT), speaker=[spk] * len(SCRIPT),
                                            instruct=[STYLE] * len(SCRIPT))
        n += 1
        save(f"{spk.lower()}-preset", list(wavs), sr, n, time.time() - t, results)
    del cv
    vd = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    for label, desc in DESIGNS.items():
        t = time.time()
        wavs, sr = vd.generate_voice_design(text=SCRIPT, language=["English"] * len(SCRIPT), instruct=[desc] * len(SCRIPT))
        n += 1
        save(label, list(wavs), sr, n, time.time() - t, results)


if __name__ == "__main__":
    family, run = sys.argv[1], sys.argv[2]
    results: list = []
    try:
        {"chatterbox": chatterbox, "qwen": qwen}[family](results)
    finally:
        from studio.storage import Gateway

        gw = Gateway()
        for r in results:
            gw.put(OUT / r["file"], f"voice-lab/{run}/{r['file']}")
        (OUT / f"{family}.json").write_text(json.dumps(results, indent=1))
        gw.put(OUT / f"{family}.json", f"voice-lab-meta/{run}/{family}.json")
    print(json.dumps(results, indent=1))
