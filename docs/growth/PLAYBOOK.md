# What Hides Inside: Shorts growth playbook

Goal: make every Short as captivating as the best animated explainer Shorts, without ever trading away accuracy.
This file is the living rulebook. The daily growth task (`.claude/skills/shorts-growth-lab`) revises it as evidence
comes in, and every rule says where it came from and how sure we are. `scripts/shorts_audit.py` checks the measurable
rules on every render.

Evidence levels: **[measured]** our own YouTube Studio data · **[observed]** what top channels visibly do · **[claimed]**
creator blogs and guides (unverified, test before trusting).

## Reference channels (study their public pages and videos; never download or copy their work)
| Channel | Why it matters | Observed traits |
|---|---|---|
| Zack D. Films | Animated explainer Shorts with very large view counts | ~35 s median length; one surprising question in second 1; a new shot every ~2.5-3.5 s; consistent recognisable look; calm narrator over strong visuals [observed/claimed] |
| Kurzgesagt | Gold standard for 2D vector explainers | Flat bold vector art, saturated palette, recurring characters (birds), dense meaningful motion, ~70 s Shorts [observed] |
| TED-Ed | Story-led 2D explainers | Question-led hooks, a character the viewer follows, one idea per video [observed] |
| The Infographics Show | Huge flat-2D channel | "What if / why" framing, constant visual change, bold captions [observed] |
| MinuteEarth / MinutePhysics | Simple drawn style | One clear idea, fast whiteboard pacing, humour [observed] |

## Rules (current)
1. **The first frame is the hook.** Something striking is already on screen at frame 0. No logo, no title card, no fade from black. Narration starts within 0.5 s. [claimed by several 2026 guides; matches top channels] → audit `starts_immediately`, `instant_motion`
2. **Hook sentence ≤ ~3 s and ends with "?" or "!"**: a surprising claim or question the video then pays off. Start on the content itself: no "here's something wild" framing. [measured + claimed] → `fast_hook`, `hook_punctuation`
2b. **The line right after the hook pays off or escalates at once**, never a slow set-up. [measured]
3. **Say it twice: voice + on-screen text.** The headline restates the hook for muted viewers. [claimed]
4. **Something visibly changes at least every 2-2.5 s**: a new element, camera punch, cut, stamp or transition. Long explanatory beats get micro-beats keyed to keywords. [observed: ~2.5-3.5 s shots; claimed: 1.5-3 s] → `no_long_static`, `dense_changes`
5. **Energetic, clear pace: ~2.6-3.6 words/s**, short sentences. [our voice tests] → `energetic_pace`
6. **25-45 s total.** [observed ~35 s median for the top animated Shorts channel] → `short_length`
7. **Hold the payoff to the end, and make the last line loop into the first.** [claimed] → `loopable_ending`
8. **Big captions with the active word highlighted.** Already standard in our kit. [claimed]
9. **A consistent, recognisable look** (palette, 3D emoji, bright stamps) and, to test, a recurring mascot. [observed]
10. **Accuracy is non-negotiable.** Every spoken or on-screen fact maps to a claim in the evidence ledger; numbers keep their qualifiers ("about", "around", "typical"); illustrative scenes keep the ILLUSTRATIVE tag; counters show ≈/≥ only on the final value.

## Packaging: titles + thumbnails (owner 2026-12-05: "a strong engaging thumbnail and a catchy title for each video")
Where it counts: the swipe feed (most of our views) shows the video itself plus the title over it; search, the channel
page, the Shorts shelf and subscriptions show the cover. Our channel can upload custom 9:16 Shorts covers in Studio
(verified 2026-12-05). Long films: 16:9 thumbnail + title, A/B testing available in Studio.
11. **Title = the hook, sharpened.** Front-load the surprise or the open question; 35-55 characters; reads in full on a
    phone; the video pays it off; rests only on ledger claims (listed in `config/packaging.yml`). Formats that work:
    contradiction ("Your Card Has No Battery. So How Does Tap Work?"), a hidden thing ("The Tiny Brake Inside Every
    Mechanical Watch"), a number clash ("Study A found X. Study B found 100,000 X. Why?"), the twist as a question. No all-caps, at most 2 ?/!, no promise the video doesn't keep. [claimed:
    vidIQ, AIR Media Tech 2026 study, Overseeros] → `render_packaging.py` checks
