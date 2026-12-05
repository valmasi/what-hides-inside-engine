"""Deterministic cloud queue planner. Does not render or publish."""
import argparse, hashlib, json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

MOVES = ["march", "step-touch", "heel-dig", "knee-lift", "mini-squat"]

def plan(config, start, days=7):
    if not 1 <= days <= 60:
        raise ValueError("days must be between 1 and 60")
    result = []
    for day in range(days):
        date = start + timedelta(days=day)
        quest = (date - datetime(2026, 12, 6).date()).days + 1
        offset = date.toordinal() % len(MOVES)
        moves = MOVES[offset:] + MOVES[:offset]
        for slot in config["slots"]:
            when = datetime(date.year, date.month, date.day, slot["hour"],
                            tzinfo=ZoneInfo(config["timezone"]))
            kind = slot["kind"]
            key = f"daily-quest-fit:{date.isoformat()}:{kind}"
            result.append({
                "job_id": hashlib.sha256(key.encode()).hexdigest()[:20],
                "date": date.isoformat(), "kind": kind,
                "publish_at": when.astimezone(timezone.utc).isoformat(),
                "title": (f"5-Minute No-Jumping Workout | Daily Quest {quest}"
                          if kind == "routine" else
                          f"Controller Down: Try This {moves[0].replace('-', ' ')} Quest"),
                "duration_seconds": 300 if kind == "routine" else 40,
                "moves": moves if kind == "routine" else moves[:1],
                "work_seconds": 45 if kind == "routine" else 30,
                "recovery_seconds": 15 if kind == "routine" else 10,
                "state": "awaiting_render",
                "required_checks": ["rights", "exercise_form", "foot_contact",
                    "full_body_visible", "voice_sync", "audio", "originality",
                    "thumbnail_accuracy", "owner_first_render"],
                "description": "Animated low-impact workout for adults. Move at your pace. "
                    "Complete a suitable warm-up first. Stop if you feel pain or unwell. "
                    "Before/after artwork is a humorous change in mood, not a promised body transformation."
            })
    return result

def launch_blockers(config, actual_channel_id):
    errors = []
    if not config.get("launch_enabled"): errors.append("launch_disabled")
    if not config.get("channel_id") or config["channel_id"] != actual_channel_id:
        errors.append("channel_mismatch_or_missing")
    for field in ("character_rights_verified", "movement_reviewed", "first_render_approved"):
        if not config.get(field): errors.append(field)
    return errors

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True)
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--output", default="build/fitness-queue.json")
    args = parser.parse_args()
    config = json.loads(Path("fitness/config.json").read_text())
    jobs = plan(config, datetime.fromisoformat(args.start).date(), args.days)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"jobs": jobs, "launch_blockers":
        launch_blockers(config, None)}, indent=2))
    print(f"Prepared {len(jobs)} jobs. No uploads or paid workloads executed.")
