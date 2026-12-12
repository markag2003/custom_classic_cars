# Custom Classic Cars: 1963 Corvette split-window coupe, built in Blender.
# Site coordinates: x right, y up, z backwards (front of car at -z), metres.
# Blender coords: (x, -z, y)  -> glTF export maps back to site coords.
import bpy, bmesh, math, sys, json
from mathutils import Vector, Matrix
import numpy as np

def B(x, y, z): return Vector((x, -z, y))

# ---------------------------------------------------------------- helpers
def spline(keys):
    k = np.array(keys, float)
    zs = np.linspace(k[0, 0], k[-1, 0], 1200)
    # Catmull-Rom through keys, resampled by z
    pts = []
    P = np.vstack([k[0], k, k[-1]])
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, 40, endpoint=False):
            t2, t3 = t * t, t * t * t
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts.append(k[-1]); pts = np.array(pts)
    o = np.argsort(pts[:, 0]); pts = pts[o]
    return lambda z: float(np.interp(z, pts[:, 0], pts[:, 1]))

def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def gauss(x, c, w): return math.exp(-((x - c) / w) ** 2)

def mat(name, color, metal=0.0, rough=0.5, coat=0.0, coat_r=0.03, alpha=1.0, emit=None, emit_s=0.0, tex=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = coat_r
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = emit_s
    if tex:
        img = bpy.data.images.load(tex); tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img
        nt.links.new(tn.outputs['Color'], b.inputs['Base Color'])
    return m

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)

def new_obj(name, me, m=None):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o

