# Mechanical parts for the exploded view, modelled from the split-window build book
# (Street Shop C2399 tray frame, C7 suspension with QA1 coilovers, 8.8 diff, LS3 500 hp with
# fabricated intake, 6L80E, Mattson radiator with SPAL fan and condenser, HighFlo side exhaust,
# Flaming River rack, chrome tilt column, Optima battery, electric brake booster).
# Exec'd inside car.py after the body exists. Every object is named X_<group> so the site can
# move each group apart. Site coordinates: x right, y up, z backwards.

FRAME_M = mat('FrameSilver', (0.62, 0.63, 0.65), metal=0.85, rough=0.32, coat=0.5)
ENG_M = mat('EngineSilver', (0.58, 0.59, 0.6), metal=0.6, rough=0.38)
POL_M = mat('Polished', (0.92, 0.92, 0.93), metal=1.0, rough=0.08)
ALU_M = mat('CastAlu', (0.45, 0.46, 0.47), metal=0.8, rough=0.45)
CER_M = mat('CeramicHeader', (0.55, 0.55, 0.56), metal=0.5, rough=0.55)
BLUE_M = mat('CoiloverBlue', srgb('#2048c8'), metal=0.6, rough=0.3)
RUB_M = mat('Hose', (0.02, 0.02, 0.02), rough=0.8)
RED_M = mat('RedAnod', srgb('#b3151b'), metal=0.4, rough=0.35)
FAN_M = mat('FanBlack', (0.025, 0.025, 0.027), rough=0.5)

def beam(name, p0, p1, w, h, m):
    a, b = B(*p0), B(*p1); d = b - a
    bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (w, h, d.length)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(m); return o

def rail(name, pts, w, h, m):
    return [beam(name, pts[i], pts[i + 1], w, h, m) for i in range(len(pts) - 1)]

def helix(name, c, r, h, turns, wire, m):
    pts = [(c[0] + r * math.cos(t), c[1] + h * t / (turns * 2 * math.pi), c[2] + r * math.sin(t)) for t in np.linspace(0, turns * 2 * math.pi, int(turns * 24))]
    return tube(name, pts, wire, m, res=2)

def group(name, objs):
    objs = [o for o in objs if o]
    for o in objs:
        if o.type != 'MESH':
            bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.convert(target='MESH')
    g = join(objs, name); shade_smooth(g, 40); return g

FZ, RZ, TR = WF, WR, CFG['track']
# ------------------------------------------------------------------ frame
fr = []
for sx in (-1, 1):
    x = sx * 0.47
    fr += rail('rail', [(x, 0.33, -1.98), (x, 0.31, -1.2), (x, 0.2, -0.85), (x, 0.17, 0.0), (x, 0.17, 0.72), (x, 0.3, 0.95), (x, 0.36, 1.3), (x, 0.32, 1.7), (x, 0.32, 2.0)], 0.05, 0.1, FRAME_M)
    fr.append(box('mount', (sx * 0.3, 0.33, -0.86), (0.08, 0.1, 0.1), m=RUB_M))
for z, y in ((-1.95, 0.33), (-1.62, 0.31), (-0.86, 0.22), (-0.15, 0.17), (0.72, 0.17), (1.62, 0.33), (1.98, 0.32)):
    fr.append(beam('cross', (-0.47, y, z), (0.47, y, z), 0.09, 0.08, FRAME_M))
for sx in (-1, 1):   # shock towers
    fr.append(beam('tower', (sx * 0.47, 0.31, FZ - 0.08), (sx * 0.47, 0.66, FZ - 0.02), 0.06, 0.12, FRAME_M))
    fr.append(beam('tower', (sx * 0.47, 0.36, RZ - 0.08), (sx * 0.47, 0.66, RZ - 0.02), 0.06, 0.12, FRAME_M))
fr.append(cyl('bump', (-0.12, 0.25, -0.15), 0.035, 0.07, 'y', m=RUB_M)); fr.append(cyl('bump', (0.12, 0.25, -0.15), 0.035, 0.07, 'y', m=RUB_M))
group('X_Frame', fr)

