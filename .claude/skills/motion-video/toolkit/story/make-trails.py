# Long-exposure trails for three/story.html: every recorded path in a window as short segments that carry their own clock time,
# so the page can draw them growing. usage: python3 story/make-trails.py OUT_PREFIX NAME=YYYY-MM-DDTHH:MM,HOURS ... -- VEH.json ... -- PLANES.json ...
# Writes OUT_PREFIX-NAME.bin (little endian): uint32 n, float32[n][8] = x0 y0 z0 x1 y1 z1 t0 t1 (metres on the page's plane, seconds into the window),
# uint8[n][4] = r g b mode (0 train, 1 bus, 2 plane, 3 ferry, and the Blue Line shuttle buses, drawn in blue so they can be shown on their own). Prints the counts per mode.
import collections, json, math, struct, sys
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
a = sys.argv[1:]; i = a.index('--'); j = a.index('--', i + 1); pre = a[0]; vf, pf = a[i + 1:j], a[j + 1:]
ZN = ZoneInfo('America/New_York'); W = {}
for w in a[1:i]: k, v = w.split('='); d, h = v.split(','); t = datetime.fromisoformat(d).replace(tzinfo=ZN).timestamp(); W[k] = (t, t + float(h) * 3600)
LON0, LAT0 = -71.055, 42.353; M = 40075016.686 * math.cos(math.radians(LAT0)); my = lambda la: (1 - np.log(np.tan(np.radians(la)) + 1 / np.cos(np.radians(la))) / np.pi) / 2; Y0 = my(LAT0)
WX = lambda lo, la: ((np.asarray(lo) - LON0) / 360 * M, -(my(np.asarray(la)) - Y0) * M)
COL = {'red': (255, 47, 34), 'orange': (255, 138, 0), 'blue': (63, 140, 255), 'green': (18, 208, 106), 'cr': (196, 95, 216), 'ferry': (79, 224, 216), 'bus': (255, 174, 0)}; ICE = (207, 230, 255); HELI = {'B06', 'B407', 'EC35', 'EC45', 'A139', 'AS50', 'R44', 'R22', 'H60', 'S76', 'B429', 'EC30', 'A109', 'B505', 'R66'}
OUT = {k: ([], []) for k in W}; cnt = collections.Counter(); seen = set()
def emit(T, x, y, z, c, m, lo, hi):   # T is absolute seconds
    d = np.hypot(np.diff(x), np.diff(y)); ok = (d > lo) & (d < hi)
    for k, (w0, w1) in W.items():
        s = ok & (T[:-1] >= w0) & (T[1:] <= w1)
        if not s.any(): continue
        OUT[k][0].append(np.c_[x[:-1], y[:-1], z[:-1], x[1:], y[1:], z[1:], T[:-1] - w0, T[1:] - w0][s].astype('<f4')); OUT[k][1].append(np.tile(np.array([*c, m], np.uint8), (int(s.sum()), 1))); cnt[k, m] += int(s.sum())
for f in vf:
    D = json.load(open(f)); t0 = D['t0'] / 1000; G = {}
    for k, p in D['shapes'].items():
        lo, la = np.array(p[0::2]) / 1e5, np.array(p[1::2]) / 1e5; G[k] = (*WX(lo, la), np.r_[0, np.cumsum(np.hypot(np.diff(lo) * 82230, np.diff(la) * 111070))])
    for v in D['veh']:
        st = 2 if v['sh'] else 3; t = np.array(v['p'][0::st], float); key = (v['v'], v['r'], int(t0 + t[0]))
        if key in seen or t[-1] - t[0] < 30: continue
        seen.add(key); g = np.arange(t[0], t[-1], 12.0)
        if v['sh']:
            q = np.array(v['p'][1::2], float); s = (np.interp(g - 10, t, q) + 2 * np.interp(g, t, q) + np.interp(g + 10, t, q)) / 4; X, Y, S = G[v['sh']]; x, y = np.interp(s, S, X), np.interp(s, S, Y)
        else: x, y = WX(np.interp(g, t, np.array(v['p'][1::3]) / 1e5), np.interp(g, t, np.array(v['p'][2::3]) / 1e5))
        if v['r'] == 'Shuttle-Generic-Blue': emit(g + t0, x, y, np.full(len(g), 3.0), (70, 150, 255), 3, 4, 700); continue
        emit(g + t0, x, y, np.full(len(g), 3.0), COL[v['m']], 1 if v['m'] == 'bus' else 3 if v['m'] == 'ferry' else 0, 4, 700)
def cr(t, a, g):
    i = np.clip(np.searchsorted(t, g, 'right') - 1, 0, len(t) - 2); i0, i3 = np.maximum(0, i - 1), np.minimum(len(t) - 1, i + 2); dt = t[i + 1] - t[i]; u = (g - t[i]) / dt
    m1 = (a[i + 1] - a[i0]) / (t[i + 1] - t[i0]) * dt; m2 = (a[i3] - a[i]) / (t[i3] - t[i]) * dt; return (2 * u**3 - 3 * u**2 + 1) * a[i] + (u**3 - 2 * u**2 + u) * m1 + (3 * u**2 - 2 * u**3) * a[i + 1] + (u**3 - u**2) * m2
for f in pf:
    D = json.load(open(f)); t0 = D['t0'] / 1000
    for v in D['tracks']:
        P = np.array(v['p'], float).reshape(-1, 5); t = P[:, 0] / 10; key = (v['id'], int(t0 + t[0]))
        if key in seen or len(t) < 4: continue
        seen.add(key); x, y = WX(P[:, 1] / 1e5, P[:, 2] / 1e5); z = P[:, 3] * .3048; z = (np.r_[z[0], z[:-1]] + 2 * z + np.r_[z[1:], z[-1]]) / 4; g = np.arange(t[0], t[-1], 4.0); air = np.interp(g, t, P[:, 4]) < .5
        x, y, z = cr(t, x, g), cr(t, y, g), np.maximum(4, cr(t, z, g)); x = np.where(air | (np.r_[0, np.hypot(np.diff(x), np.diff(y))] > 110), x, np.nan)   # flying, or fast on the runway; no taxiing
        emit(g + t0, x, y, z, (255, 214, 140) if v['ty'] in HELI else ICE, 2, 20, 2500)
for k, (A, B) in OUT.items():
    A, B = np.concatenate(A), np.concatenate(B); o = np.argsort(A[:, 6], kind='stable'); open(f'{pre}-{k}.bin', 'wb').write(struct.pack('<I', len(A)) + A[o].tobytes() + B[o].tobytes()); print(k, len(A), 'segments', {n: cnt[k, m] for m, n in enumerate(('train', 'bus', 'plane', 'ferry'))}, '%.0f MB' % (len(A) * 36 / 1e6))
