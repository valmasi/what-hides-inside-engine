# What Hides Inside — render engine

Open-source engine behind the *What Hides Inside* YouTube channel: research, script checking, Remotion animation,
narration, captions, music and automated quality checks, all run on GitHub-hosted runners. Nothing is rendered or
stored on a personal computer.

## What it makes today: the daily trend Short
Once a day since 2026-12-20 (`.github/workflows/daily-trend.yml`, hourly check-ins; the post is due from 11:00
UTC) the engine:

1. **Scans** the most-viewed videos of the last 24 hours: YouTube via the official Data API (exact view counts),
   TikTok / Instagram / X via public news and trend reporting (none of them offers a "most viewed" API), plus
   Google Trends.
2. **Picks** the highest-viewed safe story. Skipped: tragedies and violence, elections, accusations about real
   people, children, sexual content, medical or financial advice, and pure creative works (trailers, music videos,
   skits) unless they show a real-world thing with a factual angle.
3. **Re-shares or animates.** Footage released for reuse with an official download (NASA public domain, Wikimedia
   Commons PD / CC0 / CC BY) can be re-shared with credit. Everything else becomes an *original* animated explainer
   on the same story, written from independent sources — never the creator's script, footage, characters or likeness.
4. **Writes and checks the script** (`trend/write.py`): every factual sentence maps to a claim with authoritative
   sources; a separate fact-check pass opens the sources and rejects anything unsupported. Flagged claims are fixed
   or dropped, never invented. Historical claims (dates, firsts, inventors, origins) need a museum, archive,
   university, peer-reviewed or official source; Wikipedia or trivia sites alone fail.
4b. **Editorial gate** (owner rules 2026-12-20, `write.editorial_review`, `run.editorial_gate`): every script states
   ONE central question and its answer; every beat has a role (hook -> context -> explanation/evidence -> revelation)
   and says how it serves the question. Code checks the structure; then an independent editor (a separate model pass)
   rejects any beat that is off-topic or decorative, any fact given without its reason, any gap the viewer must infer,
   any picture that does not demonstrate its words, and a video that does not answer its question. One edit is
   allowed, then the fact-check runs on the edited words; any later change (fact fix, scene cut) is re-reviewed
   without edits. Beats about colour are shown in full colour instead of the sepia grade. Nothing renders without
   this pass, nothing publishes without it, and the final review on the rendered video also checks that the
   question is still answered (also after a scene cut).
5. **Finds real pictures of the actual thing** (`trend/assets.py`): every beat is either a REAL_PHOTO of its exact
   subject (Wikimedia Commons / Openverse, PD / CC0 / CC BY only, identity confirmed from the image and its source
   record) or an animated PHYSICS_DIAGRAM of the mechanism. Generic icons never stand in for a real object.
6. **Adds AI motion** to the hook photo and 2 key photos (Runway gen4_turbo, `trend/motion.py`): only modern photos with
   no people and nothing archival, subtle natural motion, each clip checked against its photo (fallback: the still with
   a camera move), within a monthly cap; disclosed in the description.