12. **Cover = 1-6 huge words + one hero object that is really in the video.** Words restate the hook (not the title
    word for word); yellow on the key word; heavy outline; readable at shelf size; same look on every video
    (bright palette, 3D emoji hero, stamp, "WHAT HIDES INSIDE" pill). Numbers keep their units/qualifiers
    (e.g. "per litre"). [claimed + house style] → `ThumbV2`
13. **Every new video ships with packaging.** No upload without a `config/packaging.yml` entry: the render makes
    `thumb_cover.jpg`, the private upload uses that title and cover, and scheduling never reverts the title.
14. **Measure it.** Studio: impressions click-through rate (shelf/search/browse) and the "viewed vs swiped away" share.
    Change one thing at a time, wait >= 48 h, log before/after in LOG.md; long films: use Studio A/B testing
    (thumbnail and title) once public.

## Trend of the week (owner 2026-12-06: Shorts only + "find the trend of the week on relevant subjects")
15. **Ride the week's wave, through our lens.** Every week, one Short on what people are already searching for or
    talking about (news, season, a viral question), told as "what hides inside" it. The trend brings the audience;
    the accuracy and the hidden-mechanism reveal keep them. [claimed: Shorts trend/topic guides; our tap/what data]
16. **Speed with sources.** A trend fades in days: pick on Monday, render in 1-2 days. News claims are said only the way
    the official statement says them (keep "no immediate threat"-type qualifiers); no hype the sources don't support.
17. **Shorts only.** No long films (owner decision 2026-12-06).

## Pictures: exact first, honest stand-ins allowed (owner 2026-12-16/17)
- Every beat shows a real photo of the exact thing it talks about, or an exact animated diagram of the mechanism.
- When no free photo of the exact thing exists, a real photo of the same kind of thing may stand in (owner chose
  "Allow honest stand-ins"): it is labelled on screen for the whole beat as "SIMILAR … · NOT THE ORIGINAL", noted in
  the description, never carries a year tag, and the sentence never presents it as the original. At most 3 per Short.
- Year tags appear only over photos whose own record shows that year.

## Pictures in step with the voice + animation in every Short (owner 2026-12-18)
- A picture changes on the word that names its subject; a named part gets a zoom with red corner marks; the label
  always names what is on screen at that moment.
- True photos + animations: at least 2 beats per Short animate the explanation (callouts pinned to real parts,
  a focus zoom, or an animated timeline / steps / compare / physics diagram, timed to the spoken words). Every
  number or year an animation shows is spoken in that beat. The writer's lint rejects a plan with fewer than 2.
- Diagrams never open on an empty frame: every item shows faintly from the first frame and lights up when spoken.
- Every Short shows HOW the thing works as a precise moving cutaway (1-2 MECHANISM beats): real parts in the real
  arrangement, motion with the right direction, order and coupling, each step landing on its spoken word; physics
  model unit-tested and the stills checked by an independent reviewer before the Short is made (visualize method).
- Voice: natural documentary narration (Gemini TTS, one take per line), not sentence-by-sentence stitching.

## Skills and tools (owner 2026-12-17)
- **antialgorithm** (github.com/mankidev/antialgorithm, MIT; installed as a Claude skill): steers creative choices
  away from the first, most average pick. Its method is built into the trend writer (`trend/write.py`, CREATIVE
  CHOICES): name the default title/hook/cover, then move off it using this story's own concrete details; avoid the
  marks of default AI copy. Accuracy, the hook rules (1-2) and the loop ending (7) always win.
- **visualize** (github.com/aaryan1524/visualize, MIT; installed as a Claude skill): builds interactive or narrated
  3D/diagram lessons checked against a running model (Engine A: sculpted machines; Engine C: abstract processes).
  Use it for visual explanations of how something works, and as the next source of mechanism visuals for Shorts
  (render its scenes in CI to video for beats no photo or existing diagram can show). Not wired into the daily
  pipeline yet.