def grid_mesh(name, rings, closed_ring=True, crease_cols=(), cap=True):
    """rings: list of lists of site-space points (same length). Quads between rings."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    V = [[bm.verts.new(B(*p)) for p in r] for r in rings]
    M = len(rings[0]); nk = M if closed_ring else M - 1
    for i in range(len(rings) - 1):
        for k in range(nk):
            a, b2, c, d = V[i][k], V[i][(k + 1) % M], V[i + 1][(k + 1) % M], V[i + 1][k]
            try: bm.faces.new((a, b2, c, d))
            except ValueError: pass
    if cap and closed_ring:
        for r in (V[0], V[-1]):
            try: bm.faces.new(r if r is V[-1] else list(reversed(r)))
            except ValueError: pass
    bm.edges.ensure_lookup_table()
    if crease_cols:
        cl = bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
        for i in range(len(rings) - 1):
            for k in crease_cols:
                e = bm.edges.get((V[i][k], V[i + 1][k]))
                if e: e[cl] = 1.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return me

def subsurf(o, lvl=2):
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = lvl; m.render_levels = lvl
    return m

def apply_all(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.ops.object.modifier_apply(modifier=m.name)

def shade_smooth(o, angle=40):
    # smooth shading with sharp edges marked above `angle` (no asset needed)
    import bmesh as _bm
    for p in o.data.polygons: p.use_smooth = True
    b = _bm.new(); b.from_mesh(o.data)
    lim = math.radians(angle)
    for e in b.edges:
        if len(e.link_faces) == 2:
            try:
                if e.calc_face_angle() > lim: e.smooth = False
            except ValueError: pass
        elif len(e.link_faces) != 2: pass
    b.to_mesh(o.data); b.free()

def boolean(o, cutter, op='DIFFERENCE'):
    m = o.modifiers.new('b', 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = 'EXACT'
    apply_all(o); bpy.data.objects.remove(cutter, do_unlink=True)

def box(name, c, s, rot=(0, 0, 0), m=None, bevel=0.0, segs=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=B(*c))
    o = bpy.context.active_object; o.name = name
    o.scale = (s[0], s[2], s[1]); o.rotation_euler = (rot[0], rot[2], rot[1])
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if bevel:
        bm_ = o.modifiers.new('bv', 'BEVEL'); bm_.width = bevel; bm_.segments = segs; apply_all(o)
    if m: o.data.materials.append(m)
    return o

def cyl(name, c, r, depth, axis='x', m=None, verts=32, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=B(*c))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=B(*c))
    o = bpy.context.active_object; o.name = name
    if axis == 'x': o.rotation_euler = (0, math.pi / 2, 0)
    elif axis == 'z': o.rotation_euler = (math.pi / 2, 0, 0)   # site z = blender -y
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    if m: o.data.materials.append(m)
    return o

def tube(name, pts, r, m=None, closed=False, res=8):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY' if len(pts) < 3 else 'NURBS'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): v = B(*p); sp.points[i].co = (v.x, v.y, v.z, 1)
    if len(pts) >= 3: sp.order_u = min(4, len(pts)); sp.use_endpoint_u = True
    sp.use_cyclic_u = closed; cu.use_fill_caps = True; cu.resolution_u = res; cu.bevel_resolution = 2
    o = new_obj(name, cu)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.active_object
    if m: o.data.materials.clear(); o.data.materials.append(m)
    return o

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); objs[0].name = name
    return objs[0]

# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
ENV = json.load(open('/home/claude/bl/work/env.json'))
CFG = json.load(open('/home/claude/bl/work/cfg.json'))

PAINT = mat('Paint', srgb(CFG['paint']), metal=0.4, rough=0.36, coat=1.0, coat_r=0.02)
CHROME = mat('Chrome', (0.9, 0.9, 0.92), metal=1.0, rough=0.06)
SATIN = mat('SatinMetal', (0.55, 0.56, 0.58), metal=1.0, rough=0.28)
GLASS = mat('Glass', (0.02, 0.025, 0.03), metal=0.0, rough=0.0, alpha=0.32)
LEATHER = mat('Leather', srgb(CFG['interior']), rough=0.55)
LEATHER_D = mat('LeatherDark', tuple(c * 0.55 for c in srgb(CFG['interior'])), rough=0.6)
CARPET = mat('Carpet', srgb('#2a2019'), rough=0.95)
BLACK = mat('Black', (0.012, 0.012, 0.013), rough=0.55)
RUBBER = mat('Rubber', (0.018, 0.018, 0.019), rough=0.82)
REDLINE = mat('RedLine', srgb('#a01218'), rough=0.6)
ROTOR = mat('Rotor', (0.32, 0.32, 0.33), metal=0.9, rough=0.38)
CALIPER = mat('Caliper', srgb('#b8121b'), rough=0.3, coat=0.6)
LAMP_R = mat('LampRed', srgb('#7a0508'), rough=0.08, emit=srgb('#ff2014'), emit_s=1.2)
LAMP_C = mat('LampClear', (0.75, 0.76, 0.78), rough=0.05, emit=(1, 1, 1), emit_s=0.25)
LAMP_A = mat('LampAmber', srgb('#a06008'), rough=0.08, emit=srgb('#ff9a20'), emit_s=0.8)
PLATE = mat('Plate', (1, 1, 1), rough=0.45, tex='/home/claude/bl/work/plate.png')
GAUGE = mat('Gauge', srgb('#101114'), rough=0.2, emit=srgb('#f2e9d8'), emit_s=0.15)

# ---------------------------------------------------------------- profiles
L = 4.45; Z0, Z1 = -L / 2, L / 2
WF, WR = CFG['wf'], CFG['wr']          # axle z
WRAD = 0.335
hw = spline([[Z0, .30], [-2.13, .58], [-1.98, .74], [-1.7, .835], [-1.4, .87], [-0.8, .875], [0.0, .865], [0.6, .875], [1.1, .89], [1.55, .875], [1.9, .82], [2.1, .72], [Z1, .52]])
belt = spline([[Z0, .50], [-2.05, .62], [-1.75, .73], [-1.45, .80], [-1.1, .78], [-0.6, .745], [0.0, .74], [0.6, .76], [1.1, .82], [1.5, .80], [1.9, .75], [2.15, .70], [Z1, .66]])
top = spline([[Z0, .50], [-2.08, .61], [-1.8, .70], [-1.4, .755], [-0.9, .80], [-0.5, .835], [-0.3, .80], [0.6, .76], [1.4, .79], [1.9, .77], [2.15, .71], [Z1, .66]])
sill = spline([[Z0, .44], [-2.1, .40], [-1.9, .30], [-1.7, .22], [-1.2, .2], [1.4, .2], [1.7, .25], [2.0, .40], [Z1, .52]])
fb = spline([[Z0, 0], [-1.95, .04], [-1.45, .075], [-1.0, .045], [-0.5, .012], [0.2, 0], [0.7, .01], [1.1, .06], [1.55, .04], [2.0, .01], [Z1, 0]])
ridge = spline([[Z0, 0], [-1.95, .012], [-1.4, .035], [-0.75, .045], [-0.5, .03], [-0.42, 0], [Z1, 0]])
deckridge = spline([[Z0, 0], [1.5, 0], [1.7, .016], [2.05, .02], [Z1, 0]])
dip = spline([[Z0, 0], [-0.55, 0], [-0.42, .44], [1.05, .44], [1.2, 0], [Z1, 0]])
CW = 0.69

A, Bn, Cn = 16, 8, 4      # points: top, side, bottom (half section)
CREASE = A - 1

def section(z):
    h = hw(z); yt = top(z); yb0 = belt(z); f = fb(z); D = dip(z)
    pts = []
    for i in range(A):
        s = i / (A - 1); x = h * s
        y = yb0 + (yt - yb0) * (1 - s ** 2.6)
        y += f * gauss(x, 0.63, 0.16) * (1 - ss(0.93, 1, s))
        y += ridge(z) * gauss(x, 0, 0.17) + deckridge(z) * gauss(x, 0, 0.05)
        if D > 0: y -= D * (1 - ss(CW - 0.06, CW, x))
        pts.append((x, y))
    yte = pts[-1][1]; yb = min(sill(z), yte - 0.06)
    for j in range(1, Bn + 1):
        u = j / Bn; y = yte - (yte - yb) * u
        pts.append((h * (1 - 0.09 * u * u), y))
    xs = pts[-1][0]
    for k in range(1, Cn + 1):
        v = k / Cn; pts.append((xs * (1 - v) * 0.999 + 0.001 * (1 - v), yb - 0.006 * math.sin(math.pi * v)))
    return pts

def ring(z, sec):
    half = sec(z)
    r = [(x, y, z) for x, y in half]
    r += [(-x, y, z) for x, y in reversed(half[1:-1])]
    return r

NZ = 118
zs = [Z0 + (Z1 - Z0) * (0.5 - 0.5 * math.cos(math.pi * i / NZ)) for i in range(NZ + 1)]
rings = [ring(z, section) for z in zs]
M = len(rings[0])
cre = [CREASE, M - CREASE]
body = new_obj('Body', grid_mesh('Body', rings, crease_cols=cre), PAINT)
subsurf(body, 1); apply_all(body)

# wheel arches: crisp cuts
for z in (WF, WR):
    for sx in (-1, 1):
        boolean(body, cyl('archcut', (sx * 1.0, WRAD, z), 0.405, 1.0, 'x', verts=56))

# panel gaps (2 cm deep, 4 mm wide)
def gap_slab(c, s, rot=(0, 0, 0)):
    return box('gap', c, s, rot)
for sx in (-1, 1):
    # door front & rear shut lines
    boolean(body, gap_slab((sx * 0.9, 0.48, -0.43), (0.06, 0.62, 0.004)))
    boolean(body, gap_slab((sx * 0.9, 0.48, 0.70), (0.06, 0.62, 0.004), rot=(0.14, 0, 0)))
    # hood side seams
    boolean(body, gap_slab((sx * 0.53, 0.9, -1.25), (0.004, 0.25, 1.62)))
    # hidden headlamp doors
    for zc, sz in ((-1.98, 0.004), (-1.62, 0.004)):
        boolean(body, gap_slab((sx * 0.57, 0.85, zc), (0.30, 0.25, sz)))
    for xc in (0.42, 0.72):
        boolean(body, gap_slab((sx * xc, 0.85, -1.8), (0.004, 0.25, 0.36)))
# hood rear seam at cowl and nose
boolean(body, gap_slab((0, 0.95, -0.46), (1.06, 0.3, 0.004)))
# hood grille recesses (1963)
for sx in (-1, 1):
    boolean(body, box('hg', (sx * 0.285, CFG['hoodY'], -0.86), (0.22, 0.05, 0.34)))
# fender vents (1963: two horizontal)
for sx in (-1, 1):
    for y in (0.49, 0.56):
        boolean(body, box('fv', (sx * 0.9, y, -0.9), (0.08, 0.035, 0.36)))
shade_smooth(body, 35)

# chrome inserts in vents / grilles
parts = []
for sx in (-1, 1):
    for y in (0.49, 0.56):
        parts.append(box('fvs', (sx * (hw(-0.9) - 0.006), y, -0.9), (0.012, 0.008, 0.34), m=CHROME, bevel=0.003))
        for k in range(3):
            parts.append(box('fvs2', (sx * (hw(-0.9) - 0.01), y, -1.02 + k * 0.12), (0.01, 0.03, 0.006), m=SATIN))
    for k in range(14):
        parts.append(box('hgs', (sx * 0.285, CFG['hoodY'] - 0.012, -1.02 + k * 0.024), (0.21, 0.01, 0.008), m=SATIN))
    for k in range(9):
        parts.append(box('hgs2', (sx * (0.18 + k * 0.026), CFG['hoodY'] - 0.006, -0.86), (0.006, 0.01, 0.33), m=SATIN))
join(parts, 'VentInserts')

# wheel wells (dark liners) and chassis
wells = []
for z in (WF, WR):
    for sx in (-1, 1):
        w = cyl('well', (sx * 0.66, 0.35, z), 0.39, 0.4, 'x', m=BLACK, verts=48)
        bmw = bmesh.new(); bmw.from_mesh(w.data)
        bmesh.ops.delete(bmw, geom=[f for f in bmw.faces if len(f.verts) > 4], context='FACES_ONLY')
        bmw.to_mesh(w.data); bmw.free()
        wells.append(w)
wells.append(box('chassis', (0, 0.3, -0.1), (1.2, 0.2, 3.0), m=BLACK))
wells.append(box('floor', (0, 0.27, 0.3), (1.35, 0.02, 1.55), m=CARPET))
join(wells, 'Underbody')

# ---------------------------------------------------------------- greenhouse
GH0, GH1 = -0.47, 2.06
roof = spline([[GH0, .80], [-0.3, .93], [-0.12, 1.08], [0.05, 1.19], [0.25, 1.245], [0.45, 1.255], [0.7, 1.24], [0.95, 1.2], [1.2, 1.13], [1.45, 1.05], [1.7, .95], [1.9, .86], [GH1, .78]])
wr = spline([[GH0, .72], [-0.15, .62], [0.2, .565], [0.6, .56], [1.0, .5], [1.5, .41], [1.85, .33], [GH1, .28]])
wb = spline([[GH0, .80], [0.2, .785], [0.9, .78], [1.4, .70], [1.8, .60], [GH1, .48]])
gbase = lambda z: belt(z) - 0.02

GN_T, GN_S = 12, 7
def gsection(z):
    yr, w1, w0, y0 = roof(z), wr(z), wb(z), gbase(z)
    h = max(0.002, yr - y0); cr = min(0.045, h * 0.25)
    pts = []
    for i in range(GN_T):
        s = i / (GN_T - 1); x = w1 * s
        y = yr - cr * s * s + (0.016 * gauss(x, 0, 0.028) if z > 0.75 else 0)
        pts.append((x, y))
    for j in range(1, GN_S + 1):
        u = j / GN_S; pts.append((w1 + (w0 - w1) * u, yr - cr - (yr - cr - y0) * u))
    return pts

gz = [GH0 + (GH1 - GH0) * i / 56 for i in range(57)]
grings = []
for z in gz:
    half = gsection(z)
    grings.append([(-x, y, z) for x, y in reversed(half[1:])] + [(x, y, z) for x, y in half])
GM = len(grings[0])
# classify faces: glass or body
me = bpy.data.meshes.new('GH'); bm = bmesh.new()
V = [[bm.verts.new(B(*p)) for p in r] for r in grings]
gl_faces = []
for i in range(len(grings) - 1):
    for k in range(GM - 1):
        f = bm.faces.new((V[i][k], V[i][k + 1], V[i + 1][k + 1], V[i + 1][k]))
        zc = (gz[i] + gz[i + 1]) / 2
        kk = min(k, GM - 2 - k)       # index from the side, mirrored
        side_idx = (GM - 1) // 2
        on_top = abs(k - side_idx) <= (GN_T - 1) - 0.5 and abs((k + 0.5) - (GM - 1) / 2) < GN_T - 1
        # distance from centre column in "top" units
        dc = abs((k + 0.5) - (GM - 1) / 2)
        glass = False
        if zc < -0.02 and dc < (GN_T - 1) + GN_S - 1.5: glass = True                 # windscreen wraps to the A-pillar
        if dc > (GN_T - 1) + 0.6 and dc < (GN_T - 1) + GN_S - 1.0:                    # side band
            if -0.12 < zc < 0.66: glass = True                                         # door glass
            if 0.98 < zc < 1.4 and dc < (GN_T - 1) + GN_S - 1.6: glass = True          # quarter glass
        if 0.8 < zc < 1.6 and 0.7 < dc < (GN_T - 1) - 1.2: glass = True                # split rear window (spine at centre)
        if zc < -0.02 and dc > (GN_T - 1) + GN_S - 2.5 and zc > -0.3: glass = glass   # keep
        if glass: gl_faces.append(f)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
# split glass into its own object
gme = bpy.data.meshes.new('GlassM'); gbm = bmesh.new()
vm = {}
for f in gl_faces:
    vs = []
    for v in f.verts:
        if v.index not in vm or True:
            key = tuple(round(c, 6) for c in v.co)
            if key not in vm: vm[key] = gbm.verts.new(v.co)
            vs.append(vm[key])
    try: gbm.faces.new(vs)
    except ValueError: pass
bmesh.ops.delete(bm, geom=gl_faces, context='FACES')
bm.to_mesh(me); bm.free(); gbm.to_mesh(gme); gbm.free()
gh = new_obj('Greenhouse', me, PAINT)
sol = gh.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.018; sol.offset = -1
subsurf(gh, 1); apply_all(gh); shade_smooth(gh, 35)
glass = new_obj('Glass', gme, GLASS)
subsurf(glass, 1); apply_all(glass); shade_smooth(glass, 60)

# chrome window trim from glass boundary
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
    sk = o.modifiers.new('skin', 'SKIN')
    for v in o.data.skin_vertices[0].data: v.radius = (r, r)
    dec = o.modifiers.new('dec', 'DECIMATE'); dec.ratio = 0.35
    apply_all(o); o.data.materials.append(CHROME); shade_smooth(o, 60)
    return o
boundary_trim(glass, 'WindowTrim', 0.006)

# ---------------------------------------------------------------- wheels
def wheel(sx, z):
    parts = []
    R, Wd, rim = WRAD, 0.27, 0.245
    # tyre via spin of a rounded profile (in x-y plane of site, around x axis)
    bm_ = bmesh.new()
    prof = []
    side = R - rim
    for i in range(17):
        a = -math.pi / 2 + math.pi * i / 16
        prof.append((math.sin(a) * Wd / 2 * 0.98, R - side * 0.22 + math.cos(a) * side * 0.22))
    prof = [(-Wd / 2 * 0.92, rim)] + prof + [(Wd / 2 * 0.92, rim)]
    vs = [bm_.verts.new(B(sx * 0.0 + p[0], p[1], 0)) for p in prof]
    for a, b2 in zip(vs[:-1], vs[1:]): bm_.edges.new((a, b2))
    bmesh.ops.spin(bm_, geom=bm_.verts[:] + bm_.edges[:], cent=B(0, 0, 0), axis=Vector((1, 0, 0)), angle=math.radians(360), steps=72, use_duplicate=False)
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-5)
    tm = bpy.data.meshes.new('tyre'); bm_.to_mesh(tm); bm_.free()
    t = new_obj('tyre', tm, RUBBER); shade_smooth(t, 50); parts.append(t)
    # red line ring on outer sidewall
    bpy.ops.mesh.primitive_torus_add(major_radius=R - side * 0.48, minor_radius=0.0045, major_segments=72, minor_segments=4, location=B(Wd / 2 * 0.97, 0, 0))
    rl = bpy.context.active_object; rl.rotation_euler = (0, math.pi / 2, 0); bpy.ops.object.transform_apply(rotation=True)
    rl.data.materials.append(REDLINE); parts.append(rl)
    # barrel + lip
    b_ = cyl('barrel', (0, 0, 0), rim, Wd * 0.9, 'x', m=SATIN, verts=64)
    bm2 = bmesh.new(); bm2.from_mesh(b_.data)
    bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if len(f.verts) > 4], context='FACES_ONLY'); bm2.to_mesh(b_.data); bm2.free()
    parts.append(b_)
    bpy.ops.mesh.primitive_torus_add(major_radius=rim - 0.004, minor_radius=0.011, major_segments=72, minor_segments=8, location=B(Wd / 2 - 0.012, 0, 0))
    lip = bpy.context.active_object; lip.rotation_euler = (0, math.pi / 2, 0); bpy.ops.object.transform_apply(rotation=True)
    lip.data.materials.append(CHROME); parts.append(lip)
    # rotor + caliper
    rt = cyl('rotor', (-0.03, 0, 0), 0.178, 0.028, 'x', m=ROTOR, verts=48); parts.append(rt)
    hub = cyl('hubc', (Wd / 2 - 0.03, 0, 0), 0.06, 0.06, 'x', m=CHROME, verts=32); parts.append(hub)
    cap = cyl('cap', (Wd / 2 - 0.0, 0, 0), 0.035, 0.02, 'x', m=BLACK, verts=24); parts.append(cap)
    cal = box('caliper', (-0.005, 0.0, 0.0), (0.07, 0.12, 0.2), m=CALIPER, bevel=0.015)
    cal.location = B(0, 0.13, -0.08); cal.rotation_euler = (math.radians(-35), 0, 0)
    bpy.context.view_layer.objects.active = cal; bpy.ops.object.transform_apply(location=True, rotation=True)
    # caliper placed relative to wheel centre, move back to origin frame
    parts.append(cal)
    # twin five-spoke
    for k in range(5):
        a0 = k / 5 * 2 * math.pi
        for off in (-0.085, 0.085):
            a = a0 + off
            ln = rim - 0.05
            sp = box('spoke', (0, 0, 0), (0.028, ln, 0.026), m=CHROME, bevel=0.008, segs=2)
            # spoke along +y (site) from hub; rotate about x
            sp.location = B(Wd / 2 - 0.045, 0.05 + ln / 2, 0)
            bpy.context.view_layer.objects.active = sp
            bpy.ops.object.transform_apply(location=True)
            sp.data.transform(Matrix.Rotation(a, 4, 'X'))
            parts.append(sp)
    w = join(parts, 'Wheel')
    if sx < 0: w.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
    w.data.transform(Matrix.Translation(B(sx * CFG['track'], WRAD, z)))
    return w

wheels = [wheel(sx, z) for z in (WF, WR) for sx in (-1, 1)]

# ---------------------------------------------------------------- interior
inter = []
for sx in (-0.34, 0.34):
    c = box('cush', (sx, 0.36, 0.42), (0.46, 0.13, 0.5), m=LEATHER, bevel=0.04, segs=3)
    bk = box('back', (sx, 0.62, 0.7), (0.46, 0.5, 0.12), m=LEATHER, bevel=0.04, segs=3)
    bk.data.transform(Matrix.Translation(-B(sx, 0.62, 0.7))); bk.data.transform(Matrix.Rotation(math.radians(-16), 4, 'X')); bk.data.transform(Matrix.Translation(B(sx, 0.62, 0.7)))
    bol = [box('bol', (sx + s2 * 0.21, 0.62, 0.68), (0.06, 0.48, 0.14), m=LEATHER_D, bevel=0.025, segs=2) for s2 in (-1, 1)]
    inter += [c, bk] + bol
dash = box('dash', (0, belt(-0.3) - 0.06, -0.3), (1.34, 0.16, 0.3), m=LEATHER_D, bevel=0.05, segs=3)
inter.append(dash)
for sx in (-0.34, 0.34):
    inter.append(box('cowl', (sx, belt(-0.3) + 0.02, -0.22), (0.5, 0.06, 0.16), m=LEATHER, bevel=0.03, segs=3))
inter.append(box('gauges', (-0.34, belt(-0.3) - 0.05, -0.145), (0.36, 0.1, 0.01), m=GAUGE))
cons = box('console', (0, 0.36, 0.1), (0.22, 0.26, 0.9), m=LEATHER_D, bevel=0.05, segs=3); inter.append(cons)
for sx in (-1, 1):
    inter.append(box('doorcard', (sx * (CW - 0.02), 0.5, 0.15), (0.05, 0.3, 1.05), m=LEATHER, bevel=0.02))
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.016, major_segments=64, minor_segments=10, location=B(-0.34, 0.84, -0.06))
sw = bpy.context.active_object; sw.rotation_euler = (math.radians(90 - 25), 0, 0); bpy.ops.object.transform_apply(rotation=True)
sw.data.materials.append(LEATHER_D); inter.append(sw)
for a in (0, 120, 240):
    s_ = box('swsp', (0, 0, 0), (0.022, 0.012, 0.17), m=SATIN)
    s_.data.transform(Matrix.Translation(Vector((0, 0.085, 0))))
    s_.data.transform(Matrix.Rotation(math.radians(a + 90), 4, 'Z'))
    s_.data.transform(Matrix.Rotation(math.radians(90 - 25), 4, 'X'))
    s_.data.transform(Matrix.Translation(B(-0.34, 0.84, -0.06)))
    inter.append(s_)
join(inter, 'Interior')

# ---------------------------------------------------------------- chrome, lights, exhaust
def end_z(x, front):
    z = Z0 if front else Z1; step = 0.004
    for _ in range(800):
        if hw(z) * 0.985 >= x: return z
        z += step if front else -step
    return z

ch = []
for sx in (-1, 1):
    # front blades
    pts = [(sx * (0.1 + 0.7 * t), 0.4 - 0.015 * t, end_z(0.1 + 0.7 * t, True) - 0.03 + (0.1 if t > 0.92 else 0) * (t - 0.92) * 12) for t in np.linspace(0, 1, 9)]
    ch.append(tube('fblade', pts, 0.022, CHROME))
    # rear blades
    pts = [(sx * (0.14 + 0.7 * t), 0.43, end_z(0.14 + 0.7 * t, False) + 0.035 - (0.1 if t > 0.9 else 0) * (t - 0.9) * 12) for t in np.linspace(0, 1, 9)]
    ch.append(tube('rblade', pts, 0.02, CHROME))
    # mirrors (door) with stem
    mz = -0.2; x = sx * (hw(mz) - 0.07); y0 = belt(mz)
    ch.append(cyl('mstem', (x, y0 + 0.05, mz), 0.01, 0.1, 'y', m=CHROME, verts=12))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=B(x + sx * 0.01, y0 + 0.12, mz)); mm = bpy.context.active_object
    mm.scale = (0.75, 1.4, 0.85); bpy.ops.object.transform_apply(scale=True); mm.data.materials.append(CHROME); shade_smooth(mm, 80); ch.append(mm)
    # door handle
    ch.append(box('handle', (sx * (hw(0.45) + 0.004), belt(0.45) - 0.07, 0.45), (0.016, 0.022, 0.15), m=CHROME, bevel=0.006))
    # side exhaust (ribbed)
    for k in range(6):
        ch.append(cyl('pipe', (sx * (hw(0) + 0.03 + 0.006 * math.sin(k / 5 * math.pi)), 0.15 + k * 0.022, 0.0), 0.012, 1.6, 'z', m=CHROME, verts=12))
    ch.append(box('pipeback', (sx * (hw(0) + 0.012), 0.2, 0.0), (0.03, 0.14, 1.6), m=BLACK))
    # rear lamps: outer red, inner clear (as on this car)
    for x, m_ in ((0.62, LAMP_R), (0.36, LAMP_C)):
        ez = end_z(x, False)
        ch.append(cyl('lamp', (sx * x, 0.57, ez + 0.01), 0.058, 0.03, 'z', m=m_, verts=32))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.009, major_segments=40, minor_segments=8, location=B(sx * x, 0.57, ez + 0.022))
        t = bpy.context.active_object; t.rotation_euler = (math.pi / 2, 0, 0); bpy.ops.object.transform_apply(rotation=True); t.data.materials.append(CHROME); ch.append(t)
    # front parking lamps
    ch.append(cyl('park', (sx * 0.58, 0.33, end_z(0.58, True) + 0.02), 0.035, 0.03, 'z', m=LAMP_A, verts=24))
# front grille + rear panel
zf = end_z(0.3, True)
ch.append(box('grille', (0, 0.35, zf + 0.16), (1.02, 0.15, 0.3), m=BLACK))
for k in range(5):
    ch.append(box('gbar', (0, 0.29 + k * 0.03, zf + 0.03), (0.98, 0.008, 0.02), m=CHROME))
zr = end_z(0.4, False)
ch.append(box('tailpanel', (0, 0.36, zr - 0.04), (1.05, 0.18, 0.1), m=BLACK))
# plate
ch.append(box('plateframe', (0, 0.37, zr + 0.015), (0.33, 0.17, 0.01), m=SATIN))
bpy.ops.mesh.primitive_plane_add(size=1, location=B(0, 0.37, zr + 0.021))
pl = bpy.context.active_object; pl.scale = (0.305, 0.152, 1); pl.rotation_euler = (math.pi / 2, 0, 0)
bpy.ops.object.transform_apply(rotation=True, scale=True)
pl.data.materials.append(PLATE); pl.name = 'Plate'
bpy.ops.object.mode_set(mode='OBJECT')
join(ch, 'Trim')

for o in bpy.context.scene.objects:
    if o.type == 'MESH' and o.name not in ('Body', 'Greenhouse', 'Glass'):
        shade_smooth(o, 50)

bpy.ops.wm.save_as_mainfile(filepath='/home/claude/bl/work/split63.blend')
print('BUILD OK', {o.name: len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'})

# ---------------------------------------------------------------- AO bake to vertex colours
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48
bpy.ops.mesh.primitive_plane_add(size=30); ground = bpy.context.active_object; ground.name = 'BakeGround'
for name in ('Body', 'Greenhouse', 'Interior', 'Underbody'):
    o = bpy.data.objects[name]
    ca = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT')
    o.data.color_attributes.active_color = ca
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='AO')
    # soften: AO multiplies the colour, keep it gentle
    for d in ca.data:
        v = d.color[0]; v = 0.35 + 0.65 * v; d.color = (v, v, v, 1)
    print('baked', name)
bpy.data.objects.remove(ground, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/bl/work/split63.blend')
bpy.ops.export_scene.gltf(filepath='/home/claude/bl/work/split63.glb', export_format='GLB', export_apply=True,
                          export_vertex_color='ACTIVE', export_yup=True, export_image_format='AUTO')
print('EXPORT OK')
