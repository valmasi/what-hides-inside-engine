# Growth log (newest first)

## 2026-12-10 — differ v4 swap-ready; cover follows the title
- Studio data (numbers private): the newest public Short (tap-to-pay security topic) has the lowest "stayed to watch"
  share so far in its first ~17 h; judge it after 48 h (rule from 12-07). The plastic-detection Short keeps leading
  and gets almost all its views from the feed. A title-only change on the weakest card Short brought only a few
  search views and no feed push [measured, small sample].
- Research [claimed, vendor blogs / anecdotes, no primary study found]: openings that name a viewer's own problem
  are said to hold better than generic ones; a pattern interrupt every ~4 s is said to beat static openings; the
  first frame and the spoken hook should show the same thing. Sources: opus.pro/blog/youtube-shorts-hook-formulas ·
  dev.to/bulkdl/hook-engineering-the-science-of-the-first-3-seconds-in-short-form-video-2026-2jp9 ·
  shortsfast.com/blog/why-the-first-three-seconds-matter-in-youtube-shorts/
- Trend check: no breaking story in our niche beat the week's pick (already scheduled). W51 scan due Mon 14 Dec.
- Changed (engine): DifferV2 v4 layout lifts the study-one stack 60 px so the British-works chip clears the caption
  band (frame review found the chip touching the caption). v2/v3 layouts unchanged.
- Renders: differ v4 x2. shorts_audit **67 -> 67** (fails fast_hook 3.4 s, energetic_pace 2.4 w/s, no_long_static
  5.3 s: all voice-driven); all automated QA PASS incl. `word_timing_reliable`; frame review clean (≈ on every number,
  units kept, ILLUSTRATIVE on the size chart, loop stamp clear). Swap-ready, pending the owner's OK.
- Packaging: one cover change (cover only, title kept) on the card Short whose views now come from search: the cover
  now restates the searched question; same ledger claims. All packaging checks PASS. Measure after >= 48 h.
- Next: voice speed test or a shorter spoken hook with the big number on screen only (new version, same claims).

## 2026-12-09 — differ v4: face-off cold open + micro-beats
- Studio data (numbers private): the newest public Short (plastic topic) had its best first evening so far among the
  v3 Shorts, but its "stayed to watch" share is still below the two everyday leaders; the watch-energy Short is the
  weakest by that share. Supports the 12-08 note: topic pull first, then hook mechanics [measured, small sample].
- Research [claimed]: educational Shorts can state the answer or the number clash first and then show why; animated
  explainers are said to hold viewers better than static formats, but over-animation distracts; one concept per caption
  block. Sources: opus.pro/blog/ideal-youtube-shorts-length-format-retention · opus.pro/blog/youtube-shorts-hook-formulas ·
  air.io/en/audience-growth/why-investing-in-motion-graphics-can-double-your-viewer-retention ·
  socialmediaexaminer.com/youtube-shorts-hooks-and-curiosity-loops-that-explode-your-views/
- Trend check: no breaking story in our niche beat the week's pick (already scheduled).
- Changed (engine): DifferV2 takes an optional `hook_headline` + `[[one]]`/`[[uk]]`/`[[litres]]` cues (a two-number
  face-off with both units and ≈ qualifiers at frame 0, then the study-one layout), and `[[limit]]`/`[[nano]]`/`[[blanks]]`
  and `[[loop]]` micro-beats in the why and end beats. CI green.
