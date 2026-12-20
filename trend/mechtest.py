"""Build one mechanism cutaway from a private spec (plan + beat), without making a Short: for testing the generator.

python -m trend.mechtest records/mechtests/<name>.json   -> build/trend/mech/ (preview mp4, stills, architecture, log)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from trend import assets, llm, mech


def main(path: str) -> None:
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    plan, beat = spec["plan"], spec["plan"]["beats"][spec["beat_index"]]
    photo = None
    if spec.get("photo_query"):
        for c in assets.commons(spec["photo_query"], 4):
            try:
                c["data"] = assets.prepare(c["url"], assets.OUT / "_cand" / "mechtest.jpg")
                c.setdefault("caption", (c.get("title", "") + " " + c.get("desc", "")).strip() or spec["photo_query"])
                photo = c
                break
            except Exception:  # noqa: BLE001
                continue
    log: list[str] = []
    ok = mech.build(spec.get("id", "m_test"), plan, beat, photo, log, [])
    usd = llm.spent()["usd"]
    mech.OUT.mkdir(parents=True, exist_ok=True)
    (mech.OUT / "log.txt").write_text("\n".join(log) + f"\n\nresult: {'PASSED' if ok else 'FAILED'}; spend ${usd:.2f}\n", encoding="utf-8")
    print(f"result: {'PASSED' if ok else 'FAILED'}; spend ${usd:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
