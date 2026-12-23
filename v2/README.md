# My Diary V2 · piston film lab

**Offline design study.** No channel access, publishing, scheduled job, production configuration, episode key or release approval. Keep media, sound inputs, reports and analytics outside the checkout. Stop on either PAUSE file. This directory depends on the sibling Prism sources in this revision. Use a scratch checkout with no secrets. It does not need YouTube, a GPU, paid assets or a network to render.

## Creative decision

Show the whole moving mechanism before moving in close. A macro start on the gold bearing made the motion legible but hid what was moving it. The open cylinder gives the close-up a purpose. At 8.4 seconds the pin becomes a bicycle pedal analogy. A second version puts the pin on the axis. With no moment arm, the push no longer produces a turn. Restore the offset, then trace the energy to the tyre and the road. The centred pin is a thought experiment.

Use **Studio 3D** to follow power through changes of direction. Keep **Blueprint** for comparisons where two positions have to line up precisely. A future test could change only that shot. Neither treatment is a proven audience winner.

### Audit at the branch point

- Prism already separates episode logic, preview, master validation and reviewed release. Its timed captions, style rotation, duplicate controls and secret boundary are valuable. Reuse those controls on any future integration.
- In the sample reviewed, several stories use similar dark front views, labels and arrows. Those can explain one relationship well. They give fewer cues about the depth of a shaft or how its axis changes. The block renderer gives true occlusion with a constrained box vocabulary. Round bearings and moving metal highlights need different geometry.
- A uses original section drawings on the existing Prism blueprint sheet and subtitle functions. B uses new perspective meshes. Both use this lab's clock, chapter overlay, editing and mix. The comparison tests two complete visual treatments. It cannot isolate the effect of lighting, camera, captions or materials individually.
- Production uses a synthetic voice treatment and a generated score. This study uses an independently prepared, synthetic English voice and a common stereo mix with timed mechanical, ignition and road cues. The exact sound is a private input. No model or private stem is distributed here. Voice generation for new stories remains separate.
- The four balanced formats and the separate fixed-time block slot remain unchanged. This study adds no slot. Do not interpret a design review as retention evidence.

## Reproduce in cloud scratch

Tested with Linux, Python 3.12, NumPy 2.3.5, Pillow 13, DejaVu core and extra, g++ 14.2 with C++17, FFmpeg and ffprobe 7.1.6 with libx264, AAC and ebur128. Use a fresh directory outside the checkout. Provide a reviewed, rights-cleared 55 s soundtrack aligned to lines.json. Either delivered portrait MP4 can supply it for a private rehearsal. Using AAC as input entails another encode. Prefer the original WAV for a matching master.

```sh
bash v2/demo.sh /private/mix.wav /private/new-output
python v2/hybrid.py /private/new-output
python v2/openings.py /private/new-output/openings.jpg
python v2/review.py > /private/new-output/blank-review.json
```

The optional hybrid keeps the 3D opening and switches to Blueprint from 8.4 to 17.8 seconds for the off-axis experiment. It returns to 3D on intake. The two rows in the opening comparison are full cutaway and macro at frames 0, 8, 16 and 29 without captions. The demo checks fixtures and geometry, renders A and B, assembles a side-by-side and a short silent five-view sample, then decodes all three full films. A failed step must stop the trial. Discard partial outputs. Review the complete decoded sound and pictures in sync before assessing them.

### Components and changes

| File | Responsibility |
| --- | --- |
| brief.json | Evergreen query, alternative titles, original visual hook, hypothesis, sources and draft metadata. No evidence of a search spike is claimed. |
| lines.json, story.py | Edit points, speech, captions, chapters and a single mechanical clock. The final time is a sentinel. Keep the question under three seconds and a complete spoken and visible answer by six. |
| control.py | Existing-style vector control, controlled pin experiment and plan view of the drive. |
| studio.hpp | CPU triangle rasterisation, depth test, bevels, materials, reflected studio strips, edge lights, contact darkening and camera transforms. |
| engine.cpp | Original procedural engine, cutaway, valve motion, particles, flywheel, clutch, final drive, wheels, car and moving street. |
| play.py, finish.py | Cached native compilation and fonts, streamed RGB frames into a four-thread encoder, reusable silent picture passes and paired audio. Reuse picture passes for sound-only changes. |
| lookbook.py | Same power stroke in five views. Cinematic engineering uses Studio, visual experiments use Blueprint, microscopic worlds use conceptual gas particles, motion graphics use flat vector forms and block 3D uses Prism boxes. Only A and B span the full story. |
| mix.py | Optional offline cue mixer for this edit, with gate-free speech compression, fades, high-pass filter and limiter. Requires SciPy and four 48 kHz stereo PCM16 files. Supply voice, score, machine cues, road cues and a new private WAV destination in order. Cues and gains are specific to the inputs. Listen and measure again after any edit. |
| check.py, review.py | Mechanical reference tests, sample rendering, final stream/decode checks and a separate digest-bound editorial rubric. No release output. |
| learning.py | Offline comparison of authorised, deduplicated public observations. No network or repository access. |

To revise timing, change the time list, speech, caption pairs, the corresponding native and control shot indices and the sound cues together. Match the physical model on both sides. Retest the first second and changes of shot. This is a working piston pipeline with reusable primitives. A new subject needs its own artwork, evidence, physical tests and speech.

### Evidence and limits

