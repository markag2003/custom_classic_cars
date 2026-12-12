# Custom Classic Cars: generic Blender builder for every build.
#   blender -b -P car.py -- cfg_<name>.json
# Site coordinates: x right, y up, z backwards (front at -z), metres.
import sys, json
exec(open('/home/claude/bl/work/lib.py').read())

CFG = json.load(open(sys.argv[sys.argv.index('--') + 1]))
NAME = CFG['name']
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
LAMP_W = mat('LampHead', (0.85, 0.87, 0.9), rough=0.03, emit=srgb('#eef3ff'), emit_s=0.6)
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
    ridge = spline([[Z0, 0], [-1.95, .012], [-1.4, .035], [-0.75, .045], [-0.5, .03], [-0.42, 0], [Z1, 0]]) if not CFG.get('stinger') else spline([[Z0, 0], [-1.95, .01], [-1.6, .03], [-0.75, .055], [-0.45, .03], [-0.38, 0], [Z1, 0]])
    deckridge = spline([[Z0, 0], [1.5, 0], [1.7, .016], [2.05, .02], [Z1, 0]])
    if ROADSTER: dip = spline([[Z0, 0], [-0.47, 0], [-0.36, .44], [0.62, .44], [0.78, 0], [Z1, 0]])
    else: dip = spline([[Z0, 0], [-0.55, 0], [-0.42, .44], [1.05, .44], [1.2, 0], [Z1, 0]])
    CW = 0.69; BX, BW, CROWN, TUCK = 0.64, 0.21, 2.6, 0.09
    COCK = (-0.36, 0.62) if ROADSTER else (-0.42, 1.05)
else:
    L = 4.48; Z0, Z1 = -L / 2, L / 2
    hw = spline([[Z0, .5], [-2.19, .76], [-2.05, .87], [-1.9, .89], [-1.3, .9], [0, .895], [1.2, .905], [1.9, .86], [2.14, .72], [Z1, .48]])
    belt = spline([[Z0, .55], [-1.95, .69], [-1.4, .72], [-0.6, .69], [0.2, .67], [1.0, .71], [1.6, .74], [2.0, .71], [Z1, .6]])
    top = spline([[Z0, .56], [-2.0, .66], [-1.6, .72], [-1.0, .76], [-0.45, .80], [0, .72], [1.0, .74], [1.6, .78], [2.0, .75], [Z1, .64]])
    sill = spline([[Z0, .56], [-2.1, .5], [-1.95, .36], [-1.75, .27], [-1.5, .25], [1.6, .25], [2.0, .3], [Z1, .4]])
    fb = spline([[Z0, .05], [-1.95, .13], [-1.3, .1], [-0.6, .045], [-0.3, .02], [0.6, .02], [1.0, .07], [1.6, .1], [2.1, .06], [Z1, .02]])
    ridge = lambda z: 0; deckridge = lambda z: 0; flare = lambda z: 0
    dip = spline([[Z0, 0], [-0.43, 0], [-0.32, .42], [0.5, .42], [0.68, 0], [Z1, 0]])
    CW = 0.66; BX, BW, CROWN, TUCK = 0.64, 0.24, 2.5, 0.2
    COCK = (-0.32, 0.5)

A, Bn, Cn = 16, 8, 4
CREASE = A - 1

def section(z):
    h = hw(z); yt = top(z); yb0 = belt(z); f = fb(z); D = dip(z)
    pts = []
    for i in range(A):
        s = i / (A - 1); x = h * s
        y = yb0 + (yt - yb0) * (1 - s ** CROWN)
        y += f * gauss(x, BX, BW) * (1 - ss(0.93, 1, s))
        y += ridge(z) * gauss(x, 0, 0.17 if CFG.get('stinger') else 0.22) + deckridge(z) * gauss(x, 0, 0.05)
        if D > 0: y -= D * (1 - ss(CW - 0.06, CW, x))
        pts.append((x, y))
    yte = pts[-1][1]; yb = min(sill(z), yte - 0.06)
    for j in range(1, Bn + 1):
        u = j / Bn; y = yte - (yte - yb) * u
        pts.append((h * (1 - TUCK * u * u), y))
    xs = pts[-1][0]
    for k in range(1, Cn + 1):
        v = k / Cn; pts.append((xs * (1 - v) * 0.999 + 0.001 * (1 - v), yb - 0.006 * math.sin(math.pi * v)))
    return pts

