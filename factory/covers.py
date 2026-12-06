"""Makes a cover picture (1080x1920) for EVERY Short of EVERY episode (folder is created in "Ready to Upload" if needed)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import render

n = 0
for e in sorted(render.EPIS.glob("tk*.json")):
    data = json.loads(e.read_text(encoding="utf-8")); ep = e.stem
    sh_dir = render.READY / ep / "Shorts"
    if not data.get("shorts"): continue
    sh_dir.mkdir(parents=True, exist_ok=True)
    for k, sh in enumerate(data.get("shorts", []), 1):
        cv = sh_dir / f"{ep}_short{k}_cover.jpg"
        try: render.short_cover(ep, data, sh, k, cv); n += 1; print(f"  {ep} Short {k}: {cv.name}")
        except Exception as ex: print(f"  {ep} Short {k}: FAILED ({ex})")
print(f"\nDone: {n} covers made. They are inside each video's Shorts folder in Ready to Upload.")
