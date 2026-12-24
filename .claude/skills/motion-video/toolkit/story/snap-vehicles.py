# Put record-bos.py vehicles on their MBTA route shapes, so they follow streets and tracks between GPS fixes.
# usage: python3 story/snap-vehicles.py REC_DIR SHAPES_JSON OUT.json MMDD-HH[,MMDD-HH...] ...   (each argument is one continuous window)
# OUT = {shapes: {id: [lon*1e5, lat*1e5, ...]}, veh: [{m, r, v, sh, p: [dt_s, metres along shape, ...] or [dt_s, lon*1e5, lat*1e5, ...], c: [dt_s, level, ...]}], t0}
# A vehicle whose fixes sit more than 45 m (median) from every shape of its route keeps its raw positions (sh null).
import json, math, sys, collections
import numpy as np
rec, shp, out = sys.argv[1:4]; wins = [w.split(',') for w in sys.argv[4:]]
SH = json.load(open(shp)); G = SH.pop('_groups'); KX, KY = 82230., 111070.
xy = lambda a: np.asarray(a, float) * (KX, KY)
geo = {}
for k, p in SH.items():
    q = xy(p); d = np.hypot(*np.diff(q, axis=0).T); keep = np.r_[True, d > .01]; q = q[keep]; d = np.hypot(*np.diff(q, axis=0).T)
    if len(q) > 1: geo[k] = (q, np.r_[0, np.cumsum(d)])
def mode(r):
    r = r or ''
    return 'red' if r in ('Red', 'Mattapan') else 'orange' if r == 'Orange' else 'blue' if r == 'Blue' else 'green' if r.startswith('Green') else 'cr' if r.startswith('CR-') else 'ferry' if r.startswith('Boat') else 'bus'
LV = {'MANY_SEATS_AVAILABLE': 0, 'EMPTY': 0, 'FEW_SEATS_AVAILABLE': 1, 'FULL': 2, 'STANDING_ROOM_ONLY': 2, 'CRUSHED_STANDING_ROOM_ONLY': 2}
def proj(P, g):  # every point against every segment -> distance and arc length matrices
    q, c = g; a, b = q[:-1], q[1:]; ab = b - a; L2 = (ab ** 2).sum(1)
    t = np.clip(((P[:, None] - a) * ab).sum(2) / L2, 0, 1); near = a + t[..., None] * ab
    return np.hypot(*np.moveaxis(P[:, None] - near, 2, 0)), c[:-1] + t * np.sqrt(L2)
veh = []; used = set(); st = collections.Counter(); T0 = None
for win in wins:
    fx = collections.defaultdict(list)
    for h in win:
        for line in open(f'{rec}/{h}/mbta.jsonl'):
            j = json.loads(line); T0 = T0 or j['t']
            for r in j['d']:
                if r[1] is not None: fx[(r[0], r[3], r[4])].append((j['t'], r[1], r[2], LV.get(r[9], -1) if len(r) > 9 else -1))
    for (vid, route, trip), F in fx.items():
        F.sort(); runs = [[F[0]]]
        for f in F[1:]: (runs.append([f]) if f[0] - runs[-1][-1][0] > 240 else runs[-1].append(f))
        for R in runs:
            K = [R[0]]
            for f in R[1:]:
                if abs(f[1] - K[-1][1]) + abs(f[2] - K[-1][2]) > 1e-5: K.append(f)
            K.append((R[-1][0], K[-1][1], K[-1][2], R[-1][3])) if R[-1][0] > K[-1][0] else None
            if len(K) < 3: continue
            P = xy([f[1:3] for f in K]); t = np.array([f[0] for f in K], float); m = mode(route); best = None
            smp = P[:: max(1, len(P) // 14)]
            for s in G.get(route, []):
                g = geo.get(s)
                if g is None: continue
                d, a = proj(smp, g); md = np.median(d.min(1)); ar = a[np.arange(len(smp)), d.argmin(1)]
                back = (np.diff(ar) < -60).mean(); sc = md + 400 * back
                if best is None or sc < best[0]: best = (sc, s, md)
            c = []
            for f in R:
                if not c or c[-1] != f[3]: c += [int(f[0] - T0), f[3]]
            if all(x == -1 for x in c[1::2]): c = []
            o = {'m': m, 'r': route, 'v': vid, 'c': c}
            if best and best[0] < (45 if m == 'bus' else 160):
                D, A = proj(P, geo[best[1]]); s = None; pts = []
                for i in range(len(P)):
                    if s is None: w = D[i]
                    else:
                        dt = max(1, t[i] - t[i - 1]); vmax = 22 if m == 'bus' else 32
                        w = D[i] + np.maximum(0, s - 25 - A[i]) * 1.5 + np.maximum(0, A[i] - s - vmax * dt - 60) * 1.5
                    k = int(w.argmin()); s = A[i, k] if s is None else max(s, A[i, k]); pts += [int(t[i] - T0), round(float(s), 1)]
                o.update(sh=best[1], p=pts); used.add(best[1]); st[m + ' snapped'] += 1
            else: o.update(sh=None, p=[v for f in K for v in (int(f[0] - T0), round(f[1] * 1e5), round(f[2] * 1e5))]); st[m + ' raw'] += 1
            veh.append(o)
json.dump({'t0': T0 * 1000, 'shapes': {k: [round(v * 1e5) for p in SH[k] for v in p] for k in used}, 'veh': veh}, open(out, 'w'), separators=(',', ':'))
print(len(veh), 'runs', dict(st))
