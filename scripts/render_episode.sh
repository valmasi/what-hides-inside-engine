#!/usr/bin/env bash
# Full render of one episode on a cloud runner: narration -> sound -> picture -> assemble -> QA.
# usage: scripts/render_episode.sh episodes/B-contactless/long
set -euo pipefail
EP="$1"
COMP=$(python -c "import yaml,sys;print(yaml.safe_load(open('$EP/episode.yml'))['composition'])")
KIND=$(python -c "import yaml,sys;print(yaml.safe_load(open('$EP/episode.yml'))['kind'])")
python -c "from studio.policy import require_kind; require_kind('$KIND')"  # Shorts only (owner 2026-12-06)
ORIENT=$([ "$KIND" = "short" ] && echo Portrait || echo Landscape)
B="build/$COMP"
t=$(date +%s); python -m studio.cli narrate "$EP"; echo "narrate_s=$(( $(date +%s)-t ))" >> "$B/timings.env"
t=$(date +%s); python -m studio.cli sound "$EP"; echo "sound_s=$(( $(date +%s)-t ))" >> "$B/timings.env"
python scripts/fetch_kit_assets.py > "$B/kit_assets.log"
cd animation
t=$(date +%s)
npx remotion render src/index.ts "$ORIENT" "../$B/picture.mp4" --props="../$B/props.json" --concurrency="${RENDER_CONCURRENCY:-2}" --muted --log=info 2>&1 | grep -vE "^\s*$" | grep -E "Rendered|Encoded|error|Error|warn" | tail -20
echo "remotion_render_s=$(( $(date +%s)-t ))" >> "../$B/timings.env"
cd ..
python -m studio.cli assemble "$EP"
for T in $(python -c "import yaml;print(' '.join(yaml.safe_load(open('$EP/episode.yml')).get('thumbnails') or []))"); do
  (cd animation && npx remotion still src/index.ts Thumb "../$B/thumb_$T.png" --props="{\"id\":\"$T\"}" --log=error)
done
EPID=$(python -c "import yaml;print(yaml.safe_load(open('$EP/episode.yml'))['id'])")
python scripts/render_packaging.py --one "$EPID" "$B" || echo "packaging cover failed (non-fatal)"
python -m studio.cli qa "$EP" ${SKIP_ASR:+--skip-asr} | tee "$B/qa.txt"
[ "$KIND" = "short" ] && { python scripts/shorts_audit.py "$B" || true; }
cat "$B/timings.env"
