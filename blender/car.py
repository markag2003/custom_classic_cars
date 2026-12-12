# Custom Classic Cars: generic Blender builder for every build.
#   blender -b -P car.py -- cfg_<name>.json
# Site coordinates: x right, y up, z backwards (front at -z), metres.
import sys, json
exec(open('/home/claude/bl/work/lib.py').read())

CFG = json.load(open(sys.argv[sys.argv.index('--') + 1]))
NAME = CFG.get('out', CFG['name'])
bpy.ops.wm.read_factory_settings(use_empty=True)

PAINT = mat('Paint', srgb(CFG['paint']), metal=CFG.get('metal', 0.4), rough=CFG.get('rough', 0.36), coat=CFG.get('coat', 1.0), coat_r=CFG.get('coat_r', 0.02))
PAINT2 = mat('Paint2', srgb(CFG.get('paint2', CFG['paint'])), metal=CFG.get('metal2', 0.5), rough=CFG.get('rough2', 0.3), coat=1.0, coat_r=0.02)
CHROME = mat('Chrome', (0.9, 0.9, 0.92), metal=1.0, rough=0.06)
SATIN = mat('SatinMetal', (0.55, 0.56, 0.58), metal=1.0, rough=0.28)
GLASS = mat('Glass', (0.02, 0.025, 0.03), metal=0.0, rough=0.0, alpha=0.32)
LEATHER = mat('Leather', srgb(CFG['interior']), rough=0.55)
LEATHER_D = mat('LeatherDark', tuple(c * 0.55 for c in srgb(CFG['interior'])), rough=0.6)
CARPET = mat('Carpet', srgb(CFG.get('carpet', '#2a2019')), rough=0.95)
BLACK = mat('Black', (0.012, 0.012, 0.013), rough=0.55)
RUBBER = mat('Rubber', (0.018, 0.018, 0.019), rough=0.82)
STRIPE = mat('TyreStripe', srgb(CFG.get('tyre_stripe', '#a01218')), rough=0.6)
ROTOR = mat('Rotor', (0.32, 0.32, 0.33), metal=0.9, rough=0.38)
CALIPER = mat('Caliper', srgb(CFG.get('caliper', '#b8121b')), rough=0.3, coat=0.6)
LAMP_R = mat('LampRed', srgb('#7a0508'), rough=0.08, emit=srgb('#ff2014'), emit_s=1.2)
LAMP_C = mat('LampClear', (0.75, 0.76, 0.78), rough=0.05, emit=(1, 1, 1), emit_s=0.25)
LAMP_A = mat('LampAmber', srgb('#a06008'), rough=0.08, emit=srgb('#ff9a20'), emit_s=0.8)
LAMP_W = mat('LampHead', (0.8, 0.82, 0.85), metal=0.3, rough=0.04, emit=srgb('#eef3ff'), emit_s=0.18)
PLATE = mat('Plate', (1, 1, 1), rough=0.45, tex='/home/claude/bl/work/plate.png')
GAUGE = mat('Gauge', srgb('#101114'), rough=0.2, emit=srgb('#f2e9d8'), emit_s=0.15)
WOOD = mat('Wood', srgb('#6a3418'), rough=0.3, coat=0.8)
for m_ in (PAINT, PAINT2): pass

C1 = CFG['model'] == 'c1'
ROADSTER = CFG['body'] != 'coupe'
WRAD = 0.335
WF, WR = CFG['wf'], CFG['wr']

# ---------------------------------------------------------------- profiles
if not C1:
    L = 4.45; Z0, Z1 = -L / 2, L / 2
    hw0 = spline([[Z0, .30], [-2.13, .58], [-1.98, .74], [-1.7, .835], [-1.4, .87], [-0.8, .875], [0.0, .865], [0.6, .875], [1.1, .89], [1.55, .875], [1.9, .82], [2.1, .72], [Z1, .52]])
    flare = spline([[Z0, 0], [0.4, 0], [0.8, .018], [1.15, .045], [1.55, .035], [1.95, .01], [Z1, 0]]) if CFG.get('flare') else (lambda z: 0)
    hw = lambda z: hw0(z) + flare(z)
    belt = spline([[Z0, .50], [-2.05, .62], [-1.75, .73], [-1.45, .80], [-1.1, .78], [-0.6, .745], [0.0, .74], [0.6, .76], [1.1, .82], [1.5, .80], [1.9, .75], [2.15, .70], [Z1, .66]])
    top = spline([[Z0, .50], [-2.08, .61], [-1.8, .70], [-1.4, .755], [-0.9, .80], [-0.5, .835], [-0.3, .80], [0.6, .76], [1.4, .79], [1.9, .77], [2.15, .71], [Z1, .66]])
    sill = spline([[Z0, .44], [-2.1, .40], [-1.9, .30], [-1.7, .22], [-1.2, .2], [1.4, .2], [1.7, .25], [2.0, .40], [Z1, .52]])
    fb = spline([[Z0, 0], [-1.95, .04], [-1.45, .075], [-1.0, .045], [-0.5, .012], [0.2, 0], [0.7, .01], [1.1, .06], [1.55, .04], [2.0, .01], [Z1, 0]])
    if not ROADSTER and CFG.get('crease'):   # taut panels: pointed V-nose, fender peak ridges, flat inward-leaning upper sides, sharp low crease
        hw = spline([[Z0, .06], [-2.17, .22], [-2.08, .43], [-2.0, .59], [-1.93, .70], [-1.82, .80], [-1.6, .865], [-1.4, .88], [-1.0, .885], [0.0, .875], [0.6, .885], [1.1, .9], [1.45, .895], [1.8, .85], [2.0, .78], [2.12, .70], [2.19, .60], [Z1, .46]])
        ycr = spline([[Z0, .50], [-2.1, .52], [-1.9, .575], [-1.6, .625], [-1.2, .645], [0.0, .65], [0.6, .655], [1.1, .67], [1.6, .665], [1.95, .64], [2.15, .61], [Z1, .59]])
        belt = spline([[Z0, .52], [-2.1, .60], [-1.95, .72], [-1.7, .80], [-1.45, .85], [-1.2, .865], [-0.9, .865], [-0.6, .855], [0.0, .84], [0.6, .845], [1.0, .87], [1.3, .885], [1.6, .865], [1.85, .82], [2.05, .74], [2.18, .66], [Z1, .60]])
        xrid = spline([[Z0, .04], [-2.1, .3], [-1.95, .52], [-1.7, .62], [-1.3, .66], [-0.9, .70], [-0.6, .76], [-0.3, .80], [0.6, .81], [0.95, .78], [1.2, .72], [1.5, .70], [1.8, .66], [2.05, .60], [2.18, .50], [Z1, .36]])
        top = spline([[Z0, .5], [-2.1, .57], [-1.9, .65], [-1.6, .72], [-1.3, .77], [-0.9, .81], [-0.6, .84], [-0.45, .855], [-0.3, .85], [0.6, .84], [1.0, .83], [1.4, .81], [1.8, .78], [2.05, .72], [2.18, .645], [Z1, .595]])
        fb = lambda z: 0
        sill = spline([[Z0, .44], [-2.1, .40], [-1.9, .31], [-1.7, .23], [-1.2, .21], [1.4, .21], [1.7, .26], [2.0, .40], [Z1, .50]])
    elif not ROADSTER:   # the split-window keeps its original body; only its windows were reworked
        belt = spline([[Z0, .50], [-2.05, .62], [-1.75, .73], [-1.45, .80], [-1.1, .78], [-0.6, .745], [0.0, .74], [0.6, .76], [1.1, .82], [1.5, .80], [1.9, .75], [2.15, .70], [Z1, .66]])
        top = spline([[Z0, .50], [-2.08, .61], [-1.8, .70], [-1.4, .755], [-0.9, .80], [-0.5, .835], [-0.3, .80], [0.6, .76], [1.4, .79], [1.9, .77], [2.15, .71], [Z1, .66]])
        fb = spline([[Z0, 0], [-1.95, .04], [-1.45, .075], [-1.0, .045], [-0.5, .012], [0.2, 0], [0.7, .01], [1.1, .06], [1.55, .04], [2.0, .01], [Z1, 0]])
    ridge = spline([[Z0, 0], [-1.95, .012], [-1.4, .035], [-0.75, .045], [-0.5, .03], [-0.42, 0], [Z1, 0]]) if not CFG.get('stinger') else spline([[Z0, 0], [-1.95, .01], [-1.6, .03], [-0.75, .055], [-0.45, .03], [-0.38, 0], [Z1, 0]])
    deckridge = spline([[Z0, 0], [1.5, 0], [1.7, .016], [2.05, .02], [Z1, 0]])
    if ROADSTER: dip = spline([[Z0, 0], [-0.47, 0], [-0.36, .44], [0.62, .44], [0.78, 0], [Z1, 0]])
    else: dip = spline([[Z0, 0], [-0.55, 0], [-0.42, .44], [1.05, .44], [1.2, 0], [Z1, 0]])
    CW = 0.69; BX, BW, CROWN, TUCK = 0.64, 0.21, 2.6, 0.09
    COCK = (-0.36, 0.62) if ROADSTER else (-0.42, 1.05)