def ring(z):
    half = section(z)
    return [(x, y, z) for x, y in half] + [(-x, y, z) for x, y in reversed(half[1:-1])]

NZ = 118
zs = [Z0 + (Z1 - Z0) * (0.5 - 0.5 * math.cos(math.pi * i / NZ)) for i in range(NZ + 1)]
rings = [ring(z) for z in zs]
M = len(rings[0])
body = new_obj('Body', grid_mesh('Body', rings, crease_cols=([] if C1 else [CREASE, M - CREASE])), PAINT)
body.data.materials.append(PAINT2); body.data.materials.append(LEATHER_D)
subsurf(body, 1); apply_all(body)

def end_z(x, front):
    z = Z0 if front else Z1; step = 0.004
    for _ in range(900):
        if hw(z) * 0.985 >= x: return z
        z += step if front else -step
    return z

for z in (WF, WR):      # arch cutters only reach the outer fenders, never the hood or deck
    for sx in (-1, 1):
        boolean(body, cyl('archcut', (sx * 1.0, WRAD, z), 0.41 if C1 else 0.405, 1.0, 'x', verts=56))

def slab(c, s, rot=(0, 0, 0)): return box('gap', c, s, rot)
if not C1:
    for sx in (-1, 1):
        boolean(body, slab((sx * 0.9, 0.48, -0.43), (0.06, 0.62, 0.004)))
        boolean(body, slab((sx * 0.9, 0.48, 0.70 if not ROADSTER else 0.6), (0.06, 0.62, 0.004), rot=(0.14, 0, 0)))
        boolean(body, slab((sx * 0.53, 0.9, -1.25), (0.004, 0.25, 1.62)))
        for zc in (-1.98, -1.62): boolean(body, slab((sx * 0.57, 0.85, zc), (0.30, 0.25, 0.004)))
        for xc in (0.42, 0.72): boolean(body, slab((sx * xc, 0.85, -1.8), (0.004, 0.25, 0.36)))
    boolean(body, slab((0, 0.95, -0.46), (1.06, 0.3, 0.004)))
    if ROADSTER:   # rear deck lid seam behind the cockpit
        boolean(body, slab((0, 0.95, 0.86), (1.2, 0.3, 0.004)))
    if CFG.get('hood_grilles'):
        for sx in (-1, 1): boolean(body, box('hg', (sx * 0.285, 0.83, -0.86), (0.22, 0.05, 0.34)))
    if CFG.get('vents') == '63':
        for sx in (-1, 1):
            for y in (0.49, 0.56): boolean(body, box('fv', (sx * 0.9, y, -0.9), (0.08, 0.035, 0.36)))
    if CFG.get('vents') == '65':
        for sx in (-1, 1):
            for k in range(3):
                boolean(body, box('fv', (sx * 0.9, 0.52, -1.0 + k * 0.1), (0.08, 0.2, 0.035), rot=(0.18, 0, 0)))
else:
    for sx in (-1, 1):
        boolean(body, slab((sx * 0.92, 0.5, -0.34), (0.06, 0.5, 0.004)))
        boolean(body, slab((sx * 0.92, 0.5, 0.52), (0.06, 0.5, 0.004)))
    boolean(body, slab((0, 0.9, -0.42), (0.9, 0.3, 0.004)))
    for sx in (-1, 1): boolean(body, slab((sx * 0.46, 0.85, -1.3), (0.004, 0.3, 1.6)))
    boolean(body, slab((0, 0.95, 0.72), (0.95, 0.3, 0.004)))   # trunk

