import sys
from pathlib import Path
root = Path('.').resolve()
if str(root) not in sys.path:
    sys.path.insert(0, str(root))
import json
from dataclasses import asdict
import numpy as np

from physlint import core

videos = list(Path('data/raw/youtube').glob('*.mp4')) + list(Path('data/raw/dataset').glob('*.mp4'))
outdir = Path('outputs/eval')
outdir.mkdir(parents=True, exist_ok=True)
ckpt = '.physlint/physics_backend.npz'
if not Path(ckpt).exists():
    raise SystemExit('Checkpoint not found: ' + ckpt)

for v in videos:
    print('Evaluating', v)
    res = core.evaluate_video(str(v), checkpoint_path=ckpt)
    try:
        payload = asdict(res)
    except Exception:
        payload = getattr(res, '__dict__', {})
    def clean(obj):
        if isinstance(obj, (list, tuple)):
            return [clean(x) for x in obj]
        if isinstance(obj, dict):
            return {k: clean(v) for k, v in obj.items()}
        if isinstance(obj, (int, float, str, type(None), bool)):
            return obj
        if hasattr(obj, '__array_interface__') or isinstance(obj, np.ndarray):
            return obj.tolist()
        if hasattr(obj, '__dict__'):
            return clean(obj.__dict__)
        return str(obj)
    payload = clean(payload)
    json_path = outdir / (v.stem + '.json')
    with open(json_path, 'w', encoding='utf8') as f:
        json.dump(payload, f, indent=2)
    png_path = outdir / (v.stem + '.png')
    core.render_timeline_plot(res, str(png_path))
    print('Wrote', json_path, png_path)

print('Done.')