# ------------------------------------------------------------------ suspension (C7 arms, QA1 coilovers)
def corner(sx, z, front):
    p = []; xh = sx * (TR - 0.13); yk = WRAD
    p.append(box('upright', (xh, yk + 0.02, z), (0.07, 0.3, 0.12), m=ALU_M, bevel=0.015))
    for (a, b) in (((sx * 0.45, 0.5, z - 0.16), (xh, yk + 0.15, z)), ((sx * 0.45, 0.5, z + 0.14), (xh, yk + 0.15, z))):
        p.append(beam('uarm', a, b, 0.035, 0.03, ALU_M))
    for (a, b) in (((sx * 0.45, 0.22, z - 0.22), (xh, yk - 0.13, z)), ((sx * 0.45, 0.22, z + 0.2), (xh, yk - 0.13, z))):
        p.append(beam('larm', a, b, 0.04, 0.035, ALU_M))
    bot, top = (sx * 0.58, 0.24, z + 0.03), (sx * 0.5, 0.64, z + 0.01)
    p.append(beam('shock', bot, top, 0.045, 0.045, POL_M))
    mid = tuple(bot[k] + (top[k] - bot[k]) * 0.35 for k in range(3))
    sp = helix('spring', (mid[0], mid[1], mid[2]), 0.05, 0.22, 6, 0.009, BLUE_M)
    p.append(sp)
    if not front:
        p.append(tube('halfshaft', [(sx * 0.15, 0.33, z), (sx * 0.4, 0.335, z), (xh, 0.335, z)], 0.028, ENG_M))
        for xc in (sx * 0.2, sx * 0.55): p.append(cyl('cvboot', (xc, 0.335, z), 0.05, 0.1, 'x', m=RUB_M, verts=16))
    return p
for sx in (-1, 1):
    group('X_SuspF_' + ('L' if sx < 0 else 'R'), corner(sx, FZ, True))
    group('X_SuspR_' + ('L' if sx < 0 else 'R'), corner(sx, RZ, False))
sw = [tube('swaybar', [(-0.42, 0.26, FZ - 0.32), (-0.3, 0.27, FZ - 0.38), (0.3, 0.27, FZ - 0.38), (0.42, 0.26, FZ - 0.32)], 0.014, POL_M)]
for sx in (-1, 1): sw.append(beam('swaylink', (sx * 0.42, 0.26, FZ - 0.32), (sx * 0.5, 0.3, FZ - 0.05), 0.02, 0.02, POL_M))
diff = sw + [cyl('diffcase', (0, 0.33, RZ), 0.16, 0.26, 'x', m=ALU_M, verts=32),
             cyl('diffcover', (0, 0.33, RZ + 0.12), 0.15, 0.04, 'z', m=POL_M, verts=40),
             cyl('pinion', (0, 0.33, RZ - 0.2), 0.07, 0.18, 'z', m=ALU_M, verts=20)]
for k in range(10):
    a = k / 10 * 2 * math.pi
    diff.append(cyl('bolt', (0.12 * math.cos(a), 0.33 + 0.12 * math.sin(a), RZ + 0.145), 0.008, 0.01, 'z', m=POL_M, verts=8))
group('X_Diff', diff)
group('X_Driveshaft', [cyl('dshaft', (0, 0.315, (0.38 + RZ - 0.3) / 2), 0.04, RZ - 0.3 - 0.38, 'z', m=POL_M, verts=20)])

# ------------------------------------------------------------------ LS3 (fabricated intake, polished coil covers, front drive)
eng = []
EZ0, EZ1, CY = -1.24, -0.64, 0.42
EC = (EZ0 + EZ1) / 2
eng.append(box('block', (0, CY + 0.05, EC), (0.42, 0.34, EZ1 - EZ0), m=ENG_M, bevel=0.02))
for sx in (-1, 1):
    hd = box('head', (0, 0, 0), (0.17, 0.12, EZ1 - EZ0 - 0.02), m=ALU_M, bevel=0.01)
    hd.data.transform(Matrix.Rotation(-sx * 0.6, 4, 'Y')); hd.location = B(sx * 0.2, CY + 0.25, EC)
    vc = box('valvecover', (0, 0, 0), (0.15, 0.06, EZ1 - EZ0 - 0.06), m=POL_M, bevel=0.02)
    vc.data.transform(Matrix.Rotation(-sx * 0.6, 4, 'Y')); vc.location = B(sx * 0.25, CY + 0.32, EC)
    for k in range(4):   # coil packs under covers
        cc = box('coil', (0, 0, 0), (0.05, 0.03, 0.06), m=POL_M, bevel=0.006)
        cc.data.transform(Matrix.Rotation(-sx * 0.6, 4, 'Y')); cc.location = B(sx * 0.29, CY + 0.37, EZ0 + 0.1 + k * 0.13)
        eng.append(cc)
    eng += [hd, vc]
    eng.append(box('fuelrail', (sx * 0.13, CY + 0.36, EC), (0.02, 0.02, EZ1 - EZ0 - 0.1), m=POL_M))