# interior tub: faces inside the cockpit opening get the interior material
for p in body.data.polygons:
    c = p.center; x, y, z = c.x, c.z, -c.y
    if COCK[0] - 0.02 < z < COCK[1] + 0.06 and abs(x) < CW - 0.004 and y < belt(z) - 0.025:
        p.material_index = 2
shade_smooth(body, 35)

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
if C1:   # coves: paint the body's own faces in the second colour (chrome trim covers the edge)
    for p in body.data.polygons:
        c = p.center; z, y = -c.y, c.z
        if abs(p.normal.x) > 0.3 and z > -1.06 and ((z + 0.62) / 0.78) ** 2 + ((y - 0.5) / 0.19) ** 2 <= 1.0 and p.material_index == 0:
            p.material_index = 1
if False:
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1, depth=3.0, location=B(0, 0.5, -0.62))
    cut = bpy.context.active_object; cut.scale = (0.19, 0.78, 1.0); cut.rotation_euler = (0, math.pi / 2, 0)
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    # trim the front of the ellipse just behind the wheel arch
    skin_patch(cut, lambda f: abs(f.normal.x) > 0.3 and -f.calc_center_median().y > -1.06, 'Cove')

# ---------------------------------------------------------------- vent / grille inserts
parts = [box('dummy', (0, 0.3, 0), (0.01, 0.01, 0.01), m=BLACK)]
for sx in (-1, 1):
    if CFG.get('vents') == '63':
        for y in (0.49, 0.56):
            parts.append(box('fvs', (sx * (hw(-0.9) - 0.006), y, -0.9), (0.012, 0.008, 0.34), m=CHROME, bevel=0.003))
            for k in range(3): parts.append(box('fvs2', (sx * (hw(-0.9) - 0.01), y, -1.02 + k * 0.12), (0.01, 0.03, 0.006), m=SATIN))
    if CFG.get('hood_grilles'):
        for k in range(14): parts.append(box('hgs', (sx * 0.285, 0.818, -1.02 + k * 0.024), (0.21, 0.01, 0.008), m=SATIN))
        for k in range(9): parts.append(box('hgs2', (sx * (0.18 + k * 0.026), 0.824, -0.86), (0.006, 0.01, 0.33), m=SATIN))
join(parts, 'VentInserts')

wells = []
for z in (WF, WR):
    for sx in (-1, 1):
        w = cyl('well', (sx * 0.66, 0.35, z), 0.39, 0.4, 'x', m=BLACK, verts=48)
        bmw = bmesh.new(); bmw.from_mesh(w.data)
        bmesh.ops.delete(bmw, geom=[f for f in bmw.faces if len(f.verts) > 4], context='FACES_ONLY'); bmw.to_mesh(w.data); bmw.free()
        wells.append(w)
wells.append(box('chassis', (0, 0.3, -0.1), (1.2, 0.2, 3.0), m=BLACK))
wells.append(box('floor', (0, 0.27, (COCK[0] + COCK[1]) / 2), (1.35, 0.02, COCK[1] - COCK[0] + 0.1), m=CARPET))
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

if ROADSTER:
    zc = COCK[0] - 0.08; H = 0.36 if C1 else 0.38; hwW = 0.70 if C1 else 0.69; yb = belt(zc) + 0.015
    wrap = 0.22 if C1 else 0.08
    P = lambda u, v: (hwW * u * (1 - 0.06 * v), yb + H * v, zc + 0.36 * v + wrap * abs(u) ** 3 * (1 - 0.3 * v))
    NU, NV = 32, 8
    rw = [[P(-1 + 2 * i / NU, j / NV) for i in range(NU + 1)] for j in range(NV + 1)]
    gme = grid_mesh('Wind', rw, closed_ring=False, cap=False)
    glass = new_obj('Glass', gme, GLASS); shade_smooth(glass, 60)
    fr = [P(-1 + 2 * i / 24, 1) for i in range(25)]
    tube('WindFrameTop', fr, 0.016, CHROME)
    for u in (-1, 1):
        tube('WindPost', [P(u, 0), P(u, 0.5), P(u, 1.0)], 0.02, CHROME)
    tube('WindBase', [P(-1 + 2 * i / 24, 0) for i in range(25)], 0.012, CHROME)
