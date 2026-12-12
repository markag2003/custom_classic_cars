import bpy, math, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/bl/work/split63.blend')
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = int(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else 24
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 800, 450
sc.view_settings.view_transform = 'AgX'
sc.cycles.max_bounces = 6
# world: soft studio gradient
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes['Background']
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (0.01, 0.01, 0.012, 1)
ramp.color_ramp.elements[1].position = 0.56; ramp.color_ramp.elements[1].color = (0.9, 0.9, 0.92, 1)
e = ramp.color_ramp.elements.new(0.75); e.color = (0.03, 0.03, 0.035, 1)
nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
# floor
bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.active_object
fm = bpy.data.materials.new('Floor'); fm.use_nodes = True
fb = fm.node_tree.nodes['Principled BSDF']; fb.inputs['Base Color'].default_value = (0.02, 0.02, 0.022, 1); fb.inputs['Roughness'].default_value = 0.18
fl.data.materials.append(fm)
# lights: big overhead softbox + side strips
def area(name, loc, rot, size, power, shape='RECTANGLE', sy=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.shape = shape; l.size = size
    if sy: l.size_y = sy
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
area('top', (0, 0, 5), (0, 0, 0), 5, 1600, sy=7)
area('sideL', (-5, 0, 1.6), (0, -math.radians(90), 0), 0.5, 900, sy=8)
area('sideR', (5, 0, 1.6), (0, math.radians(90), 0), 0.5, 900, sy=8)
area('front', (0, 7, 2.5), (math.radians(-70), 0, 0), 3, 500, sy=1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
views = {
  'front34': ((-4.2, 5.6, 2.6), (0, 0.2, 0.55)),
  'side': ((-8.5, 0.0, 0.95), (0, 0.0, 0.6)),
  'rear34': ((-4.0, -6.0, 2.4), (0, -0.4, 0.6)),
  'front': ((0, 7.5, 2.8), (0, 0.5, 0.5)),
  'wheel': ((-2.2, 1.9, 0.5), (-0.74, 1.40, 0.33)),
}
which = [a for a in sys.argv[sys.argv.index('--') + 2:]] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 2 else list(views)
for n in which:
    loc, tgt = views[n]
    cam.location = loc
    d = Vector(tgt) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'/home/claude/bl/work/r_{n}.png'
    bpy.ops.render.render(write_still=True)
    print('rendered', n)