eng.append(box('plenum', (0, CY + 0.36, EC + 0.02), (0.2, 0.12, EZ1 - EZ0 - 0.04), m=POL_M, bevel=0.03, segs=3))
for k in range(4):
    for sx in (-1, 1): eng.append(beam('runner', (0, CY + 0.34, EZ0 + 0.1 + k * 0.13), (sx * 0.15, CY + 0.31, EZ0 + 0.1 + k * 0.13), 0.04, 0.035, POL_M))
eng.append(cyl('throttle', (0, CY + 0.36, EZ0 - 0.06), 0.05, 0.1, 'z', m=POL_M, verts=24))
eng.append(box('oilpan', (0, CY - 0.2, EC + 0.04), (0.32, 0.12, EZ1 - EZ0 - 0.06), m=ENG_M, bevel=0.02))
# front accessory drive (A/C, alternator, power steering) with the belt
pul = [((0, CY - 0.06), 0.1), ((0, CY + 0.13), 0.075), ((0.19, CY + 0.24), 0.06), ((-0.19, CY + 0.02), 0.07), ((-0.18, CY + 0.25), 0.055)]
for (x, y), r in pul: eng.append(cyl('pulley', (x, y, EZ0 - 0.05), r, 0.035, 'z', m=POL_M, verts=32))
eng.append(cyl('alternator', (0.19, CY + 0.24, EZ0 + 0.02), 0.07, 0.12, 'z', m=POL_M, verts=24))
eng.append(cyl('compressor', (-0.19, CY + 0.02, EZ0 + 0.03), 0.065, 0.16, 'z', m=POL_M, verts=24))
eng.append(cyl('pspump', (-0.18, CY + 0.25, EZ0 + 0.02), 0.05, 0.1, 'z', m=POL_M, verts=20))
belt = [(x + r * math.cos(a), y + r * math.sin(a), EZ0 - 0.05) for (x, y), r in [pul[0], pul[3], pul[4], pul[1], pul[2]] for a in [0]]
eng.append(tube('belt', [(0, CY - 0.17, EZ0 - 0.05), (-0.26, CY + 0.02, EZ0 - 0.05), (-0.22, CY + 0.3, EZ0 - 0.05), (0, CY + 0.2, EZ0 - 0.05), (0.25, CY + 0.28, EZ0 - 0.05), (0.1, CY - 0.1, EZ0 - 0.05)], 0.008, RUB_M, closed=True))
eng.append(box('ecu', (0.36, 0.6, -0.68), (0.14, 0.04, 0.18), m=ALU_M, bevel=0.01))
group('X_Engine', eng)
# long-tube headers into the side exhaust
for sx in (-1, 1):
    hp = []
    for k in range(4):
        z0 = EZ0 + 0.1 + k * 0.13
        hp.append(tube('primary', [(sx * 0.3, CY + 0.18, z0), (sx * 0.42, CY + 0.08, z0), (sx * 0.55, CY - 0.15, z0 + 0.1 + k * 0.03), (sx * 0.72, 0.22, -0.82 + k * 0.012), (sx * 0.86, 0.21, -0.78)], 0.019, CER_M))
    hp.append(cyl('collector', (sx * 0.86, 0.21, -0.72), 0.045, 0.14, 'z', m=CER_M, verts=20))
    group('X_Headers_' + ('L' if sx < 0 else 'R'), hp)

# ------------------------------------------------------------------ 6L80E
tr = [cyl('bell', (0, CY - 0.02, EZ1 + 0.09), 0.23, 0.2, 'z', m=ALU_M, verts=36, r2=0.16),
      box('case', (0, CY - 0.06, EZ1 + 0.42), (0.24, 0.24, 0.48), m=ALU_M, bevel=0.03, segs=3),
      box('tpan', (0, CY - 0.2, EZ1 + 0.42), (0.26, 0.05, 0.42), m=ENG_M, bevel=0.01),
      cyl('tail', (0, CY - 0.08, EZ1 + 0.8), 0.07, 0.3, 'z', m=ALU_M, verts=24, r2=0.05)]
group('X_Trans', tr)

# ------------------------------------------------------------------ Mattson radiator stack: fan, shroud, radiator, condenser
RZc, RY = -1.8, 0.47
def tilt(o, ang=0.18):
    o.data.transform(Matrix.Rotation(ang, 4, 'X')); return o
