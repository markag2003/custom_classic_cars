// Alternative settings for the showroom: a lakeside at golden hour and the car shop.
// Everything is built in code (no downloaded assets). Each builder returns
// { group, env, update(T, cam), enter(), leave(), exposure, envI }.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const NOISE = `float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 x){ vec2 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }`;
const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
function vnoise(x, z) {   // cheap smooth value noise for JS-side terrain/colour
  const h = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
  const ix = Math.floor(x), iz = Math.floor(z), fx = x - ix, fz = z - iz, ux = fx * fx * (3 - 2 * fx), uz = fz * fz * (3 - 2 * fz);
  return (h(ix, iz) * (1 - ux) + h(ix + 1, iz) * ux) * (1 - uz) + (h(ix, iz + 1) * (1 - ux) + h(ix + 1, iz + 1) * ux) * uz;
}
function colorize(g, c) {
  const n = g.attributes.position.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { a[i * 3] = c[0]; a[i * 3 + 1] = c[1]; a[i * 3 + 2] = c[2]; }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g;
}
const clean = g => { const o = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(o.attributes)) if (!['position', 'normal', 'color', 'uv'].includes(k)) o.deleteAttribute(k); if (!o.attributes.uv) o.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(o.attributes.position.count * 2), 2)); return o; };
function canvasTex(w, h, draw, srgb = true) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(cv); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

