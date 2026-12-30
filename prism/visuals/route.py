"""Stable two-slot render strategy. Never change an older master's format."""
from datetime import date
START = date(2026, 12, 31)
ENGINES = {'2': 'three-remotion', '3': 'godot'}
def engine_for(key):
    day, slot = key.rsplit('-', 1)
    if date.fromisoformat(day) < START:
        return 'cpp'
    if slot not in ENGINES:
        raise ValueError('No authorised new visual slot')
    return ENGINES[slot]
