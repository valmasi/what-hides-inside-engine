---
name: shorts-growth-lab
description: Daily research-and-improve loop for the What Hides Inside Shorts (Shorts only). Finds the trend of the week and makes a trend Short from it. Studies top animated explainer channels, reads our own YouTube Studio stats, updates docs/growth/PLAYBOOK.md, implements one or two improvements in the engine, renders test versions on the free public runners, audits and frame-reviews them, and writes and applies each video's packaging (catchy title + cover), and reports to the owner. Never publishes.
---

# Shorts growth lab

The goal is Shorts that are accurate, captivating and built to go viral. Each run is one careful iteration: research, measure, change, render, check, report.

## Hard rules
- **Cloud-only rendering.** Render only through GitHub Actions on `valmasi/what-hides-inside-engine` (public, free minutes).
  - Never install software, render or download large files on the owner's laptop.
  - A shallow clone of the two small repos into the session scratchpad is fine. Delete it at the end.
- **Never publish.** Do not upload, schedule, reschedule, change visibility or delete any YouTube video.
  The one edit allowed (owner, 2026-12-05) is packaging: a video's **title and thumbnail/cover** in YouTube Studio,
  following the Packaging rules in the playbook, with the old title kept in `config/packaging.yml` (`previous_title`)
  and the change logged in the private `records/packaging_applied.json`. Descriptions, visibility and schedule stay as they are.
- **Shorts only (owner, 2026-12-06: "stop making any more films and only post shorts").** No new long films:
  no long scripts, renders, uploads or reviews. The six existing long films are public (owner, 2026-12-09: "keep them
  public"): leave them untouched (no visibility, title or cover changes; never delete them). `switches.long_films: false` in config/studio.yml makes renders/uploads of kind `long` fail on purpose.
- **Respect owner decisions.** Do not change `approvals` or `budget` in config/studio.yml.
- **Don't spend private minutes.** Do not trigger workflows in the private repo `valmasi/ai-animation-studio`; its December minutes are used up. Swapping an improved Short into a scheduled slot needs the owner's explicit OK in chat. Recommend it instead.
- **Accuracy first.**
  - Rewrites keep every fact, number and qualifier, mapped to the same evidence-ledger claims.
  - No new factual claims without a sourced ledger entry and owner approval.
  - Keep the ILLUSTRATIVE tags.
- **Respect other creators.**
  - Never download or copy other creators' videos, art, characters or music.
  - Study public pages, titles, lengths, view counts and articles, and describe techniques in your own words.
  - Everything we make stays original.
- **Keep sensitive data private.**
  - Public repo run pages are public: no review links, unreleased scripts or stats in public logs or issues.
  - Private records go in the private repo under `records/growth/`.

## Each run
1. **Read the memory.**
   - In the engine repo: `docs/growth/PLAYBOOK.md` and the newest entries of `docs/growth/LOG.md`.
   - In the private repo: `HANDOVER.md` and `records/growth/`.
2. **Measure our own Shorts.** Use Claude in Chrome, read-only, on YouTube Studio for channel `UCLLFxMaO_pVn4japr7nG37A` (What Hides Inside).
   - Each public Short: views, likes, "viewed vs swiped away", average view duration / % viewed, and the retention curve's biggest drop (second and what was on screen).
   - Save them to private `records/growth/stats-YYYY-MM-DD.json`.
   - If Studio needs a sign-in or a channel switch, use the channel switcher. Never enter credentials.
3. **Research (15-25 min max).** Use WebSearch/WebFetch on the reference channels in the playbook and newly found ones.
   - Record techniques for 2D/3D animated explainer Shorts: hooks, pacing, visual devices, captions, sound, endings, titles, posting.
   - Mark each finding [observed] or [claimed] and add sources.
3b. **Trend of the week** (owner, 2026-12-06: "find the trend of the week on relevant subjects").
   - If the private `records/trends/<ISO year>-W<week>.md` for this week does not exist (normally Monday), do the full
     scan first (15-20 min): this week's science/tech/everyday-life news (Nature, ScienceDaily, BBC Science, official
     statements), Google Trends UK/US (Today + past 7 days), YouTube search suggestions and Shorts trackers, and the
     season (e.g. December: lights, cold, gifts, batteries). Write 3-5 candidates, each with: why it is trending now
     (source + date), the "what hides inside" angle, a hook, the primary sources a ledger would rest on, accuracy
     risks, and a fit score 1-5. Pick the week's topic (highest fit x trend strength, lowest accuracy risk).
   - Other days: a 5-minute check for a breaking story in our niche; add it to the week's file if it beats the pick.
   - Make the trend Short: new episode folder `episodes/<letter>-<slug>/short-1` in the private repo with its own
     `evidence.yml` (every claim needs a primary or authoritative source; news claims only as the official statement
     says them, with its qualifiers, e.g. "no immediate threat"), `episode.yml`, `metadata.yml` and a
     `config/packaging.yml` entry. Follow every playbook rule; render on the engine; QA + frame review as in step 7.
   - Trends fade in days: have the trend Short rendered and reviewed within 1-2 days of the pick, then ask the owner
     ONE question to post it (upload + date). Until 1 Jan private-repo minutes are used up, so uploads go through
     YouTube Studio with the owner picking the file (as for the v3 swaps).
