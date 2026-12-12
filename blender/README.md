# Blender source for all five builds

| Build | Blender file | Settings |
|---|---|---|
| 1963 Split-Window Coupe | `split63.blend` | `build.py` + `cfg.json` |
| 1963 Roadster | `roadster63.blend` | `cfg_roadster63.json` |
| 1965 Roadster · Blue | `blue65.blend` | `cfg_blue65.json` |
| 1965 Roadster · White & Teal | `white65.blend` | `cfg_white65.json` |
| 1958 Convertible | `conv58.blend` | `cfg_conv58.json` |

Open any `.blend` in Blender 4.5+ to inspect or render the car. Each part is a
separate object (Body, Glass, Interior, Wheel x4, Trim, ...). Soft shadowing is
baked into the "AO" colour attribute.

## Rebuild a car
    blender -b -P car.py -- cfg_roadster63.json    # roadsters and the 1958
    blender -b -P build.py                         # the split-window coupe
Each run writes `<name>.blend` and `<name>.glb`. The settings files hold paint
and interior colours, wheel style (`five`, `multi`, `wire`, `chrome58`), tire
stripe or whitewall, vents (`63`/`65`), hood grilles, stinger stripe, flares,
side exhaust and wheel positions. Paths in the scripts point at
`/home/claude/bl/work/`; change them to this folder.

## Put a rebuilt car on the site
Compress with gltf-transform (`meshopt`) and replace `site/assets/<name>.gltf.json`
(or point the build's `car.gltf` in `config.js` at a `.glb`).

`render.py` makes Cycles studio test renders: `blender -b -P render.py -- <name> 24`.
