# The whole low-flight area in Blender: downtown with real heights (boston-massing.json) plus MassGIS footprints around it
# with heights estimated from footprint size. Cycles bakes two lights into every corner: dawn sun, and plain sky for dusk.
# usage: BLENDER_PYTHON story/bake-boston.py boston-massing.json ma.json OUT.bin SUN_AZ SUN_EL [SAMPLES]
# OUT.bin (little endian): uint32 header length, JSON header {cells: [{nv, ni}]}, then per cell: float32 xyz[nv], uint8 [dawn r,g,b, sky][nv], int8 [normal x,y,z, building tint][nv], uint32 index[ni].
# Metres around 42.353, -71.055 on the page's mercator plane (x east, y north, z up).
import bpy, json, math, struct, sys, time, collections
import numpy as np
# SUBWAY (env) = a snap-vehicles.py file: buildings standing on surface subway track are left out, so trains don't run through them.
import os
mass, ma, out = sys.argv[1:4]; az, el = float(sys.argv[4]), float(sys.argv[5]); SPP = int(sys.argv[6]) if len(sys.argv) > 6 else 24
LON0, LAT0 = -71.055, 42.353; M = 40075016.686 * math.cos(math.radians(LAT0)); my = lambda la: (1 - math.log(math.tan(math.radians(la)) + 1 / math.cos(math.radians(la))) / math.pi) / 2; Y0 = my(LAT0)
W = lambda lo, la: ((lo - LON0) / 360 * M, -(my(la) - Y0) * M)
T = time.time(); BL = []; B = json.load(open(mass)); kx = math.cos(math.radians(B['lat0'])) * 111320
for b in B['buildings']: BL.append(([W(B['lon0'] + b['o'][i] / 10 / kx, B['lat0'] - b['o'][i + 1] / 10 / 110540) for i in range(0, len(b['o']), 2)], max(3, b['h'])))
x0, y0 = W(B['lon0'] + B['box'][0] / kx, B['lat0'] + B['box'][2] / 110540); x1, y1 = W(B['lon0'] + B['box'][1] / kx, B['lat0'] + B['box'][3] / 110540); nd = len(BL)
for a, rings in json.load(open(ma)):
    P = [W(*p[:2]) for p in rings[0]]; P = P[:-1] if P[0] == P[-1] else P
    if len(P) < 3: continue
    cx, cy = np.mean(P, 0); A = abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2
    if (x0 < cx < x1 and y0 < cy < y1) or A < 55: continue
    r = (int(abs(cx) * 7 + abs(cy) * 13) % 100) / 100; BL.append((P, 7.5 + 3.5 * r if A < 260 else 9 + 5 * r if A < 900 else 11 + 9 * r if A < 5000 else 10 + 5 * r))
