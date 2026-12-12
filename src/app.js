// Custom Classic Cars: 3D studio scene. Camera pose, paint state and light
// sweep are pure functions of scroll position, so scrolling back reverses
// everything exactly. Ported from the Lustre reference scene (three.js).
import * as THREE from 'three';
import { buildCar, mergeCar } from './cars.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
import Lenis from 'lenis';
import { buildLake, buildShop } from './scenes.js';

const C = window.SITE, CCC = window.CCC;
const Q = new URLSearchParams(location.search);
const TOUCH = matchMedia('(pointer: coarse)').matches || innerWidth < 760;
const HQ = !TOUCH || Q.has('hq');
const CALM = matchMedia('(prefers-reduced-motion: reduce)').matches || Q.has('calm');
const $ = s => document.querySelector(s);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;   // deterministic

/* ---------- renderer (falls back to the static image if WebGL is missing) ---------- */
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas: $('#gl'), antialias: true, powerPreference: 'high-performance' });
} catch (e) { CCC.fail(); throw e; }
let dpr = Math.min(devicePixelRatio, HQ ? 2 : 1.5);
renderer.setPixelRatio(dpr);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.debug.checkShaderErrors = Q.has('debug');
$('#gl').addEventListener('webglcontextlost', e => { e.preventDefault(); CCC.fail(); });
RectAreaLightUniformsLib.init();
if (HQ) { renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; }
const scene = new THREE.Scene();
const studio = new THREE.Group(); scene.add(studio);   // everything that belongs to the dark studio setting
scene.environmentIntensity = 0;
const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 200);