else:
    # traced from the side profile of the build photos (short front overhang, long tail)
    Z0, Z1 = -2.07, 2.43; L = Z1 - Z0
    hw = spline([[Z0, .40], [-2.04, .62], [-2.0, .75], [-1.95, .85], [-1.85, .895], [-1.5, .905], [0, .9], [1.3, .91], [1.8, .89], [2.1, .83], [2.3, .7], [2.4, .52], [Z1, .36]])
    belt = spline([[Z0, .50], [-2.02, .66], [-1.95, .785], [-1.8, .83], [-1.4, .83], [-0.8, .85], [-0.15, .875], [0.4, .88], [0.9, .895], [1.3, .905], [1.7, .885], [2.0, .82], [2.25, .70], [Z1, .50]])
    top = spline([[Z0, .50], [-2.03, .66], [-1.95, .75], [-1.8, .80], [-1.5, .84], [-1.0, .885], [-0.5, .925], [-0.2, .94], [0.4, .93], [0.9, .925], [1.3, .925], [1.7, .9], [2.0, .84], [2.25, .72], [Z1, .52]])
    sill = spline([[Z0, .44], [-2.0, .36], [-1.88, .31], [-1.72, .25], [-1.55, .205], [-0.5, .195], [1.5, .2], [1.68, .26], [1.85, .30], [2.1, .29], [2.3, .33], [Z1, .44]])
    fb = spline([[Z0, 0], [-2.0, .07], [-1.92, .12], [-1.8, .095], [-1.6, .06], [-1.3, .035], [-0.8, .012], [-0.3, 0], [0.8, 0], [1.1, .012], [1.4, .028], [1.8, .028], [2.15, .012], [Z1, 0]])
    HB = CFG.get('hood_panel', 1.0)
    hb0 = spline([[Z0, 0], [-1.95, 0], [-1.8, .018], [-1.4, .028], [-0.6, .03], [-0.32, .022], [-0.2, 0], [Z1, 0]])   # raised centre hood panel
    hb = lambda z: hb0(z) * HB
    wp = spline([[Z0, .18], [-1.8, .2], [-1.2, .26], [-0.5, .32], [Z1, .32]])
    ridge = lambda z: 0; deckridge = lambda z: 0; flare = lambda z: 0
    dip = spline([[Z0, 0], [-0.18, 0], [-0.08, .40], [0.62, .40], [0.78, 0], [Z1, 0]])
    CW = 0.66; BX, BW, CROWN, TUCK = 0.69, 0.2, 2.4, 0.0
    SH, BT, UW = 0.05, 0.045, 0.42          # shoulder inset, rocker tuck, widest point (fraction down the side)
    COCK = (-0.14, 0.72)

CRZ = (not C1) and (not ROADSTER) and bool(CFG.get('crease'))
BU = 6 if CRZ else 0
A, Bn, Cn = (12 if CRZ else 16), (16 if C1 else 8), 4
WRAPW = 0.35 if C1 else (0.08 if ROADSTER else 0.0)   # windshield wrap (how far its sides sweep back)
HWW = 0.70 if C1 else 0.69
def wrapz(x): return WRAPW * min(1.0, abs(x) / HWW) ** 3
def dip_at(z, x):
    if z < (COCK[0] + COCK[1]) / 2: z = z - wrapz(x)
    return dip(z)
CREASE = A - 1 + BU

def section(z):
    if CRZ:   # top: centre to the fender ridge (slightly concave hood), ridge to crease (flat), crease to sill (tucks under)
        h, xr, yr, yc, ycr_ = hw(z), min(xrid(z), hw(z) - 0.06), belt(z), top(z), min(ycr(z), belt(z) - 0.03)
        pts = []
        for i in range(A):
            s_ = i / (A - 1); x = xr * s_
            y = yc + (yr - yc) * s_ ** 1.7 + ridge(z) * gauss(x, 0, 0.22) * (1 - s_)
            D = dip_at(z, x)
            if D > 0: y -= D * (1 - ss(CW - 0.06, CW, x))
            pts.append((x, y))
        for j in range(1, BU + 1):
            t = j / BU; pts.append((xr + (h - xr) * t ** 0.85, yr - (yr - ycr_) * t))
        yb = min(sill(z), ycr_ - 0.06)
        for j in range(1, Bn + 1):
            u = j / Bn; pts.append((h - 0.085 * u ** 1.5, ycr_ - (ycr_ - yb) * u))
        xs = pts[-1][0]
        for k in range(1, Cn + 1):
            v = k / Cn; pts.append((xs * (1 - v) * 0.999 + 0.001 * (1 - v), yb - 0.006 * math.sin(math.pi * v)))
        return pts
    h = hw(z); yt = top(z); yb0 = belt(z); f = fb(z)
    SHm = SH if C1 else 0.0
    ht = h - SHm
    pts = []
    for i in range(A):
        s = i / (A - 1); x = ht * s
        y = yb0 + (yt - yb0) * (1 - s ** CROWN)
        y += f * gauss(x, BX, BW) * (1 - ss(0.93, 1, s))
        y += ridge(z) * gauss(x, 0, 0.17 if CFG.get('stinger') else 0.22) + deckridge(z) * gauss(x, 0, 0.05)
        if C1: y += hb(z) * (1 - ss(wp(z) - 0.045, wp(z), x))
        D = dip_at(z, x)
        if D > 0: y -= D * (1 - ss(CW - 0.06, CW, x))
        pts.append((x, y))
    yte = pts[-1][1]
    yb = min(sill(z), yte - 0.06)
    for j in range(1, Bn + 1):
        u = j / Bn; y = yte - (yte - yb) * u
        if C1: x = h - SHm * max(0.0, (UW - u) / UW) ** 2 - BT * max(0.0, (u - UW) / (1 - UW)) ** 2.5
        else: x = h * (1 - TUCK * u * u)
        pts.append((x, y))
    xs = pts[-1][0]
    for k in range(1, Cn + 1):
        v = k / Cn; pts.append((xs * (1 - v) * 0.999 + 0.001 * (1 - v), yb - 0.006 * math.sin(math.pi * v)))
    return pts

def surf_side_x(z, y):   # outer surface x at height y (between the top edge and the sill)
    pts = section(z); best = None
    for (x1, y1), (x2, y2) in zip(pts[A - 1:-Cn], pts[A:-Cn + 1]):
        if (y1 - y) * (y2 - y) <= 0 and y1 != y2:
            best = x1 + (x2 - x1) * (y - y1) / (y2 - y1); break
    return best if best is not None else hw(z)

def ring(z):
    half = section(z)
    return [(x, y, z) for x, y in half] + [(-x, y, z) for x, y in reversed(half[1:-1])]

def surf_y(z, x):
    pts = section(z)[:A]
    xs_ = [p[0] for p in pts]; ys_ = [p[1] for p in pts]
    return float(np.interp(abs(x), xs_, ys_))

NZ = 150 if C1 else (150 if CRZ else 118)
zs = [Z0 + (Z1 - Z0) * (0.5 - 0.5 * math.cos(math.pi * i / NZ)) for i in range(NZ + 1)]
rings = [ring(z) for z in zs]
M = len(rings[0])
body = new_obj('Body', grid_mesh('Body', rings, crease_cols=([] if C1 else [CREASE, M - CREASE])), PAINT)
if CRZ:
    bmr = bmesh.new(); bmr.from_mesh(body.data); bmr.verts.ensure_lookup_table()
    cl = bmr.edges.layers.float.get('crease_edge') or bmr.edges.layers.float.new('crease_edge')
    for i in range(len(rings) - 1):
        zm = (zs[i] + zs[i + 1]) / 2; wgt = 0.75 * ss(0.015, 0.05, belt(zm) - top(zm))
        for k in (A - 1, M - (A - 1)):
            e = bmr.edges.get((bmr.verts[i * M + k], bmr.verts[(i + 1) * M + k]))
            if e: e[cl] = wgt
    bmr.to_mesh(body.data); bmr.free()
body.data.materials.append(PAINT2); body.data.materials.append(LEATHER_D); body.data.materials.append(BLACK); body.data.materials.append(CHROME)
subsurf(body, 1); apply_all(body)

