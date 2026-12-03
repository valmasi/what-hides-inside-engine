"""One page with a fresh 7-day private link for the latest render of every episode (owner review on a phone)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from studio.storage import Gateway  # noqa: E402

latest = {}
for p in sorted(Path("records/runs").glob("*.json")):
    r = json.loads(p.read_text())
    if r.get("storage") and (r["episode"] not in latest or int(r["run_id"]) > int(latest[r["episode"]]["run_id"])):
        latest[r["episode"]] = r
gw = Gateway()
print("## Studio review links (private, expire in 7 days)\n")
print("| Episode | Length | Automated QA | Review |\n|---|---|---|---|")
for ep in sorted(latest):
    r = latest[ep]
    q = r.get("qa", {})
    fails = [g for g, v in q.get("gates", {}).items() if v == "FAIL" and g != "owner_final_review"]
    status = "all automated gates pass" if not fails else "fails: " + ", ".join(fails)
    link = gw.sign(f"previews/{ep}/{r['run_id']}")
    print(f"| {ep} | {q.get('seconds', '?')} s | {status} | [open]({link}) |")
print("\nReply to Claude with `approve <episode>` or a list of changes. Nothing is published from these pages.")
