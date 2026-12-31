"""Render an isolated V2 candidate. Never produce a publication-ready file."""
from pathlib import Path
import json
import subprocess
import sys
import time

PRISM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PRISM))

from quality import master
from render import render
from route import engine_for

# Reference films are copied in runner scratch. Their public episode files and
# approved masters remain immutable. The test keys only select candidate lanes.
FIXTURES = {
    'three-remotion': ('2027-01-03-2', '2026-12-30-2'),
    'godot': ('2027-01-03-3', '2026-12-30-3'),
}


def run(engine):
    key, reference = FIXTURES[engine]
    if engine_for(key) != engine:
        raise ValueError('Incorrect candidate engine')
    fixture = PRISM / 'episodes' / f'{key}.py'
    try:
        with fixture.open('xb') as f:
            f.write((PRISM / 'episodes' / f'{reference}.py').read_bytes())
    except FileExistsError:
        raise SystemExit('Existing episode at test key; stop')
    start = time.monotonic()
    try:
        wrong_engine = 'godot' if engine == 'three-remotion' else 'three-remotion'
        try:
            render(key, False, pilot_renderer=wrong_engine)
        except ValueError as exc:
            if str(exc) != 'Pilot renderer does not match the assigned slot':
                raise
        else:
            raise AssertionError('Wrong slot engine was accepted')
        render(key, False, pilot_renderer=engine)
        master(key, 'calibration-do-not-post')
        data = json.loads(Path('meta.json').read_bytes())
        if data.get('pilot_only') is not True or data.get('visual_renderer') != engine:
            raise ValueError('Pilot metadata missing')
        if not 50 <= data['duration'] <= 59 or data['file'] != 'calibration-do-not-post.mp4':
            raise ValueError('Invalid isolated master')
        streams = json.loads(subprocess.check_output([
            'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', 'short.mp4'
        ]))['streams']
        video = streams[0]
        if (video['width'], video['height'], video['avg_frame_rate']) != (1080, 1920, '30/1'):
            raise ValueError('Wrong master format')
        print(f'Pilot only: {engine} rendered and encoded in {time.monotonic()-start:.1f}s')
    finally:
        fixture.unlink()


if __name__ == '__main__':
    run(sys.argv[1])