def end_z(x, front):
    z = Z0 if front else Z1; step = 0.004
    for _ in range(900):
        if hw(z) * 0.985 >= x: return z
        z += step if front else -step
    return z

for z in (WF, WR):      # arch cutters only reach the outer fenders, never the hood or deck
    for sx in (-1, 1):
        boolean(body, cyl('archcut', (sx * 1.0, WRAD, z), 0.41 if C1 else (0.36 if CRZ else 0.405), 1.0, 'x', verts=56))

def slab(c, s, rot=(0, 0, 0)): return box('gap', c, s, rot)
if not C1:
    for sx in (-1, 1):
        boolean(body, slab((sx * 0.9, 0.55, -0.43), (0.06, 0.76, 0.004)))
        boolean(body, slab((sx * 0.9, 0.55, 0.70 if not ROADSTER else 0.6), (0.06, 0.76, 0.004), rot=(0.14, 0, 0)))
        if CRZ:
            ang = math.atan2(0.3, 1.62)
            boolean(body, slab((sx * 0.35, 0.9, -1.27), (0.004, 0.3, 1.66), rot=(0, -sx * ang, 0)))
        else: boolean(body, slab((sx * 0.53, 0.9, -1.25), (0.004, 0.25, 1.62)))
        for zc in (-1.98, -1.62): boolean(body, slab((sx * 0.57, 0.85, zc), (0.30, 0.25, 0.004)))
        for xc in (0.42, 0.72): boolean(body, slab((sx * xc, 0.85, -1.8), (0.004, 0.25, 0.36)))
    boolean(body, slab((0, 0.95, -0.46), (1.06, 0.3, 0.004)))
    if ROADSTER:   # rear deck lid seam behind the cockpit
        boolean(body, slab((0, 0.95, 0.86), (1.2, 0.3, 0.004)))
    if CFG.get('hood_grilles'):
        for sx in (-1, 1): boolean(body, box('hg', (sx * 0.285, surf_y(-0.86, 0.285) - 0.004, -0.86), (0.22, 0.05, 0.34)))
    if CFG.get('vents') == '63':
        for sx in (-1, 1):
            for y in (0.49, 0.56): boolean(body, box('fv', (sx * 0.9, y, -0.9), (0.08, 0.035, 0.36)))
    if CFG.get('vents') == '65':
        for sx in (-1, 1):
            for k in range(3):
                boolean(body, box('fv', (sx * 0.9, 0.52, -1.0 + k * 0.1), (0.08, 0.2, 0.035), rot=(0.18, 0, 0)))
else:
    for sx in (-1, 1):
        boolean(body, slab((sx * 0.92, 0.55, -0.13), (0.08, 0.64, 0.004)))
        boolean(body, slab((sx * 0.92, 0.55, 0.81), (0.08, 0.64, 0.004), rot=(-0.05, 0, 0)))
    boolean(body, slab((0, 0.95, -0.27), (0.82, 0.3, 0.004)))          # hood rear seam at the cowl
    for sx in (-1, 1): boolean(body, slab((sx * 0.44, 0.92, -1.1), (0.004, 0.3, 1.62)))
    boolean(body, slab((0, 1.0, 1.02), (0.95, 0.3, 0.004)))   # trunk lid
    boolean(body, slab((0, 1.0, 2.05), (0.8, 0.3, 0.004), rot=(0.5, 0, 0)))

# ---------------------------------------------------------------- raycast helpers
from mathutils.bvhtree import BVHTree
def bvh_body():
    bm_ = bmesh.new(); bm_.from_mesh(body.data); t = BVHTree.FromBMesh(bm_); bm_.free(); return t
def to_site(v): return (v.x, v.z, -v.y)
def ray(bv, o_site, d_site):
    loc, nrm, idx, dist = bv.ray_cast(B(*o_site), B(*d_site))
    return (to_site(loc), to_site(nrm)) if loc is not None else (None, None)
def side_x(bv, sx, y, z, fallback):
    p, _ = ray(bv, (sx * 1.6, y, z), (-sx, 0, 0))
    return p[0] if (p and abs(p[0]) > 0.55) else fallback
def front_z(bv, x, y):
    p, _ = ray(bv, (x, y, -3.5), (0, 0, 1)); return p[2] if p else None
def rear_z(bv, x, y):
    p, _ = ray(bv, (x, y, 3.5), (0, 0, -1)); return p[2] if p else None
def top_y(bv, x, z):
    p, _ = ray(bv, (x, 3.0, z), (0, -1, 0)); return p[1] if p else None
def mark(test, idx):
    for p in body.data.polygons:
        c = p.center
        if test(c.x, c.z, -c.y, p): p.material_index = idx