else:
    GH0, GH1 = -0.47, 2.06
    roof = spline([[GH0, .80], [-0.3, .93], [-0.12, 1.08], [0.05, 1.19], [0.25, 1.245], [0.45, 1.255], [0.7, 1.24], [0.95, 1.2], [1.2, 1.13], [1.45, 1.05], [1.7, .95], [1.9, .86], [GH1, .78]])
    wr = spline([[GH0, .72], [-0.15, .62], [0.2, .565], [0.6, .56], [1.0, .5], [1.5, .41], [1.85, .33], [GH1, .28]])
    wb = spline([[GH0, .80], [0.2, .785], [0.9, .78], [1.4, .70], [1.8, .60], [GH1, .48]])
    GN_T, GN_S = 12, 7
    def gsection(z):
        yr, w1, w0, y0 = roof(z), wr(z), wb(z), belt(z) - 0.02
        h = max(0.002, yr - y0); cr = min(0.045, h * 0.25)
        pts = [(w1 * i / (GN_T - 1), yr - cr * (i / (GN_T - 1)) ** 2 + (0.016 * gauss(w1 * i / (GN_T - 1), 0, 0.028) if z > 0.75 else 0)) for i in range(GN_T)]
        pts += [(w1 + (w0 - w1) * j / GN_S, yr - cr - (yr - cr - y0) * j / GN_S) for j in range(1, GN_S + 1)]
        return pts
    gz = [GH0 + (GH1 - GH0) * i / 56 for i in range(57)]
    grings = [[(-x, y, z) for x, y in reversed(gsection(z)[1:])] + [(x, y, z) for x, y in gsection(z)] for z in gz]
    GM = len(grings[0])
    me = bpy.data.meshes.new('GH'); bm = bmesh.new()
    V = [[bm.verts.new(B(*p)) for p in r] for r in grings]
    gl = []
    for i in range(len(grings) - 1):
        for k in range(GM - 1):
            f = bm.faces.new((V[i][k], V[i][k + 1], V[i + 1][k + 1], V[i + 1][k]))
            zc_ = (gz[i] + gz[i + 1]) / 2; dc = abs((k + 0.5) - (GM - 1) / 2); g = False
            if zc_ < -0.02 and dc < (GN_T - 1) + GN_S - 1.5: g = True
            if (GN_T - 1) + 0.6 < dc < (GN_T - 1) + GN_S - 1.0:
                if -0.12 < zc_ < 0.66: g = True
                if 0.98 < zc_ < 1.4 and dc < (GN_T - 1) + GN_S - 1.6: g = True
            if 0.8 < zc_ < 1.6 and 0.7 < dc < (GN_T - 1) - 1.2: g = True
            if g: gl.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    gme = bpy.data.meshes.new('GlassM'); gbm = bmesh.new(); vm = {}
    for f in gl:
        vs = []
        for v in f.verts:
            key = tuple(round(c, 6) for c in v.co)
            if key not in vm: vm[key] = gbm.verts.new(v.co)
            vs.append(vm[key])
        try: gbm.faces.new(vs)
        except ValueError: pass
    bmesh.ops.delete(bm, geom=gl, context='FACES')
    bm.to_mesh(me); bm.free(); gbm.to_mesh(gme); gbm.free()
    gh = new_obj('Greenhouse', me, PAINT)
    sol = gh.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.018; sol.offset = -1
    subsurf(gh, 1); apply_all(gh); shade_smooth(gh, 35)
    glass = new_obj('Glass', gme, GLASS); subsurf(glass, 1); apply_all(glass); shade_smooth(glass, 60)
    boundary_trim(glass, 'WindowTrim', 0.006)