/* ---------- ceiling: honeycomb of LED tubes ---------- */
const HR = 0.8, CEIL = 5.0, cells = [];
for (let c = -3; c <= 3; c++) for (let r = -4; r <= 4; r++) {
  const x = c * 1.5 * HR, z = (r + (c & 1) * 0.5) * Math.sqrt(3) * HR;
  if (Math.abs(z) < 5.3) cells.push({ x, z, d: Math.hypot(x / 3.6, z / 5.3), h: rnd() });
}
const hexMat = new THREE.ShaderMaterial({
  uniforms: { uGain: { value: 1 } },
  vertexShader: `attribute float aOn; varying vec2 vP; varying float vOn;
    void main(){ vP = position.xz; vOn = aOn; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }`,
  fragmentShader: `uniform float uGain; varying vec2 vP; varying float vOn;
    void main(){
      vec2 p = abs(vP);
      float e = abs(max(p.y, p.x * 0.8660254 + p.y * 0.5) - ${(HR * 0.8660254).toFixed(5)});
      float core = 1.0 - smoothstep(0.03, 0.03 + fwidth(e) * 1.5, e);
      vec3 c = vec3(1.0, 0.97, 0.93) * (core * 3.2 + exp(-e * 18.0) * 0.22) * vOn * uGain;
      gl_FragColor = vec4(c, 1.0);
    }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false,
});
function hexRig(on) {
  const g = new THREE.PlaneGeometry(2.3 * HR, 2.3 * HR).rotateX(Math.PI / 2);
  g.setAttribute('aOn', new THREE.InstancedBufferAttribute(on, 1));
  const m = new THREE.InstancedMesh(g, hexMat, cells.length), o = new THREE.Object3D();
  cells.forEach((c, i) => { o.position.set(c.x, CEIL, c.z); o.updateMatrix(); m.setMatrixAt(i, o.matrix); });
  m.frustumCulled = false; m.renderOrder = 4;
  return m;
}
const hexOn = new Float32Array(cells.length);
const rig = hexRig(hexOn);
studio.add(rig);

/* ---------- reflection environment: same grid, side softboxes, horizon band ---------- */
{
  const env = new THREE.Scene();
  env.background = new THREE.Color(0x010101);
  const panel = (w, h, k, x, y, z, ry = 0, rx = 0) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color().setScalar(k), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.rotation.set(rx, ry, 0); env.add(m);
  };
  panel(14, 0.45, 3.2, 6.5, 1.5, 0, Math.PI / 2);
  panel(14, 0.45, 3.2, -6.5, 1.5, 0, Math.PI / 2);
  panel(9, 1.4, 0.45, 0, 1.8, -8.5);
  panel(9, 1.4, 0.35, 0, 1.8, 8.5, Math.PI);
  panel(40, 40, 0.03, 0, 0, 0, 0, -Math.PI / 2);
  const cv = document.createElement('canvas'); cv.width = 4; cv.height = 256;
  const g = cv.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 256);
  [[0, '#040404'], [0.6, '#0e0e0e'], [0.8, '#4a4a4a'], [0.89, '#9a9a9a'], [0.95, '#3a3a3a'], [1, '#101010']].forEach(([o, c]) => gr.addColorStop(o, c));
  g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
  const wt = new THREE.CanvasTexture(cv); wt.colorSpace = THREE.SRGBColorSpace;
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(11, 11, 8, 48, 1, true), new THREE.MeshBasicMaterial({ map: wt, side: THREE.BackSide }));
  wall.position.y = 4; env.add(wall);
  env.add(hexRig(new Float32Array(cells.length).fill(1)));
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(env, 0.008, 0.1, 100, { size: HQ ? 512 : 256, position: new THREE.Vector3(0, 0.9, 0) }).texture;
  pm.dispose();
}
const studioEnv = scene.environment;

/* ---------- background: dark studio, soft horizon, drifting haze ---------- */
const NOISE = `float h3(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n3(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }`;
const bgU = { uTime: { value: 0 }, uLight: { value: 0 }, uGlowDir: { value: new THREE.Vector3(0, 0.3, -1) }, uGlowCol: { value: new THREE.Color(0xffffff) } };
const bg = new THREE.Mesh(new THREE.SphereGeometry(60, 48, 24), new THREE.ShaderMaterial({
  uniforms: bgU, side: THREE.BackSide, depthWrite: false,
  vertexShader: `varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `uniform float uTime, uLight; uniform vec3 uGlowDir, uGlowCol; varying vec3 vD;
    ${NOISE}
    void main(){
      vec3 d = normalize(vD);
      float f = n3(d * 3.0 + vec3(0.0, -uTime * 0.05, uTime * 0.04)) * 0.6 + n3(d * 7.0 + vec3(uTime * 0.07, 0.0, 0.0)) * 0.4;
      float band = exp(-abs(d.y - 0.03) * 7.0);
      vec3 c = vec3(0.004, 0.0045, 0.0055);
      c += vec3(0.05, 0.052, 0.058) * band * (0.45 + 0.9 * f) * uLight;
      c += vec3(0.022, 0.023, 0.026) * smoothstep(0.5, 0.95, f) * smoothstep(-0.05, 0.6, d.y) * uLight;
      c += uGlowCol * pow(max(dot(d, normalize(uGlowDir)), 0.0), 10.0) * 0.14 * uLight;
      gl_FragColor = vec4(c, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
}));
bg.renderOrder = -1;
studio.add(bg);

/* ---------- floor: dark poured resin, edge dissolves ---------- */
{
  const cv = document.createElement('canvas'); cv.width = cv.height = 256;
  const g = cv.getContext('2d'), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, '#fff'); gr.addColorStop(0.35, '#fff'); gr.addColorStop(1, '#000');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(26, 72).rotateX(-Math.PI / 2),
    new THREE.MeshStandardMaterial({ color: 0x0a0a0c, roughness: 0.2, metalness: 0, transparent: true, opacity: HQ ? 0.8 : 1, alphaMap: new THREE.CanvasTexture(cv), depthWrite: false }));
  floor.renderOrder = 1;
  studio.add(floor);
  const sc = document.createElement('canvas'); sc.width = 256; sc.height = 512;
  const sg = sc.getContext('2d'); sg.fillStyle = '#fff'; sg.fillRect(0, 0, 256, 512);
  sg.filter = 'blur(22px)'; sg.fillStyle = '#1a1a1a'; sg.beginPath(); sg.roundRect(48, 40, 160, 432, 70); sg.fill();
  sg.filter = 'blur(8px)'; sg.fillStyle = '#000'; sg.beginPath(); sg.roundRect(70, 70, 116, 372, 50); sg.fill();
  const ao = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 5.2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
    map: new THREE.CanvasTexture(sc), blending: THREE.MultiplyBlending, toneMapped: false, transparent: true, premultipliedAlpha: true, depthWrite: false }));
  ao.position.y = 0.003; ao.renderOrder = 2;
  scene.add(ao);
}

/* ---------- dust specks in the light ---------- */
const pU = { uTime: { value: 0 }, uPx: { value: 1 }, uLight: { value: 0 } };
{
  const N = HQ ? 380 : 150, pos = new Float32Array(N * 3), s = new Float32Array(N);
  for (let i = 0; i < N; i++) { pos.set([(rnd() - .5) * 12, rnd() * 4.2, (rnd() - .5) * 14], i * 3); s[i] = rnd(); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aS', new THREE.BufferAttribute(s, 1));
  const pts = new THREE.Points(g, new THREE.ShaderMaterial({
    uniforms: pU, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `attribute float aS; uniform float uTime, uPx; varying float vA;
      void main(){
        vec3 p = position; p.y = mod(p.y + uTime * (0.04 + aS * 0.07), 4.2);
        p.x += sin(uTime * 0.3 + aS * 20.0) * 0.18; p.z += cos(uTime * 0.23 + aS * 13.0) * 0.18;
        vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv;
        gl_PointSize = uPx * (0.5 + aS) * 22.0 / -mv.z;
        vA = (0.3 + 0.7 * fract(aS * 7.31)) * smoothstep(0.0, 0.6, p.y) * smoothstep(4.2, 3.3, p.y);
      }`,
    fragmentShader: `uniform float uLight; varying float vA;
      void main(){ float a = smoothstep(0.5, 0.0, length(gl_PointCoord - 0.5)); gl_FragColor = vec4(vec3(1.0, 0.95, 0.88) * a * vA * 0.42 * uLight, 1.0); }`,
  }));
  pts.renderOrder = 5; pts.frustumCulled = false;
  studio.add(pts);
}

/* ---------- inspection light bar follows the pointer ---------- */
const bar = new THREE.RectAreaLight(0xfff6ea, 0, 5, 0.3);
scene.add(bar);

/* ---------- wordmark behind the car ---------- */
const word = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
  uniforms: { map: { value: null }, uRev: { value: 0 }, uOp: { value: 0 } }, transparent: true, depthWrite: false, toneMapped: false,
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `uniform sampler2D map; uniform float uRev, uOp; varying vec2 vUv;
    void main(){
      vec2 uv = vUv; uv.y -= (1.0 - uRev) * 0.18;
      vec4 t = texture2D(map, uv);
      float m = smoothstep(uv.y - 0.12, uv.y, uRev * 1.12) * step(0.0, uv.y);
      gl_FragColor = vec4(t.rgb, t.a * m * uOp);
      #include <colorspace_fragment>
    }`,
}));
word.renderOrder = 3;
scene.add(word);
let wordTall = null;
function buildWord(tall) {
  wordTall = tall;
  const lines = tall ? C.brand.wordmark.tall : C.brand.wordmark.wide;
  const cv = document.createElement('canvas'), g = cv.getContext('2d');
  const W = 2048, font = s => `900 ${s}px Archivo, "Arial Black", sans-serif`;
  const setF = s => { g.font = font(s); try { g.fontStretch = 'expanded'; } catch (e) {} };
  setF(100);
  const w100 = Math.max(...lines.map(s => g.measureText(s).width));
  const fs = Math.floor(100 * (W * 0.98) / w100), lh = fs * 0.8;
  cv.width = W; cv.height = Math.ceil(lh * lines.length + fs * 0.06);
  setF(fs); g.fillStyle = '#ECE8DF'; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  lines.forEach((s, i) => g.fillText(s, W / 2, lh * (i + 1) - fs * 0.02));
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  word.material.uniforms.map.value?.dispose();
  word.material.uniforms.map.value = t;
  word.userData.ratio = cv.height / W;
}

/* ---------- cars: original procedural models, one per build ---------- */
renderer.localClippingEnabled = true;
const B = C.builds, NB = B.length, cars = [];
let ready = false;
const bar$ = $('.load .t i');
function makeCar(i) {
  const raw = buildCar(B[i].car), paint = raw.userData.paint;
  const car = mergeCar(raw);
  const plane = new THREE.Plane(new THREE.Vector3(0, 0, 1), 99);
  car.traverse(o => { if (o.isMesh) { o.material.clippingPlanes = [plane]; o.castShadow = true; } });
  car.visible = false; scene.add(car);
  let mir = null;
  if (HQ) { mir = car.clone(); mir.scale.y = -1; mir.visible = false; scene.add(mir); }
  cars[i] = { car, mir, plane, U: paint.userData.U, glow: new THREE.Color(B[i].car.glow || '#ffffff') };
}
// Blender-built models (glTF) replace the procedural car once loaded
const gltfLoader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
function glowPaint(m, U) {
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWPz;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvWPz = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWPz; uniform float uWipe, uGlow; uniform vec3 uGlowCol;')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
float gd = abs(vWPz.z - uWipe);
totalEmissiveRadiance += uGlowCol * uGlow * (exp(-gd * 40.0) * 1.6 + exp(-gd * 5.0) * 0.12);`);
  };
  m.customProgramCacheKey = () => 'gltfpaint';
}
// per-material reflection strength: needs the material's own envMap (scene.environment ignores
// envMapIntensity); scaled by the studio lights each frame so the intro still fades in
const boosted = [];
function boost(m, v) { m.envMap = scene.environment; boosted.push([m, v]); }
// convertible top: nodes named SoftTop* in the model, hidden unless the visitor puts the top up
// exploded view: config lists node-name patterns and offsets; nodes keep their base positions
function setupExplode(c, i) {
  const ex = B[i].car.explode; c.xp = null; if (!ex || !c.car.children[0]) return;
  const root = c.car.children[0], mroot = c.mir && c.mir.children[0], parts = [];
  root.children.forEach((n, k) => {
    const e = ex.find(e => new RegExp(e.m).test(n.name)); if (!e) return;
    const ctr = new THREE.Box3().setFromObject(n).getCenter(new THREE.Vector3());
    const sx = e.mx ? (ctr.x >= 0 ? 1 : -1) : 1;
    parts.push({ n, m: mroot && mroot.children[k], base: n.position.clone(), off: new THREE.Vector3(e.off[0] * sx, e.off[1], e.off[2]), e, ctr });
  });
  c.xp = parts; c.xk = c.xk || 0;
}
function applyExplode(c, k) {
  if (!c.xp) return;
  const kk = k * k * (3 - 2 * k);
  for (const p of c.xp) { p.n.position.copy(p.base).addScaledVector(p.off, kk); if (p.m) p.m.position.copy(p.n.position); }
}
function applyTop(c) { [c.car, c.mir].forEach(g => g && g.traverse(o => { if (/^SoftTop/.test(o.name)) o.visible = !!c.topUp; })); }
function loadGltf(i, done) {
  const url = B[i].car.gltf && (B[i].car.gltf + (C.version ? (B[i].car.gltf.includes('?') ? '&' : '?') + 'v=' + C.version : ''));
  if (!url) { done && done(); return; }
  gltfLoader.load(url, g => {
    const c = cars[i], root = g.scene;
    const U = { uWipe: { value: -9 }, uGlow: { value: 0 }, uGlowCol: { value: new THREE.Color(1, 1, 1) } };
    root.position.y = 0.012;   // tyres sit on the floor, not in it
    root.traverse(o => {
      if (!o.isMesh) return;
      o.frustumCulled = false; o.castShadow = true;
      (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => {
        m.clippingPlanes = [c.plane];
        if (m.name === 'Paint') { glowPaint(m, U); boost(m, 1.2); }
        if (m.name === 'Chrome') boost(m, 1.5);
        if (m.name === 'Paint2') { boost(m, 2.4); m.metalness = Math.min(m.metalness, 0.25); }
        if (m.name === 'Glass') { m.depthWrite = false; boost(m, 2.2); }
      });
    });
    c.car.clear(); c.car.add(root);
    if (c.mir) { scene.remove(c.mir); c.mir = c.car.clone(); c.mir.scale.y = -1; scene.add(c.mir); }
    applyTop(c); setupExplode(c, i); applyExplode(c, c.xk || 0);
    c.U = U;
    try { renderer.compile(scene, camera); } catch (e) {}
    done && done();
  }, e => { if (i === 0 && e.total) bar$.style.setProperty('--p', (0.4 + 0.55 * e.loaded / e.total).toFixed(3)); },
  err => { console.error(err); done && done(); });
}
setTimeout(() => {
  try { makeCar(0); } catch (e) { console.error(e); CCC.fail(); return; }
  const start = () => {
    cars[0].car.visible = true;
    renderer.compile(scene, camera);
    ready = true; bar$.style.setProperty('--p', 1);
    if (!Q.has('hold')) go();
    let i = 1;
    const next = () => { if (i >= NB) return; const k = i++; try { makeCar(k); loadGltf(k); } catch (e) { console.error(e); } setTimeout(next, 30); };
    setTimeout(next, 400);
  };
  let started = false;
  const once = () => { if (!started) { started = true; start(); } };
  loadGltf(0, once);
  setTimeout(once, 6000);   // never hold the page for the model: show the procedural car, swap when it arrives
}, 30);
bar$.style.setProperty('--p', .4);

