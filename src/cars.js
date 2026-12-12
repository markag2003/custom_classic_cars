// Procedural Corvette models, built from scratch in code (no third-party
// meshes). Front of every car faces -Z, ground is y = 0, units are metres.
// Body = lofted cross-sections; masks (glass, interior, vents, stripes,
// coves) are painted in the shader from object-space position/normal.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

/* ---------- helpers ---------- */
export function curve(keys) {
  const sp = new THREE.SplineCurve(keys.map(([z, v]) => new THREE.Vector2(z, v)));
  const S = sp.getPoints(900);
  return z => {
    if (z <= S[0].x) return S[0].y;
    let lo = 0, hi = S.length - 1;
    if (z >= S[hi].x) return S[hi].y;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (S[m].x < z) lo = m; else hi = m; }
    const a = S[lo], b = S[hi], t = (z - a.x) / ((b.x - a.x) || 1);
    return a.y + (b.y - a.y) * t;
  };
}
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const gauss = (x, c, w) => Math.exp(-(((x - c) / w) ** 2));

/* ---------- body loft ---------- */
// sp: { L, hw, top, belt, sill, fb, bx, bw, crown, tuck, wheels:[{z,R}], dip?, cw?, ridge?, stinger? }
function sectionHalf(sp, z) {
  const A = 22, B = 10, C = 6;
  const hw = sp.hw(z) + (sp.flare ? sp.flare(z) : 0), yt = sp.top(z), yb0 = sp.belt(z), fb = sp.fb ? sp.fb(z) : 0;
  let yb = sp.sill(z);
  for (const w of sp.wheels) { const d = z - w.z; if (Math.abs(d) < w.R) yb = Math.max(yb, w.y + Math.sqrt(w.R * w.R - d * d)); }
  const D = sp.dip ? sp.dip(z) : 0;
  const pts = [], tags = [];
  for (let i = 0; i < A; i++) {
    const s = Math.pow(i / (A - 1), 1.15), x = hw * s;
    let y = yb0 + (yt - yb0) * (1 - Math.pow(s, sp.crown));
    y += fb * gauss(x, sp.bx, sp.bw) * (1 - ss(0.9, 1, s));
    if (sp.ridge) y += sp.ridge(z) * gauss(x, 0, z < 0 ? 0.17 : 0.05);
    if (sp.stinger) y += sp.stinger(z) * (1 - ss(0.11, 0.17, x));
    let inside = 0;
    if (D > 0) { inside = 1 - ss(sp.cw - 0.07, sp.cw, x); y -= D * inside; }
    pts.push([x, y]); tags.push(inside > 0.5 ? 1 : 0);
  }
  if (sp.crease) { pts.push([pts[A - 1][0], pts[A - 1][1]]); tags.push(tags[A - 1]); }
  const yTopEdge = pts[A - 1][1];
  yb = Math.min(yb, yTopEdge - 0.05);
  for (let j = 1; j <= B; j++) {
    const u = j / B, y = yTopEdge - (yTopEdge - yb) * u;
    pts.push([hw * (1 - sp.tuck * u * u), y]); tags.push(0);
  }
  const xs = hw * (1 - sp.tuck);
  for (let k = 1; k <= C; k++) { const v = k / C; pts.push([xs * (1 - v) * (k === 1 ? 0.97 : 1), yb]); tags.push(0); }
  return { pts, tags };
}