# ---------------------------------------------------------------- wheels
WSTYLE = CFG.get('wheel', 'five')
def wheel(sx, z):
    parts = []
    R, Wd, rim = WRAD, (0.22 if C1 else 0.27), CFG.get('rim', 0.245)
    side = R - rim
    bm_ = bmesh.new(); prof = []
    for i in range(17):
        a = -math.pi / 2 + math.pi * i / 16
        prof.append((math.sin(a) * Wd / 2 * 0.98, R - side * 0.22 + math.cos(a) * side * 0.22))
    prof = [(-Wd / 2 * 0.92, rim)] + prof + [(Wd / 2 * 0.92, rim)]
    vs = [bm_.verts.new(B(p[0], p[1], 0)) for p in prof]
    for a, b2 in zip(vs[:-1], vs[1:]): bm_.edges.new((a, b2))
    bmesh.ops.spin(bm_, geom=bm_.verts[:] + bm_.edges[:], cent=B(0, 0, 0), axis=Vector((1, 0, 0)), angle=math.radians(360), steps=72, use_duplicate=False)
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-5)
    tm = bpy.data.meshes.new('tyre'); bm_.to_mesh(tm); bm_.free()
    t = new_obj('tyre', tm, RUBBER); shade_smooth(t, 50); parts.append(t)
    if CFG.get('whitewall'):
        bpy.ops.mesh.primitive_torus_add(major_radius=rim + side * 0.48, minor_radius=side * 0.3, major_segments=72, minor_segments=8, location=B(Wd / 2 * 0.93, 0, 0))
        ww = bpy.context.active_object; ww.scale = (1, 1, 0.12); ww.rotation_euler = (0, math.pi / 2, 0)
        bpy.ops.object.transform_apply(rotation=True, scale=True); ww.data.materials.append(STRIPE); parts.append(ww)
    elif CFG.get('tyre_stripe'):
        bpy.ops.mesh.primitive_torus_add(major_radius=R - side * 0.48, minor_radius=0.0045, major_segments=72, minor_segments=4, location=B(Wd / 2 * 0.97, 0, 0))
        rl = bpy.context.active_object; rl.rotation_euler = (0, math.pi / 2, 0); bpy.ops.object.transform_apply(rotation=True)
        rl.data.materials.append(STRIPE); parts.append(rl)
    b_ = cyl('barrel', (0, 0, 0), rim, Wd * 0.9, 'x', m=SATIN, verts=64)
    bm2 = bmesh.new(); bm2.from_mesh(b_.data)
    bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if len(f.verts) > 4], context='FACES_ONLY'); bm2.to_mesh(b_.data); bm2.free()
    parts.append(b_)
    bpy.ops.mesh.primitive_torus_add(major_radius=rim - 0.004, minor_radius=0.011, major_segments=72, minor_segments=8, location=B(Wd / 2 - 0.012, 0, 0))
    lip = bpy.context.active_object; lip.rotation_euler = (0, math.pi / 2, 0); bpy.ops.object.transform_apply(rotation=True)
    lip.data.materials.append(CHROME); parts.append(lip)
    parts.append(cyl('rotor', (-0.03, 0, 0), 0.178 if rim > 0.22 else 0.15, 0.028, 'x', m=ROTOR, verts=48))
    cal = box('caliper', (0, 0, 0), (0.07, 0.12, 0.2), m=CALIPER, bevel=0.015)
    cal.location = B(0, 0.13 if rim > 0.22 else 0.11, -0.08); cal.rotation_euler = (math.radians(-35), 0, 0)
    bpy.context.view_layer.objects.active = cal; bpy.ops.object.transform_apply(location=True, rotation=True)
    parts.append(cal)
    face = Wd / 2 - 0.045
    def spoke(a, ln, w, th, x=face, r0=0.05, mtl=CHROME, bev=0.006):
        sp = box('spoke', (0, 0, 0), (th, ln, w), m=mtl, bevel=bev, segs=2)
        sp.data.transform(Matrix.Translation(B(x, r0 + ln / 2, 0)))
        sp.data.transform(Matrix.Rotation(a, 4, 'X'))
        parts.append(sp)
    if WSTYLE == 'five':
        for k in range(5):
            for off in (-0.085, 0.085): spoke(k / 5 * 2 * math.pi + off, rim - 0.05, 0.026, 0.028, bev=0.008)
        parts.append(cyl('hubc', (Wd / 2 - 0.03, 0, 0), 0.06, 0.06, 'x', m=CHROME, verts=32))
    elif WSTYLE == 'multi':
        for k in range(10):
            a = k / 10 * 2 * math.pi
            spoke(a, rim * 0.45, 0.022, 0.024, r0=0.05, bev=0.006)
            for off in (-0.07, 0.07): spoke(a + off, rim * 0.5, 0.014, 0.02, r0=rim * 0.42, bev=0.004)
        parts.append(cyl('hubc', (Wd / 2 - 0.03, 0, 0), 0.065, 0.06, 'x', m=CHROME, verts=32))
    elif WSTYLE == 'wire':
        n = 40
        for k in range(n):
            a = k / n * 2 * math.pi
            xo = face - 0.02 if k % 2 else face - 0.07
            sp = cyl('wire', (0, 0, 0), 0.0028, rim - 0.06, 'y', m=CHROME, verts=6)
            sp.data.transform(Matrix.Translation(B(0, 0.065 + (rim - 0.06) / 2, 0)))
            sp.data.transform(Matrix.Rotation(0.05 if k % 2 else -0.05, 4, 'Z'))
            sp.data.transform(Matrix.Translation(B(xo, 0, 0)))
            sp.data.transform(Matrix.Rotation(a, 4, 'X'))
            parts.append(sp)
        parts.append(cyl('hubc', (Wd / 2 - 0.05, 0, 0), 0.07, 0.09, 'x', m=CHROME, verts=32, r2=0.055))
        for k in range(3):   # knock-off ears
            spoke(k / 3 * 2 * math.pi + 0.5, 0.1, 0.03, 0.02, x=Wd / 2 - 0.0, r0=0.02, bev=0.006)
    elif WSTYLE == 'chrome58':
        d = cyl('dish', (face + 0.01, 0, 0), rim - 0.01, 0.02, 'x', m=CHROME, verts=64); parts.append(d)
        for k in range(12): spoke(k / 12 * 2 * math.pi, rim * 0.55, 0.03, 0.012, x=face + 0.025, r0=rim * 0.35, mtl=BLACK, bev=0.004)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=B(face + 0.02, 0, 0)); cap = bpy.context.active_object
        cap.scale = (0.45, 1, 1); bpy.ops.object.transform_apply(scale=True); cap.data.materials.append(CHROME); parts.append(cap)
    w = join(parts, 'Wheel')
    if sx < 0: w.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
    w.data.transform(Matrix.Translation(B(sx * CFG['track'], WRAD, z)))
    return w
