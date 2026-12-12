# Wheels modelled from the build photos. Exec'd inside car.py (uses its helpers/materials).
# Local wheel frame (Blender coords): axle = +X (outward), radial plane = Y/Z, centre at origin.
import bmesh as _bm
from mathutils import Vector as _V, Matrix as _M

GUN = mat('GunMetal', (0.06, 0.062, 0.066), metal=0.9, rough=0.35)
DISC = mat('BrakeDisc', (0.09, 0.09, 0.095), metal=0.85, rough=0.42)

def _mesh_obj(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = new_obj(name, me, m); return o

def _beam(bm, p0, p1, w, th, twist=0.0):
    """Box from p0 to p1 (Blender coords). w = tangential width, th = axial thickness."""
    p0, p1 = _V(p0), _V(p1); u = (p1 - p0); L = u.length; u.normalize()
    ax = _V((1, 0, 0))
    t = u.cross(ax)
    if t.length < 1e-6: t = _V((0, 1, 0))
    t.normalize(); a = t.cross(u).normalized()
    if twist:
        R = _M.Rotation(twist, 3, u); t = R @ t; a = R @ a
    rot = _M(((t.x, u.x, a.x), (t.y, u.y, a.y), (t.z, u.z, a.z))).to_4x4()
    res = _bm.ops.create_cube(bm, size=1.0)
    vs = res['verts']
    _bm.ops.scale(bm, vec=(w, L, th), verts=vs)
    _bm.ops.transform(bm, matrix=_M.Translation((p0 + p1) / 2) @ rot, verts=vs)

def _polar(r, ang, x): return _V((x, r * math.cos(ang), r * math.sin(ang)))

def _bevel(o, w=0.003, segs=2, angle=40):
    b = o.modifiers.new('bv', 'BEVEL'); b.width = w; b.segments = segs
    b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle)
    apply_all(o); shade_smooth(o, 45)

def _ring(name, r_in, r_out, x, m, seg=72):
    bm = _bm.new()
    c1 = _bm.ops.create_circle(bm, segments=seg, radius=r_out)['verts']
    c2 = _bm.ops.create_circle(bm, segments=seg, radius=r_in)['verts']
    _bm.ops.bridge_loops(bm, edges=[e for e in bm.edges])
    _bm.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=_M.Rotation(math.pi / 2, 3, 'Y'))
    _bm.ops.translate(bm, verts=bm.verts, vec=(x, 0, 0))
    return _mesh_obj(name, bm, m)

