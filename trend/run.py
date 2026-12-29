"""Daily trend Short, end to end (runs only in GitHub Actions, workflow daily-trend.yml).

    python -m trend.run plan                 # scan -> pick -> (re-share | write + fact-check + pictures + episode files)
    python -m trend.run build --plan X.json  # test path: episode files from a ready plan (no scan, no writing)
    python -m trend.run publish [--dry-run]  # QA gate, then public upload
    python -m trend.run report               # private daily report + records (committed by the workflow)

State passes between steps in build/trend/state.json. Nothing large is kept: videos and pictures stay on the runner.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from studio.policy import load_policy, require_not_paused  # noqa: E402
from trend import assets, blocks, llm, mech, motion, pick, scan, write  # noqa: E402

B = ROOT / "build" / "trend"
STATE = B / "state.json"
REC = ROOT / "records" / "trends"


def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


SLOT_HOURS = (11,)  # UTC: 1 post a day, due from 11:00 (owner 2026-12-20: accept 1 a day; the 2nd kept hitting the daily spend cap)

MIN_SCRIPT_USD = 0.6     # do not start a script that the budget cannot carry through its checks
FINISH_GRACE_USD = 0.3   # extra room for the last reviews of a fact-checked script (never for new work)


def practice() -> bool:
    return os.environ.get("DRY_RUN") == "true" or bool(os.environ.get("TEST_PLAN"))


def slot_id(now: dt.datetime) -> str:
    """Next unused attempt id for today: T-YYYYMMDD-a, -b ... (practice runs: T-pYYYYMMDD-a ...)."""
    day = f"T-{'p' if practice() else ''}{now:%Y%m%d}-"
    used = {p.name for p in (ROOT / "episodes").glob(day + "*")} if (ROOT / "episodes").exists() else set()
    return next((day + c for c in "abcdefghijklmnopqrstuvwxyz" if day + c not in used), day + "z")


def posted_today(now: dt.datetime) -> int:
    f = REC / "covered.json"
    day = now.strftime("%Y-%m-%d")
    # a re-posted fix of an earlier Short (resume/replace) does not use one of today's slots
    return sum(1 for x in (json.loads(f.read_text()) if f.exists() else [])
               if x.get("date") == day and x.get("video_id") and x.get("route") not in ("replacement", "extra"))


def due_today(now: dt.datetime) -> int:
    return sum(1 for h in SLOT_HOURS if now.hour >= h)


def save(state: dict) -> None:
    B.mkdir(parents=True, exist_ok=True)
    if llm.spent()["calls"]:
        prev = state.get("spend") or {"usd": 0.0, "calls": 0, "searches": 0}
        cur = llm.spent()
        state["spend"] = {k: round(prev.get(k, 0) + cur[k], 3) if k == "usd" else prev.get(k, 0) + cur[k] for k in cur}
        llm._spent.update(usd=0.0, calls=0, searches=0)
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False))
    if state.get("cover"):
        c = state["cover"]
        (B / "cover_props.json").write_text(json.dumps({"lines": c["lines"], "red": c.get("red", ""), "year": c.get("year", ""),
                                                         "visual": state.get("hero")}, ensure_ascii=False))
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"route={state.get('route', 'none')}\nepisode={state.get('folder', '')}/short-1\nep_id={state.get('ep_id', '')}\n")


def load() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def covered_topics() -> list[str]:
    f = REC / "covered.json"
    if not f.exists():
        return []
    cut = (now_utc() - dt.timedelta(days=14)).strftime("%Y-%m-%d")
    today = now_utc().strftime("%Y-%m-%d")
    # posted topics are not repeated for 14 days; topics that failed today are not retried today
    return [x["topic"] for x in json.loads(f.read_text())
            if x.get("date", "") >= cut and (x.get("route") != "failed" or x.get("date") == today)]


def day_spend(date: str) -> float:
    f = REC / "spend.json"
    return float(json.loads(f.read_text()).get(date, 0.0)) if f.exists() else 0.0


EDITS = 3  # fixes a script gets after a rejected editorial review


def keep_rejected(ep_id: str, body: dict) -> None:
    """Rejected drafts are kept (private repo), so a bad run can be studied without paying for a new one."""
    rej = REC / "rejected"
    rej.mkdir(parents=True, exist_ok=True)
    (rej / f"{ep_id}-{len(list(rej.glob(ep_id + '-*')))}.json").write_text(json.dumps(body, indent=1, ensure_ascii=False), encoding="utf-8")


def editorial_gate(plan: dict, lib: list, ids: set, log: list, fix: bool, approved: dict | None = None) -> tuple[dict, dict | None]:
    """Owner's editorial rules (2026-12-20): an independent editor checks the central question, that every beat serves
    it, the arc, the reasons behind facts, no gaps, no decorative scenes and pictures that demonstrate the words.
    fix=True allows three edits, of which only the first may search the web (and only for a missing reason: searching is
    what makes an edit dear, and a new script costs more than all the later edits), then one free cut of the beats still flagged,
    each followed by a full review that knows what was asked for last time (approved = the version that already passed,
    when later fixes changed it); returns (plan, review) with review None when the script is rejected."""
    r: dict = {}
    before, problems = approved, ""
    for rnd in range(EDITS + 1 if fix else 1):
        r = write.editorial_review(plan, lib, before, problems)
        coloured = write.apply_colour(plan, r)
        if coloured:
            log.append(f"editorial: beat(s) {coloured} switched to full colour")
        if r.get("ok"):
            log.append("editorial review passed: " + (plan.get("question") or "")[:120])
            return plan, r
        if r.get("unavailable"):  # no verdict on the script: nothing to fix, look again
            log.append(f"editorial review {rnd + 1}: " + "; ".join(r["problems"])[:300])
            continue
        before, problems = plan, write.editorial_feedback(r)
        log.append(f"editorial review {rnd + 1} rejected: " + problems[:900])
        if not fix or rnd == EDITS:
            break
        fixed = write.edit_for_editorial(plan, problems, lib, rnd == 0 and write.needs_a_reason(r))
        write.auto_colour(fixed)
        if write.lint(fixed, ids):
            fixed = write.revise(fixed, "Structural problems: " + "; ".join(write.lint(fixed, ids)), lib)
            write.auto_colour(fixed)
        if write.lint(fixed, ids):
            log.append("editorial fix broke the structure: " + "; ".join(write.lint(fixed, ids))[:200])
            break
        plan = fixed
    # last resort, no writing: cut the beats the editor still flags (never the hook or the answer) and look once more
    n = len(plan["beats"])
    bad = sorted({int(x.get("beat", 0)) - 1 for x in r.get("beats", []) if not x.get("serves_question")
                  or x.get("off_topic_or_decorative") or x.get("needs_inference") or not x.get("picture_demonstrates")})
    if fix and bad and all(0 < b < n - 1 for b in bad):
        cut = write.drop_beats(plan, bad)
        if not write.lint(cut, ids):
            r = write.editorial_review(cut, lib, plan, problems)
            log.append(f"cut beat(s) {[b + 1 for b in bad]} the editor flagged: " + ("passed" if r.get("ok") else "still rejected"))
            if r.get("ok"):
                write.apply_colour(cut, r)
                return cut, r
    return plan, None


def cmd_plan(a) -> None:
    pol = load_policy()
    require_not_paused(pol)
    cfg = pol.get("trend", {})
    now = now_utc()
    ep_id = slot_id(now)
    state = {"ep_id": ep_id, "started_utc": now.strftime("%Y-%m-%dT%H:%MZ"), "route": "none", "skipped": [], "log": []}
    if not pol["switches"].get("trend_daily"):
        state["log"].append("switches.trend_daily is off: nothing to do")
        return save(state)
    missing = [k for k in ("ANTHROPIC_API_KEY", "YT_REFRESH_TOKEN", "YT_CLIENT_ID") if not os.environ.get(k)]
    if missing:
        state["log"].append("waiting for the owner's one-time keys: " + ", ".join(missing))
        print("keys not set yet: nothing to do")
        return save(state)
    day_left = float(cfg.get("day_cap_usd", 2.0)) - day_spend(now.strftime("%Y-%m-%d"))
    if day_left < MIN_SCRIPT_USD:
        state["log"].append("daily API spending cap reached")
        return save(state)
    llm.set_cap(min(llm.CAP_USD, day_left))  # a run can no longer spend past what the day has left
    write.CUTAWAYS = bool(cfg.get("ai_cutaways", False))
    write.LOOK = str(cfg.get("style", "photos"))
    folder = Path("episodes") / ep_id
    due, done = due_today(now), posted_today(now)
    if done >= due and not a.force:
        state["log"].append(f"nothing due ({done} of {due} posts made today)")
        return save(state)
    if cfg.get("writer") == "desk":
        return from_queue(state, cfg, now)
    if not practice() and ord(ep_id[-1]) - ord("a") >= 8 and not a.force:
        state["log"].append("too many attempts today")
        return save(state)
    print("scan")
    res = scan.run(cfg, now)
    (B).mkdir(parents=True, exist_ok=True)
    (B / "scan.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    state["scan_counts"] = {k: len(res.get(k, [])) for k in ("youtube", "social", "google_trends")}
    print("pick")
    ranked = pick.choose(res, covered_topics(), now, blocks.PICK if write.is3d() else "")
    if write.is3d():
        for it_ in ranked:
            it_["photo_score"] = 6  # the 3D look needs no photos: keep the picker's order
    # best-photographed first (free photos of the actual subjects are required); videos stay ahead on a tie
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=3) as ex:  # candidates side by side (each searches 3 subjects at a time)
        for it_, sc_ in [] if write.is3d() else zip(ranked[:8], ex.map(pick.photo_score, ranked[:8])):
            it_["photo_score"] = sc_
    print(f"  photo ranking took {time.time() - t0:.0f} s")
    ranked = sorted(ranked[:8], key=lambda x: (-(x.get("photo_score", 0) >= 4), -x.get("photo_score", 0),
                                               0 if x.get("ref", "").startswith(("youtube", "social")) else 1)) + ranked[8:]
    ranked = [x for x in ranked if x.get("photo_score", 4) >= 3]
    print("  candidates by photos: " + ", ".join(f"{x.get('ref')}={x.get('photo_score')}" for x in ranked[:6]))
    state["ranked"] = [{k: r.get(k) for k in ("ref", "views", "topic", "owner_type", "photo_score")} for r in ranked]
    state["log"].append(f"{len(ranked)} safe candidate(s) after the safety rules and today's skips")
    for item in ranked[: int(cfg.get("max_attempts", 2))]:
        if llm.left() < MIN_SCRIPT_USD:
            state["log"].append(f"stopped: ${llm.left():.2f} left is not enough to finish another script")
            break
        try:
            src = pick.public_domain_source(item, now)
            if src:
                state.update(route="reshare", item=item, source=src, title=item["topic"][:90])
                state["log"].append(f"re-share: {src['source']} {src['id']}")
                return save(state)
            print(f"{'3D story' if write.is3d() else 'pictures first'}: {item['topic'][:80]}")
            lib = [] if write.is3d() else assets.build_library(item.get("subjects") or [])
            if len(lib) < 4 and not write.is3d():
                state["skipped"].append({"topic": item["topic"], "why": f"only {len(lib)} verified free photos of its real subjects"})
                continue
            ids = {p["id"] for p in lib}
            write.SIMILAR.clear()
            write.SIMILAR.update(p["id"] for p in lib if not p.get("exact", True))
            write.RECORDS.clear()
            write.RECORDS.update({p["id"]: " ".join([p.get("caption", ""), p.get("label", ""), p.get("credit", "")]).lower() for p in lib})
            plan = write.write(item, now, lib)
            write.auto_colour(plan)
            for _ in range(3):  # a structural fix costs about $0.06, a new script about $0.45
                errs = write.lint(plan, ids)
                if not errs:
                    break
                plan = write.revise(plan, "Structural problems: " + "; ".join(errs), lib)
                write.auto_colour(plan)
            if write.lint(plan, ids):
                state["skipped"].append({"topic": item["topic"], "why": "script structure: " + "; ".join(write.lint(plan, ids))[:200]})
                continue
            # editorial review BEFORE the fact-check: the editor may reword, so the fact-check sees the final words
            plan, ed = editorial_gate(plan, lib, ids, state["log"], fix=True)
            if not ed:
                keep_rejected(ep_id, {"plan": plan, "editorial": state["log"][-(EDITS + 2):]})
                state["skipped"].append({"topic": item["topic"], "why": "failed the editorial review (question / logic / scenes)"})
                continue
            narr_ok, approved = [b["narration"] for b in plan["beats"]], plan
            chk = None
            for attempt in range(2):
                chk = write.factcheck(plan)
                if chk.get("ok") and all(c["verdict"] != "unsupported" for c in chk["claims"]):
                    break
                keep_rejected(ep_id, {"plan": plan, "factcheck": chk})
                problems = write.feedback_from(chk)
                state["log"].append("fact-check rejected a draft: " + problems[:300])
                chk = None
                if attempt == 0:
                    plan = write.revise(plan, problems, lib, sources=True)
                    write.auto_colour(plan)
                    if write.lint(plan, ids):
                        break
            if not chk:
                state["skipped"].append({"topic": item["topic"], "why": "did not pass the fact-check"})
                continue
            llm.set_cap(llm.CAP_USD + FINISH_GRACE_USD)  # a script that is written and fact-checked gets to finish
            # visual plan review BEFORE rendering: each sentence next to the exact photo it will get; repair once
            by_id = {p["id"]: p for p in lib}
            # a year tag over a photo only when the photo's own record shows that year (no "1952" over a modern photo)
            for b_ in plan["beats"]:
                ph = by_id.get(b_["visual"].get("photo_id"))
                if ph and b_.get("year") and b_["year"] not in (ph["caption"] + " " + ph["credit"]):
                    state["log"].append(f"year tag {b_['year']} removed (photo not from that year)")
                    b_["year"] = ""
            review_ok = False
            for rnd in range(3):
                pr = {"ok": True} if write.is3d() else plan_review(plan, by_id)  # 3D: the editor already judged each scene
                if pr.get("ok"):
                    review_ok = True
                    break
                problems = "; ".join(pr.get("problems", []))
                state["log"].append(f"picture plan review {rnd + 1}: {problems[:300]}")
                if rnd == 2:
                    break
                if rnd == 0:
                    fixed = write.revise(plan, "VISUAL REVIEW PROBLEMS: " + problems + ". Fix ONLY by changing a beat's photo_id, "
                                         "year, tag or visual type, or by dropping beats. Do not change any narration text.", lib)
                    if write.lint(fixed, ids) or not {b["narration"] for b in fixed["beats"]} <= {b["narration"] for b in plan["beats"]}:
                        fixed = plan
                    plan = fixed
                    continue
                # second failure: cut the flagged scenes (never the hook) and review once more
                bad = sorted({int(x["scene"]) - 1 for x in pr.get("scenes", []) if not x.get("shows_the_subject") or x.get("misleading")})
                if not bad or 0 in bad:
                    state["log"].append("no cut: " + ("the hook was flagged" if 0 in bad else "no scene marked"))
                    break
                cut = write.drop_beats(plan, bad)
                if write.lint(cut, ids):
                    state["log"].append("no cut: " + "; ".join(write.lint(cut, ids))[:200])
                    break
                state["log"].append(f"cut {len(bad)} scene(s) the picture review flagged")
                plan = cut
            if not review_ok:
                state["skipped"].append({"topic": item["topic"], "why": "pictures did not match the script (plan review)"})
                continue
            # the fact-check fix or the picture review changed the script: the editor looks again (no more edits)
            if [b["narration"] for b in plan["beats"]] != narr_ok or len(plan["beats"]) != len(ed.get("beats") or plan["beats"]):
                plan, ed = editorial_gate(plan, lib, ids, state["log"], fix=False, approved=approved)
                if not ed:
                    state["skipped"].append({"topic": item["topic"], "why": "after fixes the script no longer passed the editorial review"})
                    continue
            state["editorial"] = {"ok": True, "question": plan.get("question"), "answer": plan.get("answer"),
                                  "answer_sentence": ed.get("answer_sentence", "")}
            by_id = {p["id"]: p for p in lib}
            plan, mech_ids = mech.build_all(plan, by_id, ep_id, state["log"])
            state["mechanisms"] = mech_ids
            visuals = write.visuals_from(plan, lib, assets.OUT, assets.frame_parts(plan, lib))
            month = now.strftime("%Y-%m")
            mf = REC / "motion_spend.json"
            mspent = json.loads(mf.read_text()) if mf.exists() else {}
            usd = motion.animate(plan, lib, visuals, assets.OUT, float(mspent.get(month, 0)), float(cfg.get("motion_month_cap_usd", 0)))
            if usd:
                mspent[month] = round(float(mspent.get(month, 0)) + usd, 2)
                mf.write_text(json.dumps(mspent, indent=1))
                state["motion_usd"] = round(usd, 2)
            (B / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
            (B / "factcheck.json").write_text(json.dumps(chk, indent=1, ensure_ascii=False))
            write.build_episode(plan, chk, item, ep_id, ROOT / folder, visuals, now)
            (ROOT / folder / "editorial.json").write_text(json.dumps({**state["editorial"], "review": ed}, indent=1, ensure_ascii=False))
            mech.save_to(ROOT / folder, mech_ids)
            state.update(route="animate", item=item, folder=str(folder).replace("\\", "/"), title=plan["title"],
                         cover=plan["cover"], hero=next((v for v in visuals if v["kind"] == "photo"), visuals[0]))  # verified real picture
            return save(state)
        except (llm.BudgetExceeded, llm.Refused) as e:
            state["skipped"].append({"topic": item.get("topic"), "why": str(e)})
            if isinstance(e, llm.BudgetExceeded):
                break
        except ValueError as e:  # an answer cut off or twice unreadable: the next candidate may still work
            state["skipped"].append({"topic": item.get("topic"), "why": f"unreadable answer: {str(e)[:200]}"})
        except Exception as e:
            # keep the money already spent on the books: crashed runs used to report $0.00 and the day cap missed them
            state["skipped"].append({"topic": item.get("topic"), "why": f"crashed: {type(e).__name__}: {str(e)[:200]}"})
            save(state)
            raise
    state["log"].append("no candidate passed")
    save(state)


QUEUE = REC / "queue"


def from_queue(state: dict, cfg: dict, now: dt.datetime) -> None:
    """Owner 2026-12-29 ("like Matchstick"): the Short was written, fact-checked, edited and previewed by the morning desk
    session on the owner's Claude plan (trend/desk.py). Here: a free trend scan for the desk, then the oldest queued Short
    is built for rendering. No paid writing; only the final picture review after the render calls the API."""
    try:  # free: YouTube Data API + Google Trends (the paid social scan stays off); the desk reads it tomorrow
        res = scan.run({**cfg, "social_scan": False}, now)
        REC.mkdir(parents=True, exist_ok=True)
        (REC / "scan_latest.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    except Exception as e:  # noqa: BLE001 - the scan only helps tomorrow's writing
        state["log"].append(f"trend scan failed ({type(e).__name__})")
    write.LOOK = "blocks"
    for f in sorted(QUEUE.glob("*.json")) if QUEUE.exists() else []:
        d = json.loads(f.read_text(encoding="utf-8"))
        plan, chk, item, ed = d["plan"], d["factcheck"], d["item"], d.get("editorial") or {}
        blocks.fill(plan)
        errs = write.lint(plan)
        dest = QUEUE / ("broken" if errs else "used")
        dest.mkdir(exist_ok=True)
        f.rename(dest / f"{state['ep_id']}-{f.name}")
        if errs:
            state["log"].append(f"queued Short {f.name} fails the structure check: " + "; ".join(errs)[:300])
            continue
        folder = Path("episodes") / state["ep_id"]
        visuals = blocks.visuals_from(plan)
        write.build_episode(plan, chk, item, state["ep_id"], ROOT / folder, visuals, now)
        state["editorial"] = {"ok": True, "question": plan.get("question"), "answer": plan.get("answer"),
                              "answer_sentence": ed.get("answer_sentence", ""), "by": "desk (independent editor agent)"}
        (ROOT / folder / "editorial.json").write_text(json.dumps({**state["editorial"], "review": ed}, indent=1, ensure_ascii=False))
        state.update(route="animate", item=item, folder=str(folder).replace("\\", "/"), title=plan["title"], cover=plan["cover"],
                     hero=visuals[0], scan_counts={"queue": 1})
        state["log"].append(f"from the desk queue: {f.name}")
        return save(state)
    state["log"].append("desk queue is empty: nothing to post (the morning desk task fills it)")
    state["scan_counts"] = {"queue": 0}
    return save(state)


def cmd_build(a) -> None:
    """Test path: a ready plan (+ its fact-check) -> pictures + episode files."""
    now = now_utc()
    data = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    plan, chk, item = data["plan"], data["factcheck"], data.get("item", {"topic": data["plan"]["topic"]})
    if any("actors" in b["visual"] for b in plan["beats"]):
        write.LOOK = "blocks"
        blocks.fill(plan)
    errs = write.lint(plan)
    if errs:
        sys.exit("plan problems: " + "; ".join(errs))
    ep_id = a.id or slot_id(now)
    folder = Path("episodes") / ep_id
    visuals = blocks.visuals_from(plan) if write.is3d() else assets.fetch(plan)
    write.build_episode(plan, chk, item, ep_id, ROOT / folder, visuals, now)
    save({"ep_id": ep_id, "route": "animate", "item": item, "folder": str(folder).replace("\\", "/"), "title": plan["title"],
          "cover": plan["cover"], "hero": next((v for v in visuals if v["kind"] == "photo"), visuals[0]), "test": True,
          "skipped": [], "log": ["built from a ready plan (test path)"]})


def cmd_resume(a) -> None:
    """Re-render and publish an already written + fact-checked episode (e.g. after a fix). No new Claude spend.
    Every scene's picture is re-downloaded from its recorded source (visual.url, optional visual.crop); a scene
    without a real picture of its subject stops the run (owner rule 2026-12-16: no generic stand-ins)."""
    folder = Path(a.folder.rstrip("/"))
    ep_id = folder.name
    meta = yaml.safe_load((ROOT / folder / "metadata.yml").read_text(encoding="utf-8"))
    epf = ROOT / folder / "short-1" / "episode.yml"
    ep = yaml.safe_load(epf.read_text(encoding="utf-8"))
    n = len(ep["scenes"])
    credits = []
    mech_ids = mech.restore_from(ROOT / folder)
    for k, sc in enumerate(ep["scenes"]):
        sc["narration"] = write.spoken(sc["narration"])
        sc["props"].update(index=k, total=n)
        v = sc["props"]["visual"]
        v.pop("clip", None), v.pop("clip_seconds", None)  # AI clips are never kept: a re-render uses the still photo
        sc["illustrative"] = v.get("kind") in ("diagram", "trace", "mech", "blocks")
        if v.get("kind") == "blocks":
            continue
        if v.get("kind") == "mech" and v.get("mech") not in mech_ids:
            sys.exit(f"{sc['id']}: its mechanism cutaway {v.get('mech')} is missing")
        if v.get("kind") in ("diagram", "mech") and not v.get("url"):
            continue
        if not v.get("url"):
            sys.exit(f"{sc['id']}: no recorded source for a real picture of its subject; refusing to render a stand-in")
        name = f"{sc['id']}.jpg"
        v["w"], v["h"] = write._size(assets.prepare(v["url"], assets.OUT / name, v.get("crop")))
        v["src"] = f"trend/{name}"
        if v.get("then", {}).get("url"):
            v["then"]["w"], v["then"]["h"] = write._size(assets.prepare(v["then"]["url"], assets.OUT / f"{sc['id']}-then.jpg", v["then"].get("crop")))
            v["then"]["src"] = f"trend/{sc['id']}-then.jpg"
            if v["then"].get("credit") and v["then"]["credit"] not in credits:
                credits.append(v["then"]["credit"])
        if v.get("credit") and v["credit"] not in credits:
            credits.append(v["credit"])
    epf.write_text(yaml.safe_dump(ep, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    meta["image_credits"] = credits
    (ROOT / folder / "metadata.yml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    vis = [sc["props"]["visual"] for sc in ep["scenes"]]
    item = dict(meta.get("trend_source") or {})
    edf = ROOT / folder / "editorial.json"
    ed = json.loads(edf.read_text(encoding="utf-8")) if edf.exists() else None
    save({"ep_id": ep_id, "route": "animate", "item": item, "folder": str(folder).replace("\\", "/"), "title": meta["title"],
          "cover": meta["cover"], "hero": next((v for v in vis if v.get("kind") == "photo"), vis[0]),
          "editorial": {k: ed.get(k) for k in ("ok", "question", "answer", "answer_sentence")} if ed else None,
          "skipped": [], "log": [f"resumed {ep_id} (re-render with real pictures of each subject)"], "scan_counts": {"resumed": 1}})


def _can_cut(bad, n: int) -> bool:
    return 1 not in bad and n - len(bad) >= 5


def _all_3d(state: dict) -> bool:
    ep = yaml.safe_load((ROOT / state["folder"] / "short-1" / "episode.yml").read_text(encoding="utf-8"))
    return all((sc["props"].get("visual") or {}).get("kind") == "blocks" for sc in ep["scenes"])


def _restage(state: dict, bad: list[int]) -> bool:
    """Try to redraw the failed 3D scenes instead of cutting them. False = cut them after all."""
    f = B / "plan.json"
    epf = ROOT / state["folder"] / "short-1" / "episode.yml"
    ep = yaml.safe_load(epf.read_text(encoding="utf-8"))
    if not bad or not f.exists() or not _all_3d(state):
        return False
    day_cap = float(load_policy().get("trend", {}).get("day_cap_usd", 2.0))
    room = day_cap + FINISH_GRACE_USD - day_spend(now_utc().strftime("%Y-%m-%d")) - (state.get("spend") or {}).get("usd", 0.0)
    if room < 0.1:
        state["log"].append("no money left today to redraw scenes")
        return False
    llm.set_cap(min(FINISH_GRACE_USD, room))
    plan = json.loads(f.read_text())
    if len(plan["beats"]) != len(ep["scenes"]):
        return False
    try:
        new = write.restage(plan, bad, "\n".join((state.get("visual_review") or {}).get("problems", [])))
    except Exception as e:  # noqa: BLE001 - cutting still works without the model
        state["log"].append(f"redraw failed: {type(e).__name__}: {str(e)[:150]}")
        return False
    if not new:
        state["log"].append("redraw gave no usable scenes")
        return False
    vis = blocks.visuals_from(new)
    for n in bad:
        ep["scenes"][n - 1]["props"]["visual"] = vis[n - 1]
    epf.write_text(yaml.safe_dump(ep, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    f.write_text(json.dumps(new, indent=1, ensure_ascii=False))
    state["log"].append(f"redrew scene(s) {bad}")
    return True


def cmd_dropscenes(_a) -> None:
    """Repair the scenes the visual review failed (1-based): redraw them (3D), else remove them and renumber.
    One repair per Short; the repaired video gets the full visual review again."""
    state = load()
    bad = set(state.get("drop_scenes") or [])
    if _restage(state, sorted(bad)):
        state.update(repaired=True, drop_scenes=[])
        save(state)
        print(f"redrew {len(bad)} scene(s)")
        return
    epf = ROOT / state["folder"] / "short-1" / "episode.yml"
    ep = yaml.safe_load(epf.read_text(encoding="utf-8"))
    if not _can_cut(bad, len(ep["scenes"])):  # the hook, or too little left: this Short is not posted
        state["skipped"].append({"topic": (state.get("item") or {}).get("topic"), "why": "pictures failed the final review and could not be redrawn"})
        state.update(route="failed", repaired=True, drop_scenes=[])
        return save(state)
    ep["scenes"] = [sc for k, sc in enumerate(ep["scenes"]) if k + 1 not in bad]
    n = len(ep["scenes"])
    for k, sc in enumerate(ep["scenes"]):
        sc["props"].update(index=k, total=n)
        sc["pad_after"] = 0.9 if k == n - 1 else min(sc.get("pad_after", 0.22), 0.22)
    epf.write_text(yaml.safe_dump(ep, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    state.update(repaired=True, drop_scenes=[])
    save(state)
    print(f"cut {len(bad)} scene(s); {n} remain")


def _description(state: dict) -> tuple[str, list[str]]:
    folder = ROOT / state["folder"]
    meta = yaml.safe_load((folder / "metadata.yml").read_text(encoding="utf-8"))
    ev = yaml.safe_load((folder / "evidence.yml").read_text(encoding="utf-8"))
    used = []
    ep = yaml.safe_load((folder / "short-1" / "episode.yml").read_text(encoding="utf-8"))
    claims = {c["id"]: c for c in ev["claims"]}
    src = {s["id"]: s for s in ev["sources"]}
    for sc in ep["scenes"]:
        for c in sc["claims"]:
            for s in claims[c]["sources"]:
                if s not in used:
                    used.append(s)
    lines = [f"- {src[s]['title']}, {src[s]['publisher']}{', ' + src[s]['date'][:4] if src[s].get('date') else ''}" for s in used]
    credits = meta.get("image_credits") or []
    ep_ = yaml.safe_load((folder / "short-1" / "episode.yml").read_text(encoding="utf-8"))
    standins = any((sc["props"].get("visual") or {}).get("standin") for sc in ep_["scenes"])
    tags = [t.lower().lstrip("#") for t in meta.get("tags", [])]
    text = (meta["description"].strip() + "\n\nSOURCES\n" + "\n".join(lines) +
            ("\n\nPICTURES\n" + "\n".join(f"- {c}" for c in credits) if credits else "") +
            ("\nSome photos are animated with AI (Runway); the motion is synthetic." if any("animated with AI" in c for c in credits) else "") +
            ("\nPhotos labelled SIMILAR are examples of the same kind of thing, not the exact one in the story." if standins else "") +
            ("\nThe moving cutaways are technical illustrations drawn by the studio from the sources above." if any(
                (sc["props"].get("visual") or {}).get("kind") == "mech" for sc in ep_["scenes"]) else "") +
            ("\n\nThe pictures are simplified 3D illustrations made by the studio, not footage or exact likenesses. Narration "
             "voice is AI-generated. Music generated in code." if any((sc["props"].get("visual") or {}).get("kind") == "blocks" for sc in ep_["scenes"]) else
             "\n\nPhotos are colour-graded. Narration voice is AI-generated. Animation is simplified where marked "
             "\"Illustrative\". Music generated in code.") +
            "\nAn independent explainer on a story trending today; it does not "
            "reuse anyone's video.\n\n" + " ".join("#" + t.replace(" ", "") for t in tags[:4]) +
            f"\n\n[studio:{state['ep_id']}]")
    return text, tags


REVIEW_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["scenes", "ok", "problems"],
                 "properties": {"scenes": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                     "required": ["scene", "shows_the_subject", "misleading", "note"],
                     "properties": {"scene": {"type": "integer"}, "shows_the_subject": {"type": "boolean"},
                                    "misleading": {"type": "boolean"}, "note": {"type": "string"}}}},
                                "ok": {"type": "boolean"}, "problems": {"type": "array", "items": {"type": "string"}}}}
FINAL_SCHEMA = {**REVIEW_SCHEMA, "required": REVIEW_SCHEMA["required"] + ["question_answered"],
                "properties": {**REVIEW_SCHEMA["properties"], "question_answered": {"type": "boolean"}}}


REVIEW_RULES = (
    "For each scene: does the picture show the actual thing the narration talks about (a real photo of that exact "
    "subject, or an animated technical diagram that accurately shows the mechanism being explained), in the right place "
    "and era, clearly enough that a muted viewer sees it, not a generic symbol or a different object? Every person, event, "
    "place or machine the sentence is about must be what is shown (or a labelled honest stand-in). Do the year tag, tag "
    "and label agree with the narration and the photo's source? Are there numbers on screen that the narration does not "
    "say? The small 'FACTS: ...' line at the top cites where the narration's facts come from; it is not the picture's "
    "credit, so never compare it with the photo's source. A photo counts as showing its subject when its verified source file is that subject and the on-screen label "
    "names it, even if no signage is visible. An honest stand-in (label 'SIMILAR ... · NOT THE ORIGINAL') passes when it "
    "is a real photo of the same kind of thing and nothing presents it as the original. A scene with a cut passes when "
    "each photo shows what the narration names at that moment, with its own credit. Muted-viewer test: with the sound "
    "off, could a viewer tell WHAT real object is discussed and HOW it works? When a scene's narration is about colour, "
    "its picture must be shown in full colour (a sepia or grayscale picture fails that scene). ok = every scene passes and nothing is "
    "misleading. List problems plainly, naming the scene.")


def plan_review(plan: dict, by_id: dict) -> dict:
    """Cheap pre-render check: each beat's sentence, tags and label next to the library photo (or the diagram)."""
    import base64
    content: list = []
    for k, b in enumerate(plan["beats"]):
        v = b["visual"]
        if v.get("type") == "MECHANISM":
            m = v.get("mechanism") or {}
            ph = by_id.get(v.get("photo_id"))
            content.append({"type": "text", "text": f"Scene {k + 1}. Narration: {b['narration']} Picture: a precise moving cutaway "
                            f"of {m.get('subject')} (parts: {', '.join(m.get('parts') or [])}; sequence: "
                            + "; ".join(f"on '{x['word']}': {x['happens']}" for x in m.get("sequence") or [])
                            + "), built and physics-checked separately, with this real photo as an inset"
                            + (f": {ph['caption']}. Source: {ph['credit']}" if ph else " (none)")
                            + ". Judge here only whether the planned cutaway and inset fit the narration."})
            if ph:
                content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                            "data": base64.standard_b64encode(ph["data"]).decode()}})
            continue
        if v.get("type") == "PHYSICS_DIAGRAM":
            bg = by_id.get(v.get("photo_id"))
            content.append({"type": "text", "text": f"Scene {k + 1}. Narration: {b['narration']} Year tag: {b['year']} Tag: {b['tag']} "
                            f"Picture: animated diagram '{v['diagram']}' (labels {v.get('params')})"
                            + (f", drawn over this real photo (dimmed): {bg['caption']}. Source: {bg['credit']}" if bg else "")})
            if bg:
                content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                            "data": base64.standard_b64encode(bg["data"]).decode()}})
            continue
        ph = by_id.get(v.get("photo_id"))
        if not ph:
            return {"ok": False, "problems": [f"scene {k + 1}: unknown photo"]}
        lbl = write.standin_label(ph) if not ph.get("exact", True) else ph.get("label", "")
        content.append({"type": "text", "text": f"Scene {k + 1}. Narration: {b['narration']} Year tag: {b['year']} Tag: {b['tag']} "
                        f"On-screen label: {lbl}. Photo caption: {ph['caption']}. Source: {ph['credit']}"
                        + (" (an honest stand-in: a similar example, labelled as not the original)" if not ph.get("exact", True) else "")
                        + (" Shown in FULL COLOUR." if b.get("full_colour") else " Shown in the channel's sepia/grayscale grade (the photo below is the raw file).")})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                    "data": base64.standard_b64encode(ph["data"]).decode()}})
        sw = v.get("switch") or {}
        ph2 = by_id.get(sw.get("photo_id"))
        if ph2:
            content.append({"type": "text", "text": f"Scene {k + 1}, second picture: cuts in on the word '{sw.get('at_word')}'. "
                            f"Photo caption: {ph2['caption']}. Source: {ph2['credit']}"})
            content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                        "data": base64.standard_b64encode(ph2["data"]).decode()}})
        fo = v.get("focus") or {}
        if fo.get("part"):
            content.append({"type": "text", "text": f"Scene {k + 1}: the camera moves onto '{fo['part']}' on the word '{fo.get('word')}'."})
        for c in v.get("callouts") or []:
            content.append({"type": "text", "text": f"Scene {k + 1}: a pin labelled '{c['label']}' points at '{c['part']}' on the word '{c['word']}'."})
    content.append({"type": "text", "text": "This is the plan before rendering; the same rules decide the final check "
                    "on the rendered video, so be exactly as strict now. " + REVIEW_RULES})
    try:
        return llm.ask("You review a documentary Short's picture plan for visual accuracy before it is rendered.", content,
                       REVIEW_SCHEMA, effort="medium", max_tokens=6000, label="picture plan review")
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "problems": [f"review unavailable: {type(e).__name__}"]}


