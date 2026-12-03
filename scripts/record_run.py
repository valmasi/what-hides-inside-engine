"""Write a durable run record (records/runs/<run>.json) and print a Markdown summary."""
import json, os, sys, time
from pathlib import Path
import yaml
ep_dir, run_id = Path(sys.argv[1]), sys.argv[2]
ep = yaml.safe_load((ep_dir / "episode.yml").read_text(encoding="utf-8"))
b = Path("build") / ep["composition"]
rec = {"episode": ep["id"], "path": str(ep_dir), "run_id": run_id, "recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "runner": {"cpus": os.cpu_count()}, "cost_gbp": 0.0, "cost_note": "GitHub-hosted runner within free private-repo minutes; R2 within free tier"}
if (b / "timings.env").exists():
    rec["timings_s"] = {k: int(v) for k, v in (l.split("=") for l in (b / "timings.env").read_text().split())}
if (b / "qa.json").exists():
    q = json.loads((b / "qa.json").read_text())
    rec["qa"] = {"sha256": q["sha256"], "bytes": q["bytes"], "seconds": q["seconds"], "critical_failures": q["critical_failures"],
                 "gates": {g["gate"]: g["result"] for g in q["gates"]}}
if (b / "manifest.json").exists():
    rec["storage"] = json.loads((b / "manifest.json").read_text())
Path("records/runs").mkdir(parents=True, exist_ok=True)
Path(f"records/runs/{run_id}.json").write_text(json.dumps(rec, indent=1))
print(f"## {ep['id']} — run {run_id}\n")
if "qa" in rec:
    print(f"* Length {rec['qa']['seconds']} s, {rec['qa']['bytes']/1e6:.1f} MB, sha256 `{rec['qa']['sha256'][:16]}…`")
    print(f"* Critical QA failures: {', '.join(rec['qa']['critical_failures']) or 'none'}\n")
    for g, r in rec["qa"]["gates"].items():
        print(f"  * {r} {g}")
if "timings_s" in rec:
    print("\n* Timings: " + ", ".join(f"{k} {v}s" for k, v in rec["timings_s"].items()))
link = b / "review_link.txt"
if link.exists():
    print(f"\n**Private review link (expires in 7 days):** {link.read_text().strip()}")