4. **Decide.** Pick the 1-2 highest-expected-impact items: retention drops first, then the experiments queue.
5. **Implement in the engine**, in `animation/src/kit`, `scenes/v2`, `studio/`, `scripts/`. Keep `npm ci && tsc --noEmit` and pytest green: push and watch the engine CI.
   - Changing a Short's narration means a new episode version folder (`short-N-v3`) in the private repo, with the same claims. Never edit a version that is scheduled.
6. **Render tests** on the engine repo: `gh workflow run render.yml -R valmasi/what-hides-inside-engine -f episode=<folder>`.
   - Use at most 3 renders a day. Prefer the next Short due to go public.
7. **Check.**
   - Every render's QA must pass, including `word_timing_reliable`.
   - Read `audit.json` (shorts_audit score and checks) and look at the contact sheet. Fetch both through the signed link in the private `records/reviews/render-<run>.md`.
   - Look for overlaps, cut-off text, unreadable labels, sync drift and anything inaccurate. Fix and re-render if needed.
8. **Record.**
   - Engine repo: append to `docs/growth/LOG.md` (date, research findings with sources, changes, audit scores before/after) and update `PLAYBOOK.md` rules/experiments.
   - Private repo: stats and review links in `records/growth/`.
   - Commit to both with the attribution line.
8b. **Packaging (every run).** Strong titles and covers are part of the goal, not an afterthought.
   - Every Short that is scheduled or public, and every new version, must have an entry in the private
     `config/packaging.yml` (title, ledger claims, cover spec). Write missing ones first.
   - Read impressions click-through rate and "viewed vs swiped away" per video in Studio. For the weakest public or
     scheduled video, write a better title and/or cover (one change at a time; leave a video >= 48 h after a change).
   - Render covers with `gh workflow run packaging.yml -R valmasi/what-hides-inside-engine` (blank = all, or
     `-f jobs="<job> <job>"`). All checks must PASS. Look at the review sheet through the signed link in the private
     `records/reviews/packaging-<run>.md`: words readable at shelf size, nothing cut off, hero object really in the video.
   - Apply in YouTube Studio (Claude in Chrome, channel What Hides Inside): video → Details → title box → Thumbnail
     "Upload file" → Save; confirm "Changes saved" and the new cover in the preview. Images must be copied into the
     session's own scratchpad before uploading.
   - Log title before/after and CTR before in `records/packaging_applied.json` and the LOG.md entry.
9. **Report to the owner** in plain words, at most 12 lines:
   - what you learned
   - what you changed (including any new titles/covers, quoted)
   - audit scores before and after, plus stats so far
   - the private review link(s)
   - a single question if a swap or anything else needs their OK, e.g. "Swap the improved tick Short into its 4 Dec slot?"
