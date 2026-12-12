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

def boolean(o, cutter, op='DIFFERENCE', self_=False, mat_index=None):
    n0 = len(o.data.polygons)
    if mat_index is not None:   # new faces from the cutter take this slot of the target (exact, no guessing)
        cutter.data.materials.clear()
        for mm in o.data.materials: cutter.data.materials.append(mm)
        for p in cutter.data.polygons: p.material_index = mat_index
    m = o.modifiers.new('b', 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = 'EXACT'
    if self_: m.use_self = True
    apply_all(o)
    if len(o.data.polygons) < n0 * 0.6: print('BOOLDBG collapse', cutter.name, n0, '->', len(o.data.polygons))
    bpy.data.objects.remove(cutter, do_unlink=True)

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