TK = collections.defaultdict(list)
if os.environ.get('SUBWAY'):
    d = json.load(open(os.environ['SUBWAY'])); use = {v['sh'] for v in d['veh'] if v['sh'] and v['m'] in ('red', 'orange', 'blue', 'green')}
    for k in use:
        q = d['shapes'][k]; P = [W(q[i] / 1e5, q[i + 1] / 1e5) for i in range(0, len(q), 2)]
        for a, b in zip(P, P[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 5))
            for i in range(n): x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; TK[int(x // 50), int(y // 50)].append((x, y))
    # downtown (the tunnels) keeps its buildings, except beside the Lechmere viaduct and the Longfellow
    r = [(W(-71.0785, 42.3650), W(-71.0640, 42.3716)), (W(-71.0858, 42.3600), W(-71.0693, 42.3635))]; tun = (W(-71.0800, 42.3400), W(-71.0540, 42.3660)); kend = (W(-71.1100, 42.3560), W(-71.0850, 42.3900))
    IN = lambda p, b: b[0][0] < p[0] < b[1][0] and b[0][1] < p[1] < b[1][1]
    def blocked(P):
        xs, ys = [p[0] for p in P], [p[1] for p in P]; c = (sum(xs) / len(xs), sum(ys) / len(ys))
        if (IN(c, tun) or IN(c, kend)) and not any(IN(c, b) for b in r): return False
        for gx in range(int((min(xs) - 4) // 50), int((max(xs) + 4) // 50) + 1):
            for gy in range(int((min(ys) - 4) // 50), int((max(ys) + 4) // 50) + 1):
                for x, y in TK.get((gx, gy), ()):
                    s = False
                    for i in range(len(P)):
                        (x1, y1), (x2, y2) = P[i - 1], P[i]
                        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: s = not s
                        L = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1; u = max(0, min(1, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / L))
                        if (x1 + (x2 - x1) * u - x) ** 2 + (y1 + (y2 - y1) * u - y) ** 2 < 9: return True
                    if s: return True
        return False
    keep = [not blocked(P) for P, _ in BL]; nd = sum(keep[:nd]); print('left out on track:', keep.count(False)); BL = [b for b, k in zip(BL, keep) if k]
V, F, C, BI = [], [], [], []
for i, (P, h) in enumerate(BL):
    if sum(P[k - 1][0] * P[k][1] - P[k][0] * P[k - 1][1] for k in range(len(P))) < 0: P = P[::-1]
    n, o = len(P), len(V); lv = [0, min(9, h * .35), h] if i < nd and h > 14 else [0, h]; cell = (math.floor(P[0][0] / 1100), math.floor(P[0][1] / 1100))
    for z in lv: V += [(x, y, z) for x, y in P]
    for k in range(len(lv) - 1):
        for j in range(n): q = (j + 1) % n; F.append((o + k * n + j, o + k * n + q, o + (k + 1) * n + q, o + (k + 1) * n + j)); C.append(cell)
    F.append(tuple(o + (len(lv) - 1) * n + j for j in range(n))); C.append(cell); BI += [i] * (len(F) - len(BI))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('city'); me.from_pydata(V, [], F); city = bpy.data.objects.new('city', me); sc.collection.objects.link(city)
def mat(c):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .85; return m
me.materials.append(mat((.6, .6, .62))); bpy.ops.mesh.primitive_plane_add(size=60000, location=(0, 0, -.3)); bpy.context.object.data.materials.append(mat((.05, .055, .07)))
L = bpy.data.lights.new('sun', 'SUN'); L.energy = 4; L.color = (1, .58, .3); L.angle = .02; s = bpy.data.objects.new('sun', L); sc.collection.objects.link(s); s.rotation_euler = (math.radians(90 - el), 0, math.radians(180 - az))
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.max_bounces = 2; sc.render.bake.target = 'VERTEX_COLORS'
bpy.ops.object.select_all(action='DESELECT'); city.select_set(True); bpy.context.view_layer.objects.active = city; N = len(me.loops)
def bake(name, sky, k, sun):
    bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = k; L.energy = sun; a = me.color_attributes.new(name, 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = a; me.color_attributes.render_color_index = len(me.color_attributes) - 1
    bpy.ops.object.bake(type='COMBINED'); v = np.empty(N * 4, np.float32); a.data.foreach_get('color', v); return v.reshape(-1, 4)[:, :3]
dawn = bake('dawn', (.3, .4, .68), .55, 4); sky = bake('sky', (1, 1, 1), 1, 0); print('baked %.0f s' % (time.time() - T), 'dawn mean', dawn.mean(0).round(3), 'p95', np.percentile(dawn, 95, 0).round(2), 'sky mean', sky.mean().round(3))
ls = np.empty(len(me.polygons), np.int32); lt = ls.copy(); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); vi = np.empty(N, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.array(V, np.float32)[vi]
me.calc_loop_triangles(); nt = len(me.loop_triangles); tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tp = np.empty(nt, np.int32); me.loop_triangles.foreach_get('polygon_index', tp)
fn = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', fn); hs = (np.array(BI) * 7919 % 251 - 125).astype(np.int8); nrm = np.c_[np.round(fn.reshape(-1, 3) * 127).astype(np.int8), hs][np.repeat(np.arange(len(BI)), lt)]
enc = lambda c: (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8); col = np.c_[enc(dawn), enc(sky.mean(1, keepdims=True))]
ids = {c: i for i, c in enumerate(dict.fromkeys(C))}; pc = np.array([ids[c] for c in C]); lc = np.repeat(pc, lt); tc = pc[tp]; tl = tl.reshape(-1, 3); blobs, H = [], []; remap = np.empty(N, np.uint32)
for i in range(len(ids)):
    k = np.flatnonzero(lc == i); remap[k] = np.arange(len(k)); ix = remap[tl[tc == i]].astype(np.uint32); H.append({'nv': len(k), 'ni': ix.size}); blobs += [co[k].tobytes(), col[k].tobytes(), nrm[k].tobytes(), ix.tobytes()]
hd = json.dumps({'cells': H}).encode(); hd += b' ' * (-len(hd) % 4)
open(out, 'wb').write(struct.pack('<I', len(hd)) + hd + b''.join(blobs)); print(len(BL), 'buildings', N, 'corners', nt, 'triangles', len(H), 'cells, %.0f s' % (time.time() - T))
