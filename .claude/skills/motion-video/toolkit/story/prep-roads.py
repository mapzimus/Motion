# Directed highway centrelines (OpenStreetMap) with the 511 speed class sampled along them at chosen snapshots.
# usage: python3 story/prep-roads.py OSM_ROADS.json TRAFFIC_DIR OUT.json NAME=MMDD-HH/HHMM ...
# OUT = {step, snaps: [names], ch: [{k: rank, n: lanes, b: bridge flags string, p: [lon*1e5, lat*1e5, ...], c: ['1123...', one string per snapshot]}]}
# k: 0 motorway, 1 ramp, 2 trunk/primary. Classes: 1 free, 2 slow, 3 jammed, 4 stop and go. Points every STEP metres, in travel direction.
import collections, json, math, os, sys
import numpy as np
from PIL import Image
src, tdir, out = sys.argv[1:4]; snaps = [a.split('=') for a in sys.argv[4:]]; STEP = 30; KX, KY = 82230., 111070.
PAL = np.array([[36, 157, 116], [240, 240, 32], [192, 0, 0], [64, 0, 0]], float); Z = 12; TX = 256 * 2 ** Z
W = []
for w in json.load(open(src))['elements']:
    t = w['tags']; h = t['highway']; k = 0 if h == 'motorway' else 1 if h.endswith('_link') else 2; g = [(p['lon'], p['lat']) for p in w['geometry']]
    one = t.get('oneway') == 'yes' or h.startswith('motorway'); br = 1 if t.get('bridge') and t['bridge'] != 'no' else 2 if t.get('tunnel') and t['tunnel'] != 'no' else 0
    n = int(''.join(c for c in t.get('lanes', '')[:1] if c.isdigit()) or (3 if k == 0 else 1)); nm = t.get('ref') or t.get('name') or ''
    W.append((k, nm, n if one else max(1, n // 2), br, g)); 
    if not one: W.append((k, nm, max(1, n // 2), br, g[::-1]))
head = collections.defaultdict(list)
for i, w in enumerate(W): head[w[4][0]].append(i)
done = [False] * len(W); hasprev = set()
def nxt(i):
    w = W[i]; e = w[4][-1]; a = w[4][-2]; best = None
    for j in head.get(e, []):
        if done[j] or W[j][0] != w[0]: continue
        b = W[j][4][1]; v = np.array([e[0] - a[0], (e[1] - a[1]) * 1.35]); u = np.array([b[0] - e[0], (b[1] - e[1]) * 1.35]); c = v @ u / (np.hypot(*v) * np.hypot(*u) + 1e-15) + (.3 if W[j][1] == w[1] else 0)
        if c > .75 and (best is None or c > best[0]): best = (c, j)
    return best and best[1]
tails = collections.Counter((w[0], w[4][-1]) for w in W); order = sorted(range(len(W)), key=lambda i: tails[(W[i][0], W[i][4][0])])
ch = []
for i in order:
    if done[i]: continue
    done[i] = True; seq = [i]; j = nxt(i)
    while j is not None: done[j] = True; seq.append(j); j = nxt(j)
    P, B, n = [], [], []
    for q in seq:
        g = W[q][4]
        for a in (g if not P else g[1:]): P.append(a); B.append(W[q][3])
        n.append(W[q][2])
    q = np.array(P) * (KX, KY); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    if d[-1] < 60: continue
    s = np.linspace(0, d[-1], max(2, int(d[-1] / STEP) + 1)); ch.append([W[i][0], int(round(np.mean(n))), np.c_[np.interp(s, d, q[:, 0]), np.interp(s, d, q[:, 1])], ''.join(str(B[k]) for k in np.clip(np.searchsorted(d, s), 0, len(B) - 1))])
cache = {}
def tile(f, x, y):
    if (f, x, y) not in cache:
        p = f'{tdir}/{f}/z{Z}_{x}_{y}.png'
        if os.path.exists(p):
            a = np.asarray(Image.open(p).convert('RGBA')); D = ((a[..., None, :3].astype(float) - PAL) ** 2).sum(-1); k = D.argmin(-1) + 1; k[(a[..., 3] < 128) | (D.min(-1) > 3600)] = 0
        else: k = np.zeros((256, 256), int)
        cache[f, x, y] = k
    return cache[f, x, y]
def px(lo, la): return (lo + 180) / 360 * TX, (1 - math.log(math.tan(math.radians(la)) + 1 / math.cos(math.radians(la))) / math.pi) / 2 * TX
O = []
for k, n, q, b in ch:
    t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; r = q + np.c_[t[:, 1], -t[:, 0]] * 22  # sample on the travel side of the centreline
    C = []
    for _, f in snaps:
        c = []
        for x, y in r:
            X, Y = px(x / KX, y / KY); v = collections.Counter()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1): z = int(tile(f, int(X + dx) // 256, int(Y + dy) // 256)[int(Y + dy) % 256, int(X + dx) % 256]); v[z] += (2 if dx == dy == 0 else 1) if z else 0
            c.append(v.most_common(1)[0][0] if v and max(v.values()) else 0)
        c = np.array(c); nz = np.flatnonzero(c)
        if len(nz): c = c[nz[np.abs(np.arange(len(c))[:, None] - nz).argmin(1)]]   # fill holes from the nearest reading
        else: c[:] = 1
        for _ in range(2): c = np.array([np.median(c[max(0, i - 2):i + 3]) for i in range(len(c))]).astype(int)
        C.append(''.join(map(str, c)))
    O.append({'k': k, 'n': n, 'b': b, 'p': [round(v * 1e5) for x, y in q for v in (x / KX, y / KY)], 'c': C})
json.dump({'step': STEP, 'snaps': [s[0] for s in snaps], 'ch': O}, open(out, 'w'), separators=(',', ':'))
for i, s in enumerate(snaps):
    m = [c for o in O if o['k'] == 0 for c in o['c'][i]]; print(s[0], 'highway slow or worse %.0f%%' % (100 * sum(c > '1' for c in m) / len(m)))
print(len(O), 'chains')
