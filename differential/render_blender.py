"""python differential/render_blender.py -- OUT_DIR   (needs bpy and timeline.json)"""
import bpy, sys, os, math, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
FPS = 24
SHARD, SHARDS = int(os.environ.get("SHARD", 0)), int(os.environ.get("SHARDS", 1))
timeline = json.load(open("timeline.json"))
conv = lambda v: (float(v[0]), float(-v[2]), float(v[1]))   # y-up -> z-up
lin = lambda c: ((c / 255 + 0.055) / 1.055) ** 2.4

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 24
sc.cycles.max_bounces = 4
sc.cycles.use_denoising = True
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"

sc.world = bpy.data.worlds.new("sky")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes["Background"]
# blue sky fading to a pale horizon, so metal has something to reflect
nt = sc.world.node_tree
coord, split = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(coord.outputs["Generated"], split.inputs[0])
nt.links.new(split.outputs["Z"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].color = (lin(235), lin(232), lin(222), 1)
ramp.color_ramp.elements[1].position = 0.3
ramp.color_ramp.elements[1].color = (lin(100), lin(160), lin(225), 1)
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.9

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 2.5
sun.data.angle = math.radians(8)
sun.rotation_euler = (math.radians(35), math.radians(25), 0)
sc.collection.objects.link(sun)
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
fill.data.energy = 0.8
fill.data.use_shadow = False
fill.rotation_euler = (math.radians(70), math.radians(-30), 0)
sc.collection.objects.link(fill)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.sensor_fit = "HORIZONTAL"
sc.collection.objects.link(cam)
sc.camera = cam

import bmesh
import geometry as g

mats = {}
# scenery without outlines, so it stays soft behind the subject
NO_LINES = {g.HILL, g.HILL2, g.CLOUD, g.TRUNK, g.LEAF, g.LEAF2, g.AUTUMN, g.TUFT}
plain = bpy.data.collections.new("plain")
sc.collection.children.link(plain)
def material(color):
    if color in mats:
        return mats[color]
    m = bpy.data.materials.new(str(color))
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[lin(c) for c in color], 1)
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.15
    if color == g.CLOUD:
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        b.inputs["Emission Strength"].default_value = 0.5
    mats[color] = m
    return m

def add(name, verts, faces, color):
    # weld shared corners so outlines follow real edges, not every triangle
    index, welded, out = {}, [], []
    for f in faces:
        ids = []
        for k in f:
            key = tuple(round(x, 4) for x in verts[k])
            if key not in index:
                index[key] = len(welded)
                welded.append(verts[k])
            ids.append(index[key])
        if len(set(ids)) == len(ids):
            out.append(ids)
    me = bpy.data.meshes.new(name)
    me.from_pydata(welded, [], out)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material(color))
    ob = bpy.data.objects.new(name, me)
    (plain if color in NO_LINES else sc.collection).objects.link(ob)
    return ob

# cartoon outlines
sc.render.use_freestyle = True
sc.render.line_thickness = 0.7
layer = sc.view_layers[0]
layer.use_freestyle = True
fs = layer.freestyle_settings
fs.crease_angle = math.radians(125)
lines = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("outline")
if lines.linestyle is None:
    lines.linestyle = bpy.data.linestyles.new("ink")
lines.linestyle.color = (0.07, 0.05, 0.1)
lines.select_by_collection = True
lines.collection = plain
lines.collection_negation = "EXCLUSIVE"
lines.select_silhouette = True
lines.select_crease = True
lines.select_border = False

made = []
for i in range(SHARD, int(timeline[-1][1] * FPS), SHARDS):
    st = scenes.state(i / FPS, timeline)
    for ob in made:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    made = []
    for tris, color, _ in st["items"]:
        verts = [conv(v) for tri in tris for v in tri]
        made.append(add("m", verts, [(k, k + 1, k + 2) for k in range(0, len(verts), 3)], color))
    z = st["floor_y"]
    made.append(add("floor", [(-60, -60, z), (60, -60, z), (60, 60, z), (-60, 60, z)],
                    [(0, 1, 2, 3)], st["floor"]))
    cam.data.angle = math.radians(st["fov"])
    cam.location = conv(st["eye"])
    cam.rotation_euler = (Vector(conv(st["target"])) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, f"{i:04d}.png")
    bpy.ops.render.render(write_still=True)
