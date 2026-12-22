# Turn record-bos.py MBTA polls into per-vehicle tracks for three/traffic.html (cfg.transit).
# usage: python3 prep-mbta.py REC_DIR OUT_JSON
# Output {t0, counts: [[t_ms, buses, subway, commuter, all]...] raw per poll, tracks: [[mode, route, [dt_s, lon*1e5, lat*1e5, ...], crowd], ...]}; dt_s is seconds since t0.
# crowd is [dt_s, level, ...], one pair per change: 0 many seats, 1 few seats, 2 standing or full, -1 not reported. It is [] for
# tracks that never report, and for recordings made before record-bos.py saved occupancy (9-column rows still work).
# Mode from the route id: subway lines (red/orange/blue/green/mattapan), cr (commuter rail), ferry, bus (everything else,
# shuttles included). Cleaning: a fix that repeats the previous position is dropped (stale), a fix implying more than
# 45 m/s (bus, ferry) or 60 m/s (rail) from the last kept one is dropped, and a track splits after a gap over 5 minutes.
import glob, json, math, sys
rec, out = sys.argv[1], sys.argv[2]
def mode(r):
    if not r: return 'bus'
    if r == 'Red': return 'red'
    if r == 'Mattapan': return 'red'
    if r == 'Orange': return 'orange'
    if r == 'Blue': return 'blue'
    if r.startswith('Green'): return 'green'
    if r.startswith('CR-'): return 'cr'
    if r.startswith('Boat'): return 'ferry'
    return 'bus'
LEVEL = {'MANY_SEATS_AVAILABLE': 0, 'EMPTY': 0, 'FEW_SEATS_AVAILABLE': 1, 'STANDING_ROOM_ONLY': 2, 'CRUSHED_STANDING_ROOM_ONLY': 2, 'FULL': 2}
fix = {}; counts = []; occ = {}
def kind(r):  # raw feed counts per poll, the numbers quoted on screen: buses (no rail shuttles), subway (incl. Mattapan), commuter rail
    m = mode(r)
    return 'subway' if m in ('red', 'orange', 'blue', 'green') else 'cr' if m == 'cr' else 'ferry' if m == 'ferry' else 'shuttle' if (r or '').startswith('Shuttle') else 'bus'
for f in sorted(glob.glob(f'{rec}/*/mbta.jsonl')):
    for line in open(f):
        j = json.loads(line); c = {}
        for v in j['d']: k = kind(v[3]); c[k] = c.get(k, 0) + 1
        counts.append([j['t'] * 1000, c.get('bus', 0), c.get('subway', 0), c.get('cr', 0), len(j['d'])])
        for v in j['d']:
            vid, lon, lat, route = v[:4]
            if lon is None: continue
            fix.setdefault(vid, []).append((j['t'], lon, lat, route))
            if len(v) > 9: occ.setdefault(vid, []).append((j['t'], LEVEL.get(v[9], -1)))
t0 = min(p[0] for v in fix.values() for p in v)
def dist(a, b):
    k = 111320 * math.cos(math.radians(42.36)); return math.hypot((a[1] - b[1]) * k, (a[2] - b[2]) * 110540)
tracks = []; n_in = n_out = 0
for vid, P in fix.items():
    P.sort(); cur = []; cm = None
    def flush():
        if len(cur) >= 2:
            flat = []
            for t, lon, lat, r in cur: flat += [t - t0, round(lon * 1e5), round(lat * 1e5)]
            seen = [(t, l) for t, l in occ.get(vid, []) if cur[0][0] <= t <= cur[-1][0]]; cr = []
            if any(l >= 0 for _, l in seen):
                for t, l in seen:
                    if not cr or cr[-1] != l: cr += [t - t0, l]
            tracks.append([cm, cur[0][3], flat, cr])
    for p in P:
        n_in += 1; m = mode(p[3])
        if cur and (m != cm or p[0] - cur[-1][0] > 300): flush(); cur = []
        if cur:
            d = dist(cur[-1], p); dt = max(1, p[0] - cur[-1][0])
            if d < 1: continue
            if d / dt > (60 if m in ('red', 'orange', 'blue', 'green', 'cr') else 45): continue
        cur.append(p); cm = m; n_out += 1
    flush()
from collections import Counter
json.dump({'t0': t0 * 1000, 'tracks': tracks, 'counts': counts}, open(out, 'w'), separators=(',', ':'))
print(f'{len(tracks)} tracks, fixes {n_in} -> {n_out}', dict(Counter(t[0] for t in tracks)))
