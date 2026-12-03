# What Hides Inside — render engine

Open-source engine behind the *What Hides Inside* explainer channel: Remotion animation, narration, music,
captions and automated quality checks, rendered on GitHub-hosted runners.

- `animation/` — Remotion (React) scenes and the visual kit.
- `studio/` — Python: narration, alignment, captions, sound, mixing, QA gates, storage client.
- `lab/` — voice and music experiments (Qwen3-TTS, Chatterbox, ACE-Step 1.5).
- `.github/workflows/` — CI, renders and the lab. Runs are started by the owner only.

Episode scripts, research and approvals are kept in a separate private repository; rendered media is stored
privately and is never attached to runs here.

Third-party models and libraries keep their own licences: Remotion (Remotion licence), Qwen3-TTS (Apache-2.0),
Chatterbox (MIT), ACE-Step 1.5 (MIT), Kokoro (Apache-2.0), faster-whisper (MIT).