function loft(sectionFn, z0, z1, NZ, capBoth = true) {
  const rings = [], tg = [];
  for (let i = 0; i <= NZ; i++) {
    const t = i / NZ, z = z0 + (z1 - z0) * (0.5 - 0.5 * Math.cos(Math.PI * t));
    const { pts, tags } = sectionFn(z);
    const ring = [], rt = [];
    pts.forEach(([x, y], k) => { ring.push([x, y, z]); rt.push(tags[k]); });
    for (let k = pts.length - 2; k >= 1; k--) { ring.push([-pts[k][0], pts[k][1], z]); rt.push(tags[k]); }
    rings.push(ring); tg.push(rt);
  }
  const M = rings[0].length, pos = [], tag = [], idx = [];
  rings.forEach((r, i) => r.forEach((p, k) => { pos.push(...p); tag.push(tg[i][k]); }));
  for (let i = 0; i < NZ; i++) for (let k = 0; k < M; k++) {
    const a = i * M + k, b = i * M + (k + 1) % M, c = (i + 1) * M + k, d = (i + 1) * M + (k + 1) % M;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('aInt', new THREE.Float32BufferAttribute(tag, 1));
  g.setIndex(idx);
  g.computeVertexNormals();
  const geos = [g];
  if (capBoth) for (const [ri, sgn] of [[0, -1], [NZ, 1]]) {
    const r = rings[ri], cx = 0, cy = r.reduce((s, p) => s + p[1], 0) / M, cz = r[0][2];
    const p2 = [cx, cy, cz], ii = [];
    r.forEach(p => p2.push(...p));
    for (let k = 0; k < M; k++) { const a = 1 + k, b = 1 + (k + 1) % M; sgn > 0 ? ii.push(0, a, b) : ii.push(0, b, a); }
    const cg = new THREE.BufferGeometry();
    cg.setAttribute('position', new THREE.Float32BufferAttribute(p2, 3));
    cg.setAttribute('aInt', new THREE.Float32BufferAttribute(new Array(M + 1).fill(0), 1));
    cg.setIndex(ii); cg.computeVertexNormals();
    geos.push(cg);
  }
  return geos;
}

/* ---------- coupe greenhouse (glass tagged in aInt = 2) ---------- */
function greenhouse(gh) {
  const N = 16;
  return z => {
    const yr = gh.roof(z), wr = gh.wr(z), wb = gh.wb(z), y0 = gh.base(z);
    const h = Math.max(0.001, yr - y0), crown = Math.min(0.05, h * 0.3);
    const pts = [], tags = [];
    const glassBand = z > gh.side[0] && z < gh.side[1] && Math.abs(z - gh.bpillar) > 0.04;
    const ws = z < gh.wsEnd, rear = z > gh.rear[0] && z < gh.rear[1];
    for (let i = 0; i < N; i++) {
      const s = i / (N - 1), x = wr * s;
      pts.push([x, yr - crown * s * s + (z > 0.55 ? 0.018 * gauss(x, 0, 0.03) : 0)]);
      let tag = 0;
      if (ws && s < 0.92) tag = -1;
      if (rear && s > 0.15 && s < 0.86) tag = -1;   // split rear window, centre spine at s < 0.09
      tags.push(tag);
    }
    const S = 8;
    for (let j = 1; j <= S; j++) {
      const u = j / S, x = wr + (wb - wr) * u, y = yr - crown - (yr - crown - y0) * u;
      pts.push([x, y]);
      tags.push((glassBand && u > 0.12 && u < 0.86) || (ws && u < 0.86) ? -1 : 0);
    }
    pts.push([wb * 0.5, y0]); tags.push(0);
    return { pts, tags };
  };
}

/* ---------- materials ---------- */
const NOISE = `float h3(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }`;
export function paintMaterial(o) {
  const U = {
    uSec: { value: new THREE.Color(o.sec || o.color) }, uInt: { value: new THREE.Color(o.interior) },
    uStyle: { value: o.style }, uWipe: { value: -9 }, uGlow: { value: 0 }, uGlowCol: { value: new THREE.Color(1, 1, 1) },
  };
  const m = new THREE.MeshPhysicalMaterial({
    color: o.color, metalness: o.metal ?? .5, roughness: o.rough ?? .22, clearcoat: o.clear ?? 1, clearcoatRoughness: o.ccr ?? .03,
    side: THREE.DoubleSide,
  });
  m.userData.U = U;
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float aInt; varying vec3 vLP; varying vec3 vLN; varying float vInt;')
      .replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvLN = objectNormal;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvLP = position; vInt = aInt;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
varying vec3 vLP; varying vec3 vLN; varying float vInt;
uniform vec3 uSec, uInt, uGlowCol; uniform int uStyle; uniform float uWipe, uGlow;
float box(vec2 p, vec2 a, vec2 b){ return step(a.x,p.x)*step(p.x,b.x)*step(a.y,p.y)*step(p.y,b.y); }
// returns: x = secondary paint, y = dark recess, z = grille (silver), w = glass
vec4 masks(vec3 p, vec3 n){
  float side = step(0.55, abs(n.x)), top = step(0.62, n.y);
  float ax = abs(p.x);
  vec4 m = vec4(0.0);
  if (uStyle <= 2) {
    // C2 Sting Ray: door shut lines, hidden-headlamp seams
    float door = (step(abs(p.z + 0.30), 0.004) + step(abs(p.z - 0.52), 0.004)) * box(p.zy, vec2(-1.0, 0.24), vec2(1.0, 0.72));
    m.y += door * side;
    vec2 hl = vec2(ax, p.z);
    float seam = box(hl, vec2(0.40, -1.98), vec2(0.70, -1.62)) * (1.0 - box(hl, vec2(0.405, -1.975), vec2(0.695, -1.625)));
    m.y += seam * top * 0.8;
  }
  if (uStyle == 0 || uStyle == 1) {
    // 1963: two horizontal fender vents + twin hood grilles
    float v = box(p.zy, vec2(-0.86, 0.48), vec2(-0.56, 0.505)) + box(p.zy, vec2(-0.86, 0.53), vec2(-0.56, 0.555));
    m.y += v * side;
    float hg = box(vec2(ax, p.z), vec2(0.17, -1.12), vec2(0.40, -0.70)) * top;
    m.z += hg;
  }
  if (uStyle == 2) {
    // 1965: three vertical fender louvres, hood centre (stinger) stripe
    for (int k = 0; k < 3; k++) {
      float zc = -0.80 + float(k) * 0.085 + (p.y - 0.42) * 0.12;
      m.y += box(p.zy, vec2(zc - 0.016, 0.42), vec2(zc + 0.016, 0.62)) * side;
    }
    m.x += step(ax, 0.135) * step(p.z, -0.36) * step(-1.95, p.z) * step(0.6, n.y) * float(${'${STRIPE}'});
  }
  if (uStyle >= 3) {
    // C1: scalloped side cove in a second colour (1958 adds the hood washboard)
    vec2 q = vec2((p.z + 0.62) / 0.78, (p.y - 0.50) / 0.19);
    float cove = step(length(q), 1.0) * step(-1.08, p.z);
    m.x += cove * step(0.4, abs(n.x));
    float wb = box(vec2(ax, p.z), vec2(0.0, -1.25), vec2(0.30, -0.85)) * step(0.5, fract(p.x * 30.0)) * top * float(uStyle == 3);
    m.z += wb * 0.6;
    float door = step(abs(p.z + 0.22), 0.004) * box(p.zy, vec2(-1.0, 0.30), vec2(1.0, 0.70));
    m.y += door * side;
  }
  return clamp(m, 0.0, 1.0);
}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
vec4 mk = masks(vLP, normalize(vLN));
float isInt = step(0.5, vInt);
float isGlass = step(vInt, -0.5);
diffuseColor.rgb = mix(diffuseColor.rgb, uSec, mk.x);
diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.012), mk.y);
float gr = step(0.5, fract(vLP.z * 55.0));
diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(0.02), vec3(0.55), gr), mk.z);
diffuseColor.rgb = mix(diffuseColor.rgb, uInt, isInt);
if (isGlass > 0.5) discard;`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
roughnessFactor = mix(roughnessFactor, 0.55, isInt); roughnessFactor = mix(roughnessFactor, 0.02, isGlass); roughnessFactor = mix(roughnessFactor, 0.35, mk.z);`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
metalnessFactor = mix(metalnessFactor, 0.0, isInt + isGlass); metalnessFactor = mix(metalnessFactor, 0.9, mk.z);`)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
material.clearcoat *= (1.0 - isInt) * (1.0 - mk.y);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
float gd = abs(vLP.z - uWipe);
totalEmissiveRadiance += uGlowCol * uGlow * (exp(-gd * 40.0) * 1.6 + exp(-gd * 5.0) * 0.12);`)
      .replace('${STRIPE}', o.stripe ? '1.0' : '0.0');
  };
  m.customProgramCacheKey = () => 'paint' + o.style + (o.stripe ? 's' : '');
  return m;
}

