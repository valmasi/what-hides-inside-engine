"""Download the visual kit's third-party art onto the render runner (animation/public/kit/, git-ignored).

Reads the names in animation/src/kit/assets.ts. Sources are pinned and licensed for commercial use:
  Fluent Emoji 3D (Microsoft, MIT) at a fixed commit; Noto animated emoji Lottie (Google, CC BY 4.0, credited).
Fails if any file is missing, so a render never silently ships with a blank image.
"""
import concurrent.futures as cf
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLUENT_COMMIT = "1ffb34c752ecf5d402f04cfb4b392c77f57c54bc"
SRC = (ROOT / "animation/src/kit/assets.ts").read_text(encoding="utf-8")
OUT = ROOT / "animation/public/kit"
UA = {"User-Agent": "what-hides-inside-engine/1.0 (+github.com/valmasi/what-hides-inside-engine)"}


def slug(n: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", n.lower()).strip("_")


def get(url: str, dest: Path) -> str:
    if dest.exists() and dest.stat().st_size > 0:
        return f"cached {dest.name}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                data = r.read()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return f"ok {dest.name} {len(data)//1024} KB"
        except Exception as e:  # noqa: BLE001
            err = e
    raise SystemExit(f"Could not fetch {url}: {err}")


jobs = []
block = SRC[SRC.index("export const FLUENT"):SRC.index("] as const")]
for name in re.findall(r'"([^"]+)"', block):
    file = name.lower().replace(" ", "_") + "_3d.png"
    url = (f"https://raw.githubusercontent.com/microsoft/fluentui-emoji/{FLUENT_COMMIT}/assets/"
           f"{urllib.parse.quote(name)}/3D/{urllib.parse.quote(file)}")
    jobs.append((url, OUT / "fluent" / f"{slug(name)}.png"))
noto_block = SRC[SRC.index("export const NOTO"):]
for code in re.findall(r':\s*"([0-9a-f_]+)"', noto_block[:noto_block.index("} as const")]):
    jobs.append((f"https://fonts.gstatic.com/s/e/notoemoji/latest/{code}/lottie.json", OUT / "noto" / f"{code}.json"))

with cf.ThreadPoolExecutor(8) as ex:
    for line in ex.map(lambda j: get(*j), jobs):
        print(line)
print(f"{len(jobs)} kit assets ready in {OUT.relative_to(ROOT)}", file=sys.stderr)