for z in (WF, WR):
    for sx in (-1, 1): wheel(sx, z)

# ---------------------------------------------------------------- interior
inter = []
SZ = 0.2 if ROADSTER else 0.42
for sx in (-0.34, 0.34):
    c = box('cush', (sx, 0.36, SZ), (0.46, 0.13, 0.5), m=LEATHER, bevel=0.04, segs=3)
    bk = box('back', (sx, 0.62, SZ + 0.28), (0.46, 0.5, 0.12), m=LEATHER, bevel=0.04, segs=3)
    piv = B(sx, 0.62, SZ + 0.28)
    bk.data.transform(Matrix.Translation(-piv)); bk.data.transform(Matrix.Rotation(math.radians(-16), 4, 'X')); bk.data.transform(Matrix.Translation(piv))
    inter += [c, bk]
    for s2 in (-1, 1):
        bo = box('bol', (sx + s2 * 0.21, 0.62, SZ + 0.26), (0.06, 0.48, 0.14), m=LEATHER_D, bevel=0.025, segs=2)
        bo.data.transform(Matrix.Translation(-piv)); bo.data.transform(Matrix.Rotation(math.radians(-16), 4, 'X')); bo.data.transform(Matrix.Translation(piv))
        inter.append(bo)
    for k in range(4):   # pleats
        inter.append(box('pleat', (sx, 0.43, SZ - 0.18 + k * 0.11), (0.36, 0.012, 0.012), m=LEATHER_D))