/* ---------- wheels ---------- */
function wheel(st, M) {
  const g = new THREE.Group();
  const R = st.r, W = st.w, rim = st.rim;
  // tyre: lathe around Y, then turned so the axle is X
  const prof = [];
  const sidewall = R - rim;
  for (let i = 0; i <= 12; i++) { const a = -Math.PI / 2 + Math.PI * i / 12; prof.push(new THREE.Vector2(R - sidewall * 0.18 + Math.cos(a) * sidewall * 0.18, Math.sin(a) * W / 2)); }
  prof.unshift(new THREE.Vector2(rim, -W / 2 * 0.95)); prof.push(new THREE.Vector2(rim, W / 2 * 0.95));
  const tyre = new THREE.Mesh(new THREE.LatheGeometry(prof, 48), M.rubber);
  tyre.rotation.z = Math.PI / 2; g.add(tyre);
  const face = W / 2 + 0.002;
  if (st.stripe) {
    const r0 = st.white ? rim + sidewall * 0.18 : R - sidewall * 0.45, r1 = st.white ? R - sidewall * 0.28 : r0 + 0.009;
    const ring = new THREE.Mesh(new THREE.RingGeometry(r0, r1, 64), st.stripeMat);
    ring.rotation.y = Math.PI / 2; ring.position.x = face * 0.96; g.add(ring);
  }
  // rim barrel + lip
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(rim, rim, W * 0.9, 40, 1, true), M.chromeDark);
  barrel.rotation.z = Math.PI / 2; g.add(barrel);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(rim - 0.006, 0.011, 8, 48), M.chrome);
  lip.rotation.y = Math.PI / 2; lip.position.x = face - 0.02; g.add(lip);
  // brake rotor + caliper
  const rotor = new THREE.Mesh(new THREE.CylinderGeometry(rim * 0.78, rim * 0.78, 0.025, 32), M.rotor);
  rotor.rotation.z = Math.PI / 2; rotor.position.x = -0.02; g.add(rotor);
  const cal = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.1, 0.16), st.caliperMat);
  cal.position.set(0.02, rim * 0.62, -rim * 0.35); cal.rotation.x = 0.5; g.add(cal);
  const spokesG = new THREE.Group(); spokesG.position.x = face - 0.035; g.add(spokesG);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.055, 0.05, 20), M.chrome);
  hub.rotation.z = Math.PI / 2; spokesG.add(hub);
  const spoke = (len, wd, th, ang, off = 0, mat = M.chrome) => {
    const b = new THREE.Mesh(new THREE.BoxGeometry(th, len, wd), mat);
    const r = 0.045 + len / 2;
    b.position.set(0, Math.cos(ang) * r, Math.sin(ang) * r);
    b.rotation.x = ang + off;
    spokesG.add(b);
  };
  const L = rim - 0.05;
  if (st.type === 'multi') for (let k = 0; k < 10; k++) { const a = k / 10 * Math.PI * 2; spoke(L, 0.016, 0.02, a, 0.07); spoke(L, 0.016, 0.02, a, -0.07); }
  if (st.type === 'five') for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2; spoke(L, 0.03, 0.03, a, 0.09); spoke(L, 0.03, 0.03, a, -0.09); }
  if (st.type === 'wire') {
    for (let k = 0; k < 28; k++) spoke(L, 0.006, 0.006, k / 28 * Math.PI * 2, 0);
    for (let k = 0; k < 3; k++) { const e = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.12, 0.025), M.chrome); e.position.x = 0.03; e.rotation.x = k / 3 * Math.PI * 2; e.geometry.translate(0, 0.06, 0); spokesG.add(e); }
  }
  if (st.type === 'dish') {
    const d = new THREE.Mesh(new THREE.CylinderGeometry(rim * 0.92, rim * 0.96, 0.03, 40), M.chrome);
    d.rotation.z = Math.PI / 2; spokesG.add(d);
    for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI * 2; const s = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.07, 0.03), M.dark); s.position.set(0.016, Math.cos(a) * 0.15, Math.sin(a) * 0.15); s.rotation.x = a; spokesG.add(s); }
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.07, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), M.chrome);
    cap.rotation.z = -Math.PI / 2; cap.position.x = 0.015; spokesG.add(cap);
  }
  return g;
}