def build_wheel(style, R, Wd, rim, stripe_mat=None, whitewall=False):
    parts = []
    side = R - rim
    # tyre: rounded profile spun around the axle
    bm = _bm.new(); prof = []
    for i in range(17):
        a = -math.pi / 2 + math.pi * i / 16
        prof.append((math.sin(a) * Wd / 2 * 0.98, R - side * 0.25 + math.cos(a) * side * 0.25))
    prof = [(-Wd / 2 * 0.9, rim + 0.004)] + prof + [(Wd / 2 * 0.9, rim + 0.004)]
    vs = [bm.verts.new((p[0], 0, p[1])) for p in prof]
    for a, b2 in zip(vs[:-1], vs[1:]): bm.edges.new((a, b2))
    _bm.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(1, 0, 0), angle=math.radians(360), steps=80, use_duplicate=False)
    _bm.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    t = _mesh_obj('tyre', bm, RUBBER); shade_smooth(t, 50); parts.append(t)
    face = Wd / 2 * 0.985
    if whitewall:
        parts.append(_ring('whitewall', rim + 0.012, R - side * 0.34, face + 0.0015, stripe_mat, 96))
    elif stripe_mat is not None:   # thin line near the outer shoulder, as on the cars
        parts.append(_ring('pinstripe', R - side * 0.36, R - side * 0.29, face + 0.0015, stripe_mat, 96))
    # rim barrel (inner, dark on the forked wheels) + polished lip
    bmb = _bm.new()
    _bm.ops.create_cone(bmb, cap_ends=False, segments=72, radius1=rim, radius2=rim, depth=Wd * 0.9)
    _bm.ops.rotate(bmb, verts=bmb.verts, cent=(0, 0, 0), matrix=_M.Rotation(math.pi / 2, 3, 'Y'))
    parts.append(_mesh_obj('barrel', bmb, GUN if style in ('fork5',) else SATIN))
    bpy.ops.mesh.primitive_torus_add(major_radius=rim - 0.002, minor_radius=0.009, major_segments=80, minor_segments=8, location=(face - 0.008, 0, 0))
    lip = bpy.context.active_object; lip.rotation_euler = (0, math.pi / 2, 0); bpy.ops.object.transform_apply(rotation=True)
    lip.data.materials.append(CHROME); parts.append(lip)
    # brake: rotor + caliper (caliper sits behind the spokes, upper rear)
    bmr = _bm.new()
    _bm.ops.create_cone(bmr, cap_ends=True, segments=48, radius1=rim * 0.7, radius2=rim * 0.7, depth=0.028)
    _bm.ops.rotate(bmr, verts=bmr.verts, cent=(0, 0, 0), matrix=_M.Rotation(math.pi / 2, 3, 'Y'))
    _bm.ops.translate(bmr, verts=bmr.verts, vec=(-0.035, 0, 0))
    parts.append(_mesh_obj('rotor', bmr, DISC))
    bmc = _bm.new()
    _beam(bmc, _polar(rim * 0.62, math.radians(115), -0.01), _polar(rim * 0.62, math.radians(155), -0.01), 0.06, 0.075)
    cal = _mesh_obj('caliper', bmc, CALIPER); _bevel(cal, 0.012, 3, 30); parts.append(cal)

    X0 = face - 0.02            # spoke face plane at the rim
    DISH = 0.045                # how far the hub sits back from the rim face
    sp = _bm.new()
    if style == 'fork5':
        for k in range(5):
            a = k / 5 * 2 * math.pi
            hub = _polar(0.07, a, X0 - DISH); mid = _polar(rim * 0.58, a, X0 - DISH * 0.35)
            _beam(sp, hub, mid, 0.05, 0.036)
            for off in (-0.13, 0.13):
                _beam(sp, mid, _polar(rim - 0.008, a + off, X0), 0.027, 0.03)
        cap = (0.085, 0.07)
    elif style == 'y10':
        for k in range(10):
            a = k / 10 * 2 * math.pi
            hub = _polar(0.07, a, X0 - DISH); mid = _polar(rim * 0.55, a, X0 - DISH * 0.4)
            _beam(sp, hub, mid, 0.036, 0.03, twist=0.3)
            for off in (-0.09, 0.09):
                _beam(sp, mid, _polar(rim - 0.008, a + off, X0), 0.022, 0.026, twist=0.3)
        cap = (0.08, 0.06)
    elif style == 'turbine':
        n = 36
        for k in range(n):
            a = k / n * 2 * math.pi
            _beam(sp, _polar(0.08, a, X0 - 0.012), _polar(rim - 0.006, a, X0), 0.0045, 0.034, twist=0.45)
        cap = (0.075, 0.08)
    elif style == 'billet58':
        for k in range(8):
            a = k / 8 * 2 * math.pi
            _beam(sp, _polar(0.075, a, X0 - 0.02), _polar(rim - 0.025, a, X0), 0.092, 0.016)
            _beam(sp, _polar(0.085, a, X0 - 0.008), _polar(rim - 0.03, a, X0 + 0.012), 0.012, 0.016)   # raised centre rib
        cap = (0.095, 0.05)
    elif style == 'slot12':   # flat silver face with 12 windows near the rim, polished ribs, large cap
        CER = mat('SilverCeramic', (0.62, 0.63, 0.64), metal=0.7, rough=0.3)
        fb = _bm.new()
        n = 12; ro, ri = rim - 0.008, rim * 0.5
        # face disc between the windows: ring of 12 wedge-shaped webs + inner disc
        for k in range(n):
            a0 = (k + 0.5) / n * 2 * math.pi
            _beam(fb, _polar(ri - 0.01, a0, X0 - 0.01), _polar(ro, a0, X0), 0.045, 0.018)
        inner = _bm.ops.create_cone(fb, cap_ends=True, segments=72, radius1=ri + 0.012, radius2=ri + 0.012, depth=0.02)['verts']
        _bm.ops.rotate(fb, verts=inner, cent=(0, 0, 0), matrix=_M.Rotation(math.pi / 2, 3, 'Y'))
        _bm.ops.translate(fb, verts=inner, vec=(X0 - 0.014, 0, 0))
        face_o = _mesh_obj('wheelface', fb, CER); _bevel(face_o, 0.003, 2, 35); parts.append(face_o)
        parts.append(_ring('outerband', ro - 0.03, ro + 0.004, X0 + 0.002, CER, 96))
        for k in range(n):    # polished raised ribs on the webs
            a0 = (k + 0.5) / n * 2 * math.pi
            _beam(sp, _polar(ri * 0.62, a0, X0 - 0.002), _polar(ro - 0.012, a0, X0 + 0.008), 0.009, 0.01)
        cap = (ri * 0.9, 0.05)
    spokes = _mesh_obj('spokes', sp, CHROME); _bevel(spokes, 0.0025, 2, 35); parts.append(spokes)
    if style == 'billet58':   # flat outer ring joining the spokes
        parts.append(_ring('facering', rim - 0.035, rim - 0.004, X0 + 0.006, CHROME, 80))
    # centre cap / hub
    bmh = _bm.new()
    _bm.ops.create_cone(bmh, cap_ends=True, segments=40, radius1=cap[0], radius2=cap[0] * 0.82, depth=cap[1])
    _bm.ops.rotate(bmh, verts=bmh.verts, cent=(0, 0, 0), matrix=_M.Rotation(math.pi / 2, 3, 'Y'))
    _bm.ops.translate(bmh, verts=bmh.verts, vec=(X0 - DISH + cap[1] / 2, 0, 0))
    hubo = _mesh_obj('hub', bmh, CHROME); shade_smooth(hubo, 40); parts.append(hubo)
    if style == 'turbine':     # three-eared knock-off spinner
        bms = _bm.new()
        for k in range(3):
            a = k / 3 * 2 * math.pi + 0.4
            _beam(bms, _polar(0.02, a, X0 + 0.035), _polar(0.115, a, X0 + 0.028), 0.03, 0.016)
        cone = _bm.ops.create_cone(bms, cap_ends=True, segments=24, radius1=0.04, radius2=0.03, depth=0.04)['verts']
        _bm.ops.rotate(bms, verts=cone, cent=(0, 0, 0), matrix=_M.Rotation(math.pi / 2, 3, 'Y'))
        _bm.ops.translate(bms, verts=cone, vec=(X0 + 0.03, 0, 0))
        spin = _mesh_obj('spinner', bms, CHROME)
        _bevel(spin, 0.004, 2, 35); parts.append(spin)
    if style in ('fork5', 'y10', 'billet58'):  # small dark centre badge (no maker logos)
        parts.append(_ring('badge', 0.0, cap[0] * 0.45, X0 - DISH + cap[1] + 0.001, BLACK, 32))
    return parts
