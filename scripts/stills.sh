#!/usr/bin/env bash
# Cheap visual QA: narrate (cached), then render one 960px still per scene at 60% of its length.
set -euo pipefail
EP="$1"
COMP=$(python -c "import yaml;print(yaml.safe_load(open('$EP/episode.yml'))['composition'])")
KIND=$(python -c "import yaml;print(yaml.safe_load(open('$EP/episode.yml'))['kind'])")
ORIENT=$([ "$KIND" = "short" ] && echo Portrait || echo Landscape)
python -m studio.cli narrate "$EP"
mkdir -p "build/$COMP/stills"
for F in $(python -c "import json;t=json.load(open('build/$COMP/timeline.json'));print(' '.join(str(int(s['from']+s['frames']*0.6)) for s in t['scenes']))"); do
  (cd animation && npx remotion still src/index.ts "$ORIENT" "../build/$COMP/stills/f$(printf %06d $F).jpg" --props="../build/$COMP/props.json" --frame=$F --scale=0.5 --image-format=jpeg --log=error)
done
ffmpeg -y -loglevel error -pattern_type glob -i "build/$COMP/stills/*.jpg" -vf "tile=5x6:padding=4" -frames:v 1 "build/$COMP/stills_sheet.jpg"