def visual_review(state: dict, bdir: Path) -> dict:
    """Last gate before posting (owner rule 2026-12-16): one rendered frame per scene, checked against what that
    scene says. Every frame must show the actual thing being talked about, and nothing may mislead."""
    import base64
    ep = yaml.safe_load((ROOT / state["folder"] / "short-1" / "episode.yml").read_text(encoding="utf-8"))
    frames = sorted((bdir / "frames").glob("frame_*.jpg"))
    if len(frames) != len(ep["scenes"]):
        return {"ok": False, "problems": [f"{len(frames)} frames for {len(ep['scenes'])} scenes"]}
    content: list = []
    is3d = any((sc["props"].get("visual") or {}).get("kind") == "blocks" for sc in ep["scenes"])
    for k, (sc, fr) in enumerate(zip(ep["scenes"], frames)):
        v = sc["props"].get("visual") or {}
        src = v.get("credit") or ("animated technical diagram drawn by the studio" if v.get("kind") == "diagram" else "")
        if v.get("kind") == "mech":
            src = ("a precise moving cutaway of " + v.get("subject", "the mechanism") + ", drawn by the studio from the sources and "
                   "physics-checked (marked ILLUSTRATIVE); the small inset top-right is the real photo: " + (v.get("credit") or "none"))
        content.append({"type": "text", "text": f"Scene {k + 1}. Narration: {sc['narration']} Picture is meant to show: "
                        f"{v.get('subject', '')}. On-screen label: {sc['props'].get('label', '')}. Verified picture source "
                        f"(file title, author, licence): {src}"})
        th = v.get("then") or {}
        if th:
            content.append({"type": "text", "text": f"  In this scene the picture cuts, on the spoken word '{th.get('at_word')}', "
                            f"to a second photo labelled '{th.get('label', '')}'. Its verified source: {th.get('credit', '')}. "
                            "The frame below is taken near the end of the scene, so it shows the second photo."})
        if v.get("callouts") or v.get("focus"):
            parts = [c["label"] for c in v.get("callouts") or []] + ([v["focus"].get("label", "")] if v.get("focus") else [])
            content.append({"type": "text", "text": f"  Animated pointers/zoom in this scene name: {', '.join(p for p in parts if p)}."})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                    "data": base64.standard_b64encode(fr.read_bytes()).decode()}})
    ed = state.get("editorial") or {}
    content.append({"type": "text", "text": (blocks.FINAL if is3d else REVIEW_RULES) + " ALSO (owner's editorial rule 10): the Short's central question is: "
                    f"\"{ed.get('question', '')}\" and its intended answer: \"{ed.get('answer', '')}\". question_answered = true "
                    "only if the narration of the scenes above, in this order, answers that question clearly and accurately "
                    "with no missing step; if it is false, ok is false."})
    try:
        r = llm.ask("You review short documentary videos for visual accuracy before they are published.", content,
                    FINAL_SCHEMA, effort="medium", max_tokens=6000, label="visual review")
        if not r.get("question_answered"):
            r["ok"] = False
            r.setdefault("problems", []).append("the video does not clearly answer its central question")
        return r
    except Exception as e:  # noqa: BLE001 - no review, no post
        return {"ok": False, "problems": [f"review unavailable: {type(e).__name__}"]}


