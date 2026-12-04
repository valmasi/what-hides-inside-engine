# Growth log (newest first)

## 2026-12-04 — cold open + faster hooks
- First real-audience signal (private numbers in the studio repo): most feed viewers swipe in the first seconds, so the
  first frame and first sentence are the biggest lever. Retention curve not yet available (Studio needs up to 2 days).
- Research: no official "stayed to watch" benchmark exists; creator guides say compare against your own channel [claimed].
  Consistent advice: open mid-action with the main visual already on screen at frame 0; a first frame that is already
  moving beats a static establishing frame; open a loop the video closes [claimed].
  Sources: 1of10.com/blog/youtube-shorts-analytics · vidiq.com/blog/post/youtube-shorts-algorithm ·
  cursa.app/en/page/hook-engineering-in-the-first-second · faceless.so/blog/hook-frameworks-to-boost-short-form-watch-time ·
  gofaceless.ai/blog/mastering-first-impressions-two-second-rule
- Changed (engine db7c5b9): **cold open**. In a Short's first scene, beat 0 now plays 12 frames ahead, so its pop-ins
  have landed at frame 0 (headline + main visual visible as a still in the feed, still moving). `cold_open_frames: 0`
  turns it off; `useColdOpen()` keeps cue-timed items in beat 0 in sync. What hook: `hook_headline` prop, `[[mm]]` cue.
- New narration versions (same ledger claims, no new facts): what-v3 (hook "Is this a microplastic?", loop ending),
  hold-v3 (hook "Approved? Nobody's been paid yet!", loop ending).
- Also (engine, second commit): optional cue-timed micro-beats on the What Short (`[[who]]` second ruler + thinking emoji
  in the hook; `[[ca]]`/`[[eu]]`/`[[same]]` put the marks, chips and stamp on the spoken words, with camera punches).
- shorts_audit (first full audits with video): hold-v3 **78** (fails instant_motion 2.7 s, max_static 9.6 s);
  what-v3 **56 → 56** after micro-beats (max_static 13.2 → 10.8 s; pace 2.42 w/s still slow; first detected change 8.0 s).
  v2 baselines had no video audit (timeline-only: hooks 1.4-5.8 s, loop overlap 0 on all 8).
- Lesson: the FFmpeg scene score (threshold 0.08 on the whole frame) does not register element pops, punches or
  stamps, so it under-counts real visual change; frame review shows the micro-beats landing. Next: measure change
  with a per-frame pixel diff (or a lower threshold) so `instant_motion`/`no_long_static` reflect what viewers see.
- Next: the hook beat is still one layout for ~8 s in what-v3 (the first sentence pair is long); split it into two
  beats. The voice runs slow on technical words (2.4 w/s): test a speed setting in the voice lab.

## 2026-12-03 — setup
- Owner goal: make the Shorts viral; quality, accuracy and being captivating are key. Daily task created (shorts-growth-lab).
- First research pass (sources below): first frame = hook, visual change every ~2-3 s, ~35 s length, loopable endings, captions for muted viewers, consistent recognisable style. Seeded PLAYBOOK.md.
- Built `scripts/shorts_audit.py` (timeline + FFmpeg scene detection), run on every Short render; `audit.json` stored with the private preview.
- Baseline (timeline-only) for A-short-tick-v2: hook sentence 5.8 s (target ≤ 3.2), pace 2.96 words/s, loop overlap 0 → hook rewrite and loopable ending queued.
- Sources: prepublish.ai/guides/youtube-shorts-retention · scalelab.com/en/41-tips-to-make-youtube-shorts-viral ·
  aibrify.com/blog/youtube-shorts-retention-curve-playbook · reelpantry.com/guides/how-to-make-animated-explainer-videos-like-zack-d-films ·
  ivideonow.com/blog/why-zack-d-films-dominates-youtube-shorts-with-unsettling-3d-animation-content-en (all [claimed] unless noted).