- New narration version for the differ Short (same ledger claims, ILLUSTRATIVE kept, no new facts): 7-word hook,
  ending repeats the hook. First v4 render: shorts_audit **67** (v3 67): hook 3.4 s (the voice reads the big number
  slowly), 2.4 words/s, max static 7.9 s; frame review found the hook headline numbers without ≈ (fixed) and two still
  stretches -> litres/loop stamps added; two re-renders: max static 7.9 -> 5.3 s, score still **67** (hook length and
  pace come from the voice). Last render: the litres stamp sits under the headline -> moved below the counter
  (committed, not yet rendered; the day's 3 renders are used). Not swap-ready yet.
- Packaging: one title change (title only, cover kept) on the weakest public Short: an everyday "how long does it run"
  question the video pays off, resting on the same ledger claims. Measure after >= 48 h.
- Lesson: spelled-out big numbers make hooks long ("two hundred and forty thousand" ~1.5 s). Next: test a voice speed
  setting, or hooks whose big number is on screen while the voice says a shorter phrase.

## 2026-12-08 — topic beats hook mechanics; hands v4
- Studio data (numbers private): the two newest Shorts, both with fast hooks and loop endings, show a low "stayed to
  watch" share and little feed exposure, close to the older slow-hook watch Short. The best Shorts so far are the
  everyday-life topics (microplastics in water, tapping a card). Working hypothesis [measured, small sample]: the topic's
  pull on a broad audience matters more than hook timing once the hook is under ~3 s. Watch-mechanics Shorts trail.
- Trend check: no breaking story in our niche beat the week's pick (already scheduled).
- Packaging: one title change (title only, cover kept) on the weakest public Short: an everyday question the video
  answers, resting on the same ledger claims. Measure after >= 48 h.
- New narration version for the hands Short (same ledger claims, ILLUSTRATIVE kept): 2 s hook sentence ending in "!",
  one-sentence ending that repeats the hook words (for `loopable_ending`). Rendered on the engine.
- Next: rank future topics by everyday relevance ("something in your pocket/kitchen/home"); test a "you/your" question
  hook on a visible object (the best Short's pattern); micro-beats for the remaining long static stretches.

## 2026-12-07 — trend Short of the week built and rendered
- Studio data reviewed (numbers kept in the private studio records). The newest public Short barely entered the feed in
  its first day, while the earlier three each passed a thousand views; the v3 Short with the cold open still has the best
  "stayed to watch" share. Impressions CTR is still not shown for our Shorts.
- Research [claimed]: YouTube publishes no view "walls" or test-batch sizes; guides describe a seed-audience test whose
  outcome follows "viewed vs swiped away", and many Shorts that start under 100 views keep growing later.
  Sources: cut.pro/en/blog/youtube-shorts-stuck-low-views-2026 · vidiq.com/blog/post/youtube-shorts-algorithm ·
  overseeros.com/blog/youtube-shorts-0-views
- Trend of the week (step 3b): confirmed with Google Trends; a primary-sourced trend Short was scripted and rendered
  (details private until it is posted).
- Changed (engine): new `PadlockV2` scene (cold open, cue-timed micro-beats, loop ending, ILLUSTRATIVE tags on the
  key-agreement picture); `studio/spec.py` accepts pilot letters beyond A-C so weekly trend Shorts get their own ledgers.
- shorts_audit: trend Short first render **89** (hook 2.0 s, 2.9 words/s, loop 1.0; fails no_long_static 7.6 s in one
  beat) -> micro-beats added to that beat; re-render **89** (max static 7.6 -> 4.5 s). Frame review clean.
- Packaging: no title/cover change today (the weakest public Shorts were changed < 48 h ago).

## 2026-12-06 (evening) — Shorts only + trend of the week
- Owner: "stop making any more films and only post shorts" and "find the trend of the week on relevant subjects".
- Long films switched off (`switches.long_films: false`; `require_kind` in studio/policy.py refuses kind `long` in
  render_episode.sh, upload and scheduling). Existing private long films kept as they are.
- Growth lab: new step 3b (weekly trend scan -> one trend Short a week), playbook rules 15-17. The week's picks and
  sources are kept privately until the Short is out.

## 2026-12-06 — fast hook + loop ending for token, hands, differ
- Studio data reviewed (numbers kept in the private studio records). The first v3 Short (cold open + fast hook + loop
  ending) has the best "stayed to watch" share so far; the slowest-hook Short is still the weakest, and its retention
  falls inside its hook sentence. One title change was followed by a second feed push (cause not proven; one data point).
  Studio shows no impressions CTR for our Shorts yet (feed traffic ~97 %), so covers can't be judged by CTR for now.
- Research [claimed]: "viewed vs swiped away" is fixed by the opening frame and pacing, not the title; a Shorts view counts
  from the first frame, so a view jump after a title change may be swipes; loop endings that call back to the hook drive
  rewatches (anecdotal, no controlled study found). Sources: vidiq.com/blog/post/youtube-shorts-algorithm ·
  vidiq.com/blog/post/youtube-shorts-titles · virvid.ai/blog/looping-structure-shorts-retention-2026 ·
  aibrify.com/blog/youtube-shorts-retention-curve-playbook
- Changed (engine): HandsV2 hook beat takes an optional `hook_headline` (restates the spoken hook). CI green.
- New narration versions for token, hands, differ (same ledger claims, ILLUSTRATIVE kept, no new facts): filler openers
  cut, hooks shortened, endings call back to the hook. All automated QA PASS incl. `word_timing_reliable`.
- shorts_audit: token v3 **89** (hook 0.9 s, loop 0.5; fails no_long_static 10.4 s) · hands v3 **67** (hook 2.4 s but
  first sentence ends in "." and the last sentence shares no words with it) · differ v3 **67** (hook 3.8 s, 2.5 words/s,
  11 s static hook beat). v2 baselines had timeline-only audits.
- Packaging: no title/cover change today (the weakest public Short was changed < 48 h ago; all others have entries).
- Next: hands: hook "Watch hands don't measure time!" + one-sentence loop ending; differ: `hook_headline` + a cue to split
  the ~11 s hook beat, shorter hook; micro-beats for the 7-11 s static stretches (12:1 beat, token beat).

## 2026-12-05 (afternoon) — packaging: catchy titles + covers on every video
- Owner: "a strong engaging thumbnail and a catchy title for each video ... applied accurately, strongly, captivating".
- Found: the channel can upload custom 9:16 Shorts covers in Studio; covers show in search, channel page, Shorts shelf
  and subscriptions (not in the swipe feed, where the title over the video is what is seen). Long films have A/B testing.
- Research [claimed]: short titles keep the curiosity gap open; contradiction / hidden-thing / number-clash formats;
  informational Shorts do best with a direct, specific promise; titles must summarise the video honestly.
  Sources: vidiq.com/blog/post/youtube-shorts-titles · air.io/en/audience-growth/how-to-write-a-youtube-title-that-gets-clicked-research-across-11-niches ·
  overseeros.com/blog/best-youtube-shorts-title-formulas · wbcomdesigns.com/do-youtube-shorts-thumbnails-really-matter ·
  vidiq.com/blog/post/youtube-shorts-custom-thumbnails
- Built: `animation/src/kit/ThumbV2.tsx` (ThumbShort 1080x1920, ThumbLong 1280x720; auto-fit headline, 3D emoji hero,
  stamp/chip, brand pill), `scripts/render_packaging.py` + `packaging.yml` workflow (renders from the private
  `config/packaging.yml`, checks title length/caps/claims and cover word count/size, stores privately).
  Every episode render now also makes `thumb_cover.jpg`; private upload uses the packaging title + cover; scheduling
  keeps the packaging title.
- Applied in Studio: new titles + covers on all 9 public/scheduled Shorts and the 3 private long films.
  Baseline numbers before the change are kept in the private studio records (records/packaging_applied.json).

## 2026-12-05 — faster hooks for spring/detect; audit learns to see pops
- Studio data reviewed (details kept in the private studio records only). Working rule reinforced: hook ≤ 3 s, and the
  next line must pay off or escalate at once.
- Research: no official "stayed to watch" benchmark; compare against your own Shorts of similar length [claimed].
  "Anti-hook" style (start on the content itself, no "here's something wild" framing) is credited to the top animated
  Shorts channel [claimed, second-hand]. Sources: shortimize.com/blog/youtube-shorts-retention-rate ·
  bytecap.io/research/youtube-shorts-retention-benchmarks · saturaai.com/blog/anti-hooks-youtube-shorts-opener-strategy ·
  support.google.com/youtube/answer/9314415
- Changed (engine): `shorts_audit.py` measures visual change with a regional pixel diff (90x160 grey frames, 10x10
  blocks, caption band masked, ≥0.4 s apart) instead of the whole-frame scene score; the old figure stays as
  `scene_cuts_per_10s`, and `block_diff_p50_p90_max` is logged for tuning. Unit test added. Detect hook takes a
  `hook_headline` (shown until a `[[filter]]` cue) and a `[[litres]]` cue that lands the counter on the spoken number.
- New narration versions for two Shorts (same ledger claims, ILLUSTRATIVE kept, no new facts): shorter hooks with the
  filler opener cut, and endings that loop back to the hook.
- shorts_audit (pixel-diff audit): spring v2 **67** → v3 **89**; detect v3 **89**. Remaining fail on both:
  `no_long_static` (5-6 s stretches). Frame review clean.
- Caveat: the block-diff median sits close to the threshold, so continuous motion may inflate `changes_per_10s`;
  tune with more renders.
- Next: break up the 5-6 s static stretches with micro-beats; roll fast hook + loop ending out to the remaining Shorts.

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
