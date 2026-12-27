"""blender -b --python-exit-code 1 --python differential/render_blender.py -- OUT_DIR"""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geometry as g

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
FPS, T0, T1 = 24, 5.0, 9.0          # test clip: straight road, then the turn
conv = lambda v: (float(v[0]), float(-v[2]), float(v[1]))   # y-up -> z-up
lin = lambda c: ((c / 255 + 0.055) / 1.055) ** 2.4

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 16
sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"

world = bpy.data.worlds.new("sky")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (lin(190), lin(215), lin(232), 1)
bg.inputs["Strength"].default_value = 0.8

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 2.0
sun.rotation_euler = (math.radians(40), math.radians(25), 0)
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.sensor_fit = "HORIZONTAL"
cam.data.angle = math.radians(35)
sc.collection.objects.link(cam)
sc.camera = cam

mats = {}
def material(color):
    if color not in mats:
        m = bpy.data.materials.new(str(color))
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*[lin(c) for c in color], 1)
        b.inputs["Roughness"].default_value = 0.8
        mats[color] = m
    return mats[color]

made = []
for n, i in enumerate(range(int(T0 * FPS), int(T1 * FPS))):
    t = i / FPS
    for ob in made:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    made = []
    parts, _, _ = g.diff(t)
    for tris, color, _flat in parts.items:
        me = bpy.data.meshes.new("m")
        verts = [conv(v) for tri in tris for v in tri]
        me.from_pydata(verts, [], [(k, k + 1, k + 2) for k in range(0, len(verts), 3)])
        me.materials.append(material(color))
        ob = bpy.data.objects.new("o", me)
        sc.collection.objects.link(ob)
        made.append(ob)
    a = min((t - 4) / 2.4, 1)
    cam.location = conv((5.4 - 1.2 * a, 4.4, 8.4))
    cam.rotation_euler = (Vector(conv((0, -0.1, 0))) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, f"{n:04d}.png")
    bpy.ops.render.render(write_still=True)