/* ---------- real footage overlay (optional, per build 0) ---------- */
const FT = B[0].footage, real = FT && document.getElementById('real');
const rctx = real ? real.getContext('2d') : null, refl = real ? document.createElement('canvas') : null;
const seqs = {};
if (real) for (const k of ['front', 'side']) {
  seqs[k] = Array.from({ length: FT[k] }, (_, i) => { const im = new Image(); im.decoding = 'async'; im.src = `${FT.dir}${k}_${String(i).padStart(2, '0')}.webp`; return im; });
}
function pickFrame(arr, t) {
  const n = arr.length; let i = Math.round(clamp(t) * (n - 1));
  for (let d = 0; d < n; d++) { for (const j of [i - d, i + d]) if (arr[j] && arr[j].complete && arr[j].naturalWidth) return arr[j]; }
  return null;
}
function drawCar(im, cx, base, w, alpha) {
  if (!im || alpha <= 0.001) return;
  const h = w * im.naturalHeight / im.naturalWidth, bpx = base, top = bpx - h * (FT._base[im._k] || 0.97);
  const x = cx - w / 2;
  // contact shadow
  rctx.save(); rctx.globalAlpha = alpha * 0.75;
  const g = rctx.createRadialGradient(cx, bpx, 0, cx, bpx, w * 0.5); g.addColorStop(0, 'rgba(0,0,0,.85)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  rctx.fillStyle = g; rctx.setTransform(1, 0, 0, 0.12, 0, bpx * 0.88); rctx.fillRect(x - w * 0.1, bpx - w * 0.5, w * 1.2, w); rctx.restore();
  // floor reflection
  const rh = Math.min(h * 0.6, real.height - bpx);
  if (rh > 4) {
    refl.width = Math.ceil(w); refl.height = Math.ceil(rh);
    const r = refl.getContext('2d');
    r.clearRect(0, 0, refl.width, refl.height);
    r.save(); r.translate(0, 0); r.scale(1, -1); r.drawImage(im, 0, -(bpx - top) - 0, w, h); r.restore();
    r.globalCompositeOperation = 'destination-in';
    const fg = r.createLinearGradient(0, 0, 0, rh); fg.addColorStop(0, 'rgba(0,0,0,.32)'); fg.addColorStop(1, 'rgba(0,0,0,0)');
    r.fillStyle = fg; r.fillRect(0, 0, refl.width, refl.height); r.globalCompositeOperation = 'source-over';
    rctx.globalAlpha = alpha; rctx.drawImage(refl, x, bpx);
  }
  rctx.globalAlpha = alpha; rctx.drawImage(im, x, top, w, h); rctx.globalAlpha = 1;
}
if (real) {
  FT._base = { front: 640 / 660, side: 545 / 560 };
  for (const k of ['front', 'side']) seqs[k].forEach(im => im._k = k);
}

/* ---------- settings: studio (default), lakeside, workshop ---------- */
const SC = { studio: { env: studioEnv, exposure: 1.05, envI: 1, fog: null } };
let SCN = 'studio';
function setScene(n) {
  if (!['studio', 'lake', 'shop'].includes(n)) n = 'studio';
  if (n !== 'studio' && !SC[n]) {
    try { SC[n] = (n === 'lake' ? buildLake : buildShop)({ renderer, HQ, CALM }); scene.add(SC[n].group); }
    catch (e) { console.error(e); n = 'studio'; }
  }
  SCN = n;
  for (const k in SC) if (SC[k].group) SC[k].group.visible = k === n;
  studio.visible = n === 'studio'; word.visible = n === 'studio';
  const s = SC[n];
  scene.environment = s.env;
  for (const [m] of boosted) { m.envMap = s.env; m.needsUpdate = true; }
  renderer.toneMappingExposure = s.exposure; scene.fog = s.fog || null;
  camera.far = n === 'lake' ? 900 : 200; camera.updateProjectionMatrix();
  document.documentElement.dataset.scene = n;
  try { renderer.compile(scene, camera); } catch (e) {}
}
addEventListener('ccc:scene', e => setScene(e.detail));
setScene(CCC.scene || 'studio');

/* ---------- scroll ---------- */
const lenis = CALM ? null : new Lenis({ autoRaf: false, lerp: 0.085, wheelMultiplier: 0.9 });
const scrollPos = () => lenis ? lenis.animatedScroll : scrollY;

let now = 0;

const secs = B.map(s => ({ id: s.id, el: document.getElementById(s.id) }));
let vh = innerHeight, maxY = 1, K = [], tall = false;
// poses: azimuth, elevation (rad), distance, look-at height, car offset on screen (x, y as fraction of viewport)
const POSE = {
  wide: [[3.72, .1, 8.2, .72, 0, .02], [5.05, .32, 9.0, .6, .17, 0], [5.9, .1, 8.0, .7, -.18, 0], [7.3, .12, 8.4, .7, .2, 0], [7.85, .05, 9.2, .72, -.2, 0], [8.7, .14, 8.2, .72, .2, 0], [9.3, .1, 8.6, .72, -.2, 0], [10.35, .08, 9.4, .75, .2, .04]],
  tall: [[3.72, .12, 7.2, .72, 0, -.02], [5.05, .36, 8.8, .6, 0, .24], [5.9, .12, 8.6, .7, 0, .22], [7.3, .14, 8.8, .7, 0, .22], [7.85, .06, 9.6, .72, 0, .22], [8.7, .16, 8.6, .72, 0, .22], [9.3, .12, 9.0, .72, 0, .22], [10.35, .1, 10.4, .75, 0, .22]],
};
// car swap: within section k, between these fractions of its scroll, a light sweep replaces car k-1 with car k
const WA = .14, WB = .44;
function layout() {
  vh = innerHeight;
  renderer.setSize(innerWidth, innerHeight, false);
  const asp = innerWidth / innerHeight;
  tall = asp < 0.9;
  const k = tall ? Math.pow(1.6 / asp, 0.32) : 1;
  camera.aspect = asp;
  camera.fov = 2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(15)) * k) * 180 / Math.PI;
  camera.userData.k = k;
  camera.updateProjectionMatrix();
  maxY = Math.max(1, document.documentElement.scrollHeight - vh);
  secs.forEach(s => { const r = s.el.getBoundingClientRect(); s.top = r.top + scrollY; s.h = r.height; });
  K = [0, ...secs.map(s => s.top + s.h / 2 - vh / 2), maxY];
  if (wordTall !== tall) buildWord(tall);
  const p = POSE[tall ? 'tall' : 'wide'][0], back = 5.5, dist = p[2] * k + back;
  const w = 2 * dist * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * asp * (tall ? 0.9 : 0.94);
  word.scale.set(w, w * word.userData.ratio, 1);
  word.position.set(-Math.sin(p[0]) * back, tall ? 2.3 : 1.35, -Math.cos(p[0]) * back);
  word.rotation.y = p[0];
  pU.uPx.value = renderer.getPixelRatio() * innerHeight / 900;
}
addEventListener('resize', layout);
new ResizeObserver(() => layout()).observe(document.body);
document.fonts.load('900 100px Archivo').catch(() => {}).finally(() => { wordTall = null; layout(); });
layout();

