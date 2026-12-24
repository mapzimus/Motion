# Planes near Logan from record-bos.py. usage: python3 story/prep-planes.py REC_DIR OUT.json MMDD-HH ...
# OUT = {t0, tracks: [{id, f, ty, p: [dt_s*10, lon*1e5, lat*1e5, ft, ground, ...]}], ev: [[kind, dt_s, track, runway_heading]]}; fix times are poll time minus seen_pos.
# Reported altitude is barometric, so it is off by the day's pressure. Each day is corrected so that planes rolling on a Logan runway sit at 0 ft.
import collections, json, math, sys
rec, out, hrs = sys.argv[1], sys.argv[2], sys.argv[3:]; F = collections.defaultdict(dict); info = {}; t0 = None
km = lambda lo, la: math.hypot((lo + 71.0096) * 82.2, (la - 42.3656) * 111)
for h in hrs:
    for l in open(f'{rec}/{h}/planes.jsonl'):
        j = json.loads(l); t0 = t0 or j['t']
        for r in j['d']:
            if r[3] is None: continue
            t = round(j['t'] - (r[8] or 0), 1); F[r[0]][t] = (r[1], r[2], 0 if r[3] == 'ground' else r[3], 1 if r[3] == 'ground' else 0, r[4], r[5]); info[r[0]] = (r[6], r[7])
RW = [((r['a'][0] * 82230, r['a'][1] * 111070), (r['b'][0] * 82230, r['b'][1] * 111070)) for r in json.load(open('data/airport.json'))['runways'] if r['w'] > 40]
def rolling(lo, la):
    for a, b in RW:
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); px, py = lo * 82230 - a[0], la * 111070 - a[1]; t = (px * dx + py * dy) / L / L
        if .3 < t < .7 and abs(px * dy - py * dx) / L < 12: return True
import statistics
low = collections.defaultdict(list)
for d in F.values():
    for t, p in d.items():
        if not p[3] and p[2] < 700 and (p[5] or 999) < 125 and rolling(p[0], p[1]): low[int((t - 18000) // 86400)].append(p[2])
OFF = {k: statistics.median(v) for k, v in low.items()}; print('barometric offset by day, ft:', {k: (v, len(low[k])) for k, v in OFF.items()})
for d in F.values():
    for t in d: p = d[t]; d[t] = (p[0], p[1], 0 if p[3] else max(0, p[2] - OFF.get(int((t - 18000) // 86400), 0)), *p[3:])
tr, ev = [], []
for k, d in F.items():
    ts = sorted(d); runs = [[ts[0]]]
    for t in ts[1:]: (runs.append([t]) if t - runs[-1][-1] > 60 else runs[-1].append(t) if t - runs[-1][-1] > 3 else None)
    for R in runs:
        if len(R) < 4 or min(d[t][2] for t in R) > 14000: continue
        P = [d[t] for t in R]; i = len(tr); tr.append({'id': k, 'f': info[k][0], 'ty': info[k][1], 'p': [v for t, p in zip(R, P) for v in (round((t - t0) * 10), round(p[0] * 1e5), round(p[1] * 1e5), p[2], p[3])]})
        for a in range(1, len(P)):
            if P[a][3] != P[a - 1][3] and km(P[a][0], P[a][1]) < 4: q = P[a - 1] if P[a][3] else P[a]; ev.append(['arr' if P[a][3] else 'dep', round(R[a] - t0), i, round(q[4] or 0)])
json.dump({'t0': t0 * 1000, 'tracks': tr, 'ev': sorted(ev, key=lambda e: e[1])}, open(out, 'w'), separators=(',', ':'))
print(len(tr), 'tracks', collections.Counter(e[0] for e in ev))
