# 1963 split-window: Blender source

- `split63.blend`: the model (Blender 4.5). Parts are separate objects:
  Body, Greenhouse, Glass, WindowTrim, Interior, Wheel x4, Trim, VentInserts,
  Underbody, Plate. Soft shadowing is baked into the "AO" colour attribute.
- `build.py`: rebuilds the whole car from scratch. Edit `cfg.json` (paint,
  interior colour, wheel positions) or the profile curves in the script.
  Run: `blender -b -P build.py` (or with the `bpy` Python module).
- `render.py`: Cycles studio test renders.
- `split63.glb`: raw export. The site uses a compressed copy
  (`site/assets/split63.gltf.json`, Meshopt, embedded so the artifact host can
  serve it).
