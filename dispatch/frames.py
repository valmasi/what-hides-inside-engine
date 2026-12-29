import json
from pathlib import Path
from .stage import render
w=Path('build/investigation')
render(json.loads((w/'today.json').read_text()),w/'frames',json.loads((w/'timing.json').read_text()))