/* ---------- small parts ---------- */
function tube(points, r, mat, closed = false) {
  const c = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)), closed);
  return new THREE.Mesh(new THREE.TubeGeometry(c, Math.max(16, points.length * 8), r, 10, closed), mat);
}
function roundLight(r, mat, ring, M) {
  const g = new THREE.Group();
  const lens = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.03, 24), mat); lens.rotation.x = Math.PI / 2; g.add(lens);
  if (ring) { const t = new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.16, 8, 28), M.chrome); g.add(t); }
  return g;
}
// z of the body surface at lateral x, height y (front or rear end), by marching the loft profile
function endZ(sp, x, front) {
  const step = 0.005; let z = front ? -sp.L / 2 : sp.L / 2;
  for (let i = 0; i < 600; i++) { if (sp.hw(z) * 0.98 >= x) return z; z += front ? step : -step; }
  return z;
}

/* ---------- the cars ---------- */
const C2 = {
  L: 4.45,
  hw: curve([[-2.225, .26], [-2.12, .56], [-1.95, .74], [-1.65, .84], [-1.2, .875], [-0.5, .875], [0.4, .87], [1.1, .885], [1.6, .875], [2.0, .81], [2.16, .68], [2.225, .5]]),
  belt: curve([[-2.225, .45], [-2.05, .56], [-1.7, .69], [-1.3, .77], [-0.9, .76], [-0.4, .72], [0.2, .71], [0.8, .74], [1.2, .79], [1.7, .77], [2.1, .72], [2.225, .66]]),
  top: curve([[-2.225, .46], [-2.05, .55], [-1.7, .64], [-1.2, .71], [-0.6, .78], [-0.32, .82], [0.0, .79], [0.8, .77], [1.4, .79], [1.9, .77], [2.15, .71], [2.225, .64]]),
  sill: curve([[-2.225, .47], [-2.1, .42], [-1.9, .3], [-1.6, .21], [1.5, .21], [1.85, .3], [2.08, .44], [2.225, .52]]),
  fb: curve([[-2.225, 0], [-1.85, .05], [-1.3, .085], [-0.8, .03], [-0.3, 0], [0.6, 0], [1.2, .065], [1.7, .035], [2.225, 0]]),
  bx: .62, bw: .17, crown: 3.0, tuck: .1, crease: true,
  ridge: curve([[-2.1, 0], [-1.85, .02], [-1.2, .045], [-0.55, .04], [-0.32, 0], [0.9, 0], [1.4, .018], [2.0, .022], [2.225, 0]]),
  wheels: [{ z: -1.29, y: .335, R: .405 }, { z: 1.2, y: .335, R: .405 }],
  axle: [-1.29, 1.2], track: .725,
};
const C1 = {
  L: 4.48,
  hw: curve([[-2.24, .5], [-2.19, .76], [-2.05, .87], [-1.9, .89], [-1.3, .9], [0, .895], [1.2, .905], [1.9, .86], [2.14, .72], [2.24, .48]]),
  belt: curve([[-2.24, .55], [-1.95, .69], [-1.4, .72], [-0.6, .69], [0.2, .67], [1.0, .71], [1.6, .74], [2.0, .71], [2.24, .6]]),
  top: curve([[-2.24, .56], [-2.0, .66], [-1.6, .72], [-1.0, .76], [-0.45, .80], [0, .72], [1.0, .74], [1.6, .78], [2.0, .75], [2.24, .64]]),
  sill: curve([[-2.24, .56], [-2.1, .5], [-1.95, .36], [-1.75, .27], [-1.5, .25], [1.6, .25], [2.0, .3], [2.24, .4]]),
  fb: curve([[-2.24, .05], [-1.95, .13], [-1.3, .1], [-0.6, .045], [-0.3, .02], [0.6, .02], [1.0, .07], [1.6, .1], [2.1, .06], [2.24, .02]]),
  bx: .64, bw: .2, crown: 2.5, tuck: .22,
  wheels: [{ z: -1.29, y: .335, R: .41 }, { z: 1.3, y: .335, R: .41 }],
  axle: [-1.29, 1.3], track: .72,
};