DZ = COCK[0] + 0.06
inter.append(box('dash', (0, belt(DZ) - 0.06, DZ), (1.34, 0.16, 0.3), m=LEATHER_D, bevel=0.05, segs=3))
for sx in (-0.34, 0.34):
    inter.append(box('cowl', (sx, belt(DZ) + 0.02, DZ + 0.08), (0.5, 0.06, 0.16), m=LEATHER, bevel=0.03, segs=3))
inter.append(box('gauges', (-0.34, belt(DZ) - 0.05, DZ + 0.155), (0.36, 0.1, 0.01), m=GAUGE))
inter.append(box('console', (0, 0.36, SZ - 0.32), (0.22, 0.26, 0.9), m=LEATHER_D, bevel=0.05, segs=3))
for sx in (-1, 1):
    inter.append(box('doorcard', (sx * (CW - 0.02), 0.5, (COCK[0] + COCK[1]) / 2), (0.05, 0.3, COCK[1] - COCK[0] - 0.1), m=LEATHER, bevel=0.02))
SWC = (-0.34, 0.84 if not C1 else 0.86, DZ + 0.24)
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.016, major_segments=64, minor_segments=10, location=B(*SWC))
sw = bpy.context.active_object; sw.rotation_euler = (math.radians(90 - 25), 0, 0); bpy.ops.object.transform_apply(rotation=True)
sw.data.materials.append(WOOD if CFG.get('wood_wheel') else LEATHER_D); inter.append(sw)
for a in (0, 120, 240):
    s_ = box('swsp', (0, 0, 0), (0.022, 0.012, 0.17), m=SATIN)
    s_.data.transform(Matrix.Translation(Vector((0, 0.085, 0))))
    s_.data.transform(Matrix.Rotation(math.radians(a + 90), 4, 'Z'))
    s_.data.transform(Matrix.Rotation(math.radians(90 - 25), 4, 'X'))
    s_.data.transform(Matrix.Translation(B(*SWC)))
    inter.append(s_)
if ROADSTER:   # rear bulkhead behind the seats
    inter.append(box('bulk', (0, 0.55, COCK[1] + 0.02), (1.3, 0.4, 0.05), m=LEATHER_D, bevel=0.02))
join(inter, 'Interior')