/* ===================================================================== LAKESIDE */
export function buildLake({ renderer, HQ, CALM }) {
  const group = new THREE.Group(); group.name = 'lake';
  const R = rng(11);
  const L = new THREE.Vector2(0.75, 0.66).normalize(), LP = new THREE.Vector2(-L.y, L.x);
  const D0 = 9.6, WATER = -0.12;
  const along = (x, z) => x * L.x + z * L.y, across = (x, z) => x * LP.x + z * LP.y;
  const shoreAt = s => D0 + 1.2 * Math.sin(s * 0.21) + 0.6 * Math.sin(s * 0.53 + 1.3);
  const shoreD = (x, z) => along(x, z) - shoreAt(across(x, z));                 // > 0 in the lake
  const farD = (x, z) => along(x, z) - (150 + 10 * Math.sin(across(x, z) * 0.04) + 5 * Math.sin(across(x, z) * 0.11));
  const sunDir = new THREE.Vector3(-0.72, 0.42, -0.5).normalize();
  const haze = new THREE.Color(0.80, 0.78, 0.70);

  /* --- sky --- */
  const SKY = `uniform vec3 uSun; ${NOISE}
    vec3 skyCol(vec3 d){
      float y = d.y, s = max(dot(d, uSun), 0.0);
      vec3 zen = vec3(0.16, 0.32, 0.62), hor = vec3(0.86, 0.78, 0.64), warm = vec3(1.0, 0.62, 0.30);
      vec3 c = mix(hor, zen, pow(smoothstep(-0.02, 0.65, y), 0.55));
      c = mix(c, warm, pow(s, 5.0) * 0.6 * (1.0 - smoothstep(0.0, 0.55, y)));
      float cl = n2(d.xz / max(0.08, d.y + 0.12) * 1.6 + 3.1) * 0.6 + n2(d.xz / max(0.08, d.y + 0.12) * 4.1) * 0.4;
      c = mix(c, vec3(1.0, 0.93, 0.84) * (0.9 + 0.4 * s), smoothstep(0.62, 0.86, cl) * smoothstep(0.04, 0.2, y) * 0.55);
      c += vec3(1.0, 0.82, 0.55) * (pow(s, 900.0) * 30.0 + pow(s, 30.0) * 0.45);
      return mix(c, vec3(0.42, 0.44, 0.36), smoothstep(0.0, -0.06, y));
    }`;
  const skyU = { uSun: { value: sunDir } };
  const skyMat = new THREE.ShaderMaterial({
    uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: `varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_Position = p.xyww; }`,
    fragmentShader: `${SKY} varying vec3 vD; void main(){ gl_FragColor = vec4(skyCol(normalize(vD)), 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), skyMat); sky.renderOrder = -2; sky.frustumCulled = false;
  group.add(sky);

  /* --- terrain: lawn round the car, bank down to the lake, far shore hills --- */
  const height = (x, z) => {
    const d = shoreD(x, z), f = farD(x, z), r = Math.hypot(x, z), s = across(x, z);
    let h;
    if (f > 0) h = -0.2 + sstep(0, 6, f) * 0.5 + sstep(4, 60, f) * (5 + 9 * vnoise(s * 0.03, 1.7));
    else if (d > 0) h = -0.16 - 0.6 * sstep(0, 4, d);
    else h = vnoise(x * 0.25, z * 0.25) * 0.08 - 0.04 + sstep(28, 110, -d) * (2 + 3 * vnoise(s * 0.04, 5.1)) - 0.18 * sstep(-2.2, 0, d);
    return h * sstep(5.5, 9, r) + 0 * (1 - sstep(5.5, 9, r));
  };
  const tg = new THREE.PlaneGeometry(460, 460, HQ ? 260 : 160, HQ ? 260 : 160).rotateX(-Math.PI / 2);
  {
    const p = tg.attributes.position, col = new Float32Array(p.count * 3);
    const grass = new THREE.Color(0.11, 0.2, 0.045), dry = new THREE.Color(0.32, 0.27, 0.09), mud = new THREE.Color(0.11, 0.085, 0.055), far = new THREE.Color(0.05, 0.1, 0.035), tmp = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      // pull vertices toward the centre so the lawn near the car is finely sampled
      let x = p.getX(i), z = p.getZ(i); const r = Math.hypot(x, z), k = r < 1e-6 ? 1 : Math.pow(r / 230, 1.7) * 230 / r;
      x *= k; z *= k; p.setX(i, x); p.setZ(i, z);
      const y = height(x, z); p.setY(i, y);
      const d = shoreD(x, z), f = farD(x, z), nn = vnoise(x * 0.18, z * 0.18), n2_ = vnoise(x * 0.9 + 7, z * 0.9);
      tmp.copy(grass).lerp(dry, Math.min(1, Math.max(0, nn * 1.1 - 0.15)) * 0.8).multiplyScalar(0.8 + 0.4 * n2_);
      if (d > -1.6 && f < 0) tmp.lerp(mud, sstep(-1.6, -0.2, d));
      if (f > 0) tmp.copy(far).multiplyScalar(0.8 + 0.5 * vnoise(x * 0.05, z * 0.05)).lerp(dry, sstep(30, 70, f) * 0.25);
      col.set([tmp.r, tmp.g, tmp.b], i * 3);
    }
    tg.setAttribute('color', new THREE.BufferAttribute(col, 3)); tg.computeVertexNormals();
  }
  const ground = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0 }));
  ground.receiveShadow = true; group.add(ground);

  /* --- water --- */
  const waterU = { uTime: { value: 0 }, uSun: skyU.uSun, uHaze: { value: haze }, uL: { value: L }, uD0: { value: D0 } };
  const water = new THREE.Mesh(new THREE.PlaneGeometry(900, 900, 1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
    uniforms: waterU, fog: false,
    vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `${SKY} uniform float uTime; uniform vec3 uHaze; uniform vec2 uL; uniform float uD0; varying vec3 vW;
      float wv(vec2 p){ return n2(p * 0.55 + vec2(uTime * 0.18, uTime * 0.11)) * 0.5 + n2(p * 1.6 - vec2(uTime * 0.31, -uTime * 0.2)) * 0.3 + n2(p * 4.4 + uTime * 0.6) * 0.15; }
      void main(){
        vec2 p = vW.xz; float e = 0.08, h0 = wv(p);
        vec3 n = normalize(vec3(-(wv(p + vec2(e, 0.0)) - h0) / e * 0.22, 1.0, -(wv(p + vec2(0.0, e)) - h0) / e * 0.22));
        vec3 v = normalize(vW - cameraPosition), r = reflect(v, n); r.y = abs(r.y) + 0.02;
        float fr = 0.03 + 0.97 * pow(1.0 - max(dot(-v, n), 0.0), 5.0);
        float sd = dot(p, uL) - uD0;
        vec3 base = mix(vec3(0.06, 0.1, 0.09), vec3(0.015, 0.05, 0.09), smoothstep(0.0, 6.0, sd));
        vec3 c = mix(base, skyCol(normalize(r)) * vec3(0.82, 0.9, 1.05), fr * 0.8);
        c += vec3(1.0, 0.8, 0.5) * pow(max(dot(normalize(r), uSun), 0.0), 260.0) * 2.4;
        float dist = length(vW - cameraPosition);
        c = mix(c, uHaze, smoothstep(80.0, 320.0, dist) * 0.65);
        gl_FragColor = vec4(c, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  }));
  water.position.y = WATER; group.add(water);

  /* --- grass blades round the car (sway in the wind, cover the bottom of the tyres) --- */
  const grassU = { uTime: { value: 0 }, uSun: skyU.uSun };
  {
    const blade = new THREE.BufferGeometry();
    const seg = 4, vs = [], uvs = [], idx = [];
    for (let i = 0; i <= seg; i++) { const t = i / seg, w = 0.5 * (1 - t * 0.85); vs.push(-w, t, 0, w, t, 0); uvs.push(0, t, 1, t); }
    for (let i = 0; i < seg; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    blade.setAttribute('position', new THREE.Float32BufferAttribute(vs, 3)); blade.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); blade.setIndex(idx);
    const N = HQ ? 90000 : 26000, ig = new THREE.InstancedBufferGeometry().copy(blade); ig.instanceCount = N;
    const off = new Float32Array(N * 3), prm = new Float32Array(N * 4);
    let n = 0, guard = 0;
    while (n < N && guard++ < N * 6) {
      const r = Math.sqrt(R()) * 10.5, a = R() * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r;
      if (shoreD(x, z) > -1.3) continue;
      if (r > 7.5 && R() > 1 - sstep(7.5, 10.5, r) * 0.95) { /* thin out at the edge */ if (R() < 0.85) continue; }
      off.set([x, height(x, z), z], n * 3);
      const nearW = Math.abs(Math.abs(x) - 0.75) < 0.35 && (Math.abs(z + 1.3) < 0.55 || Math.abs(z - 1.2) < 0.55) ? 1.3 : 1;
      prm.set([(0.045 + R() * 0.07) * nearW * (1 - 0.4 * sstep(8, 10.5, r)), 0.011 + R() * 0.01, R() * 6.283, R()], n * 4); n++;
    }
    ig.instanceCount = n;
    ig.setAttribute('aOff', new THREE.InstancedBufferAttribute(off, 3)); ig.setAttribute('aP', new THREE.InstancedBufferAttribute(prm, 4));
    const gm = new THREE.ShaderMaterial({
      uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...grassU }, side: THREE.DoubleSide, fog: true,
      vertexShader: `attribute vec3 aOff; attribute vec4 aP; uniform float uTime; varying float vT, vK, vSh; varying vec3 vW;
        #include <fog_pars_vertex>
        void main(){
          float h = aP.x, w = aP.y, ang = aP.z; vec3 p = position;
          vec3 q = vec3(p.x * w, p.y * h, 0.0);
          float c = cos(ang), s = sin(ang); q = vec3(q.x * c, q.y, q.x * s);
          float wind = sin(uTime * 1.7 + aOff.x * 0.8 + aOff.z * 0.55) * 0.55 + sin(uTime * 3.3 + aOff.x * 2.7 - aOff.z * 1.9) * 0.25 + (aP.w - 0.5) * 0.6;
          float bend = p.y * p.y * h * 0.6;
          q.x += wind * bend * 0.75; q.z += wind * bend * 0.35; q.y -= abs(wind) * bend * 0.25;
          vec3 wp = aOff + q; vW = wp; vT = p.y; vK = aP.w;
          // soft shadow of the car stretched away from the low sun
          vec2 sd = -normalize(vec2(${sunDir.x.toFixed(4)}, ${sunDir.z.toFixed(4)})) * 2.1;
          vec2 rel = wp.xz - vec2(0.0, 0.1); float t = clamp(dot(rel, sd) / dot(sd, sd), 0.0, 1.0);
          vec2 cl = rel - sd * t; vSh = 1.0 - 0.62 * (1.0 - smoothstep(0.55, 1.15, length(vec2(cl.x / 0.95, cl.y / 2.25))));
          vec4 mvPosition = viewMatrix * vec4(wp, 1.0); gl_Position = projectionMatrix * mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: `uniform vec3 uSun; varying float vT, vK, vSh; varying vec3 vW;
        #include <fog_pars_fragment>
        void main(){
          vec3 base = mix(vec3(0.035, 0.07, 0.015), vec3(0.09, 0.15, 0.03), vK);
          vec3 tip = mix(vec3(0.17, 0.30, 0.07), vec3(0.30, 0.34, 0.11), vK * vK);
          vec3 c = mix(base, tip, smoothstep(0.0, 1.0, vT));
          float sun = 0.55 + 0.75 * vT;
          c *= mix(vec3(0.55, 0.62, 0.75), vec3(1.25, 1.02, 0.72) * sun, vSh);
          gl_FragColor = vec4(c, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`,
    });
    const blades = new THREE.Mesh(ig, gm); blades.frustumCulled = false; group.add(blades);
  }

  /* --- trees: broadleaf and pines on the near bank, a tree line on the far shore --- */
  const treeMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0 });
  const tU = { uTime: grassU.uTime };
  treeMat.onBeforeCompile = sh => {
    sh.uniforms.uTime = tU.uTime;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        float sway = max(0.0, transformed.y - 2.5) * 0.012;
        transformed.x += sin(uTime * 0.9 + transformed.z * 0.3) * sway; transformed.z += cos(uTime * 0.7 + transformed.x * 0.3) * sway * 0.6;`);
  };
  const near = [], farT = [];
  const broadleaf = (x, z, s, lst, detail = 1) => {
    const y0 = height(x, z), th = (3.2 + R() * 1.5) * s;
    lst.push(colorize(clean(new THREE.CylinderGeometry(0.12 * s, 0.22 * s, th, 7).translate(x, y0 + th / 2, z)), [0.09, 0.06, 0.035]));
    const n = 6 + Math.floor(R() * 4), cy = y0 + th + 1.2 * s;
    for (let k = 0; k < n; k++) {
      const r = (1.1 + R() * 0.9) * s, g = new THREE.IcosahedronGeometry(r, detail);
      const p = g.attributes.position;
      for (let i = 0; i < p.count; i++) { const f = 0.82 + 0.3 * vnoise(p.getX(i) * 2.1 + k, p.getY(i) * 2.1 + p.getZ(i)); p.setXYZ(i, p.getX(i) * f, p.getY(i) * f * 0.85, p.getZ(i) * f); }
      const a = R() * 6.28, d = R() * 1.4 * s;
      g.translate(x + Math.cos(a) * d, cy + (R() - 0.3) * 1.5 * s, z + Math.sin(a) * d);
      const t = 0.7 + R() * 0.5; lst.push(colorize(clean(g), [0.07 * t, 0.15 * t, 0.035 * t]));
    }
  };
  const pine = (x, z, s, lst) => {
    const y0 = height(x, z), H = (8 + R() * 4) * s;
    lst.push(colorize(clean(new THREE.CylinderGeometry(0.1 * s, 0.25 * s, H * 0.4, 6).translate(x, y0 + H * 0.2, z)), [0.08, 0.05, 0.03]));
    for (let k = 0; k < 6; k++) {
      const t = k / 6, r = (2.0 * (1 - t) + 0.4) * s, h = (2.4 - t) * s;
      const t2 = 0.7 + R() * 0.4; lst.push(colorize(clean(new THREE.ConeGeometry(r, h, 9).translate(x, y0 + H * 0.25 + t * H * 0.72, z)), [0.025 * t2, 0.075 * t2, 0.04 * t2]));
    }
  };
  for (let i = 0, tries = 0; i < 34 && tries < 2000; tries++) {
    const r = 15 + R() * 40, a = R() * 6.283, x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (shoreD(x, z) > -4 || Math.abs(across(x, z) + 7) < 6 && shoreD(x, z) > -14) continue;
    (R() < 0.6 ? (a, b, c, d) => broadleaf(a, b, c, d, HQ ? 2 : 1) : pine)(x, z, 0.9 + R() * 0.5, near); i++;
  }
  for (let i = 0; i < (HQ ? 260 : 120); i++) {    // far shore tree line
    const s = -260 + R() * 520, a = 150 + 10 * Math.sin(s * 0.04) + 5 * Math.sin(s * 0.11) + 4 + R() * 30;
    const x = L.x * a + LP.x * s, z = L.y * a + LP.y * s;
    (R() < 0.5 ? broadleaf : pine)(x, z, 0.9 + R() * 0.8, farT, HQ ? 1 : 0);
  }
  const nearTrees = new THREE.Mesh(mergeGeometries(near), treeMat); nearTrees.castShadow = true; nearTrees.receiveShadow = true;
  const farTrees = new THREE.Mesh(mergeGeometries(farT), treeMat);
  group.add(nearTrees, farTrees);

  /* --- dock and boathouse --- */
  const wood = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#7d6d58'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${40 + Math.random() * 60},${30 + Math.random() * 40},${20 + Math.random() * 30},${0.08 + Math.random() * 0.12})`; g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 10 + Math.random() * 60); }
    g.fillStyle = 'rgba(20,15,10,.6)'; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 2, h);
  });
  wood.wrapS = wood.wrapT = THREE.RepeatWrapping;
  const woodMat = new THREE.MeshStandardMaterial({ map: wood, color: 0xb8aa96, roughness: 0.85 });
  const dock = new THREE.Group(), s0 = -7, root = shoreAt(s0) - 1.0;
  const dockLen = 13;
  for (let k = 0; k < dockLen / 0.24; k++) {
    const pl = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.05, 0.2), woodMat); pl.position.set(0, 0.16 + (k % 3) * 0.004, -k * 0.24); pl.castShadow = pl.receiveShadow = true; dock.add(pl);
  }
  for (let k = 0; k <= dockLen / 2; k++) for (const sx of [-0.88, 0.88]) {
    const po = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, 1.6, 8), woodMat); po.position.set(sx, -0.55, -k * 2); dock.add(po);
  }
  for (const sx of [-0.9, 0.9]) { const rl = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, dockLen), woodMat); rl.position.set(sx, 0.12, -dockLen / 2 + 0.1); dock.add(rl); }
  const boat = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 10, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x9a2a22, roughness: 0.6, side: THREE.DoubleSide }));
  boat.scale.set(0.62, 0.32, 1.7); boat.position.set(1.8, WATER + 0.18, -9.5); boat.rotation.y = 0.12; dock.add(boat);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.035, 6, 32), new THREE.MeshStandardMaterial({ color: 0xe8e2d4, roughness: 0.5 }));
  rim.rotation.x = Math.PI / 2; rim.scale.set(0.62, 1.7, 1); rim.position.copy(boat.position); rim.position.y += 0.005; rim.rotation.z = 0.12; dock.add(rim);
  // boathouse at the land end: weathered vertical boards, gable roof
  const boards = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#8b8780'; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 24) { const v = 110 + Math.random() * 50; g.fillStyle = `rgb(${v},${v - 4},${v - 10})`; g.fillRect(x, 0, 22, h); g.fillStyle = 'rgba(30,28,25,.7)'; g.fillRect(x + 22, 0, 2, h); }
    for (let i = 0; i < 600; i++) { g.fillStyle = `rgba(40,35,30,${Math.random() * 0.15})`; g.fillRect(Math.random() * w, Math.random() * h, 1, 20 + Math.random() * 80); }
    g.fillStyle = '#3b2f28'; g.fillRect(w * 0.3, h * 0.38, w * 0.4, h * 0.62); g.strokeStyle = '#2a201b'; g.lineWidth = 6; g.strokeRect(w * 0.3, h * 0.38, w * 0.4, h * 0.62);
  });
  const house = new THREE.Group();
  const wallM = new THREE.MeshStandardMaterial({ map: boards, roughness: 0.9 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(4.2, 2.8, 5.4), wallM); body.position.y = 1.4; body.castShadow = body.receiveShadow = true; house.add(body);
  const roofM = new THREE.MeshStandardMaterial({ color: 0x4a4744, roughness: 0.8 });
  for (const sx of [-1, 1]) { const rf = new THREE.Mesh(new THREE.BoxGeometry(2.7, 0.08, 5.9), roofM); rf.position.set(sx * 1.1, 3.45, 0); rf.rotation.z = -sx * 0.62; rf.castShadow = true; house.add(rf); }
  const gable = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(-2.1, 2.8, 0), new THREE.Vector3(2.1, 2.8, 0), new THREE.Vector3(0, 4.25, 0)]); gable.computeVertexNormals();
  for (const z of [-2.7, 2.7]) { const gm2 = new THREE.Mesh(gable, new THREE.MeshStandardMaterial({ color: 0x8b8780, roughness: 0.9, side: THREE.DoubleSide })); gm2.position.z = z; house.add(gm2); }
  const ang = Math.atan2(L.x, L.y);
  const dockRoot = new THREE.Vector3(L.x * root + LP.x * s0, 0, L.y * root + LP.y * s0);
  dock.position.copy(dockRoot).addScaledVector(new THREE.Vector3(L.x, 0, L.y), 0.4); dock.rotation.y = ang + Math.PI;
  house.position.copy(dockRoot).addScaledVector(new THREE.Vector3(L.x, 0, L.y), -2.4).addScaledVector(new THREE.Vector3(LP.x, 0, LP.y), -3.6);
  house.position.y = height(house.position.x, house.position.z) - 0.05; house.rotation.y = ang;
  group.add(dock, house);

  /* --- ducks paddling about, with ripples --- */
  const duckGeo = male => {
    const parts = [];
    parts.push(colorize(clean(new THREE.SphereGeometry(0.15, 14, 10).scale(1, 0.7, 1.9)), male ? [0.32, 0.3, 0.27] : [0.3, 0.2, 0.1]));
    parts.push(colorize(clean(new THREE.SphereGeometry(0.1, 10, 8).scale(1, 0.9, 1.1).translate(0, 0.02, -0.16)), male ? [0.26, 0.1, 0.04] : [0.32, 0.22, 0.12]));
    parts.push(colorize(clean(new THREE.SphereGeometry(0.075, 12, 9).translate(0, 0.17, -0.22)), male ? [0.01, 0.16, 0.05] : [0.3, 0.21, 0.11]));
    if (male) parts.push(colorize(clean(new THREE.TorusGeometry(0.055, 0.01, 6, 16).rotateX(Math.PI / 2).translate(0, 0.11, -0.2)), [0.9, 0.9, 0.88]));
    parts.push(colorize(clean(new THREE.ConeGeometry(0.03, 0.08, 8).rotateX(-Math.PI / 2).scale(1.2, 0.5, 1).translate(0, 0.16, -0.31)), [0.85, 0.55, 0.08]));
    parts.push(colorize(clean(new THREE.ConeGeometry(0.06, 0.14, 8).rotateX(Math.PI / 2 + 0.5).translate(0, 0.06, 0.3)), male ? [0.1, 0.1, 0.1] : [0.25, 0.17, 0.08]));
    return mergeGeometries(parts);
  };
  const dm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7 });
  const ringM = new THREE.MeshBasicMaterial({ color: 0xdfe8ea, transparent: true, opacity: 0.0, depthWrite: false });
  const ducks = [];
  for (let i = 0; i < 6; i++) {
    const m = new THREE.Mesh(duckGeo(i % 2 === 0), dm); m.scale.setScalar(1.15); m.castShadow = true;
    const a = D0 + 3.2 + R() * 7, s = -3 + R() * 12;
    const c = new THREE.Vector3(L.x * a + LP.x * s, WATER, L.y * a + LP.y * s);
    const rings = [0, 1].map(() => { const r = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 40).rotateX(-Math.PI / 2), ringM.clone()); r.position.y = WATER + 0.005; group.add(r); return r; });
    ducks.push({ m, c, rad: 1.4 + R() * 3, w: (0.07 + R() * 0.07) * (R() < 0.5 ? -1 : 1), ph: R() * 6.28, rings });
    group.add(m);
  }

  /* --- light: low warm sun with shadows, sky fill --- */
  const sun = new THREE.DirectionalLight(0xffd6a2, 3.0);
  sun.position.copy(sunDir).multiplyScalar(40); sun.target.position.set(0, 0, 0);
  if (HQ) { sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = -9; sc.right = 9; sc.top = 9; sc.bottom = -9; sc.near = 5; sc.far = 90; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; }
  const hemi = new THREE.HemisphereLight(0xa9c4e2, 0x4d5a2c, 0.75);
  group.add(sun, sun.target, hemi);

  /* --- reflections: same sky, green ground, dark tree ring --- */
  let env;
  {
    const es = new THREE.Scene();
    es.add(new THREE.Mesh(new THREE.SphereGeometry(80, 32, 16), skyMat));
    const gd = new THREE.Mesh(new THREE.CircleGeometry(70, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.05, 0.08, 0.025) })); gd.position.y = -0.3; es.add(gd);
    const wl = new THREE.Mesh(new THREE.CircleGeometry(70, 48, -0.6, 2.2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.25, 0.3, 0.32) })); wl.position.y = -0.28; wl.rotation.y = -ang + Math.PI / 2; es.add(wl);
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(60, 60, 14, 48, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.03, 0.06, 0.025), side: THREE.BackSide })); tr.position.y = 4; tr.scale.y = 0.7;
    es.add(tr);
    const pm = new THREE.PMREMGenerator(renderer);
    env = pm.fromScene(es, 0.02, 0.1, 200, { size: HQ ? 256 : 128 }).texture; pm.dispose();
  }

  const fog = new THREE.Fog(haze, 60, 460);
  function update(T, cam) {
    grassU.uTime.value = CALM ? 0 : T; waterU.uTime.value = CALM ? 0 : T;
    for (const d of ducks) {
      const a = d.ph + (CALM ? 0 : T) * d.w, x = d.c.x + Math.cos(a) * d.rad, z = d.c.z + Math.sin(a) * d.rad;
      d.m.position.set(x, WATER + 0.03 + (CALM ? 0 : Math.sin(T * 2.1 + d.ph) * 0.008), z);
      const vx = -Math.sin(a) * Math.sign(d.w), vz = Math.cos(a) * Math.sign(d.w); d.m.rotation.y = Math.atan2(-vx, -vz);
      d.rings.forEach((r, k) => {
        const u = ((CALM ? 0 : T) * 0.42 + k * 0.5 + d.ph) % 1;
        const ab = a - Math.sign(d.w) * u * 0.6;
        r.position.x = d.c.x + Math.cos(ab) * d.rad; r.position.z = d.c.z + Math.sin(ab) * d.rad;
        r.scale.setScalar(0.12 + u * 0.9); r.material.opacity = CALM ? 0 : (1 - u) * 0.35;
      });
    }
  }
  return { group, env, update, fog, exposure: 0.92, envI: 0.85, sun };
}

