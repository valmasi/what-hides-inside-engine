"""The desk: What Hides Inside Shorts written by a Claude session on the owner's plan, not by paid API calls
(owner 2026-12-29: "Yes, like Matchstick"). A morning scheduled task writes, checks and previews one Short a day
and puts it in the queue; the daily GitHub run (trend.writer: desk) renders, reviews and posts the oldest one.

    python -m trend.desk rules              # the writing + editorial rules for the 3D look (read before writing)
    python -m trend.desk prompts            # the brief for the independent editor and the fact-checker agents
    python -m trend.desk status             # queue, last posts, last failures, today's trending videos
    python -m trend.desk check FILE.json    # structure, words, scenes: must print OK before queueing
    python -m trend.desk queue FILE.json    # send a checked Short to the queue (private studio repo)

FILE.json = {"item": {topic, why_trending, ref, views}, "plan": <the script in the 3D schema>,
             "factcheck": {"claims": [{id, verdict: supported|qualified, note}]},
             "editorial": {"question", "answer", "answer_sentence", "notes"}}
"""
from __future__ import annotations

import base64
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

from trend import blocks, pick, write

GH = r"C:\Program Files\GitHub CLI\gh.exe"
STUDIO = "valmasi/ai-animation-studio"
QUEUE = "records/trends/queue"


def _gh(*args: str, data: bytes | None = None) -> str:
    r = subprocess.run([GH, *args], input=data, capture_output=True, check=False)
    if r.returncode:
        raise SystemExit(r.stderr.decode(errors="replace")[:400])
    return r.stdout.decode("utf-8", errors="replace")


def _read(path: str, default=None):
    try:
        return _gh("api", f"repos/{STUDIO}/contents/{path}", "-H", "Accept: application/vnd.github.raw")
    except SystemExit:
        return default


def rules() -> None:
    write.LOOK = "blocks"
    print(write.style())
    print("\n" + write.ACCURACY)
    print("\nTOPIC SAFETY RULES\n" + pick.RULES)
    print("\n" + blocks.PICK.strip())
    print("\nJSON SHAPE of 'plan' (all fields required):\n" + json.dumps(write.plan_schema(), indent=1)[:6000])


def prompts() -> None:
    write.LOOK = "blocks"
    print("=== EDITOR (give this brief + the script as text to a fresh agent that did not write it) ===")
    print(write.EDITORIAL_REVIEW + blocks.EDITOR)
    print("Answer: question_clear, answered, answer_sentence (quote), per beat: serves_question, off_topic_or_decorative,"
          " needs_inference, picture_demonstrates; missing_links; unexplained_facts; ok; problems.")
    print("\n=== FACT-CHECKER (a second fresh agent with web search; give it sources, claims and narration) ===")
    print("You are an independent fact-checker. You did not write this script. Open the cited sources and search when needed. "
          "A claim is 'supported' only if a cited source says it; 'qualified' if true with the qualifier the narration already gives; "
          "otherwise 'unsupported'. Blogs, recipe or restaurant sites, shops, content farms, Baidu Baike or social posts never support "
          "a claim. Historical claims (dates, firsts, inventors, origins, names) need a museum, archive, university, peer-reviewed, "
          "official or standards source or a major reference work; a myth the better sources dispute is unsupported. List any "
          "narration sentence that states a fact no claim covers. Judge meaning, not wording.")


def status() -> None:
    q = json.loads(_read(QUEUE, "[]") or "[]")
    names = sorted(x["name"] for x in q if isinstance(x, dict) and x.get("name", "").endswith(".json"))
    print(f"QUEUE: {len(names)} waiting " + ", ".join(names))
    cov = json.loads(_read("records/trends/covered.json", "[]") or "[]")
    print("\nLAST 10 RECORDS (date, route, video, topic): do not repeat a topic from the last 14 days")
    for x in cov[-10:]:
        print(f"  {x.get('date')} {x.get('route')} {x.get('video_id') or '-'} {x.get('topic', '')[:80]}")
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    for d in (today, (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).strftime("%Y-%m-%d")):
        rep = _read(f"records/trends/daily/{d}.md")
        if rep:
            print(f"\nDAILY REPORT {d} (last part):\n" + rep[-2500:])
            break
    scan = _read("records/trends/scan_latest.json")
    if scan:
        s = json.loads(scan)
        print(f"\nTRENDING (scanned {s.get('scanned_utc')}):")
        for v in s.get("youtube", [])[:15]:
            print(f"  YT {v.get('views', 0):>11,} {v.get('title', '')[:90]}")
        for t in s.get("google_trends", [])[:15]:
            print(f"  GT {t.get('traffic', ''):>6} {t.get('query', '')} | " + "; ".join(n.get("title", "") for n in t.get("news", []))[:110])


def _load(path: str) -> dict:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    for k in ("item", "plan", "factcheck", "editorial"):
        if k not in d:
            raise SystemExit(f"missing '{k}'")
    return d


def problems(d: dict) -> list[str]:
    write.LOOK = "blocks"
    p = blocks.fill(json.loads(json.dumps(d["plan"])))
    errs = list(write.lint(p))
    ids = {c["id"] for c in p["claims"]}
    verdict = {c["id"]: c.get("verdict") for c in d["factcheck"].get("claims", [])}
    for c in ids:
        if verdict.get(c) not in ("supported", "qualified"):
            errs.append(f"claim {c}: the fact-checker's verdict must be supported or qualified (now {verdict.get(c)})")
    ed = d["editorial"]
    for k in ("question", "answer", "answer_sentence"):
        if len((ed.get(k) or "").split()) < 3:
            errs.append(f"editorial.{k} is missing (the independent editor's verdict)")
    if (ed.get("question") or "").strip() != (p.get("question") or "").strip():
        errs.append("editorial.question must be the plan's question")
    for k in ("topic", "why_trending"):
        if not d["item"].get(k):
            errs.append(f"item.{k} is missing")
    return errs


def check(path: str) -> None:
    d = _load(path)
    errs = problems(d)
    for b in d["plan"]["beats"]:
        print(f"- [{b['role']}] {b['narration']}\n    scene: {blocks.describe(b['visual'])}")
    words = sum(len(b["narration"].split()) for b in d["plan"]["beats"])
    print(f"\n{len(d['plan']['beats'])} beats, {words} words (~{words / 2.6:.0f} s)")
    print("\nOK" if not errs else "\nPROBLEMS:\n" + "\n".join(f"  {e}" for e in errs))
    sys.exit(1 if errs else 0)


def queue(path: str) -> None:
    d = _load(path)
    errs = problems(d)
    if errs:
        raise SystemExit("not queued; fix first:\n" + "\n".join(errs))
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    slug = "".join(ch if ch.isalnum() else "-" for ch in d["item"]["topic"].lower())[:40].strip("-")
    name = f"{QUEUE}/{stamp}-{slug}.json"
    d["queued_utc"] = stamp
    body = json.dumps({"message": f"Desk: queue {slug}", "content": base64.b64encode(json.dumps(d, indent=1, ensure_ascii=False).encode()).decode()})
    _gh("api", "-X", "PUT", f"repos/{STUDIO}/contents/{name}", "--input", "-", data=body.encode())
    print(f"queued {name}")


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:] or ["status"]
    {"rules": rules, "prompts": prompts, "status": status, "check": lambda: check(rest[0]), "queue": lambda: queue(rest[0])}[cmd]()