core = [box('core', (0, RY, RZc), (0.56, 0.42, 0.06), m=SATIN), box('tankL', (-0.3, RY, RZc), (0.04, 0.44, 0.08), m=POL_M), box('tankR', (0.3, RY, RZc), (0.04, 0.44, 0.08), m=POL_M)]
core.append(cyl('neck', (-0.3, RY + 0.25, RZc), 0.025, 0.06, 'y', m=POL_M))
for k in range(18): core.append(box('fin', (0, RY - 0.2 + k * 0.024, RZc - 0.032), (0.55, 0.004, 0.004), m=POL_M))
group('X_Rad_Core', core)
group('X_Rad_Shroud', [box('shroud', (0, RY, RZc + 0.06), (0.56, 0.42, 0.04), m=POL_M, bevel=0.01), cyl('ring', (0, RY, RZc + 0.06), 0.205, 0.05, 'z', m=FAN_M, verts=48)])
fan = [cyl('motor', (0, RY, RZc + 0.11), 0.05, 0.06, 'z', m=FAN_M, verts=24)]
for k in range(7):
    bl = box('blade', (0, 0, 0), (0.06, 0.17, 0.008), m=FAN_M, bevel=0.003)
    bl.data.transform(Matrix.Rotation(0.35, 4, 'Y')); bl.data.transform(Matrix.Translation(Vector((0, 0, 0.1))))
    bl.data.transform(Matrix.Rotation(k / 7 * 2 * math.pi, 4, 'Y')); bl.location = B(0, RY, RZc + 0.1)
    fan.append(bl)
group('X_Rad_Fan', fan)
group('X_Rad_Cond', [box('cond', (0, RY - 0.01, RZc - 0.09), (0.54, 0.38, 0.025), m=POL_M), box('condcore', (0, RY - 0.01, RZc - 0.1), (0.5, 0.34, 0.02), m=FAN_M)])

# ------------------------------------------------------------------ fuel tank, steering, battery, brake booster
group('X_Tank', [box('tank', (0, 0.42, 1.62), (0.72, 0.24, 0.42), m=POL_M, bevel=0.03, segs=3), cyl('sender', (0.18, 0.55, 1.62), 0.05, 0.03, 'y', m=ENG_M),
                 tube('filler', [(0, 0.54, 1.55), (0, 0.66, 1.5), (0, 0.76, 1.48)], 0.03, RUB_M)])
st = [cyl('rack', (0, 0.3, FZ - 0.22), 0.03, 0.8, 'x', m=POL_M, verts=20)]
for sx in (-1, 1): st.append(cyl('rboot', (sx * 0.33, 0.3, FZ - 0.22), 0.04, 0.12, 'x', m=RUB_M, verts=16)); st.append(beam('tierod', (sx * 0.4, 0.3, FZ - 0.22), (sx * (TR - 0.15), 0.32, FZ - 0.12), 0.02, 0.02, POL_M))
SWz = DZ + 0.30
st.append(tube('shaft', [(-0.12, 0.3, FZ - 0.2), (-0.2, 0.42, -1.0), (-0.3, 0.55, -0.6)], 0.016, POL_M))
st.append(cyl('ujoint', (-0.2, 0.42, -1.0), 0.03, 0.05, 'x', m=POL_M, verts=12))
st.append(tube('column', [(-0.3, 0.55, -0.6), (-0.34, 0.9, SWz - 0.02)], 0.03, POL_M))
group('X_Steer', st)
group('X_Battery', [box('batt', (0.42, 0.55, -0.66), (0.25, 0.18, 0.17), m=mat('BattGrey', (0.22, 0.22, 0.24), rough=0.6), bevel=0.01),
                    box('batttop', (0.42, 0.655, -0.66), (0.25, 0.03, 0.17), m=RED_M, bevel=0.008),
                    cyl('termP', (0.36, 0.69, -0.66), 0.012, 0.03, 'y', m=RED_M), cyl('termN', (0.48, 0.69, -0.66), 0.012, 0.03, 'y', m=FAN_M)])
group('X_Booster', [box('booster', (-0.42, 0.56, -0.62), (0.18, 0.16, 0.16), m=RED_M, bevel=0.02), cyl('mc', (-0.42, 0.58, -0.76), 0.04, 0.14, 'z', m=ALU_M),
                    box('pump', (-0.4, 0.36, -0.7), (0.1, 0.1, 0.12), m=FAN_M, bevel=0.01)])
print('MECH OK')