c1_parts = []
if C1:
    bv = bvh_body()
    # --- grille mouth: oval pocket in the nose
    GY, GA, GB = 0.535, 0.455, 0.112
    zg = front_z(bv, 0, GY)
    gcut = cyl('gcut', (0, GY, zg - 0.25 + 0.115), 1.0, 0.5, 'z', verts=72)
    gcut.scale = (GA, 1, GB); bpy.ops.object.select_all(action='DESELECT'); gcut.select_set(True)
    bpy.context.view_layer.objects.active = gcut; bpy.ops.object.transform_apply(scale=True)
    # --- headlight tunnels (twin lamps per side) and the dark openings below them
    LY, LR = 0.762, 0.081
    lamps = [(sx * x, front_z(bv, sx * x, LY)) for sx in (-1, 1) for x in (0.6, 0.765)]
    under = [(sx, front_z(bv, sx * 0.68, 0.53)) for sx in (-1, 1)]
    boolean(body, gcut, mat_index=3)
    for (lx, lz) in lamps: boolean(body, cyl('lcut', (lx, LY, lz - 0.2 + 0.05), LR, 0.4, 'z', verts=48), mat_index=4)
    for sx, uz in under:
        uc = cyl('ucut', (sx * 0.675, 0.53, uz), 1.0, 0.24, 'z', verts=48); uc.scale = (0.145, 1, 0.07)
        bpy.ops.object.select_all(action='DESELECT'); uc.select_set(True); bpy.context.view_layer.objects.active = uc; bpy.ops.object.transform_apply(scale=True)
        boolean(body, uc, mat_index=3)

    bv = bvh_body()
    # --- side coves: recessed outline groove (reads as the dark stroke), second colour inside
    TIP = 0.52
    def ytop(z): return 0.69 - 0.23 * min(1, max(0, (z + 0.75) / 1.27)) ** 4
    def ybot(z): return 0.37 + 0.09 * min(1, max(0, (z - 0.20) / 0.32)) ** 2.2
    path = [(z, ytop(z)) for z in np.linspace(-1.13, TIP - 0.004, 70)] + [(TIP, 0.46)] + [(z, ybot(z)) for z in np.linspace(TIP - 0.004, -0.91, 60)]
    paths = {}
    for sx in (-1, 1):
        pts = []; xl = sx * 0.88
        for (z, y) in path:
            xl = side_x(bv, sx, y, z, xl); pts.append((xl, y, z))
        paths[sx] = pts
        gt = tube('groove', pts, 0.0062, None, closed=True, res=3)
        bmg = bmesh.new(); bmg.from_mesh(gt.data); bmesh.ops.remove_doubles(bmg, verts=bmg.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bmg, faces=bmg.faces); bmg.to_mesh(gt.data); bmg.free()
        boolean(body, gt, self_=True, mat_index=3)
    segs2d = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    def near_path(z, y, d=0.0085):
        for (a, b) in segs2d:
            az, ay = a; bz, by = b; vz, vy = bz - az, by - ay; L2 = vz * vz + vy * vy or 1e-9
            t = max(0, min(1, ((z - az) * vz + (y - ay) * vy) / L2))
            if (z - az - t * vz) ** 2 + (y - ay - t * vy) ** 2 < d * d: return True
        return False
    mark(lambda x, y, z, p: p.material_index == 0 and abs(p.normal.x) > 0.25 and -1.3 < z <= TIP and ybot(z) < y < ytop(z), 1)
    # three chrome spears stepped along the arch line
    for sx in (-1, 1):
        for yk in (0.44, 0.515, 0.59):
            za = WF + math.sqrt(max(0, 0.41 ** 2 - (yk - WRAD) ** 2)) + 0.24
            sp = []; xl = sx * 0.88
            for z in np.linspace(za, za + 0.21, 7):
                xl = side_x(bv, sx, yk, z, xl); sp.append((xl + sx * 0.003, yk, z))
            c1_parts.append(tube('spear', sp, 0.0068, CHROME))
    # grille surround, teeth and bottom bar
    ring_ = []
    for i in range(72):
        a = 2 * math.pi * i / 72; x = (GA + 0.014) * math.cos(a); y = GY + (GB + 0.014) * math.sin(a)
        zz = front_z(bv, x, y); ring_.append((x, y, (zz if zz else zg) - 0.004))
    c1_parts.append(tube('grillering', ring_, 0.014, CHROME, closed=True))
    NT = CFG.get('teeth', 12); TR = CFG.get('tooth_r', 0.016)
    c1_parts.append(tube('grillebar', [(x, GY - GB * 0.62, zg + 0.05) for x in np.linspace(-GA * 0.86, GA * 0.86, 9)], 0.011, CHROME))
    for k in range(NT):
        x = (-1 + 2 * (k + 0.5) / NT) * GA * 0.84; e = math.sqrt(max(0.05, 1 - (x / GA) ** 2))
        y0, y1 = GY - GB * 0.62 * e, GY + GB * 0.5 * e
        t_ = cyl('tooth', (x, (y0 + y1) / 2, zg + 0.045), TR, y1 - y0, 'y', m=CHROME, verts=16, r2=TR * 0.8); c1_parts.append(t_)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=TR * 0.8, segments=16, ring_count=8, location=B(x, y1, zg + 0.045))
        tip = bpy.context.active_object; tip.data.materials.append(CHROME); c1_parts.append(tip)
    # headlamps: lens + chrome ring in each tunnel
    for (lx, lz) in lamps:
        c1_parts.append(cyl('lens', (lx, LY, lz + 0.03), LR - 0.006, 0.02, 'z', m=LAMP_W, verts=40))
        bpy.ops.mesh.primitive_torus_add(major_radius=LR + 0.002, minor_radius=0.0085, major_segments=48, minor_segments=8, location=B(lx, LY, lz + 0.004))
        t = bpy.context.active_object; t.rotation_euler = (math.pi / 2, 0, 0); bpy.ops.object.transform_apply(rotation=True); t.data.materials.append(CHROME); c1_parts.append(t)
    for sx in (-1, 1):   # chrome bezel enclosing each lamp pair
        xa, xb_ = 0.6, 0.765; rr = LR + 0.015; cap = []
        for i in range(56):
            a = 2 * math.pi * i / 56; cxl = xb_ if math.cos(a) >= 0 else xa
            x = sx * (cxl + rr * math.cos(a)); y = LY + rr * math.sin(a)
            zz = front_z(bv, x, y); cap.append((x, y, (zz if zz else -1.95) - 0.003))
        c1_parts.append(tube('lampbezel', cap, 0.009, CHROME, closed=True))
    # front bumpers wrapping from the fender sides to the grille, lower valance bar, parking lamps, nose badge
    for sx in (-1, 1):
        bpts = []
        for z in (-1.66, -1.76, -1.86):
            bpts.append((side_x(bv, sx, 0.5, z, sx * 0.9) + sx * 0.02, 0.5, z))
        for x in (0.84, 0.76, 0.66, 0.56, 0.47):
            zz = front_z(bv, sx * x, 0.5); bpts.append((sx * x, 0.5, (zz if zz else -2.0) - 0.03))
        c1_parts.append(tube('fbumper', bpts, 0.026, CHROME))
        zz = front_z(bv, sx * 0.5, 0.39)
        c1_parts.append(cyl('park', (sx * 0.5, 0.39, (zz or -2.0) + 0.005), 0.032, 0.03, 'z', m=LAMP_A, verts=24))
    vb = []
    for x in np.linspace(-0.58, 0.58, 13):
        zz = front_z(bv, x, 0.355); vb.append((x, 0.355, (zz or -2.0) - 0.022))
    c1_parts.append(tube('valance', vb, 0.019, CHROME))
    zb = front_z(bv, 0, 0.69)
    if zb:
        nb = cyl('noseb', (0, 0.69, zb + 0.002), 0.034, 0.008, 'z', m=BLACK, verts=32); nb.scale = (1.3, 1, 1); c1_parts.append(nb)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.004, major_segments=40, minor_segments=6, location=B(0, 0.69, zb - 0.002))
        t = bpy.context.active_object; t.rotation_euler = (math.pi / 2, 0, 0); bpy.ops.object.transform_apply(rotation=True); t.data.materials.append(CHROME); c1_parts.append(t)
    # rear: taillamps in the fender tips, wrap-around bumpers
    for sx in (-1, 1):
        zr_ = rear_z(bv, sx * 0.6, 0.64)
        rbp = []
        for z in (2.0, 2.12):
            rbp.append((side_x(bv, sx, 0.44, z, sx * 0.86) + sx * 0.02, 0.44, z))
        for x in (0.74, 0.6, 0.45, 0.3):
            zz = rear_z(bv, sx * x, 0.44); rbp.append((sx * x, 0.44, (zz if zz else 2.4) + 0.03))
        c1_parts.append(tube('rbumper', rbp, 0.025, CHROME))
    REAR_LAMPS = [(sx * 0.6, rear_z(bv, sx * 0.6, 0.64)) for sx in (-1, 1)]
    if CFG.get('washboard'):   # 1958 simulated hood louvres
        for z in np.linspace(-0.74, -0.38, 17):
            rb = []
            for x in np.linspace(-0.2, 0.2, 7):
                yy = top_y(bv, x, z); rb.append((x, (yy or 0.95) + 0.003, z))
            c1_parts.append(tube('wash', rb, 0.0035, SATIN, res=4))

# interior tub: faces inside the cockpit opening get the interior material
for p in body.data.polygons:
    c = p.center; x, y, z = c.x, c.z, -c.y
    if COCK[0] + wrapz(x) - 0.02 < z < COCK[1] + 0.06 and abs(x) < CW - 0.004 and y < belt(z) - 0.025:
        p.material_index = 2
shade_smooth(body, 35)

if CFG.get('mech') and not C1:   # lift-off hood panel for the exploded view (the seams are already cut)
    def is_hood(f):
        c = f.calc_center_median(); zz = -c.y; xl = (0.2 + 0.3 * min(1, max(0, (zz + 2.08) / 1.62))) if CRZ else 0.53
        return abs(c.x) < xl and -2.06 < zz < -0.47 and c.z > 0.5 and f.normal.z > 0.1
    def keep_faces(obj, pred):
        bm_ = bmesh.new(); bm_.from_mesh(obj.data); bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if not pred(f)], context='FACES'); bm_.to_mesh(obj.data); bm_.free()
    HOOD = body.copy(); HOOD.data = body.data.copy(); bpy.context.scene.collection.objects.link(HOOD); HOOD.name = 'X_Hood'
    keep_faces(HOOD, is_hood); keep_faces(body, lambda f: not is_hood(f))
# second-colour skins: stinger stripe (65) or side coves (58), cut exactly to shape
def skin_patch(cutter, keep, name):
    cp = body.copy(); cp.data = body.data.copy(); bpy.context.scene.collection.objects.link(cp)
    cp.modifiers.clear()
    mm = cp.modifiers.new('i', 'BOOLEAN'); mm.object = cutter; mm.operation = 'INTERSECT'; mm.solver = 'EXACT'
    apply_all(cp); bpy.data.objects.remove(cutter, do_unlink=True)
    bm2 = bmesh.new(); bm2.from_mesh(cp.data)
    bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if not keep(f)], context='FACES')
    for v in bm2.verts: v.co += v.normal * 0.0014
    bm2.to_mesh(cp.data); bm2.free()
    cp.data.materials.clear(); cp.data.materials.append(PAINT2); cp.name = name
    shade_smooth(cp, 35)
    return cp
if CFG.get('stinger'):
    cut = box('sc', (0, 1.0, -1.15), (0.27, 0.6, 1.6))
    skin_patch(cut, lambda f: f.normal.z > 0.55 and f.material_index == 0, 'Stripe')
# ---------------------------------------------------------------- vent / grille inserts
parts = [box('dummy', (0, 0.3, 0), (0.01, 0.01, 0.01), m=BLACK)]; HOODINS = []
for sx in (-1, 1):
    if CFG.get('vents') == '63':
        for y in (0.49, 0.56):
            parts.append(box('fvs', (sx * (hw(-0.9) - 0.006), y, -0.9), (0.012, 0.008, 0.34), m=CHROME, bevel=0.003))
            for k in range(3): parts.append(box('fvs2', (sx * (hw(-0.9) - 0.01), y, -1.02 + k * 0.12), (0.01, 0.03, 0.006), m=SATIN))
    if CFG.get('hood_grilles'):
        HGY = surf_y(-0.86, 0.285) - 0.004
        tgt = HOODINS if CFG.get('mech') else parts
        for k in range(14): tgt.append(box('hgs', (sx * 0.285, HGY - 0.018, -1.02 + k * 0.024), (0.21, 0.01, 0.008), m=SATIN))
        for k in range(9): tgt.append(box('hgs2', (sx * (0.18 + k * 0.026), HGY - 0.012, -0.86), (0.006, 0.01, 0.33), m=SATIN))
