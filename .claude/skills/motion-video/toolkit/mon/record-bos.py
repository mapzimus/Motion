# Boston live recorder: polls the feeds directly and appends JSON lines per ET hour folder.
# usage: python3 record-bos.py OUTDIR SECONDS   (run as a tracked background job, one call per block, at most ~2 h)
# Writes OUTDIR/MMDD-HH/{mbta,shuttles,planes}.jsonl, one line per poll: {"t": unix_s, "d": [rows]}.
#   mbta      MBTA V3 /vehicles (subway, light rail, bus, commuter rail, ferry), every 15 s (keyless limit is 20 req/min)
#             rows [id, lon, lat, route, trip, bearing, status, updated_at, label, occupancy, cars]
#             occupancy is the vehicle's occupancy_status (buses), cars is [[label, occupancy_status, occupancy_percentage], ...]
#             for trains that report per-car crowding, else null. Both are appended last so position-based readers still work.
#   shuttles  Motion gateway region=boston (university and hospital shuttles), every 30 s
#             rows [id, lon, lat, route, feed, bearing, updatedAt]
#   planes    ADS-B around Logan (adsb.lol, adsb.fi fallback), every 10 s
#             rows [hex, lon, lat, alt_baro, track, gs, flight, type, seen_pos]
# Errors are logged to OUTDIR/errors.log and the loop carries on.
import json, os, sys, time, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
OUT, DUR = sys.argv[1], float(sys.argv[2]); ET = ZoneInfo('America/New_York')
def get(u, t=25):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'motion-recorder'}), timeout=t) as f: return f.read()
def mbta():
    d = json.loads(get('https://api-v3.mbta.com/vehicles?fields%5Bvehicle%5D=latitude,longitude,bearing,current_status,updated_at,label,occupancy_status,carriages'))
    rel = lambda v, k: ((v.get('relationships') or {}).get(k) or {}).get('data') or {}
    return [[v['id'], v['attributes']['longitude'], v['attributes']['latitude'], rel(v, 'route').get('id'), rel(v, 'trip').get('id'),
             v['attributes'].get('bearing'), v['attributes'].get('current_status'), v['attributes'].get('updated_at'), v['attributes'].get('label'),
             v['attributes'].get('occupancy_status'), cars(v['attributes'].get('carriages'))] for v in d['data']]
def cars(cs):
    cs = [[c.get('label'), c.get('occupancy_status'), c.get('occupancy_percentage')] for c in (cs or [])]
    return cs if any(c[1] not in (None, 'NO_DATA_AVAILABLE') or c[2] is not None for c in cs) else None
def shuttles():
    d = json.loads(get('https://motion-gateway.mapzimus.workers.dev/api/transit?region=boston'))
    return [[v['id'], v['lng'], v['lat'], v.get('route'), v.get('feed'), v.get('bearing'), v.get('updatedAt')] for v in d['vehicles']]
def planes():
    try:
        ac = json.loads(get('https://api.adsb.lol/v2/point/42.36/-71.01/40')).get('ac', [])
    except Exception:
        ac = json.loads(get('https://opendata.adsb.fi/api/v2/lat/42.36/lon/-71.01/dist/40')).get('aircraft', [])
    return [[a.get('hex'), a.get('lon'), a.get('lat'), a.get('alt_baro'), a.get('track'), a.get('gs'), (a.get('flight') or '').strip(), a.get('t'), a.get('seen_pos')] for a in ac if a.get('lat')]
JOBS = [('mbta', mbta, 15), ('shuttles', shuttles, 30), ('planes', planes, 10)]
end = time.time() + DUR; nxt = {k: 0 for k, _, _ in JOBS}; os.makedirs(OUT, exist_ok=True)
print(f'recording until {datetime.fromtimestamp(end, ET):%H:%M} ET', flush=True)
while time.time() < end:
    now = time.time()
    for k, fn, iv in JOBS:
        if now < nxt[k]: continue
        nxt[k] = now + iv
        try:
            rows = fn(); d = datetime.fromtimestamp(now, ET); folder = f'{OUT}/{d:%m%d-%H}'; os.makedirs(folder, exist_ok=True)
            with open(f'{folder}/{k}.jsonl', 'a') as f: f.write(json.dumps({'t': int(now), 'd': rows}, separators=(',', ':')) + '\n')
        except Exception as e:
            with open(f'{OUT}/errors.log', 'a') as f: f.write(f'{datetime.now(ET):%H:%M:%S} {k} {type(e).__name__}: {e}\n')
    time.sleep(max(0.5, min(nxt.values()) - time.time()))
print('DONE', flush=True)
