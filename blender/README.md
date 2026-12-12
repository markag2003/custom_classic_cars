# Blender source for all six builds

| Build | Blender file | Settings |
|---|---|---|
| 1963 Split-Window Coupe | `split63.blend` | `cfg_split63.json` |
| 1963 Roadster | `roadster63.blend` | `cfg_roadster63.json` |
| 1965 Roadster · Blue | `blue65.blend` | `cfg_blue65.json` |
| 1965 Roadster · White & Teal | `white65.blend` | `cfg_white65.json` |
| 1958 Convertible | `conv58.blend` | `cfg_conv58.json` |
| 1960 Custom Convertible | `green60.blend` | `cfg_green60.json` |

Open any `.blend` in Blender 4.5+ to inspect or render the car. Each part is a
separate object (Body, Greenhouse, Glass, Interior, Wheel x4, Trim, ...). Soft
shadowing is baked into the "AO" colour attribute.

## Rebuild a car
    blender -b -P car.py -- cfg_green60.json

Every car is built by `car.py` (body, windows, interior, trim) with `wheels.py`
(wheel styles `fork5`, `y10`, `turbine`, `billet58`, `slot12`) and `lib.py`
(helpers). Each run writes `<name>.blend` and `<name>.glb`. The settings files
hold paint and interior colours, wheel style, tire stripe or whitewall, vents,
hood grilles, stinger stripe, flares, side exhaust, grille teeth and the 1958
hood louvres. Paths in the scripts point at `/home/claude/bl/work/`; change
them to this folder.

## Put a rebuilt car on the site
Compress with gltf-transform (`meshopt`) and replace `assets/<name>.gltf.json`
(or point the build's `car.gltf` in `config.js` at a `.glb`).

`render.py` makes Cycles studio test renders: `blender -b -P render.py -- <name> 24`.