join(parts, 'VentInserts')

wells = []
for z in (WF, WR):
    for sx in (-1, 1):
        w = cyl('well', (sx * 0.66, 0.35, z), 0.39, 0.4, 'x', m=BLACK, verts=48)
        bmw = bmesh.new(); bmw.from_mesh(w.data)
        bmesh.ops.delete(bmw, geom=[f for f in bmw.faces if len(f.verts) > 4], context='FACES_ONLY'); bmw.to_mesh(w.data); bmw.free()
        wells.append(w)
if not CFG.get('mech'): wells.append(box('chassis', (0, 0.22, -0.1), (1.2, 0.1, 3.0), m=BLACK))
FLOOR = box('floor', (0, 0.265, (COCK[0] + COCK[1]) / 2), (1.35, 0.02, COCK[1] - COCK[0] + 0.1), m=CARPET)
if not CFG.get('mech'): wells.append(FLOOR)
join(wells, 'Underbody')

# ---------------------------------------------------------------- greenhouse (coupe) or windscreen (roadsters)
def boundary_trim(src, name, r):
    bm2 = bmesh.new(); bm2.from_mesh(src.data)
    edges = [e for e in bm2.edges if e.is_boundary]
    tm = bpy.data.meshes.new(name); tb = bmesh.new(); vmap = {}
    for e in edges:
        vv = []
        for v in e.verts:
            if v.index not in vmap: vmap[v.index] = tb.verts.new(v.co)
            vv.append(vmap[v.index])
        tb.edges.new(vv)
    tb.to_mesh(tm); tb.free(); bm2.free()
    o = new_obj(name, tm)
    o.modifiers.new('skin', 'SKIN')
    for v in o.data.skin_vertices[0].data: v.radius = (r, r)
    dec = o.modifiers.new('dec', 'DECIMATE'); dec.ratio = 0.35
    apply_all(o); o.data.materials.append(CHROME); shade_smooth(o, 60)
    return o

def rounded(poly, r, n=6):
    """Round the corners of a 2D polygon (list of (a, b)); r may be a list per corner."""
    out = []; N = len(poly)
    for i in range(N):
        p0, p1, p2 = np.array(poly[i - 1]), np.array(poly[i]), np.array(poly[(i + 1) % N])
        rr = r[i] if isinstance(r, (list, tuple)) else r
        d0 = p0 - p1; d2 = p2 - p1; l0, l2 = np.linalg.norm(d0), np.linalg.norm(d2)
        if rr <= 0 or l0 < 1e-6 or l2 < 1e-6: out.append(tuple(p1)); continue
        rr = min(rr, l0 * 0.45, l2 * 0.45)
        a = p1 + d0 / l0 * rr; c = p1 + d2 / l2 * rr
        for t in np.linspace(0, 1, n):
            q = (1 - t) ** 2 * a + 2 * (1 - t) * t * p1 + t * t * c; out.append(tuple(q))
    return out

def prism(name, poly, axis, a0, a1):
    """Extrude a 2D outline: axis 'x' -> poly in (z, y); axis 'y' -> poly in (x, z)."""
    bm_ = bmesh.new()
    P3 = (lambda p, a: B(a, p[1], p[0])) if axis == 'x' else (lambda p, a: B(p[0], a, p[1]))
    v0 = [bm_.verts.new(P3(p, a0)) for p in poly]; v1 = [bm_.verts.new(P3(p, a1)) for p in poly]
    bm_.faces.new(v0); bm_.faces.new(list(reversed(v1)))
    n = len(poly)
    for i in range(n): bm_.faces.new((v0[i], v0[(i + 1) % n], v1[(i + 1) % n], v1[i]))
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    me = bpy.data.meshes.new(name); bm_.to_mesh(me); bm_.free(); return new_obj(name, me)

def wing_window(sx, base_pts):
    """C2 roadster vent window: framed glass behind the windshield post, rear edge vertical."""
    f0, f1, r1, r0 = base_pts
    gm = bpy.data.meshes.new('vent'); bm_ = bmesh.new()
    vs = [bm_.verts.new(B(*p)) for p in (f0, f1, r1, r0)]; bm_.faces.new(vs)
    bmesh.ops.subdivide_edges(bm_, edges=bm_.edges[:], cuts=3, use_grid_fill=True)
    bm_.to_mesh(gm); bm_.free()
    g = new_obj('VentGlass', gm, GLASS)
    cs = [f0, f1, r1, r0]; dense = []
    for k in range(4):
        a_, b_ = Vector(cs[k]), Vector(cs[(k + 1) % 4])
        for t in np.linspace(0, 1, 10, endpoint=False): dense.append(tuple(a_.lerp(b_, t)))
    fr = tube('VentFrame', dense, 0.009, CHROME, closed=True, res=1)
    return g, fr