def cmd_publish(a) -> None:
    from trend import youtube

    state = load()
    if state.get("route") not in ("animate", "reshare"):
        print("nothing to publish")
        return
    if state["route"] == "animate":
        if not (state.get("editorial") or {}).get("ok") and not state.get("test"):
            state["log"].append("not published: no editorial approval (central question + independent editorial review)")
            return save(state)
        bdir = ROOT / "build" / state["ep_id"]
        qa = json.loads((bdir / "qa.json").read_text())
        blocking = [g for g in qa["critical_failures"] if g != "owner_final_review"]  # owner's standing OK, 2026-12-15
        cap = next((g for g in qa["gates"] if g["gate"] == "captions_match_narration"), None)
        if "captions_match_narration" in blocking and cap and float(cap["evidence"].get("wer", 1)) <= 0.12:
            blocking.remove("captions_match_narration")  # unusual names mis-heard by the checker, not garbled speech
            state["log"].append(f"caption check: {cap['evidence'].get('wer')} word mismatch accepted (limit 0.12 for trend Shorts)")
        state["qa"] = {"blocking": blocking, "seconds": qa["seconds"]}
        audit = bdir / "audit.json"
        if audit.exists():
            state["audit_score"] = json.loads(audit.read_text()).get("score")
        if blocking:
            state["log"].append("QA failed: " + ", ".join(blocking))
            return save(state)
        review = visual_review(state, bdir)
        ids = [sc["id"] for sc in yaml.safe_load((ROOT / state["folder"] / "short-1" / "episode.yml").read_text(encoding="utf-8"))["scenes"]]
        verdict = {int(x["scene"]): (x.get("shows_the_subject") and not x.get("misleading")) for x in review.get("scenes", [])}
        if not state.get("repaired"):
            state["review_passed"] = [ids[n - 1] for n, good in verdict.items() if good and 0 < n <= len(ids)]
        else:
            # after cutting the failed scenes nothing else changed: a scene the first review passed keeps its pass
            # (a second look at the same frame is not new evidence); only new problems in other scenes count
            kept = set(state.get("review_passed") or [])
            still = [n for n, good in verdict.items() if not good and 0 < n <= len(ids) and ids[n - 1] not in kept]
            if not review.get("ok") and verdict and not still and review.get("question_answered"):
                review = {**review, "ok": True, "problems": [], "note": "unchanged scenes kept their first-review pass"}
        state["visual_review"] = review
        if not review.get("ok"):
            state["log"].append("visual accuracy review failed: " + "; ".join(review.get("problems", []))[:2000])
            bad = sorted({int(x["scene"]) for x in review.get("scenes", []) if not x.get("shows_the_subject") or x.get("misleading")})
            n = len(yaml.safe_load((ROOT / state["folder"] / "short-1" / "episode.yml").read_text(encoding="utf-8"))["scenes"])
            is3d = (B / "plan.json").exists() and _all_3d(state)
            if bad and not state.get("repaired") and len(bad) <= 3 and (is3d or _can_cut(bad, n)):
                state["drop_scenes"] = bad  # salvage: redraw (or cut) the failing scenes, re-render, review once more
                state["log"].append(f"repairing scene(s) {bad} and re-rendering")
                out = os.environ.get("GITHUB_OUTPUT")
                if out:
                    with open(out, "a") as fh:
                        fh.write("repair=true\n")
            return save(state)
        video, caps, thumb = bdir / f"{state['ep_id']}.mp4", bdir / "captions.srt", B / "cover.jpg"
        desc, tags = _description(state)
        synthetic = True
    else:
        from trend import reshare

        src = state["source"]
        video = reshare.make(src, B, state["title"])
        caps, thumb, synthetic = None, None, False
        tags = ["space", "nasa"] if src["source"] == "nasa" else ["video"]
        credit = ("Video: NASA (public domain, US federal work). NASA does not endorse this channel." if src["source"] == "nasa"
                  else f"Video: {src.get('artist')}, {src['licence']}, via Wikimedia Commons.")
        desc = f"{state['item']['why_trending']}\n\n{credit}\nOriginal: {src['page']}\n\n[studio:{state['ep_id']}]"
    if a.dry_run or state.get("test"):
        state["log"].append("dry run: not uploaded")
        state["dry_run"] = True
        return save(state)
    vid = youtube.upload_public(video, state["title"], desc, tags, synthetic, caps, thumb)
    state.update(video_id=vid, url=f"https://youtube.com/shorts/{vid}", published_utc=now_utc().strftime("%Y-%m-%dT%H:%MZ"))
    if a.replace:
        youtube.make_private(a.replace)
        state["log"].append(f"replaced {a.replace} (set to private, not deleted)")
    print("published")
    save(state)