- **claude-shorts-skills** (github.com/fahniazz/claude-shorts-skills, MIT; `cartoon-3d-short` + `captions` installed
  as Claude skills, Minecraft skills not used): adopted its Shorts caption rules (2-3 words, no glue-word endings, no
  split names, safe zones top 8 % / right 16 % / bottom 25 %) in the dossier captions and layout, and its story shapes
  (evolution ladder, mocked-then-proven-right) in the writer. Candidate next step: free three.js builds of the story's
  real hero object (its "hero prop" method) rendered in CI, instead of paid AI motion.

## Experiments queue (the daily task picks, implements and measures)
- [x] Cold-open the hook visual at frame 0 (no pop-in delay): done in CueBeats 2026-12-04 (12-frame head start). Measure stayed-to-watch on v3 vs v2.
- [~] Micro-beats: keyword-timed pops/punch-ins so `max_static_s` ≤ 2.5 s (What Short cues added 2026-12-04; audit must learn to see them).
- [x] Audit: regional pixel diff instead of whole-frame scene score (2026-12-05). Tune the threshold (continuous motion may over-count).
- [ ] Voice speed test (technical scripts land at ~2.4 words/s, target ≥ 2.6) Spelled-out big numbers ("two hundred and forty thousand") cost ~1.5 s in a hook: keep them on screen, say less (2026-12-09).
- [ ] Rewrite hooks to ≤ 3 s (e.g. tick: "Your watch has a tiny brake. Here's why!").
- [x] Loopable endings + fast hooks: what, hold (12-04), spring, detect (12-05), token, hands, differ (12-06, rendered; swap needs owner OK).
- [x] Trend Short of the week (2026-W50 built + rendered 2026-12-07). Measure its views vs the evergreen Shorts once posted.
- [~] Face-off cold open (two numbers + units on screen at frame 0) on the differ Short, v4 2026-12-09.
- [ ] Break up the remaining 5-6 s static stretches in spring/detect v3 with keyword micro-beats.
- [ ] Recurring mascot (original character) that reacts to each reveal.
- [ ] Per-word SFX accents (pops/whooshes) on stamps; test music level -19 vs -17 dB.
- [x] Covers + catchy titles on every video (2026-12-05, see Packaging). Next: measure CTR per cover; test a
      face/mascot reaction on covers; test question vs statement titles on the same topic.

## Measured results
(Filled in by the daily task from YouTube Studio: views, "viewed vs swiped away", average % viewed, retention drop points.)
- 2026-12-10: when a Short's views come only from search, a title change alone did not bring a feed push; the cover
  (shown in search) should then restate the searched question too. Test: cover change on that Short, judge from 12 Dec
  [measured, one data point].
- 2026-12-08: fast hook + loop ending alone did not lift "stayed to watch" on the watch-mechanics topic; the everyday
  topics (water, card payments) do best. Choose topics with broad everyday pull first, then apply rules 1-7
  [measured, small sample; private numbers].
- 2026-12-07: a Short can get almost no feed exposure on day one even with a fast hook (one data point; seed-audience
  test outcome unknown). Judge a Short after ~48 h, not after the first evening [measured, private numbers].
- 2026-12-06: the first v3 Short (cold open + fast hook + loop ending) has the best "stayed to watch" share so far, clearly
  ahead of the v2 Shorts; the slowest-hook Short is still the weakest, and its retention falls inside the hook sentence
  [measured; numbers in the private studio records]. Strongest evidence yet for rules 1, 2 and 7.
- 2026-12-06: Studio shows no impressions click-through rate for our Shorts yet (feed traffic is ~97 %), so covers
  cannot be measured by CTR; judge packaging by views after a title change and by "viewed vs swiped away" instead.
- 2026-12-04: first public Short: a clear majority of feed viewers swiped away and the average view was well under half the length [measured; exact numbers in the private studio records]. Priority stays on frame 0 + first sentence.