if ROADSTER:
    bv = bvh_body()
    NU, NV = 32, 8
    if C1:   # wraparound screen, sides stand almost upright, no vent wing
        H, RAKE, LEAN, zc = 0.27, 0.17, 0.025, -0.20
    else:
        H, RAKE, LEAN, zc = 0.40, 0.38, None, -0.49
    bases = []
    for i in range(NU + 1):
        u = -1 + 2 * i / NU; x = HWW * u; z = zc + wrapz(x)
        y = top_y(bv, x, z); bases.append((x, (y if y else belt(z)) + 0.008, z))
    ytop_c = max(b[1] for b in bases) + H
    def P(i, v):
        x, yb_, z = bases[i]; u = abs(x) / HWW
        dz = v * (RAKE * (1 - u ** 4) + LEAN * u ** 4) if C1 else v * RAKE * (1 - 0.3 * u ** 3) - WRAPW * u ** 3 * 0.3 * v
        yt_ = ytop_c - (0.025 if C1 else 0.03) * u * u
        return (x * (1 - 0.06 * v), yb_ + (yt_ - yb_) * v, z + dz)
    rw = [[P(i, j / NV) for i in range(NU + 1)] for j in range(NV + 1)]
    glass = new_obj('Glass', grid_mesh('Wind', rw, closed_ring=False, cap=False), GLASS); shade_smooth(glass, 60)
    tube('WindFrameTop', [P(i, 1) for i in range(0, NU + 1, 2)], 0.017 if C1 else 0.019, CHROME)
    for i in (0, NU):
        tube('WindPost', [P(i, 0), P(i, 0.5), P(i, 1.0)], 0.02 if C1 else 0.022, CHROME)
    tube('WindBase', [P(i, 0) for i in range(0, NU + 1, 2)], 0.012, CHROME)
    if not C1:   # vent wings behind each windshield post
        for sx, i in ((-1, 0), (1, NU)):
            pb, pt = P(i, 0.03), P(i, 0.93)
            xb, xt = sx * (abs(pb[0]) + 0.035), sx * (abs(pt[0]) + 0.03)
            zf0, zf1 = pb[2] + 0.04, pt[2] + 0.04; zr_ = zf1 + 0.11
            yb0 = (top_y(bv, xb, zf0) or pb[1]) + 0.006; yb1 = (top_y(bv, xb, zr_) or pb[1]) + 0.006
            print('WING', sx, [tuple(round(c,3) for c in p) for p in [(xb, yb0, zf0), (xt, pt[1], zf1), (xt, pt[1] - 0.01, zr_), (xb, yb1, zr_)]], 'post', [round(c,3) for c in pb], [round(c,3) for c in pt])
            wing_window(sx, [(xb, yb0, zf0), (xt, pt[1], zf1), (xt, pt[1] - 0.01, zr_), (xb, yb1, zr_)])
    if C1 and CFG.get('softtop'):   # convertible top (shown or hidden on the site); built to the listing photos
        CANVAS = mat('Canvas', srgb(CFG['softtop']), rough=0.88)
        hu = [-1 + 2 * i / NU for i in range(NU + 1)]; hdr = [P(i, 1) for i in range(NU + 1)]
        Hf = lambda u: tuple(float(np.interp(u, hu, [h[k] for h in hdr])) for k in range(3))
        def Rf(u):
            x = 0.70 * u; z = 1.08 + 0.03 * u * u; y = top_y(bv, x, z)
            return (x, (y if y else belt(z)) + 0.008, z)
        H0, R0 = Hf(0), Rf(0)
        yc = spline([[0, H0[1]], [0.25, H0[1] + 0.022], [0.5, H0[1] + 0.005], [0.72, H0[1] - 0.07], [0.9, R0[1] + 0.11], [1.0, R0[1]]])
        def S(u, t):
            h, r = Hf(u), Rf(u)
            lin = h[1] + (r[1] - h[1]) * t
            off = (yc(t) - (H0[1] + (R0[1] - H0[1]) * t)) * (1 - 0.3 * u ** 4)
            bows = 0.006 * (gauss(t, 0.3, 0.025) + gauss(t, 0.58, 0.025))
            x = (h[0] + (r[0] - h[0]) * t) * (1 + 0.035 * math.sin(math.pi * t))
            return (x, lin + off + bows - 0.035 * u ** 8 * math.sin(math.pi * t), h[2] + (r[2] - h[2]) * t)
        NUT, NTT = 28, 30
        grid = [[S(-1 + 2 * i / NUT, j / NTT) for i in range(NUT + 1)] for j in range(NTT + 1)]
        RW = (22, 27, 7, 21)    # rear window: rows j0..j1, columns i0..i1
        bm_ = bmesh.new(); Vv = [[bm_.verts.new(B(*p)) for p in row] for row in grid]
        for j in range(NTT):
            for i in range(NUT):
                if RW[0] <= j < RW[1] and RW[2] <= i < RW[3]: continue
                bm_.faces.new((Vv[j][i], Vv[j][i + 1], Vv[j + 1][i + 1], Vv[j + 1][i]))
        bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
        me_ = bpy.data.meshes.new('SoftTopRoof'); bm_.to_mesh(me_); bm_.free()
        roof_o = new_obj('SoftTop', me_, CANVAS)
        so_ = roof_o.modifiers.new('s', 'SOLIDIFY'); so_.thickness = 0.012; apply_all(roof_o)
        rwg = [[(p[0], p[1] - 0.004, p[2]) for p in row[RW[2]:RW[3] + 1]] for row in grid[RW[0]:RW[1] + 1]]
        tglass = [new_obj('SoftTopGlass', grid_mesh('stg', rwg, closed_ring=False, cap=False), GLASS)]
        tube('SoftTopTrim', [(p[0], p[1] - 0.002, p[2]) for p in (grid[RW[0]][RW[2]:RW[3] + 1] + [r[RW[3]] for r in grid[RW[0]:RW[1] + 1]] + grid[RW[1]][RW[2]:RW[3] + 1][::-1] + [r[RW[2]] for r in grid[RW[0]:RW[1] + 1]][::-1])], 0.006, BLACK, closed=True, res=1)
        E = lambda sx, t: S(sx, t)
        ts = np.linspace(0, 1, 200)
        tq = float(ts[np.argmin([abs(E(1, t)[2] - 0.48) for t in ts])])
        ez = [E(1, t)[2] for t in ts]; ex = [abs(E(1, t)[0]) for t in ts]
        xs_ = lambda z: float(np.interp(z, ez, ex))
        quarters = []
        for sx, i in ((-1, 0), (1, NU)):
            Qt = E(sx, tq); Qb = (0.78, (top_y(bv, sx * xs_(0.78), 0.78) or belt(0.78)) + 0.004)
            e_pts = [E(sx, t) for t in np.linspace(tq, 1, 14)]
            bot = [(z, (top_y(bv, sx * xs_(z), z) or belt(z)) + 0.004) for z in np.linspace(e_pts[-1][2] - 0.01, 0.79, 6)]
            poly = [(Qb[0], Qb[1]), (Qt[2], Qt[1])] + [(p[2], p[1]) for p in e_pts[1:]] + bot
            bq = bmesh.new(); vq = [bq.verts.new(B(sx * xs_(z), y, z)) for z, y in poly]
            bq.faces.new(vq); bmesh.ops.triangulate(bq, faces=bq.faces[:])
            mq = bpy.data.meshes.new('stq'); bq.to_mesh(mq); bq.free()
            qo = new_obj('SoftTopQ', mq, CANVAS); sq = qo.modifiers.new('s', 'SOLIDIFY'); sq.thickness = 0.012; apply_all(qo); quarters.append(qo)
            # roll-up side glass between the windshield post and the quarter panel
            pb = P(i, 0.0); ht = Hf(sx)
            gpoly = [(pb[2] + 0.014, pb[1] + 0.004), (ht[2] + 0.01, ht[1] - 0.014)] + [(E(sx, t)[2], E(sx, t)[1] - 0.012) for t in np.linspace(0.03, tq - 0.01, 10)] \
                    + [(Qt[2] - 0.012, Qt[1] - 0.014), (Qb[0] - 0.012, Qb[1] + 0.002)] + [(z, (top_y(bv, sx * xs_(z), z) or belt(z)) + 0.002) for z in np.linspace(0.74, pb[2] + 0.03, 8)]
            bg_ = bmesh.new(); vg = [bg_.verts.new(B(sx * (xs_(z) - 0.006), y, z)) for z, y in gpoly]
            bg_.faces.new(vg); bmesh.ops.triangulate(bg_, faces=bg_.faces[:])
            mg = bpy.data.meshes.new('stsg'); bg_.to_mesh(mg); bg_.free()
            tglass.append(new_obj('SoftTopGlassS', mg, GLASS))
            tube('SoftTopTrimS', [(sx * (xs_(E(sx, t)[2]) - 0.004), E(sx, t)[1] - 0.008, E(sx, t)[2]) for t in np.linspace(0.0, tq, 10)], 0.006, CHROME, res=1)
        join([roof_o] + quarters, 'SoftTop'); shade_smooth(bpy.data.objects['SoftTop'], 40)
        join(tglass, 'SoftTopGlass')
        trims = [o for o in bpy.context.scene.objects if o.name.startswith('SoftTopTrim')]
        join(trims, 'SoftTopTrim')
