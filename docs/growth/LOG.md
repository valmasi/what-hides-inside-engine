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
- Timeline audit before → after: what hook 2.9 s → see render; hold hook punctuation n → Y; loop overlap 0 → >0.15 (both).

## 2026-12-03 — setup
- Owner goal: make the Shorts viral; quality, accuracy and being captivating are key. Daily task created (shorts-growth-lab).
- First research pass (sources below): first frame = hook, visual change every ~2-3 s, ~35 s length, loopable endings, captions for muted viewers, consistent recognisable style. Seeded PLAYBOOK.md.
- Built `scripts/shorts_audit.py` (timeline + FFmpeg scene detection), run on every Short render; `audit.json` stored with the private preview.
- Baseline (timeline-only) for A-short-tick-v2: hook sentence 5.8 s (target ≤ 3.2), pace 2.96 words/s, loop overlap 0 → hook rewrite and loopable ending queued.
- Sources: prepublish.ai/guides/youtube-shorts-retention · scalelab.com/en/41-tips-to-make-youtube-shorts-viral ·
  aibrify.com/blog/youtube-shorts-retention-curve-playbook · reelpantry.com/guides/how-to-make-animated-explainer-videos-like-zack-d-films ·
  ivideonow.com/blog/why-zack-d-films-dominates-youtube-shorts-with-unsettling-3d-animation-content-en (all [claimed] unless noted).