export const MODELS = {
  'split63': { base: C2, style: 0, body: 'coupe' },
  'roadster63': { base: C2, style: 1, body: 'roadster' },
  'roadster65': { base: C2, style: 2, body: 'roadster' },
  'conv58': { base: C1, style: 3, body: 'roadster58' },
  'conv60': { base: C1, style: 4, body: 'roadster58' },
};

export function buildCar(def) {
  const M = sharedMaterials();
  const sp = Object.assign({}, MODELS[def.model].base);
  const style = MODELS[def.model].style, kind = MODELS[def.model].body;
  {
    sp.dip = kind === 'roadster58'
      ? curve([[-2.24, 0], [-0.5, 0], [-0.36, .3], [0.55, .32], [0.72, 0], [2.24, 0]])
      : curve([[-2.225, 0], [-0.42, 0], [-0.28, .3], [0.56, .32], [0.74, 0], [2.225, 0]]);
    sp.cw = kind === 'roadster58' ? .66 : .67;
  }
  if (def.rearFlare) sp.flare = curve([[-2.225, 0], [0.4, 0], [0.8, .02], [1.2, .055], [1.6, .04], [2.0, .01], [2.225, 0]]);
  if (def.stinger) sp.stinger = curve([[-2.225, 0], [-1.95, 0], [-1.7, .03], [-0.5, .045], [-0.34, .02], [-0.3, 0], [2.225, 0]]);

  const paint = paintMaterial({ color: def.paint, sec: def.sec, interior: def.interior, style, stripe: !!def.stinger, metal: def.metal, rough: def.rough, clear: def.clear, ccr: def.ccr });
  const car = new THREE.Group();
  car.userData.paint = paint;
  const add = (o) => { car.add(o); return o; };
  for (const g of loft(z => sectionHalf(sp, z), -sp.L / 2, sp.L / 2, 170)) add(new THREE.Mesh(g, paint));

  // chassis block so you never see through the car under the body
  const ch = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.34, sp.L - 1.1), M.dark);
  ch.position.y = 0.36; add(ch);
  for (const z of sp.axle) {
    const well = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 1.5, 24, 1, false, 0, Math.PI), M.dark);
    well.rotation.z = Math.PI / 2; well.rotation.x = Math.PI / 2; well.position.set(0, 0.34, z); add(well);
  }

  const intMat = new THREE.MeshStandardMaterial({ color: def.interior, roughness: .6 });
  if (kind === 'coupe') {
    const gh = {
      base: z => sp.belt(z) - 0.03,
      roof: curve([[-0.36, .78], [-0.25, .9], [-0.05, 1.12], [0.12, 1.235], [0.35, 1.255], [0.6, 1.24], [1.0, 1.15], [1.5, 0.98], [1.9, .84], [2.06, .76]]),
      wr: curve([[-0.36, .7], [-0.05, .6], [0.2, .56], [0.6, .55], [1.2, .46], [1.8, .36], [2.06, .3]]),
      wb: curve([[-0.36, .78], [0.3, .77], [1.0, .76], [1.6, .66], [2.06, .5]]),
      side: [-0.2, 0.95], bpillar: 0.55, wsEnd: 0.09, rear: [0.72, 1.48],
    };
    for (const g of loft(greenhouse(gh), -0.36, 2.06, 120, false)) {
      add(new THREE.Mesh(g, paint));
      add(new THREE.Mesh(g, M.glassShell));
    }
    for (const s of [-1, 1]) { const pts = []; for (let i = 0; i <= 12; i++) { const z = -0.3 + 1.3 * i / 12; pts.push([s * gh.wb(z) * 0.995, gh.base(z) + 0.035, z]); } add(tube(pts, 0.008, M.chrome)); }
  }
  const zc = kind === 'roadster58' ? -0.42 : -0.36;
  if (kind !== 'coupe') {
    // windscreen: curved glass with chrome frame
    const wrap = kind === 'roadster58' ? 0.2 : 0.08;
    const H = kind === 'roadster58' ? 0.36 : 0.38, hwW = 0.69, yb = sp.belt(zc) + 0.02;
    const P = (u, v) => [hwW * u * (1 - 0.06 * v), yb + H * v, zc + 0.36 * v + wrap * Math.pow(Math.abs(u), 3) * (1 - 0.3 * v)];
    const gpos = [], gidx = [], NU = 24, NV = 6;
    for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) gpos.push(...P(-1 + 2 * i / NU, j / NV));
    for (let j = 0; j < NV; j++) for (let i = 0; i < NU; i++) { const a = j * (NU + 1) + i, b = a + 1, c = a + NU + 1, d = c + 1; gidx.push(a, c, b, b, c, d); }
    const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(gpos, 3)); gg.setIndex(gidx); gg.computeVertexNormals();
    add(new THREE.Mesh(gg, M.glass));
    const frame = []; for (let i = 0; i <= 20; i++) frame.push(P(-1 + i / 10, 1));
    add(tube(frame, 0.018, M.chrome));
    add(tube([P(-1, 0), P(-1, 0.5), P(-1, 1)], 0.022, M.chrome));
    add(tube([P(1, 0), P(1, 0.5), P(1, 1)], 0.022, M.chrome));
  }
  {
    // cockpit: seats, wheel, dash
    const seatZ = kind === 'roadster58' ? 0.2 : 0.22;
    for (const sx of [-0.33, 0.33]) {
      const cush = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.12, 0.48, 3, 0.05), intMat); cush.position.set(sx, 0.47, seatZ); add(cush);
      const back = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.46, 0.12, 3, 0.05), intMat); back.position.set(sx, 0.68, seatZ + 0.27); back.rotation.x = -0.28; add(back);
    }
    const sw = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.014, 8, 36), M.dark);
    sw.position.set(-0.33, 0.8, zc + 0.3); sw.rotation.x = -0.35; add(sw);
    const dash = new THREE.Mesh(new RoundedBoxGeometry(1.28, 0.14, 0.26, 3, 0.05), intMat); dash.position.set(0, sp.belt(zc) - 0.05, zc + 0.12); add(dash);
    const gauges = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.1, 0.02), M.dark); gauges.position.set(-0.33, sp.belt(zc) - 0.04, zc + 0.255); add(gauges);
    const cons = new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.2, 0.9, 3, 0.05), intMat); cons.position.set(0, 0.5, zc + 0.6); add(cons);
    const carpet = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.02, 1.2), M.carpet); carpet.position.set(0, 0.43, zc + 0.55); add(carpet);
    for (const sx of [-1, 1]) { const door = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.24, 0.85, 2, 0.02), intMat); door.position.set(sx * (sp.cw - 0.03), sp.belt(0.1) - 0.17, 0.12); add(door); }
  }

  // mirrors: both sides, on a stem from the door top
  const mz = kind === 'roadster58' ? -0.3 : -0.16;
  for (const s of [-1, 1]) {
    const x = s * (sp.hw(mz) - 0.06), y0 = sp.belt(mz);
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.012, 0.1, 8), M.chrome); stem.position.set(x, y0 + 0.05, mz); add(stem);
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 10), M.chrome); m.scale.set(0.7, 0.85, 1.4);
    m.position.set(x + s * 0.01, y0 + 0.11, mz); add(m);
  }

  // wheels
  const stripeMat = new THREE.MeshStandardMaterial({ color: def.tyreStripe || '#fff', roughness: .55 });
  const caliperMat = new THREE.MeshStandardMaterial({ color: def.caliper || '#8a8d91', roughness: .4, metalness: .2 });
  for (const z of sp.axle) for (const s of [-1, 1]) {
    const w = wheel({ r: .335, w: kind === 'roadster58' ? .22 : .27, rim: def.rim || .25, type: def.wheel, stripe: !!def.tyreStripe, white: def.whitewall, stripeMat, caliperMat }, M);
    w.position.set(s * sp.track, .335, z);
    if (s < 0) w.rotation.y = Math.PI;
    add(w);
  }

  // door handles
  for (const s of [-1, 1]) {
    const z = kind === 'roadster58' ? 0.35 : 0.42;
    const h = new THREE.Mesh(new RoundedBoxGeometry(0.02, 0.025, 0.16, 2, 0.008), M.chrome);
    h.position.set(s * (sp.hw(z) + 0.004), sp.belt(z) - 0.08, z); add(h);
  }

  // side exhaust (C2 builds)
  if (def.sidepipes) for (const s of [-1, 1]) {
    const x = s * (sp.hw(0) + 0.025);
    for (let k = 0; k < 5; k++) {
      const p = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 1.5, 10), M.chrome);
      p.rotation.x = Math.PI / 2; p.position.set(x + s * Math.sin(k / 4 * Math.PI) * 0.006, 0.17 + k * 0.022, -0.03); add(p);
    }
    const back = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.12, 1.5), M.chromeDark); back.position.set(x - s * 0.02, 0.215, -0.03); add(back);
  }

  // front & rear
  if (sp === C2 || MODELS[def.model].base === C2) {
    // grille opening and bumper blades
    const zf = endZ(sp, 0.3, true);
    const gr = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.13, 0.3), M.dark); gr.position.set(0, 0.36, zf + 0.2); add(gr);
    for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.96, 0.006, 0.02), M.chromeDark); b.position.set(0, 0.315 + k * 0.028, zf + 0.06); add(b); }
    for (const s of [-1, 1]) {
      const pts = []; for (let i = 0; i <= 8; i++) { const x = 0.12 + 0.72 * i / 8; pts.push([s * x, 0.42 - 0.02 * i / 8, endZ(sp, x, true) - 0.035 + (i > 6 ? (i - 6) * 0.06 : 0)]); }
      add(tube(pts, 0.022, M.chrome));
      const lamp = roundLight(0.035, M.lampAmber, true, M); lamp.position.set(s * 0.56, 0.32, endZ(sp, 0.56, true) + 0.01); add(lamp);
      // rear: two round tail lamps per side + blade
      for (const x of [0.33, 0.6]) { const t = roundLight(0.058, x < 0.4 && def.tailInner ? M.lampClear : M.lampRed, true, M); t.position.set(s * x, 0.57, endZ(sp, x, false) + 0.005); add(t); }
      const rp = []; for (let i = 0; i <= 8; i++) { const x = 0.15 + 0.68 * i / 8; rp.push([s * x, 0.44, endZ(sp, x, false) + 0.035 - (i > 6 ? (i - 6) * 0.06 : 0)]); }
      add(tube(rp, 0.02, M.chrome));
    }
    const tailPanel = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.16, 0.05), M.dark); tailPanel.position.set(0, 0.36, endZ(sp, 0.45, false) - 0.01); add(tailPanel);
  } else {
    // 1958: quad headlamps, toothed grille, full bumpers, round tail lamps
    for (const s of [-1, 1]) for (const x of [0.56, 0.75]) {
      const h = roundLight(0.075, M.lampWhite, true, M); h.position.set(s * x, 0.66, endZ(sp, x, true) - 0.01); add(h);
      const pod = new THREE.Mesh(new THREE.CylinderGeometry(0.082, 0.09, 0.1, 24), M.chrome); pod.rotation.x = Math.PI / 2; pod.position.set(s * x, 0.66, endZ(sp, x, true) + 0.05); add(pod);
    }
    const zf = endZ(sp, 0.35, true);
    const gr = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.26, 0.4), M.dark); gr.position.set(0, 0.43, zf + 0.3); add(gr);
    for (let k = 0; k < 9; k++) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.013, 0.15, 10), M.chrome); t.position.set(-0.36 + k * 0.09, 0.43, zf + 0.12); add(t); }
    const fb = []; for (let i = -8; i <= 8; i++) { const x = 0.9 * i / 8; fb.push([x, 0.31, endZ(sp, Math.abs(x), true) - 0.05 + Math.pow(Math.abs(x) / 0.9, 4) * 0.25]); }
    add(tube(fb, 0.03, M.chrome));
    const rb = []; for (let i = -8; i <= 8; i++) { const x = 0.86 * i / 8; rb.push([x, 0.38, endZ(sp, Math.abs(x), false) + 0.05 - Math.pow(Math.abs(x) / 0.86, 4) * 0.25]); }
    add(tube(rb, 0.028, M.chrome));
    for (const s of [-1, 1]) { const t = roundLight(0.06, M.lampRed, true, M); t.position.set(s * 0.62, 0.62, endZ(sp, 0.62, false) - 0.01); add(t); }
  }

  {
    const isC2 = MODELS[def.model].base === C2;
    const pz = isC2 ? endZ(sp, 0.45, false) + 0.02 : endZ(sp, 0.12, false) + 0.02, py = isC2 ? 0.36 : 0.5;
    const plate = new THREE.Mesh(new THREE.PlaneGeometry(0.305, 0.152), plateMaterial());
    plate.position.set(0, py, pz); add(plate);
    const rim = new THREE.Mesh(new THREE.BoxGeometry(0.325, 0.172, 0.01), M.chromeDark); rim.position.set(0, py, pz - 0.006); add(rim);
  }
  car.traverse(o => { if (o.isMesh) o.castShadow = false; });
  car.userData.size = { L: sp.L, W: sp.hw(0) * 2 };
  return car;
}