Use the references in brief.json. The US Department of Energy supports the petrol four-stroke sequence. NASA Glenn covers the crank, rod and force applied off axis. The transmission reference supplies the engaged clutch, propeller shaft and rear drive example. The Alaska Science Forum explains traction. The animation assumes a conventional petrol engine, ideal valve timing, a direct gear, straight travel and grip. Intake and exhaust timing, gas tracers and force arrows are explanatory. The final drive uses ten and forty rotating markers for an illustrative 4 to 1 reduction. Tooth shapes, clutch internals, bodywork and the differential are simplified. The artwork is unsuitable for engineering dimensions or assembly work.

The checks sweep 14,401 angles for rod length, stroke and clearance. They also check valve phase, drive direction, wheel distance, shot timing, source hosts, caption fit, sampled motion, frame count, audio identity and loudness. They do not prove every mesh is collision-free, interpret speech or validate the meaning of source material. Inspect bearings, valves, contact points, captions and the complete master manually. Hold any unresolved shot. Never use a successful decode as editorial approval.

Run the assessment in a private folder. Replace all nulls in the blank form, use distinct idea names, select one, and bind it to the exact file SHA-256. Use the command below only after watching and listening. Missing checks, scores below 90, fewer than five ideas, a topic below 21/25 or any topic dimension below four are holds. The tool cannot publish.

```sh
python v2/review.py /private/new-output/Piston-B-Studio.mp4 /private/assessment.json
```

## CPU measurements

One cloud CPU workspace, no accelerated rendering. These single runs include 1,650 portrait frames, 1080 × 1920, 30 fps, x264 veryfast CRF 16. Studio includes native compilation. Times exclude sound preparation, final mux, side-by-side and QA. Other work shared the host.

| Treatment | Elapsed | CPU incl. children | Parent peak | Largest child peak | Silent MP4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blueprint | 25.65 s | 78.55 s | 203 MiB | 330 MiB | 20.30 MB |
| Studio 3D | 225.23 s | 281.76 s | 67 MiB | 305 MiB | 27.16 MB |

Peaks are separate process measurements. These timings are not a runner quota estimate. The 111-frame sampler took about 3.2, 22.0, 3.2, 2.3 and 5.0 seconds respectively for Blueprint, Studio, gas, graphic and block views, including resizing and startup, excluding final encoding. Budget CPU on actual full edits. Never request a larger runner on failure.

A headless Blender 4.3.2 Cycles CPU smoke test with the default cube and a torus at 540 × 960 and two samples took 0.34 and 0.24 seconds per frame. Reproduce with `blender --background --factory-startup -t 4 -P v2/probe_blender.py`. The scene, resolution and quality differ. This establishes availability only. Keep Blender for occasional asset experiments. The software renderer avoids depending on an OpenGL context or GPU in a headless job.

### Dependencies and provenance

All scene geometry is generated here. No game assets or purchased media. No third-party binaries, fonts or weights are bundled. FFmpeg runs as a separate installed tool. Review [its build-specific licence](https://ffmpeg.org/legal.html) before distributing binaries. Existing [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx) and [Kokoro weights](https://huggingface.co/hexgrad/Kokoro-82M) are candidates for offline speech parity tests. Verify individual voices and pronunciation before adoption. The private demo uses a separately supplied mix.

[resvg](https://github.com/linebender/resvg) offers MIT/Apache-2.0 SVG rasterisation for cached vector layers. [miniaudio](https://github.com/mackron/miniaudio/blob/master/LICENSE) offers a C audio alternative under MIT-0 or public domain terms. Both have published release histories. Neither is needed in the measured build. Keep Pillow for curves and FFmpeg for this offline mix. Before adoption, pin a reviewed release, inspect transitive licences and measure CPU, binary size and output on the same workload.

## Learning, migration and rollback

Keep private daily and Monday reports outside Git. Feed `python v2/learning.py /private/history.json` an object with an ISO London date in `as_of` and a list in `rows`. Each row needs key, channel, published boolean, style, duration_band and the closest h24 and h168 observations as [age in hours, public views]. Mark pilot and excluded rows explicitly. Preserve historical baseline rows in the private archive. The first 28 eligible seven-day observations form the baseline. Compare the latest separate 28 only after 56 observations. Missing or out-of-window data stays missing. The two-hour tolerance is inclusive. Keep slot 5 separate for style interpretation.

Preserve subject, lane, opening, camera, duration, narration, consequence, search wording and slot alongside private observations. Compare only matched cohorts. Check missing coverage, shares, search versus feed and retention at the question, answer, proof and ending. Use the existing playbook's balanced blocks and retention guardrails. A lift target is aspirational. Never infer retention from views.

1. Keep this branch isolated. No production action is needed to roll back this study. Discard local scratch if unwanted.
2. Before proposing integration, compare the straight-on proof against the same proof in perspective, keeping the soundtrack and timing fixed. Repeat with another original topic. Check phone readability, budget and availability of approved speech inputs.
3. Only after separate approval, propose a default-off renderer adapter in a reviewed change. Leave scheduling, channel checks, protected release secrets, per-key deduplication, hashes and the manual review boundary intact. Test in a no-secret dry run. Never turn the demo into a queued upload.
4. If a regression or budget risk appears, disable that adapter and return to the known-good renderer. Hold the affected slot. Never retry an ambiguous upload or backfill a missed slot.