# ---------------------------------------------------------------- chrome, lights, plate
ch = []
for sx in (-1, 1):
    mz = (COCK[0] + 0.2); x = sx * (hw(mz) - 0.07); y0 = belt(mz)
    ch.append(cyl('mstem', (x, y0 + 0.05, mz), 0.01, 0.1, 'y', m=CHROME, verts=12))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=B(x + sx * 0.01, y0 + 0.12, mz)); mm = bpy.context.active_object
    mm.scale = (0.75, 1.4, 0.85); bpy.ops.object.transform_apply(scale=True); mm.data.materials.append(CHROME); shade_smooth(mm, 80); ch.append(mm)
    hz = (COCK[1] - 0.15) if not C1 else 0.38
    ch.append(box('handle', (sx * (hw(hz) + 0.004), belt(hz) - 0.07, hz), (0.016, 0.022, 0.15), m=CHROME, bevel=0.006))
    if CFG.get('sidepipes'):
        for k in range(6):
            ch.append(cyl('pipe', (sx * (hw(0) + 0.03 + 0.006 * math.sin(k / 5 * math.pi)), 0.15 + k * 0.022, 0.0), 0.012, 1.6, 'z', m=CHROME, verts=12))
        ch.append(box('pipeback', (sx * (hw(0) + 0.012), 0.2, 0.0), (0.03, 0.14, 1.6), m=BLACK))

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
    for sx in (-1, 1):
        for x in (0.56, 0.75):
            ez = end_z(x, True)
            ch.append(cyl('pod', (sx * x, 0.66, ez + 0.05), 0.085, 0.1, 'z', m=CHROME, verts=32, r2=0.09))
            lamp(sx * x, 0.66, ez - 0.01, 0.07, LAMP_W, face=-1)
        lamp(sx * 0.62, 0.62, end_z(0.62, False) + 0.0, 0.06, LAMP_R)
        ch.append(cyl('park58', (sx * 0.42, 0.36, end_z(0.42, True) + 0.02), 0.04, 0.03, 'z', m=LAMP_A, verts=24))
    zf = end_z(0.35, True)
    ch.append(box('grille', (0, 0.43, zf + 0.25), (0.92, 0.24, 0.42), m=BLACK, bevel=0.05))
    for k in range(9):
        t_ = cyl('tooth', (-0.36 + k * 0.09, 0.43, zf + 0.06), 0.02, 0.16, 'y', m=CHROME, verts=12, r2=0.013); ch.append(t_)
    fb_ = [(0.9 * i / 8, 0.31, end_z(abs(0.9 * i / 8), True) - 0.05 + (abs(i / 8)) ** 4 * 0.25) for i in range(-8, 9)]
    ch.append(tube('fbumper', fb_, 0.032, CHROME))
    for sx in (-1, 1):
        ch.append(cyl('overrider', (sx * 0.32, 0.4, end_z(0.32, True) - 0.06), 0.025, 0.2, 'y', m=CHROME, verts=16))
    rb_ = [(0.86 * i / 8, 0.38, end_z(abs(0.86 * i / 8), False) + 0.05 - (abs(i / 8)) ** 4 * 0.25) for i in range(-8, 9)]
    ch.append(tube('rbumper', rb_, 0.03, CHROME))
    # chrome trim outlining the coves
    for sx in (-1, 1):
        pts = []
        for i in range(25):
            a = -math.pi / 2 + math.pi * i / 24
            z = -0.62 + 0.78 * math.sin(a) * -1 if False else -0.62 + 0.78 * math.cos(a) * (1 if i < 12 else 1)
        cove = []
        for i in range(33):
            a = math.pi * 0.5 + math.pi * i / 32 * 2
            z = -0.62 + 0.78 * math.cos(a); y = 0.5 + 0.19 * math.sin(a)
            if z < -1.06: z = -1.06
            cove.append((sx * (hw(z) * (1 - TUCK * ((belt(z) - y) / max(0.1, belt(z) - 0.25)) ** 2) + 0.004), y, z))
        ch.append(tube('covetrim', cove, 0.006, CHROME, closed=True))
    zr = end_z(0.12, False)
    PY, PZ = 0.5, zr + 0.01
ch.append(box('plateframe', (0, PY, PZ), (0.33, 0.17, 0.01), m=SATIN))
bpy.ops.mesh.primitive_plane_add(size=1, location=B(0, PY, PZ + 0.006))
pl = bpy.context.active_object; pl.scale = (0.305, 0.152, 1); pl.rotation_euler = (math.pi / 2, 0, 0)
bpy.ops.object.transform_apply(rotation=True, scale=True); pl.data.materials.append(PLATE); pl.name = 'Plate'
join(ch, 'Trim')

for o in bpy.context.scene.objects:
    if o.type == 'MESH' and o.name not in ('Body', 'Greenhouse', 'Glass', 'Stripe', 'Cove'):
        shade_smooth(o, 50)

print('BUILD OK', NAME, {o.name: len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'})

# ---------------------------------------------------------------- AO bake, save, export
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40
bpy.ops.mesh.primitive_plane_add(size=30); ground = bpy.context.active_object; ground.name = 'BakeGround'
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
bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/bl/work/{NAME}.blend')
bpy.ops.export_scene.gltf(filepath=f'/home/claude/bl/work/{NAME}.glb', export_format='GLB', export_apply=True,
                          export_vertex_color='ACTIVE', export_yup=True, export_image_format='AUTO')
print('EXPORT OK', NAME)