let _plate = null;
function plateMaterial() {
  if (_plate) return _plate.clone();
  const c = document.createElement('canvas'); c.width = 512; c.height = 256;
  const g = c.getContext('2d');
  g.fillStyle = '#efece4'; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = '#1a1a1c'; g.lineWidth = 10; g.strokeRect(14, 14, 484, 228);
  g.fillStyle = '#121214'; g.textAlign = 'center';
  g.font = '900 86px Archivo, "Arial Black", sans-serif'; try { g.fontStretch = 'expanded'; } catch (e) {}
  g.fillText('CUSTOM', 256, 112);
  g.font = '900 60px Archivo, "Arial Black", sans-serif';
  g.fillText('CLASSIC', 256, 178);
  g.font = '500 24px "JetBrains Mono", monospace'; try { g.fontStretch = 'normal'; } catch (e) {}
  g.fillText('C U S T O M   C L A S S I C   C A R S', 256, 224);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  _plate = new THREE.MeshStandardMaterial({ map: t, roughness: .45, metalness: .1 });
  return _plate.clone();
}

export function sharedMaterials() {
  return {
    chrome: new THREE.MeshStandardMaterial({ color: 0xe8e8ea, metalness: 1, roughness: .07 }),
    chromeDark: new THREE.MeshStandardMaterial({ color: 0x9a9ca0, metalness: 1, roughness: .25 }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x0d0d0e, roughness: .78 }),
    rotor: new THREE.MeshStandardMaterial({ color: 0x4a4b4e, metalness: .8, roughness: .45 }),
    dark: new THREE.MeshStandardMaterial({ color: 0x050506, roughness: .6, side: THREE.DoubleSide }),
    glass: new THREE.MeshPhysicalMaterial({ color: 0x0a0c0e, metalness: 0, roughness: 0, transparent: true, opacity: .4, envMapIntensity: 1.6, side: THREE.DoubleSide, depthWrite: false }),
    lampRed: new THREE.MeshStandardMaterial({ color: 0x5a0404, emissive: 0xff1a10, emissiveIntensity: .9, roughness: .2 }),
    lampAmber: new THREE.MeshStandardMaterial({ color: 0x664000, emissive: 0xff8a1a, emissiveIntensity: .5, roughness: .2 }),
    lampClear: new THREE.MeshStandardMaterial({ color: 0xd8dade, emissive: 0xffffff, emissiveIntensity: .12, roughness: .05, metalness: .2 }),
    carpet: new THREE.MeshStandardMaterial({ color: 0x1b1714, roughness: .95 }),
    glassShell: new THREE.MeshPhysicalMaterial({ color: 0x1a2128, metalness: 0, roughness: 0, transparent: true, opacity: .5, envMapIntensity: 2.6, clearcoat: 1, clearcoatRoughness: 0, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 }),
    lampWhite: new THREE.MeshStandardMaterial({ color: 0xf2f5f8, emissive: 0xeaf1ff, emissiveIntensity: .8, roughness: .05, metalness: 0 }),
  };
}

// Merge every mesh that shares a material into one draw call.
export function mergeCar(car) {
  car.updateMatrixWorld(true);
  const byMat = new Map();
  car.traverse(o => {
    if (!o.isMesh) return;
    let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    g.applyMatrix4(o.matrixWorld);
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'aInt'].includes(k)) g.deleteAttribute(k);
    if (!g.attributes.normal) g.computeVertexNormals();
    if (!byMat.has(o.material)) byMat.set(o.material, []);
    byMat.get(o.material).push(g);
  });
  const out = new THREE.Group();
  out.userData = car.userData;
  for (const [m, gs] of byMat) {
    const hasInt = gs.some(g => g.attributes.aInt);
    if (hasInt) gs.forEach(g => { if (!g.attributes.aInt) g.setAttribute('aInt', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count), 1)); });
    const mesh = new THREE.Mesh(mergeGeometries(gs, false), m);
    mesh.frustumCulled = false;
    out.add(mesh);
  }
  return out;
}
