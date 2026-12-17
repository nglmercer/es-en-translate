"""Generate the scroll-scene keyframes from Cinetic Studio's motion primitives."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / 'skills/cinetic-studio/scripts'))
from motion import sweep

frames = []
for i in range(61):
    t = i / 60
    source, transfer, result = sweep(t, [.22, .68, .88], [.21, .45, .32], attack=.46)
    frames.append([round(float(x), 4) for x in (source, transfer, result)])
out = Path(__file__).resolve().parents[2] / 'src/features/landing/timeline.json'
out.write_text(json.dumps(frames, separators=(',', ':')) + '\n', encoding='utf-8')