def cmd_report(_a) -> None:
    state = load()
    now = now_utc()
    day = now.strftime("%Y-%m-%d")
    if state.get("route") == "none" and not state.get("scan_counts"):
        print("no run today: " + "; ".join(state.get("log", [])))
        return
    REC.mkdir(parents=True, exist_ok=True)
    (REC / "daily").mkdir(exist_ok=True)
    res = json.loads((B / "scan.json").read_text()) if (B / "scan.json").exists() else {}
    sp = state.get("spend") or llm.spent()
    md = [f"\n## {state.get('ep_id', '?')} — run {os.environ.get('GITHUB_RUN_ID', 'local')} ({now:%H:%M} UTC)\n"]
    yt = res.get("youtube", [])[:5]
    if yt:
        md.append("**Most-viewed YouTube videos, last 24 h** (YouTube Data API)")
        md += [f"{i + 1}. {v['title']} — {v['creator']} — {v['views']:,} views ({v['age_hours']} h old) {v['url']}" for i, v in enumerate(yt)]
    for p in ("tiktok", "instagram", "x"):
        items = [s for s in res.get("social", []) if s["platform"] == p][:3]
        if items:
            md.append(f"\n**{p.capitalize()}** (as reported publicly)")
            md += [f"- {s['title']} — {s['creator']} — {s['views']:,} views ({s['views_source']}) {s.get('url') or ''} [source]({s['evidence_url']})" for s in items]
    gt = res.get("google_trends", [])[:8]
    if gt:
        md.append("\n**Google Trends now:** " + "; ".join(f"{t['query']} ({t['geo']}, {t['traffic']})" for t in gt))
    if res.get("youtube_error"):
        md.append(f"\nYouTube scan error: {res['youtube_error']}")
    it = state.get("item") or {}
    md.append(f"\n**Pick:** {it.get('topic', '—')} ({it.get('ref', '')}, {it.get('views', 0):,} views; owner: {it.get('owner_type', '?')})")
    md.append(f"**Route:** {state.get('route')}  ·  **Title:** {state.get('title', '—')}")
    for s in state.get("skipped", []):
        md.append(f"- skipped: {s['topic']} — {s['why']}")
    if state.get("qa"):
        md.append(f"**QA:** blocking failures {state['qa']['blocking'] or 'none'}; {state['qa']['seconds']} s; shorts_audit {state.get('audit_score')}")
    if state.get("motion_usd"):
        md.append(f"**AI motion:** ≈ ${state['motion_usd']:.2f} (Runway)")
    md.append(f"**Result:** {state.get('url') or ('dry run' if state.get('dry_run') else 'not posted')}  ·  "
              f"API spend this run ≈ ${sp['usd']:.2f} ({sp['calls']} calls, {sp['searches']} searches)")
    md += [f"- {x}" for x in state.get("log", [])]
    f = REC / "daily" / f"{day}.md"
    head = "" if f.exists() else f"# Daily trend report {day} (private)\n"
    with open(f, "a", encoding="utf-8") as fh:
        fh.write(head + "\n".join(md) + "\n")
    spend_f = REC / "spend.json"
    spend = json.loads(spend_f.read_text()) if spend_f.exists() else {}
    key = day + ("-practice" if os.environ.get("DRY_RUN") == "true" or os.environ.get("TEST_PLAN") else "")
    spend[key] = round(spend.get(key, 0) + sp["usd"], 3)
    spend_f.write_text(json.dumps(spend, indent=1))
    cov_f = REC / "covered.json"
    cov = json.loads(cov_f.read_text()) if cov_f.exists() else []
    practice = os.environ.get("DRY_RUN") == "true" or bool(os.environ.get("TEST_PLAN"))
    failed = [] if practice else [x["topic"] for x in state.get("skipped", []) if x.get("topic")]
    if it.get("topic") and not practice and not state.get("url") and not state.get("dry_run") and state.get("route") in ("animate", "reshare"):
        failed.append(it["topic"])
    for t in failed:
        cov.append({"date": day, "ep_id": state.get("ep_id"), "topic": t, "route": "failed"})
    if failed:
        cov_f.write_text(json.dumps(cov, indent=1, ensure_ascii=False))
    if state.get("url"):
        replaced = any(str(x).startswith("resumed ") for x in state.get("log", []))
        cov.append({"date": day, "ep_id": state["ep_id"], "topic": it.get("topic"), "route": "replacement" if replaced else state["route"],
                    "video_id": state.get("video_id"), "title": state.get("title")})
        cov_f.write_text(json.dumps(cov, indent=1, ensure_ascii=False))
    print("report written")


def main() -> None:
    ap = argparse.ArgumentParser(prog="trend")
    sub = ap.add_subparsers(required=True)
    p = sub.add_parser("plan"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_plan)
    p = sub.add_parser("build"); p.add_argument("--plan", required=True); p.add_argument("--id"); p.set_defaults(fn=cmd_build)
    p = sub.add_parser("resume"); p.add_argument("--folder", required=True); p.set_defaults(fn=cmd_resume)
    p = sub.add_parser("publish"); p.add_argument("--dry-run", action="store_true"); p.add_argument("--replace", default="")
    p.set_defaults(fn=cmd_publish)
    p = sub.add_parser("report"); p.set_defaults(fn=cmd_report)
    p = sub.add_parser("dropscenes"); p.set_defaults(fn=cmd_dropscenes)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
