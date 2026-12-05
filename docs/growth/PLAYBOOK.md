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

## Experiments queue (the daily task picks, implements and measures)
- [x] Cold-open the hook visual at frame 0 (no pop-in delay): done in CueBeats 2026-12-04 (12-frame head start). Measure stayed-to-watch on v3 vs v2.
- [~] Micro-beats: keyword-timed pops/punch-ins so `max_static_s` ≤ 2.5 s (What Short cues added 2026-12-04; audit must learn to see them).
- [x] Audit: regional pixel diff instead of whole-frame scene score (2026-12-05). Tune the threshold (continuous motion may over-count).
- [ ] Voice speed test (technical scripts land at ~2.4 words/s, target ≥ 2.6).
- [ ] Rewrite hooks to ≤ 3 s (e.g. tick: "Your watch has a tiny brake. Here's why!").
- [~] Loopable endings + fast hooks: what, hold (12-04), spring, detect (12-05); still to do: token, hands, differ.
- [ ] Break up the remaining 5-6 s static stretches in spring/detect v3 with keyword micro-beats.
- [ ] Recurring mascot (original character) that reacts to each reveal.
- [ ] Per-word SFX accents (pops/whooshes) on stamps; test music level -19 vs -17 dB.
- [ ] Thumbnails/first frames that work as a still in the Shorts shelf.

## Measured results
(Filled in by the daily task from YouTube Studio: views, "viewed vs swiped away", average % viewed, retention drop points.)
- 2026-12-04: first public Short: a clear majority of feed viewers swiped away and the average view was well under half the length [measured; exact numbers in the private studio records]. Priority stays on frame 0 + first sentence.
