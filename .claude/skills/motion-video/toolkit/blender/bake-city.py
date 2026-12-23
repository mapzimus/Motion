# Downtown Boston in Blender: extrudes data/boston-massing.json, lights it with a low sun and a dim sky, bakes the light
# (sun, bounce, contact shadow) into vertex colours with Cycles, and exports a GLB for cfg.city in three/traffic.html.
# usage: BLENDER_PYTHON blender/bake-city.py data/boston-massing.json OUT.glb [SUN_AZ SUN_EL] [HEIGHT_SCALE] [SAMPLES]
#   BLENDER_PYTHON is any Python with the bpy wheel (uv venv -p 3.13 blend && uv pip install -p blend/bin/python bpy numpy).
# Units are metres around the model's lat0/lon0, x east, y north, z up (exported without the Y-up swap).
import bpy, json, math, sys, time
src, out = sys.argv[1:3]; az, el = [float(v) for v in (sys.argv[3:5] or (124, 9))]
EX = float(sys.argv[5]) if len(sys.argv) > 5 else 1.8; SPP = int(sys.argv[6]) if len(sys.argv) > 6 else 48
B = json.load(open(src)); T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
V, F = [], []
for b in B['buildings']:
    P = [(b['o'][i] / 10, -b['o'][i + 1] / 10) for i in range(0, len(b['o']), 2)]
    if len(P) < 3: continue
    if sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) < 0: P.reverse()
    h = max(3, b['h']) * EX; n = len(P); o = len(V); lv = [0, min(8, h * .3), h]
    for z in lv: V += [(x, y, z) for x, y in P]
    for k in range(2):
        for i in range(n): j = (i + 1) % n; F.append((o + k * n + i, o + k * n + j, o + (k + 1) * n + j, o + (k + 1) * n + i))
    F.append(tuple(o + 2 * n + i for i in range(n)))
me = bpy.data.meshes.new('city'); me.from_pydata(V, [], F); me.validate(); city = bpy.data.objects.new('city', me); sc.collection.objects.link(city)
mat = bpy.data.materials.new('wall'); mat.use_nodes = True; bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value = (.55, .56, .6, 1); bs.inputs['Roughness'].default_value = .75; me.materials.append(mat)
bpy.ops.mesh.primitive_plane_add(size=9000, location=(0, 0, -.2)); g = bpy.context.object; gm = bpy.data.materials.new('ground'); gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.03, .035, .05, 1); g.data.materials.append(gm)
L = bpy.data.lights.new('sun', 'SUN'); L.energy = 3.2; L.color = (1, .62, .34); L.angle = .03; s = bpy.data.objects.new('sun', L); sc.collection.objects.link(s)
s.rotation_euler = (math.radians(90 - el), 0, math.radians(180 - az))
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.16, .25, .5, 1); bg.inputs[1].default_value = .55
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.max_bounces = 3
ca = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
bpy.ops.object.select_all(action='DESELECT'); city.select_set(True); bpy.context.view_layer.objects.active = city
sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='COMBINED')
import numpy as np
a = np.empty(len(ca.data) * 4, np.float32); ca.data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :3]
print('baked light: mean %.3f, p5 %.3f, p95 %.3f' % (a.mean(), np.percentile(a, 5), np.percentile(a, 95)))
bpy.data.objects.remove(g); em = mat.node_tree; va = em.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Color'; em.links.new(va.outputs[0], bs.inputs['Base Color'])
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=False, use_selection=True, export_normals=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True)
print(f"{len(B['buildings'])} buildings, {len(F)} faces, {time.time() - T0:.0f} s")