/* ===================================================================== WORKSHOP */
export function buildShop({ renderer, HQ }) {
  const group = new THREE.Group(); group.name = 'shop';
  const R = rng(5);
  const X = 11, Z = 12.5, H = 6.2;
  const W = { W: new THREE.Group(), E: new THREE.Group(), N: new THREE.Group(), S: new THREE.Group(), C: new THREE.Group() };
  Object.values(W).forEach(g => group.add(g));
  const std = (c, r = 0.6, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
  const box = (g, w, h, d, mat, x, y, z, ry = 0) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); o.position.set(x, y, z); o.rotation.y = ry; o.castShadow = o.receiveShadow = true; g.add(o); return o; };

  /* --- floor: sealed concrete with joints, stains and a painted bay --- */
  const conc = canvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#8d8c87'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26000; i++) { const v = 110 + Math.random() * 60; g.fillStyle = `rgba(${v},${v},${v - 4},.18)`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2); }
    for (let i = 0; i < 26; i++) { const x = Math.random() * w, y = Math.random() * h, r = 30 + Math.random() * 140, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(40,38,34,${0.08 + Math.random() * 0.14})`); gr.addColorStop(1, 'rgba(40,38,34,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }
    g.strokeStyle = 'rgba(50,48,44,.55)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 2); g.lineTo(w, 2); g.moveTo(2, 0); g.lineTo(2, h); g.stroke();
  });
  conc.wrapS = conc.wrapT = THREE.RepeatWrapping; conc.repeat.set(2 * X / 4, 2 * Z / 4);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(2 * X, 2 * Z).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: conc, roughness: 0.42, metalness: 0, envMapIntensity: 0.6 }));
  floor.receiveShadow = true; group.add(floor);
  const yellow = new THREE.MeshStandardMaterial({ color: 0xd9ad1f, roughness: 0.55 });
  for (const [w, d, x, z] of [[3.5, 0.09, 0, -3.3], [3.5, 0.09, 0, 3.3], [0.09, 6.6, -1.75, 0], [0.09, 6.6, 1.75, 0]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), yellow); m.position.set(x, 0.004, z); m.receiveShadow = true; group.add(m); }

  /* --- walls: white tile dado, painted upper wall, blue band --- */
  const tiles = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#ecebe6'; g.fillRect(0, 0, w, h);
    const t = 512 / 4; g.fillStyle = 'rgba(0,0,0,.05)'; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) if (Math.random() < 0.3) g.fillRect(i * t, j * t, t, t);
    g.strokeStyle = '#b9b7b0'; g.lineWidth = 4; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * t, 0); g.lineTo(i * t, h); g.moveTo(0, i * t); g.lineTo(w, i * t); g.stroke(); }
  });
  tiles.wrapS = tiles.wrapT = THREE.RepeatWrapping;
  const wall = (g, len, ry, x, z) => {
    const tm = new THREE.MeshStandardMaterial({ map: tiles.clone(), roughness: 0.35 }); tm.map.repeat.set(len / 0.6, 2.4 / 0.6); tm.map.needsUpdate = true;
    const lo = new THREE.Mesh(new THREE.PlaneGeometry(len, 2.4), tm); lo.position.set(x, 1.2, z); lo.rotation.y = ry; lo.receiveShadow = true; g.add(lo);
    const band = new THREE.Mesh(new THREE.PlaneGeometry(len, 0.22), std(0x24467f, 0.5)); band.position.set(x, 2.51, z); band.rotation.y = ry; g.add(band);
    const up = new THREE.Mesh(new THREE.PlaneGeometry(len, H - 2.62), std(0xe4e1da, 0.85)); up.position.set(x, 2.62 + (H - 2.62) / 2, z); up.rotation.y = ry; g.add(up);
  };
  wall(W.N, 2 * X, 0, 0, -Z); wall(W.S, 2 * X, Math.PI, 0, Z); wall(W.W, 2 * Z, Math.PI / 2, -X, 0); wall(W.E, 2 * Z, -Math.PI / 2, X, 0);

  /* --- roll-up door glowing pink (west), high windows (east) --- */
  const door = canvasTex(512, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, h, 0, 0); gr.addColorStop(0, '#ff2a6d'); gr.addColorStop(1, '#b0124a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 64) { g.fillStyle = 'rgba(80,0,30,.45)'; g.fillRect(0, y, w, 4); g.fillStyle = 'rgba(255,190,215,.25)'; g.fillRect(0, y + 5, w, 3); }
  });
  const dm = new THREE.MeshStandardMaterial({ map: door, emissive: 0xffffff, emissiveMap: door, emissiveIntensity: 0.85, roughness: 0.5 });
  const dr = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 4.2), dm); dr.position.set(-X + 0.03, 2.1, 2.5); dr.rotation.y = Math.PI / 2; W.W.add(dr);
  box(W.W, 0.12, 4.4, 0.18, std(0x2b2d31, 0.5, 0.6), -X + 0.08, 2.2, -0.35); box(W.W, 0.12, 4.4, 0.18, std(0x2b2d31, 0.5, 0.6), -X + 0.08, 2.2, 5.35); box(W.W, 0.14, 0.22, 6.0, std(0x2b2d31, 0.5, 0.6), -X + 0.08, 4.35, 2.5);
  const winT = canvasTex(512, 128, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#f4f8ff'); gr.addColorStop(1, '#bcd2ec'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#2b3442'; for (let x = 0; x <= w; x += 64) g.fillRect(x - 3, 0, 6, h); g.fillRect(0, h / 2 - 3, w, 6); g.fillRect(0, 0, w, 6); g.fillRect(0, h - 6, w, 6);
  });
  for (const z of [-7.5, 0, 7.5]) { const wn = new THREE.Mesh(new THREE.PlaneGeometry(6, 1.5), new THREE.MeshBasicMaterial({ map: winT, toneMapped: false, color: new THREE.Color(1.6, 1.6, 1.6) })); wn.position.set(X - 0.03, 4.6, z); wn.rotation.y = -Math.PI / 2; W.E.add(wn); }

  /* --- signs (our own designs) and a neon script --- */
  const sign = (draw, w, h, g, x, y, z, ry, glow = 0) => {
    const t = canvasTex(Math.round(w * 400), Math.round(h * 400), draw);
    const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.45, transparent: true, emissive: glow ? 0xffffff : 0x000000, emissiveMap: glow ? t : null, emissiveIntensity: glow });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, z); o.rotation.y = ry; g.add(o); return o;
  };
  const F = (s, wt = 900) => `${wt} ${s}px Archivo, "Arial Black", sans-serif`;
  sign((g, w, h) => {
    g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 4, 0, 7); g.fillStyle = '#e2581d'; g.fill();
    g.beginPath(); g.arc(w / 2, h / 2, w * 0.36, 0, 7); g.fillStyle = '#f2ead8'; g.fill();
    g.fillStyle = '#f2ead8'; g.font = F(w * 0.075); g.textAlign = 'center'; g.textBaseline = 'middle';
    const txt = 'CUSTOM CLASSIC CARS · SHOP · ';
    [...txt].forEach((ch, i) => { const a = -Math.PI / 2 + (i - txt.length / 2) * 0.235; g.save(); g.translate(w / 2 + Math.cos(a) * w * 0.43, h / 2 + Math.sin(a) * w * 0.43); g.rotate(a + Math.PI / 2); g.fillText(ch, 0, 0); g.restore(); });
    g.fillStyle = '#1d2a44'; g.font = F(w * 0.13); g.fillText('RESTORE', w / 2, h * 0.43); g.font = F(w * 0.06, 700); g.fillText('& CUSTOM BUILDS', w / 2, h * 0.56);
  }, 1.5, 1.5, W.N, -4.5, 4.3, -Z + 0.04, 0);
  sign((g, w, h) => {
    g.fillStyle = '#1f3c78'; g.fillRect(0, 0, w, h); g.strokeStyle = '#f2ead8'; g.lineWidth = 14; g.strokeRect(18, 18, w - 36, h - 36);
    g.fillStyle = '#f2ead8'; g.font = F(h * 0.32); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('SERVICE', w / 2, h * 0.42);
    g.font = F(h * 0.12, 700); g.fillText('BAY 1  ·  BAY 2', w / 2, h * 0.72);
  }, 2.2, 1.1, W.N, 4.2, 4.4, -Z + 0.04, 0);
  sign((g, w, h) => {
    g.fillStyle = '#c8261d'; g.fillRect(0, 0, w, h); g.fillStyle = '#f7f1e3'; g.font = F(h * 0.34); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('PARTS', w / 2, h * 0.38); g.font = F(h * 0.12, 700); g.fillText('SHELVES A · B · C', w / 2, h * 0.72);
  }, 1.9, 1.2, W.E, X - 0.04, 3.1, 4.5, -Math.PI / 2);
  sign((g, w, h) => {
    g.clearRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `italic 900 ${h * 0.5}px Archivo, "Arial Black", sans-serif`;
    g.shadowColor = '#ff3d8a'; g.shadowBlur = 40; g.fillStyle = '#ffd1e3'; g.fillText('Custom Classic', w / 2, h / 2); g.shadowBlur = 12; g.fillText('Custom Classic', w / 2, h / 2);
  }, 4.2, 1.0, W.S, 0, 4.2, Z - 0.05, Math.PI, 1.6);

  /* --- tool chests, bench with pegboard, shelving, tyres, drums, a two-post lift --- */
  const red = std(0xa8221c, 0.35, 0.3), steel = std(0x5a5e64, 0.45, 0.7), dark = std(0x26282c, 0.6, 0.3), chrome = std(0xdddddd, 0.15, 1);
  const drawers = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#a8221c'; g.fillRect(0, 0, w, h); for (let y = 10; y < h; y += 34) { g.fillStyle = '#5c0f0b'; g.fillRect(6, y + 28, w - 12, 3); g.fillStyle = '#d9d9d9'; g.fillRect(w * 0.2, y + 12, w * 0.6, 5); } });
  const chestM = new THREE.MeshStandardMaterial({ map: drawers, roughness: 0.35, metalness: 0.3 });
  for (const x of [-8.2, -6.6]) { box(W.N, 1.4, 1.05, 0.62, chestM, x, 0.6, -Z + 0.45); box(W.N, 1.4, 0.5, 0.55, chestM, x, 1.38, -Z + 0.42); for (const sx of [-0.6, 0.6]) box(W.N, 0.08, 0.08, 0.08, dark, x + sx, 0.04, -Z + 0.68); }
  box(W.N, 3.0, 0.07, 0.9, std(0x8b5a2b, 0.55), 0.6, 0.92, -Z + 0.5);
  for (const sx of [-1.4, 1.4]) box(W.N, 0.07, 0.9, 0.8, steel, 0.6 + sx, 0.45, -Z + 0.5);
  sign((g, w, h) => {
    g.fillStyle = '#c9a675'; g.fillRect(0, 0, w, h); g.fillStyle = '#7c6240'; for (let x = 12; x < w; x += 22) for (let y = 12; y < h; y += 22) { g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); }
    g.fillStyle = '#3a3d42'; for (let i = 0; i < 9; i++) { const x = 50 + i * (w - 100) / 8; g.fillRect(x - 6, 60, 12, 160 + (i % 3) * 30); g.beginPath(); g.arc(x, 56, 16, 0, 7); g.fill(); }
    for (let i = 0; i < 6; i++) { const x = 80 + i * (w - 160) / 5; g.fillRect(x - 40, h - 150, 80, 22); g.fillRect(x - 6, h - 150, 12, 90); }
  }, 2.9, 1.3, W.N, 0.6, 1.85, -Z + 0.03, 0);
  const cardboard = [0xa9824f, 0x9b7444, 0xb89260, 0x8a6a40, 0xc4c0b5, 0x3f5a8c];
  for (const z of [-6.5, -2.2, 2.1]) {
    const g = W.E, x0 = X - 0.5;
    for (const dz of [-1.0, 1.0]) for (const dx of [-0.38, 0.38]) box(g, 0.05, 3.2, 0.05, std(0x2f4f8f, 0.5, 0.4), x0 + dx, 1.6, z + dz);
    for (let k = 0; k < 5; k++) {
      const y = 0.15 + k * 0.72; box(g, 0.85, 0.04, 2.05, steel, x0, y, z);
      if (k === 4) continue;
      let zz = z - 0.9; while (zz < z + 0.85) { const bw = 0.25 + R() * 0.35, bh = 0.18 + R() * 0.35; if (R() < 0.85) box(g, 0.6 + R() * 0.15, bh, bw, std(cardboard[Math.floor(R() * cardboard.length)], 0.85), x0 - 0.02, y + 0.02 + bh / 2, zz + bw / 2); zz += bw + 0.03; }
    }
  }
  const tyre = new THREE.TorusGeometry(0.3, 0.11, 10, 24).rotateX(Math.PI / 2), rub = std(0x121212, 0.85);
  for (const [x, z, n] of [[7.8, 9.8, 4], [8.6, 9.0, 3], [-9.6, -9.2, 5]]) for (let k = 0; k < n; k++) { const t = new THREE.Mesh(tyre, rub); t.position.set(x, 0.11 + k * 0.22, z); t.castShadow = true; (x > 0 ? W.S : W.N).add(t); }
  for (const [x, z, c] of [[9.9, 11.5, 0x1f4fa8], [9.1, 11.6, 0xb3261e], [-9.9, 11.4, 0x2c6b3a]]) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.29, 0.88, 20), std(c, 0.45, 0.4)); d.position.set(x, 0.44, z); d.castShadow = true; W.S.add(d); }
  for (const z of [-8.2, -5.4]) { box(W.W, 0.32, 3.6, 0.32, std(0xeeeeee, 0.4), -8.6, 1.8, z); box(W.W, 0.34, 0.25, 0.34, std(0xc8261d, 0.4), -8.6, 2.4, z); box(W.W, 1.2, 0.1, 0.14, steel, -8.0, 0.32, z); }
  box(W.W, 0.34, 0.2, 3.1, std(0xeeeeee, 0.4), -8.6, 3.7, -6.8);
  { // rolling cart and an engine on its stand
    box(W.S, 1.0, 0.06, 0.6, steel, -6.5, 0.9, 10.6); box(W.S, 1.0, 0.06, 0.6, steel, -6.5, 0.35, 10.6);
    for (const [dx, dz] of [[-0.45, -0.25], [0.45, -0.25], [-0.45, 0.25], [0.45, 0.25]]) box(W.S, 0.04, 0.9, 0.04, steel, -6.5 + dx, 0.48, 10.6 + dz);
    box(W.S, 0.75, 0.55, 0.6, dark, -3.2, 1.0, 10.4); for (const sx of [-0.28, 0.28]) box(W.S, 0.18, 0.2, 0.62, chrome, -3.2 + sx, 1.38, 10.4);
    box(W.S, 0.08, 0.8, 0.08, red, -3.2, 0.4, 10.0); box(W.S, 0.9, 0.06, 0.08, red, -3.2, 0.04, 10.0);
  }
  { // south wall: bench, pegboard, chest and a vintage-style pump (own design)
    const g = W.S, zw = Z - 0.5;
    box(g, 2.6, 0.07, 0.85, std(0x8b5a2b, 0.55), 4.6, 0.92, zw);
    for (const sx of [-1.2, 1.2]) box(g, 0.07, 0.9, 0.75, steel, 4.6 + sx, 0.45, zw);
    box(g, 1.3, 1.0, 0.6, chestM, 7.4, 0.55, zw); box(g, 1.3, 0.48, 0.55, chestM, 7.4, 1.3, zw + 0.02);
    sign((gg, w, h) => {
      gg.fillStyle = '#c9a675'; gg.fillRect(0, 0, w, h); gg.fillStyle = '#7c6240'; for (let x = 12; x < w; x += 22) for (let y = 12; y < h; y += 22) { gg.beginPath(); gg.arc(x, y, 3, 0, 7); gg.fill(); }
      gg.fillStyle = '#3a3d42'; for (let i = 0; i < 7; i++) { const x = 60 + i * (w - 120) / 6; gg.fillRect(x - 5, 50, 10, 140 + (i % 2) * 40); gg.beginPath(); gg.arc(x, 48, 14, 0, 7); gg.fill(); }
      gg.fillStyle = '#b3261e'; for (let i = 0; i < 5; i++) { const x = 90 + i * (w - 180) / 4; gg.fillRect(x - 30, h - 140, 60, 26); }
    }, 2.5, 1.2, g, 4.6, 1.85, Z - 0.03, Math.PI);
    const pump = new THREE.Group(); pump.position.set(1.4, 0, zw - 0.05);
    box(pump, 0.62, 1.55, 0.45, std(0xb3261e, 0.35, 0.2), 0, 0.78, 0); box(pump, 0.7, 0.12, 0.5, std(0xe8e2d4, 0.4), 0, 0.06, 0);
    const globe = new THREE.Mesh(new THREE.SphereGeometry(0.24, 20, 14), new THREE.MeshStandardMaterial({ color: 0xf3ead6, emissive: 0xffe2b0, emissiveIntensity: 0.6, roughness: 0.3 })); globe.position.set(0, 1.78, 0); pump.add(globe);
    sign((gg, w, h) => { gg.fillStyle = '#f2ead8'; gg.fillRect(0, 0, w, h); gg.fillStyle = '#1d2a44'; gg.font = F(h * 0.22); gg.textAlign = 'center'; gg.textBaseline = 'middle'; gg.fillText('HIGH', w / 2, h * 0.32); gg.fillText('OCTANE', w / 2, h * 0.62); }, 0.46, 0.5, pump, 0, 1.15, -0.23, Math.PI);
    pump.rotation.y = 0; g.add(pump);
    sign((gg, w, h) => {
      gg.fillStyle = '#1d2a44'; gg.beginPath(); gg.arc(w / 2, h / 2, w / 2 - 4, 0, 7); gg.fill(); gg.strokeStyle = '#d9ad1f'; gg.lineWidth = 16; gg.beginPath(); gg.arc(w / 2, h / 2, w / 2 - 22, 0, 7); gg.stroke();
      gg.fillStyle = '#f2ead8'; gg.font = F(h * 0.17); gg.textAlign = 'center'; gg.textBaseline = 'middle'; gg.fillText('BUILT', w / 2, h * 0.38); gg.font = F(h * 0.2); gg.fillText('HERE', w / 2, h * 0.6);
    }, 1.1, 1.1, g, 7.4, 3.5, Z - 0.04, Math.PI);
  }
  // steering wheels hung on the east wall like the shop photo
  const ringG = new THREE.TorusGeometry(0.19, 0.014, 8, 32);
  for (let k = 0; k < 5; k++) { const w2 = new THREE.Mesh(ringG, k % 2 ? std(0x2a2a2a, 0.5) : std(0x6a3a1c, 0.35)); w2.position.set(X - 0.06, 3.1, -9.4 + k * 0.46); w2.rotation.y = Math.PI / 2; W.E.add(w2); }

  /* --- ceiling: navy steel beams and fluorescent tubes --- */
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(2 * X, 2 * Z).rotateX(Math.PI / 2), std(0x3a3d43, 0.9)); ceil.position.y = H; W.C.add(ceil);
  const beamM = std(0x22365c, 0.5, 0.4);
  for (let z = -Z + 2; z < Z; z += 3.6) box(W.C, 2 * X, 0.4, 0.22, beamM, 0, H - 0.25, z);
  const tubeM = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, 2.6, 2.5), toneMapped: false });
  const tubes = [];
  for (const x of [-5, 0, 5]) for (const z of [-8, -2.5, 3, 8.5]) { const f = box(W.C, 1.8, 0.08, 0.22, std(0xdedede, 0.4), x, H - 0.95, z); const t = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.03, 0.12), tubeM); t.position.set(x, H - 1.0, z); W.C.add(t); tubes.push([x, z]); f.castShadow = false; }

  /* --- light --- */
  const hemi = new THREE.HemisphereLight(0xe9eef5, 0x4a463f, 0.85);
  const key = new THREE.DirectionalLight(0xfff8ee, 1.5); key.position.set(3, 18, 4); key.target.position.set(0, 0, 0);
  if (HQ) { key.castShadow = true; key.shadow.mapSize.set(2048, 2048); const sc = key.shadow.camera; sc.left = -7; sc.right = 7; sc.top = 7; sc.bottom = -7; sc.near = 5; sc.far = 40; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03; }
  const pink = new THREE.PointLight(0xff3d82, 16, 16, 1.8); pink.position.set(-X + 1.2, 2.2, 2.5);
  const teal = new THREE.PointLight(0x3fd6d0, 14, 18, 1.8); teal.position.set(X - 1.5, 3.2, -4);
  const warm = new THREE.PointLight(0xffc887, 10, 9, 2); warm.position.set(0.6, 2.6, -Z + 1.6);
  group.add(hemi, key, key.target, pink, teal, warm);

  /* --- reflections: bright tubes overhead, pink door, white walls, grey floor --- */
  let env;
  {
    const es = new THREE.Scene(); es.background = new THREE.Color(0.08, 0.08, 0.085);
    const pl = (w, h, c, x, y, z, rx = 0, ry = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); m.position.set(x, y, z); m.rotation.set(rx, ry, 0); es.add(m); };
    pl(2 * X, 2 * Z, new THREE.Color(0.22, 0.22, 0.21), 0, 0, 0, -Math.PI / 2);
    for (const [w, ry, x, z] of [[2 * X, 0, 0, -Z], [2 * X, Math.PI, 0, Z], [2 * Z, Math.PI / 2, -X, 0], [2 * Z, -Math.PI / 2, X, 0]]) pl(w, H, new THREE.Color(0.55, 0.55, 0.53), x, H / 2, z, 0, ry);
    pl(5.6, 4.2, new THREE.Color(2.2, 0.3, 0.8), -X + 0.05, 2.1, 2.5, 0, Math.PI / 2);
    for (const z of [-7.5, 0, 7.5]) pl(6, 1.5, new THREE.Color(3, 3.2, 3.5), X - 0.05, 4.6, z, 0, -Math.PI / 2);
    for (const [x, z] of tubes) pl(1.7, 0.25, new THREE.Color(9, 9, 8.6), x, H - 1.0, z, Math.PI / 2);
    const pm = new THREE.PMREMGenerator(renderer);
    env = pm.fromScene(es, 0.015, 0.1, 100, { size: HQ ? 256 : 128, position: new THREE.Vector3(0, 1.0, 0) }).texture; pm.dispose();
  }

  // dollhouse: a wall and everything against it hide while the camera is outside it
  function update(T, cam) {
    W.W.visible = cam.x > -X + 0.4; W.E.visible = cam.x < X - 0.4;
    W.N.visible = cam.z > -Z + 0.4; W.S.visible = cam.z < Z - 0.4;
    W.C.visible = cam.y < H - 0.4;
  }
  return { group, env, update, fog: null, exposure: 1.0, envI: 0.9, sun: key };
}