/* ---------- navigation: services fly to their camera pose, the rest to the element ---------- */
CCC.nav = href => {
  const i = secs.findIndex(s => '#' + s.id === href);
  const target = i >= 0 ? K[i + 1] : href === '#top' ? 0 : document.querySelector(href);
  if (target == null) return;
  const done = () => CCC.focusTarget(href);
  if (lenis) lenis.scrollTo(target, { duration: 2.2, offset: typeof target === 'number' ? 0 : -90, onComplete: done });
  else { scrollTo(0, typeof target === 'number' ? target : target.getBoundingClientRect().top + scrollY - 90); done(); }
};

/* ---------- 360° view: free orbit around one car ---------- */
let V3 = null;
const xlabs = document.querySelector('.v360 .xlabs'); let xlabFor = -1;
const xv = new THREE.Vector3();
const v3el = document.querySelector('.v360');
function open360(i) {
  if (!cars[i]) { try { makeCar(i); loadGltf(i); } catch (e) { console.error(e); return; } }
  const a0 = POSE.wide[Math.min(i + 1, POSE.wide.length - 1)][0];
  V3 = { i, az: a0, el: 0.2, d: 9.4, saz: a0, sel: 0.2, sd: 9.4, auto: true };
  lenis?.stop();
}
function close360() {
  if (V3 && cars[V3.i]) { cars[V3.i].xk = 0; applyExplode(cars[V3.i], 0); }
  if (xlabs) xlabs.querySelectorAll('.xlab,.xnote').forEach(l => l.style.opacity = 0);
  V3 = null; lenis?.start();
}
addEventListener('ccc:360', e => (e.detail == null ? close360() : open360(e.detail)));
addEventListener('ccc:360ctl', e => {
  if (!V3) return;
  const a = e.detail;
  if (a === 'auto') { V3.auto = !V3.auto; return; }
  if (a === 'xon' || a === 'xoff') { V3.xt = a === 'xon' ? 1 : 0; if (V3.xt) { V3.d = Math.max(V3.d, 12.5); V3.el = Math.max(V3.el, 0.34); } return; }
  if (a === 'topon' || a === 'topoff') { const c = cars[V3.i]; if (c) { c.topUp = a === 'topon'; applyTop(c); } return; }
  V3.auto = false;
  if (a === 'left') V3.az += 0.4; if (a === 'right') V3.az -= 0.4;
  if (a === 'up') V3.el = clamp(V3.el + 0.12, 0.02, 1.15); if (a === 'down') V3.el = clamp(V3.el - 0.12, 0.02, 1.15);
  if (a === 'in') V3.d = clamp(V3.d * 0.85, 5, 14); if (a === 'out') V3.d = clamp(V3.d / 0.85, 5, 14);
});
if (v3el) {
  const ptrs = new Map();
  v3el.addEventListener('pointerdown', e => {
    if (!V3 || e.target.closest('button')) return;
    v3el.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY }); V3.auto = false;
    dispatchEvent(new CustomEvent('ccc:360auto', { detail: false }));
  });
  v3el.addEventListener('pointermove', e => {
    if (!V3 || !ptrs.has(e.pointerId)) return;
    const p = ptrs.get(e.pointerId);
    if (ptrs.size === 1) {
      V3.az -= (e.clientX - p.x) * 0.008;
      V3.el = clamp(V3.el + (e.clientY - p.y) * 0.005, 0.02, 1.15);
      p.x = e.clientX; p.y = e.clientY;
    } else if (ptrs.size === 2) {
      const [a, b] = [...ptrs.values()], d0 = Math.hypot(a.x - b.x, a.y - b.y);
      p.x = e.clientX; p.y = e.clientY;
      const [a2, b2] = [...ptrs.values()], d1 = Math.hypot(a2.x - b2.x, a2.y - b2.y);
      if (d0 > 0 && d1 > 0) V3.d = clamp(V3.d * d0 / d1, 5, 14);
    }
  });
  const up = e => ptrs.delete(e.pointerId);
  v3el.addEventListener('pointerup', up); v3el.addEventListener('pointercancel', up);
  v3el.addEventListener('wheel', e => { if (!V3) return; e.preventDefault(); V3.d = clamp(V3.d * Math.exp(e.deltaY * 0.0012), 5, 14); }, { passive: false });
}