else:
    # split-window coupe: painted shell with window openings cut to the outlines in the photos
    GH0, GH1 = -0.47, 2.06
    roof = spline([[GH0, .80], [-0.3, .93], [-0.12, 1.08], [0.05, 1.19], [0.25, 1.245], [0.45, 1.255], [0.7, 1.24], [0.95, 1.2], [1.2, 1.13], [1.45, 1.05], [1.7, .95], [1.9, .86], [GH1, .78]])
    if CRZ: roof = spline([[GH0, .90], [-0.3, 1.02], [-0.12, 1.13], [0.05, 1.21], [0.25, 1.25], [0.45, 1.26], [0.7, 1.245], [0.95, 1.205], [1.2, 1.12], [1.45, 1.01], [1.7, .91], [1.9, .855], [GH1, .80]])
    wr = spline([[GH0, .72], [-0.15, .62], [0.2, .565], [0.6, .56], [1.0, .5], [1.5, .41], [1.85, .33], [GH1, .28]])
    wb = spline([[GH0, .80], [0.2, .785], [0.9, .78], [1.4, .70], [1.8, .60], [GH1, .48]])
    GN_T, GN_S = 14, 12
    def crn(z): return min(0.045, max(0.002, roof(z) - (belt(z) - 0.02)) * 0.25)
    def gsection(z):
        yr, w1, w0, y0 = roof(z), wr(z), wb(z), belt(z) - 0.02
        cr = crn(z)
        pts = [(w1 * i / (GN_T - 1), yr - cr * (i / (GN_T - 1)) ** 2 + (0.016 * gauss(w1 * i / (GN_T - 1), 0, 0.028) if z > 0.75 else 0)) for i in range(GN_T)]
        pts += [(w1 + (w0 - w1) * j / GN_S, yr - cr - (yr - cr - y0) * j / GN_S) for j in range(1, GN_S + 1)]
        return pts
    gz = [GH0 + (GH1 - GH0) * i / 96 for i in range(97)]
    grings = [[(-x, y, z) for x, y in reversed(gsection(z)[1:])] + [(x, y, z) for x, y in gsection(z)] for z in gz]
    gh = new_obj('Greenhouse', grid_mesh('GH', grings, closed_ring=False, cap=False), PAINT)
    subsurf(gh, 1); apply_all(gh)
    src = gh.copy(); src.data = gh.data.copy(); bpy.context.scene.collection.objects.link(src)
    bms_ = bmesh.new(); bms_.from_mesh(src.data); GBV = BVHTree.FromBMesh(bms_); bms_.free()
    sl_ = src.modifiers.new('s', 'SOLIDIFY'); sl_.thickness = 0.003; sl_.offset = 0.0; apply_all(src)
    sol = gh.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.018; sol.offset = -1; apply_all(gh)
    yt = lambda z: roof(z) - crn(z) - 0.02
    ybw = lambda z: belt(z) + 0.012
    zA = next(z for z in np.linspace(GH0, 0.3, 600) if yt(z) - ybw(z) > 0.012)
    # door glass: front edge runs up the A-pillar, top follows the roof, big round top-rear corner
    door = [(z, yt(z)) for z in np.linspace(zA, 0.60, 24)] + [(0.66, yt(0.66)), (0.672, ybw(0.672))] + [(z, ybw(z)) for z in np.linspace(0.62, zA + 0.01, 20)]
    door = rounded(door, [0.0] * 24 + [0.065, 0.025] + [0.0] * 20, 6)
    # quarter window: starts higher than the door glass and tapers to a point at the back
    qb = lambda z: belt(z) + 0.095
    qz0, qz1 = 0.965, 1.41
    qlin = lambda z: yt(qz0) + (qb(qz1) - yt(qz0)) * ((z - qz0) / (qz1 - qz0)) ** 1.25
    quarter = rounded([(qz0, qb(qz0)), (qz0, yt(qz0))] + [(z, min(yt(z), qlin(z))) for z in np.linspace(1.01, 1.36, 8)] + [(qz1, qb(qz1))],
                      [0.03, 0.05] + [0.0] * 8 + [0.03], 6)
    ZH = 0.07
    ws = [(-(wr(z) - 0.022), z) for z in np.linspace(GH0 + 0.03, ZH, 14)] + [(wr(z) - 0.022, z) for z in np.linspace(ZH, GH0 + 0.03, 14)]
    ws = rounded(ws, [0.0] * 13 + [0.05, 0.05] + [0.0] * 13, 6)
    rear = lambda sx: rounded([(sx * 0.03, 0.98), (sx * (wr(0.98) - 0.05), 0.98)] + [(sx * (wr(z) - 0.05), z) for z in np.linspace(1.1, 1.78, 6)] + [(sx * 0.03, 1.8)],
                              [0.04, 0.06] + [0.0] * 5 + [0.08, 0.03], 6)
    def outline3d(poly, kind, sx=1):
        pts = []
        for p in poly:
            if kind == 'Side':
                o_, d_ = (sx * 1.6, p[1], p[0]), (-sx, 0, 0)
            else:
                o_, d_ = (p[0], 3.0, p[1]), (0, -1, 0)
            loc, nrm, _, _ = GBV.ray_cast(B(*o_), B(*d_))
            if loc is None: continue
            q = to_site(loc)
            pts.append((q[0] + (sx * 0.002 if kind == 'Side' else 0), q[1] + (0.002 if kind == 'Top' else 0), q[2]))
        return pts
    cutters = [('Side', door, 1), ('Side', door, -1), ('Side', quarter, 1), ('Side', quarter, -1), ('Top', ws, 1), ('Top', rear(1), 1), ('Top', rear(-1), 1)]
    panes = []
    for kind, poly, sx in cutters:
        mk = lambda: prism('pr', poly, 'x', 0.3, 1.3) if (kind == 'Side' and sx > 0) else (prism('pr', poly, 'x', -1.3, -0.3) if kind == 'Side' else prism('pr', poly, 'y', 0.6, 1.6))
        g = src.copy(); g.data = src.data.copy(); bpy.context.scene.collection.objects.link(g)
        boolean(g, mk(), op='INTERSECT')
        bm_ = bmesh.new(); bm_.from_mesh(g.data)
        dele = []
        for f in bm_.faces:
            c = f.calc_center_median()
            out = Vector((c.x, 0, 0)).normalized() if kind == 'Side' else Vector((0, 0, 1))
            if f.normal.dot(out) < 0.3: dele.append(f)
        bmesh.ops.delete(bm_, geom=dele, context='FACES')
        for v in bm_.verts:
            out = Vector((v.co.x, 0, 0)).normalized() if kind == 'Side' else Vector((0, 0, 1))
            v.co -= out * 0.005
        bm_.to_mesh(g.data); bm_.free()
        g.data.materials.clear(); g.data.materials.append(GLASS); panes.append(g)
        boolean(gh, mk())
        ol = outline3d(poly, kind, sx)
        if len(ol) > 8: tube('WindowTrim', ol, 0.0065, CHROME, closed=True, res=2)
        if poly is ws and len(ol) > 8:   # windshield frame: pillars + header, flush with the surface
            fr_ = [(p[0], p[1] - 0.006, p[2]) for p in ol if p[2] > GH0 + 0.1]
            if len(fr_) > 6: tube('WindowTrimWS', fr_, 0.014, CHROME, res=2)
    bpy.data.objects.remove(src, do_unlink=True)
    shade_smooth(gh, 35)
    glass = join(panes, 'Glass'); shade_smooth(glass, 60)
    # door vent-window divider and the B-pillar vents
    def gx(z, y):   # outer x of the greenhouse side wall at (z, y)
        yr, w1, w0, y0 = roof(z), wr(z), wb(z), belt(z) - 0.02; cr = crn(z)
        t = max(0, min(1, (yr - cr - y) / max(1e-3, yr - cr - y0))); return w1 + (w0 - w1) * t
    zd0 = zA + 0.25; zd1 = zd0 + 0.31     # vent-window divider leans back like the A-pillar
    for sx in (-1, 1):
        tube('VentDiv', [(sx * (gx(zd0, ybw(zd0)) + 0.003), ybw(zd0), zd0), (sx * (gx(zd1, yt(zd1)) + 0.003), yt(zd1) - 0.004, zd1)], 0.0065, CHROME)
        # two upright vents on the pillar behind the door glass
        for yc in (0.12, 0.25):
            zc_ = 0.80 + (0.012 if yc > 0.2 else 0.0); y_ = belt(zc_) + yc
            xw = gx(zc_, y_)
            vb = box('bvent', (sx * (xw + 0.002), y_, zc_), (0.012, 0.11, 0.05), m=BLACK, bevel=0.014, segs=3)
            vb.data.transform(Matrix.Rotation(math.radians(8), 4, 'X'))   # mesh data is centred on the object origin
            ring_v = [(sx * (xw + 0.005), y_ + 0.059 * math.sin(a), zc_ + 0.029 * math.cos(a) - 0.008 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
            tube('bventTrim', ring_v, 0.0035, CHROME, closed=True, res=1)

# ---------------------------------------------------------------- wheels
exec(open('/home/claude/bl/work/wheels.py').read())
def wheel(sx, z):
    parts = build_wheel(CFG.get('wheel', 'fork5'), WRAD, (0.22 if C1 else 0.27), CFG.get('rim', 0.225 if C1 else 0.262),
                        stripe_mat=STRIPE if (CFG.get('tyre_stripe') or CFG.get('whitewall')) else None, whitewall=CFG.get('whitewall', False))
    w = join(parts, 'Wheel')
    if sx < 0: w.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
    w.data.transform(Matrix.Translation(B(sx * CFG['track'], WRAD, z)))
    return w
for z in (WF, WR):
    for sx in (-1, 1): wheel(sx, z)

# ---------------------------------------------------------------- interior
inter = []
if C1: CY, BY, BH, SZ = 0.34, 0.60, 0.48, 0.40
elif ROADSTER: CY, BY, BH, SZ = 0.33, 0.52, 0.42, 0.2
else: CY, BY, BH, SZ = 0.33, 0.52, 0.42, 0.42
for sx in (-0.34, 0.34):
    c = box('cush', (sx, CY, SZ), (0.46, 0.12, 0.5), m=LEATHER, bevel=0.04, segs=3)
    bk = box('back', (sx, BY, SZ + 0.28), (0.46, BH, 0.12), m=LEATHER, bevel=0.04, segs=3)
    piv = B(sx, BY, SZ + 0.28)
    bk.data.transform(Matrix.Translation(-piv)); bk.data.transform(Matrix.Rotation(math.radians(-16), 4, 'X')); bk.data.transform(Matrix.Translation(piv))
    inter += [c, bk]
    for s2 in (-1, 1):
        bo = box('bol', (sx + s2 * 0.21, BY, SZ + 0.26), (0.06, BH - 0.02, 0.14), m=LEATHER_D, bevel=0.025, segs=2)
        bo.data.transform(Matrix.Translation(-piv)); bo.data.transform(Matrix.Rotation(math.radians(-16), 4, 'X')); bo.data.transform(Matrix.Translation(piv))
        inter.append(bo)
    for k in range(4):   # pleats
        inter.append(box('pleat', (sx, CY + 0.062, SZ - 0.18 + k * 0.11), (0.36, 0.012, 0.012), m=LEATHER_D))
DZ = COCK[0] + 0.06
inter.append(box('dash', (0, belt(DZ) - 0.06, DZ), (1.34, 0.16, 0.3), m=LEATHER_D, bevel=0.05, segs=3))
for sx in (-0.34, 0.34):
    inter.append(box('cowl', (sx, belt(DZ) + 0.02, DZ + 0.08), (0.5, 0.06, 0.16), m=LEATHER, bevel=0.03, segs=3))
inter.append(box('gauges', (-0.34, belt(DZ) - 0.05, DZ + 0.155), (0.36, 0.1, 0.01), m=GAUGE))
inter.append(box('console', (0, CY - 0.02, SZ - 0.32), (0.22, 0.2, 0.9), m=LEATHER_D, bevel=0.05, segs=3))
for sx in (-1, 1):
    inter.append(box('doorcard', (sx * (CW - 0.02), belt((COCK[0] + COCK[1]) / 2) - 0.2, (COCK[0] + COCK[1]) / 2), (0.05, 0.3, COCK[1] - COCK[0] - 0.1), m=LEATHER, bevel=0.02))
SWC = (-0.34, 0.86 if not C1 else 0.95, DZ + 0.30)
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.016, major_segments=64, minor_segments=10, location=B(*SWC))
sw = bpy.context.active_object; sw.rotation_euler = (math.radians(90 + 25), 0, 0); bpy.ops.object.transform_apply(rotation=True)
sw.data.materials.append(WOOD if CFG.get('wood_wheel') else LEATHER_D); inter.append(sw)
for a in (0, 120, 240):
    s_ = box('swsp', (0, 0, 0), (0.022, 0.012, 0.17), m=SATIN)
    s_.data.transform(Matrix.Translation(Vector((0, 0.085, 0))))
    s_.data.transform(Matrix.Rotation(math.radians(a + 90), 4, 'Z'))
    s_.data.transform(Matrix.Rotation(math.radians(90 + 25), 4, 'X'))
    s_.data.transform(Matrix.Translation(B(*SWC)))
    inter.append(s_)
if ROADSTER:   # rear bulkhead behind the seats
    inter.append(box('bulk', (0, belt(COCK[1]) - 0.2, COCK[1] + 0.02), (1.3, 0.4, 0.05), m=LEATHER_D, bevel=0.02))
if CFG.get('mech'): inter.append(FLOOR)
join(inter, 'Interior')

# ---------------------------------------------------------------- chrome, lights, plate
ch = []; PIPES = {-1: [], 1: []}
for sx in (-1, 1):
    mz = 0.26 if C1 else (0.02 if ROADSTER else COCK[0] + 0.2); x = sx * (hw(mz) - 0.07); y0 = belt(mz)
    ch.append(cyl('mstem', (x, y0 + 0.05, mz), 0.01, 0.1, 'y', m=CHROME, verts=12))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=B(x + sx * 0.01, y0 + 0.12, mz)); mm = bpy.context.active_object
    mm.scale = (0.75, 1.4, 0.85); bpy.ops.object.transform_apply(scale=True); mm.data.materials.append(CHROME); shade_smooth(mm, 80); ch.append(mm)
    hz = (COCK[1] - 0.15) if not C1 else 0.62
    ch.append(box('handle', (sx * ((surf_side_x(hz, belt(hz) - 0.07) if CRZ else hw(hz)) + 0.004), belt(hz) - 0.07, hz), (0.016, 0.022, 0.15), m=CHROME, bevel=0.006))
    if CFG.get('sidepipes'):
        dst = PIPES[sx] if CFG.get('mech') else ch
        for k in range(6):
            dst.append(cyl('pipe', (sx * (hw(0) + 0.03 + 0.006 * math.sin(k / 5 * math.pi)), 0.15 + k * 0.022, 0.0), 0.012, 1.6, 'z', m=CHROME, verts=12))
        dst.append(box('pipeback', (sx * (hw(0) + 0.012), 0.2, 0.0), (0.03, 0.14, 1.6), m=BLACK))