7. **Renders** in the dossier format (`animation/src/scenes/v3/`): dark documentary look, archival-toned photos
   with camera moves, technical diagrams that move with real physics, numbers drawn in code only when they are spoken.
   Pictures move with the voice: a cut to the next photo on the word that names it, a zoom with red corner marks
   onto a named part, labels that follow what is on screen.
   **True photos + animation** (owner 2026-12-18; limited by the editorial rules 2026-12-20: only animation that
   demonstrates the point, never decoration): at least 1 beat animates the explanation:
   callouts (a red pin, leader line and label landing on the real part of the photo as it is named), a focus zoom,
   or an animated diagram: `timeline` (years appear as spoken), `steps` (how it works, step by step), `compare`
   (bars grow to spoken numbers), or the physics set (`energy_track`, `force_crest`, `eddy_brake`,
   `launch_profile`). A diagram can show the real photo of its subject dimmed behind it.
   **A precise moving cutaway of the mechanism** (owner 2026-12-18, the visualize skill's method,
   `trend/mech.py`): 1-2 MECHANISM beats, only when the central question is how something works (editorial rule 6,
   2026-12-20: unrelated cutaways are removed). For each, Claude writes the verified architecture (real layout,
   parts, proportions, sources), a pure model of time with unit tests (reference cases and nearby wrong answers),
   and a component drawn only with the mechanism kit (`animation/src/scenes/v3/mechkit.tsx`: section-cut parts,
   springs, gears, forces, flow, contacts, callouts), timed to the spoken words. It is compiled, tested, rendered on
   its own, and checked still by still by an independent reviewer that never sees the code (max 2 fix rounds). A
   cutaway that does not pass falls back to the real photo. The real photo of the thing is shown as an inset.
   Test one on its own: `gh workflow run mech-test.yml -f spec=records/mechtests/<name>.json`.
   Voice: Google Gemini TTS (voice "Charon", natural documentary read, one take per line; falls back to the open
   Qwen voice if Gemini is unavailable).
8. **Checks before posting**: automated QA gates (format, loudness, captions vs. speech, timing, claims reviewed),
   then a final visual-accuracy review of one frame per scene ("would a viewer with the sound off know what real
   thing is shown and how it works?"). Any failure means no post; the next hourly run tries another story.
9. **Posts** publicly with sources and picture credits in the description, and writes a private daily report.

## Layout
- `trend/` — the daily pipeline: `scan`, `pick`, `write` (script + fact-check), `assets` (verified pictures),
  `reshare`, `motion` (AI photo motion), `youtube` (upload), `run` (orchestration and report), `llm` (Claude API calls with spending caps).
- `animation/` — Remotion (React) scenes. `scenes/v3/dossier.tsx` + `diagrams.tsx` is the current format;
  `kit/` and `scenes/v2/` are the earlier explainer style.
- `studio/` — Python: narration (Qwen3-TTS), word alignment, captions, sound and mixing, QA gates, storage client.
- `scripts/` — render driver (`render_episode.sh`), Shorts audit, packaging, run records.
- `docs/growth/` — the Shorts playbook and growth log.
- `lab/` — voice and music experiments. `fitness/` — tooling for a separate fitness channel.

## Workflows
- `daily-trend.yml` — scheduled hourly; also started by hand with `dry_run` (no posting), `force` (outside the
  posting slots), `test_plan` (render a ready plan), `resume_episode` + `replace_video` (re-render a written episode,
  post it and set the earlier version to private).
- `render.yml`, `packaging.yml`, `lab.yml`, `ci.yml`, `fitness-*.yml` — manual only and currently disabled.

Episode data, research, reports and approvals live in a separate private repository; rendered media is never
attached to runs here, and run pages show progress lines only. Secrets (names only): `ANTHROPIC_API_KEY`, `RUNWAYML_API_SECRET`,
`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `YT_CHANNEL_ID`, `DATA_DEPLOY_KEY`,
`STUDIO_UPLOAD_TOKEN`, `STUDIO_GATEWAY_URL`.

Claude skills used with this engine (installed separately, MIT): **antialgorithm** (its method is built into the
script writer for titles, hooks and covers) and **visualize** (3D / diagram explainers; planned source of mechanism
visuals). See `docs/growth/PLAYBOOK.md` → Skills and tools.

Third-party software and media keep their own licences: Remotion (Remotion licence), Qwen3-TTS (Apache-2.0),
faster-whisper (MIT), Kokoro (Apache-2.0), Chatterbox (MIT), ACE-Step 1.5 (MIT), Anthropic Python SDK (MIT),
Pillow (MIT-CMU), Tabler Icons (MIT). Photos are credited per video with their licence (PD / CC0 / CC BY).
