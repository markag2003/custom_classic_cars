# Custom Classic Cars

Website for Custom Classic Cars: classic Corvette builds, sold at
Barrett-Jackson events. A scroll-driven 3D showroom in the style of a dark
photo studio. Each build gets its own section, and a light sweep swaps one car
for the next as you scroll.

Live site (once GitHub Pages is on): https://markag2003.github.io/custom_classic_cars/

## What's here

| Path | What it is |
|---|---|
| `index.html`, `render.js`, `app.js`, `config.js` | The website (static, no build needed to edit content) |
| `config.js` | All text, builds, build sheets, photos, 3D car colours and the enquiry form |
| `assets/*.gltf.json` | All six builds, modelled in Blender (compressed glTF) |
| `photos/` | Build photos (WebP) and a render of the 1960 |
| `src/` | Source of the 3D scene (`app.js`) and the code-built models of the other builds (`cars.js`) |
| `blender/` | Blender files for all six cars plus the scripts that build them (see `blender/README.md`) |

## Settings
The switch at the bottom right (also in the 360° view) shows the cars in the
dark **Studio**, at a **Lakeside** at golden hour (grass, ducks, a dock and a
boathouse) or in the **Workshop**. The choice is remembered in the browser.
`?scene=lake` or `?scene=shop` in the address opens a setting directly. The
scenes are built in code in `src/scenes.js`; the workshop signs are original.

## 360° view
Every build has a "360° view" button: drag to spin, scroll or pinch to zoom,
arrow keys or the on-screen buttons, Esc to close. The 1960 has a **Top up /
Top down** button for its soft top. The split-window has an **Exploded view**: body,
hood, interior, LS3, 6L80E, radiator stack, chassis, suspension, wheels, exhaust and fuel
tank move apart with labels from the build book. Parts and labels are listed in
`config.js` (`SPLIT63_EXPLODE`); the parts are modelled in `blender/mech.py`.

## Updating
Bump `version` in `config.js` (and the `?v=` on the script tags in
`index.html`) whenever files change, so browsers load the new copies.

## Edit content
Open `config.js`. Each build has its text, specs, photos, optional `details`
(build sheet) and a `car` entry for the 3D model. A build with
`car.gltf` loads a Blender model; the others use the code-built models.

## Enquiry form
Set `enquiry.endpoint` in `config.js` to a URL that accepts a JSON POST
(Formspree, Basin, your own API). Until then the form validates but sends
nothing and says so.

## Rebuild the 3D script (only after editing `src/`)
    npm i three@0.186.1 lenis@1.3.26 esbuild
    npx esbuild src/app.js --bundle --format=esm --minify --target=es2020 \
      --outfile=app.js --alias:three/addons=./node_modules/three/examples/jsm

## Rebuild a Blender model
See `blender/README.md`: `car.py` + a `cfg_<name>.json` rebuilds any of the six
cars. Compress the `.glb` with
gltf-transform (`meshopt`) and replace `assets/<name>.gltf.json`.

## Credits
3D cars are original models made for this site. Fonts: Archivo and
JetBrains Mono (SIL Open Font License). Barrett-Jackson is a trademark of its
owner; no affiliation is implied.