def lamp(x, y, z, r, m_, face=1):
    ch.append(cyl('lamp', (x, y, z), r, 0.03, 'z', m=m_, verts=32))
    bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.002, minor_radius=r * 0.16, major_segments=40, minor_segments=8, location=B(x, y, z + face * 0.012))
    t = bpy.context.active_object; t.rotation_euler = (math.pi / 2, 0, 0); bpy.ops.object.transform_apply(rotation=True); t.data.materials.append(CHROME); ch.append(t)

if not C1:
    for sx in (-1, 1):
        pts = [(sx * (0.1 + 0.7 * t), 0.4 - 0.015 * t, end_z(0.1 + 0.7 * t, True) - 0.03 + (0.1 if t > 0.92 else 0) * (t - 0.92) * 12) for t in np.linspace(0, 1, 9)]
        ch.append(tube('fblade', pts, 0.022, CHROME))
        pts = [(sx * (0.14 + 0.7 * t), 0.43, end_z(0.14 + 0.7 * t, False) + 0.035 - (0.1 if t > 0.9 else 0) * (t - 0.9) * 12) for t in np.linspace(0, 1, 9)]
        ch.append(tube('rblade', pts, 0.02, CHROME))
        for x in (0.62, 0.36):
            lamp(sx * x, 0.57, end_z(x, False) + 0.01, 0.058, LAMP_C if (x < 0.5 and CFG.get('tail_clear')) else LAMP_R)
        ch.append(cyl('park', (sx * 0.58, 0.33, end_z(0.58, True) + 0.02), 0.035, 0.03, 'z', m=LAMP_A, verts=24))
    zf = end_z(0.3, True)
    ch.append(box('grille', (0, 0.35, zf + 0.16), (1.02, 0.15, 0.3), m=BLACK))
    for k in range(5): ch.append(box('gbar', (0, 0.29 + k * 0.03, zf + 0.03), (0.98, 0.008, 0.02), m=CHROME))
    zr = end_z(0.4, False)
    ch.append(box('tailpanel', (0, 0.36, zr - 0.04), (1.05, 0.18, 0.1), m=BLACK))
    PY, PZ = 0.37, zr + 0.015
else:
    ch += c1_parts
    for (lx, lz) in REAR_LAMPS:
        if lz: lamp(lx, 0.64, lz - 0.008, 0.052, LAMP_R)
    bvr = bvh_body(); zr = rear_z(bvr, 0, 0.5) or Z1
    PY, PZ = 0.52, zr + 0.012
ch.append(box('plateframe', (0, PY, PZ), (0.33, 0.17, 0.01), m=SATIN))
bpy.ops.mesh.primitive_plane_add(size=1, location=B(0, PY, PZ + 0.006))
pl = bpy.context.active_object; pl.scale = (0.305, 0.152, 1); pl.rotation_euler = (math.pi / 2, 0, 0)
bpy.ops.object.transform_apply(rotation=True, scale=True); pl.data.materials.append(PLATE); pl.name = 'Plate'
join(ch, 'Trim')
if CFG.get('mech'):
    for sx in (-1, 1):
        if PIPES[sx]: join(PIPES[sx], 'X_Exh_' + ('L' if sx < 0 else 'R'))
    if not C1:
        if HOODINS: join([HOOD] + HOODINS, 'X_Hood')
    exec(open('/home/claude/bl/work/mech.py').read())

for o in bpy.context.scene.objects:
    if o.type == 'MESH' and o.name not in ('Body', 'Greenhouse', 'Glass', 'Stripe', 'Cove', 'VentGlass') and not o.name.startswith('SoftTop'):
        shade_smooth(o, 50)

print('BUILD OK', NAME, {o.name: len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'})

# ---------------------------------------------------------------- AO bake, save, export
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40
bpy.ops.mesh.primitive_plane_add(size=30); ground = bpy.context.active_object; ground.name = 'BakeGround'
STOPS = [o for o in bpy.context.scene.objects if o.name.startswith('SoftTop')]
for o in STOPS: o.hide_render = True
for name in ('Body', 'Greenhouse', 'Interior', 'Underbody'):   # Stripe/Cove skins sit on the body: baking them would read as fully occluded
    o = bpy.data.objects.get(name)
    if not o: continue
    ca = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT')
    o.data.color_attributes.active_color = ca
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='AO')
    for d in ca.data:
        v = 0.35 + 0.65 * d.color[0]; d.color = (v, v, v, 1)
bpy.data.objects.remove(ground, do_unlink=True)
for o in STOPS: o.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/bl/work/{NAME}.blend')
bpy.ops.export_scene.gltf(filepath=f'/home/claude/bl/work/{NAME}.glb', export_format='GLB', export_apply=True,
                          export_vertex_color='ACTIVE', export_yup=True, export_image_format='AUTO')
print('EXPORT OK', NAME)