/* ---------- pointer ---------- */
let px = 0, py = 0, lastPtr = -1e9;
addEventListener('pointermove', e => { px = e.clientX / innerWidth * 2 - 1; py = e.clientY / innerHeight * 2 - 1; lastPtr = now; }, { passive: true });

/* ---------- intro: lights come on cell by cell ---------- */
let t0 = null;
function go() { if (t0 === null && ready) { t0 = now - (CALM ? 10000 : 0); document.body.classList.add('go'); } }
window.__go = () => { if (ready) go(); return ready; };

/* ---------- frame ---------- */
const cam = { az: 0, el: 0, d: 0, ty: 0, sx: 0, sy: 0 }, dir = new THREE.Vector3(), tgt = new THREE.Vector3(), right = new THREE.Vector3();
let ys = 0, mx = 0, my = 0, last = null, slow = 0, frames = 0, hudTxt = '', railI = -1, stopped = false;
const hp = $('#hp'), hc = $('#hc'), rail = [...document.querySelectorAll('.rail i')], band = $('.band div'), cards = [...document.querySelectorAll('.card')], hero = $('.hero');
function local(i, y) { const s = secs[i]; return (y - (s.top - vh / 2)) / s.h; }
function frame(t) {
  if (document.body.classList.contains('nogl')) { stopped = true; return; }
  requestAnimationFrame(frame);
  now = t;
  const dt = last === null ? 1 / 60 : Math.min((t - last) / 1000, 0.1);
  last = t;
  lenis?.raf(t);
  const ti = t0 === null ? 0 : (t - t0) / 1000;
  const T = CALM ? 0 : t / 1000;

  let on = 0;
  cells.forEach((c, i) => {
    const s = 0.35 + c.d * 0.8 + c.h * 0.25, u = ti - s;
    hexOn[i] = u < 0 ? 0 : u > 0.32 ? 1 : (Math.sin(u * 90 + c.h * 40) > 0.1 ? 1 : 0.08);
    on += hexOn[i];
  });
  rig.geometry.attributes.aOn.needsUpdate = true;
  const light = SCN === 'studio' ? on / cells.length : sstep(0.2, 1.6, ti);
  const eI = SC[SCN].envI;
  scene.environmentIntensity = light * eI;
  bgU.uLight.value = light; pU.uLight.value = light;
  for (const [m, v] of boosted) m.envMapIntensity = v * light * eI;
  bgU.uTime.value = pU.uTime.value = T;
  word.material.uniforms.uRev.value = sstep(1.1, 2.3, ti);
  word.material.uniforms.uOp.value = V3 ? 0 : light * (1 - sstep(0.12, 0.45, ys / (K[1] || 1)));
  if (ti > 1.7) hero.classList.add('in');
  if (ti > 2.6) document.body.classList.add('on');
  document.body.classList.toggle('past', ys > vh * 0.6 && ys < K[NB] + vh * 0.4);

  // scroll -> camera pose (pure function of scroll position)
  const target = scrollPos();
  ys = CALM ? target : ys + (target - ys) * (1 - Math.exp(-dt * 7));
  const P = POSE[tall ? 'tall' : 'wide'];
  let i = 0; while (i < K.length - 2 && ys > K[i + 1]) i++;
  let f = sstep(0.2, 0.8, (ys - K[i]) / Math.max(1, K[i + 1] - K[i]));
  if (CALM) f = f < 0.5 ? 0 : 1;                    // reduced motion: stable views, no flights
  const a = P[i], b = P[i + 1];
  cam.az = mix(a[0], b[0], f); cam.el = mix(a[1], b[1], f); cam.d = mix(a[2], b[2], f);
  cam.ty = mix(a[3], b[3], f); cam.sx = mix(a[4], b[4], f); cam.sy = mix(a[5], b[5], f);

  const auto = t - lastPtr > 2500;
  const tx = CALM ? 0.3 : auto ? Math.sin(T * 0.55) * 0.85 : px, ty = CALM ? -0.25 : auto ? -0.25 + Math.sin(T * 0.37) * 0.25 : py;
  mx += (tx - mx) * (CALM ? 1 : 1 - Math.exp(-dt * 3)); my += (ty - my) * (CALM ? 1 : 1 - Math.exp(-dt * 3));
  const intro = 1 - Math.pow(1 - clamp(ti / 3.6), 3);
  const drift = CALM ? 0 : Math.sin(T * 0.21) * 0.05;
  let az = cam.az + mx * 0.1 + drift - 0.5 * (1 - intro);
  let d = cam.d * camera.userData.k * (1 + 0.45 * (1 - intro));
  let el = Math.min(clamp(cam.el - my * 0.04 + 0.08 * (1 - intro), 0.02, 1.2), Math.asin(clamp((CEIL - 0.8 - cam.ty) / d, -1, 1)));
  let ty0 = cam.ty, sx0 = cam.sx, sy0 = cam.sy;
  if (V3) {
    if (V3.auto && !CALM) V3.az -= dt * 0.28;
    const k3 = CALM ? 1 : 1 - Math.exp(-dt * 8);
    V3.saz += (V3.az - V3.saz) * k3; V3.sel += (V3.el - V3.sel) * k3; V3.sd += (V3.d - V3.sd) * k3;
    const xc = cars[V3.i];
    if (xc) { const tgtK = V3.xt || 0; xc.xk = CALM ? tgtK : (xc.xk || 0) + (tgtK - (xc.xk || 0)) * (1 - Math.exp(-dt * 2.6)); if (Math.abs(xc.xk - tgtK) < 1e-3) xc.xk = tgtK; applyExplode(xc, xc.xk); }
    const xk = xc ? xc.xk || 0 : 0;
    az = V3.saz; el = V3.sel; d = V3.sd * camera.userData.k; ty0 = 0.55 + 0.75 * xk; sx0 = 0; sy0 = tall ? 0.04 : 0;
  }
  dir.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
  tgt.set(0, ty0, 0.1);
  camera.position.copy(tgt).addScaledVector(dir, d);
  camera.lookAt(tgt);
  const W = innerWidth, H = innerHeight;
  camera.setViewOffset(W, H, -sx0 * W, sy0 * H, W, H);
  camera.updateMatrixWorld();

  if (V3 && xlabs) {
    const xc = cars[V3.i], ex = B[V3.i].car.explode, xk = xc ? xc.xk || 0 : 0;
    if (ex && xc && xc.xp) {
      if (xlabFor !== V3.i) {
        xlabFor = V3.i;
        xlabs.innerHTML = '<svg class="xlines" width="100%" height="100%"></svg>' + ex.map((e, j) => e.label ? `<div class="xlab" data-j="${j}"><b></b><span></span></div>` : '').join('') + '<p class="xnote">Simplified parts, from the build book</p>';
        xlabs.querySelectorAll('.xlab').forEach(l => { const e = ex[+l.dataset.j]; l.querySelector('b').textContent = e.label; l.querySelector('span').textContent = e.note || ''; });
        xlabs._h = null;
      }
      const op = xk < 0.02 ? 0 : sstep(0.75, 1, xk);
      xlabs.querySelector('.xnote').style.opacity = op;
      const labs = [...xlabs.querySelectorAll('.xlab')], svg = xlabs.querySelector('.xlines');
      if (op > 0) {
        if (!xlabs._h || xlabs._w !== innerWidth) { xlabs._w = innerWidth; xlabs._h = labs.map(l => [l.offsetWidth, l.offsetHeight]); }
        const W = innerWidth, H = innerHeight, kk = xk * xk * (3 - 2 * xk), items = [];
        labs.forEach((l, li) => {
          const e = ex[+l.dataset.j], ps = xc.xp.filter(p => p.e === e); if (!ps.length) return;
          const pick = e.mx ? ps.filter(p => p.ctr.x >= 0) : ps, use = pick.length ? pick : ps; xv.set(0, 0, 0);
          use.forEach(p => xv.add(p.ctr).addScaledVector(p.off, kk)); xv.divideScalar(use.length);
          const q = xv.clone().project(camera);
          if (q.z >= 1) return;
          items.push({ l, li, ax: (q.x + 1) / 2 * W, ay: (1 - q.y) / 2 * H });
        });
        // two balanced columns of callouts at the screen edges, stacked without overlaps, leader lines to each part
        const pad = Math.max(14, Math.min(40, W * 0.03)), top = tall ? 150 : 118, bot = H - (tall ? 200 : 36), gap = 8;
        items.sort((a2, b2) => a2.ax - b2.ax);
        const half = Math.ceil(items.length / 2);
        let lines = '';
        for (const side of [0, 1]) {
          const col = (side ? items.slice(half) : items.slice(0, half)).sort((a2, b2) => a2.ay - b2.ay);
          const hs = col.map(it => xlabs._h[it.li][1]);
          const ys = col.map((it, k2) => it.ay - hs[k2] / 2);
          for (let k2 = 0; k2 < ys.length; k2++) ys[k2] = Math.max(ys[k2], k2 ? ys[k2 - 1] + hs[k2 - 1] + gap : top);
          for (let k2 = ys.length - 1; k2 >= 0; k2--) ys[k2] = Math.min(ys[k2], k2 < ys.length - 1 ? ys[k2 + 1] - hs[k2] - gap : bot - hs[k2]);
          for (let k2 = 0; k2 < ys.length; k2++) ys[k2] = Math.max(ys[k2], k2 ? ys[k2 - 1] + hs[k2 - 1] + 2 : top);
          col.forEach((it, k2) => {
            const [w2, h2] = xlabs._h[it.li], y = ys[k2];
            const x = side ? W - pad - w2 : pad;
            it.l.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
            it.l.classList.toggle('r', !!side);
            const lx = side ? x - 4 : x + w2 + 4, ly = y + Math.min(15, h2 / 2);
            lines += `<line x1="${lx.toFixed(1)}" y1="${ly.toFixed(1)}" x2="${it.ax.toFixed(1)}" y2="${it.ay.toFixed(1)}"/><circle cx="${it.ax.toFixed(1)}" cy="${it.ay.toFixed(1)}" r="3"/>`;
          });
        }
        svg.innerHTML = lines; svg.style.opacity = op;
        labs.forEach(l => { l.style.opacity = items.some(it => it.l === l) ? op : 0; });
      } else { labs.forEach(l => l.style.opacity = 0); svg.style.opacity = 0; }
    } else if (xlabFor !== -1) { xlabs.innerHTML = ''; xlabFor = -1; }
  }
  right.setFromMatrixColumn(camera.matrixWorld, 0);
  bar.position.copy(tgt).addScaledVector(dir.clone().setY(0).normalize(), 2.6).addScaledVector(right, mx * 3.4);
  bar.position.y = 3.0 - my * 1.2;
  bar.lookAt(tgt.x, 0.5, tgt.z);
  bar.intensity = SCN === 'studio' ? 14 * sstep(1.4, 2.6, ti) : 0;
  if (SC[SCN].update) SC[SCN].update(T, camera.position);
  bgU.uGlowDir.value.copy(bar.position).normalize();

  // car by scroll (pure function of scroll position)
  let ca = 0, cb = -1, w = 1;
  for (let k = 1; k < NB; k++) { const l = local(k, ys); if (l >= WA) { ca = k - 1; cb = k; w = clamp((l - WA) / (WB - WA)); } }
  if (CALM && cb >= 0) w = w < .5 ? 0 : 1;
  const wz = -2.6 + 5.2 * w;
  const vis = new Set();
  if (cb < 0) vis.add(0); else if (w >= 1) vis.add(cb); else if (w <= 0) vis.add(ca); else { vis.add(ca); vis.add(cb); }
  cars.forEach((c, i) => {
    if (!c) return;
    const v = vis.has(i) && (vis.size === 1 || cars[ca] && cars[cb]);
    c.car.visible = v; if (c.mir) c.mir.visible = v;
    if (!v) return;
    const both = vis.size === 2;
    if (!both) { c.plane.normal.set(0, 0, 1); c.plane.constant = 99; c.U.uGlow.value = 0; }
    else {
      if (i === ca) { c.plane.normal.set(0, 0, 1); c.plane.constant = -wz; } else { c.plane.normal.set(0, 0, -1); c.plane.constant = wz; }
      c.U.uWipe.value = wz; c.U.uGlow.value = Math.pow(Math.sin(Math.PI * w), 0.4) * 2.2; c.U.uGlowCol.value.copy(cars[cb].glow);
    }
  });
  if (vis.size === 2 && !(cars[ca] && cars[cb])) { const c = cars[ca] || cars[0]; if (c) { c.car.visible = true; if (c.mir) c.mir.visible = true; c.plane.constant = 99; c.plane.normal.set(0, 0, 1); } }
  if (V3) cars.forEach((c, i) => {
    if (!c) return; const v = i === V3.i; c.car.visible = v; if (c.mir) c.mir.visible = v;
    if (v) { c.plane.normal.set(0, 0, 1); c.plane.constant = 99; c.U.uGlow.value = 0; }
  });
  if (SCN !== 'studio') cars.forEach(c => { if (c && c.mir) c.mir.visible = false; });
  const shownI = V3 ? V3.i : cb < 0 ? 0 : w > .5 ? cb : ca;
  if (real) {
    if (cars[0]) { cars[0].car.visible = false; if (cars[0].mir) cars[0].mir.visible = false; }
    const dpr2 = Math.min(devicePixelRatio, 1.5), W2 = Math.round(innerWidth * dpr2), H2 = Math.round(innerHeight * dpr2);
    if (real.width !== W2 || real.height !== H2) { real.width = W2; real.height = H2; }
    rctx.setTransform(1, 0, 0, 1, 0, 0); rctx.clearRect(0, 0, W2, H2);
    const span = K[1] + 0.35 * ((K[2] || K[1] * 2) - K[1]);
    const r = clamp(ys / Math.max(1, span));
    const sw = sstep(0.47, 0.53, r), fw = 1 - sw;
    let op = light * (1 - sstep(0.86, 1.0, r));
    if (cb >= 1 && w > 0) op = 0;
    const fr = pickFrame(seqs.front, r / 0.5), sr = pickFrame(seqs.side, (r - 0.5) / 0.4);
    if (tall) {
      drawCar(fr, W2 * 0.5, mix(H2 * 0.66, H2 * 0.5, sstep(0.05, 0.4, r)), Math.min(W2 * 0.86, H2 * 0.44), op * fw);
      drawCar(sr, W2 * 0.5, H2 * 0.47, W2 * 1.0, op * sw);
    } else {
      const fx = mix(W2 * 0.5, W2 * 0.64, sw);
      drawCar(fr, fx, H2 * 0.82, Math.min(H2 * 0.78, W2 * 0.5), op * fw);
      drawCar(sr, mix(W2 * 0.55, W2 * 0.66, sw), H2 * 0.74, W2 * 0.58, op * sw);
    }
  }

  // phones: the outgoing card fades so it never covers the car
  cards.forEach(c => { c.style.opacity = tall ? sstep(vh * 0.5, vh * 0.85, c.getBoundingClientRect().bottom).toFixed(3) : ''; });

  if (!CALM) band.style.transform = `translate3d(${-((target * 0.35) % (band.offsetWidth / 2))}px,0,0)`;
  const ri = K.reduce((bi, k, j) => Math.abs(k - ys) < Math.abs(K[bi] - ys) ? j : bi, 0);
  if (ri !== railI) { railI = ri; rail.forEach((x, j) => x.classList.toggle('a', j === ri)); }
  const txt = B[shownI].name.replace('Corvette ', '') + '|' + String(Math.round(((az * 180 / Math.PI) % 360 + 360) % 360)).padStart(3, '0') + '° / ' + String(Math.round(el * 180 / Math.PI)).padStart(2, '0') + '°';
  if (txt !== hudTxt) { hudTxt = txt; const [n, c] = txt.split('|'); hp.textContent = n; hc.textContent = c; }

  // slow GPU: drop resolution (at most twice)
  if (t0 !== null && ti > 1 && ti < 6 && slow < 2) {
    frames = dt > 1 / 42 ? frames + 1 : Math.max(0, frames - 1);
    if (frames > 45) { slow++; frames = 0; dpr = Math.max(TOUCH ? 0.85 : 1, dpr * 0.75); renderer.setPixelRatio(dpr); layout(); }
  }
  renderer.render(scene, camera);
}
requestAnimationFrame(frame);
window.__ccc = { renderer, scene, camera, frame, setScene, setScroll: y => { scrollTo(0, y); lenis?.scrollTo(y, { immediate: true }); ys = y; } };
