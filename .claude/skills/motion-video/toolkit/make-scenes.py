# "Boston moves": places, not characters. The camera sits on a spot while everything recorded there passes through, and
# pans or zooms for the busiest moments and the oddities (target = something moving to look at). Every count here was checked against the raw recordings.
# usage: python3 make-scenes.py WORKDIR JOB_OUT [seconds,...]
import json, sys
from datetime import datetime
from zoneinfo import ZoneInfo
W, out = sys.argv[1].rstrip('/'), sys.argv[2]; FPS = 24; Z = ZoneInfo('America/New_York')
T = lambda d, hms: int(datetime(2026, 12, d, *map(int, hms.split(':')), tzinfo=Z).timestamp() * 1000)
S = []
def scene(sec, day, a, b, snap, data, place, keys, big=2.2, target=None, **k):   # keys: (fraction, lon, lat, height, distance, heading, elevation)
    s0 = S[-1]['s1'] if S else 0
    S.append({**dict(s0=s0, s1=s0 + sec, t0=T(day, a), t1=T(day, b), set=data, snap=snap, big=big, fade=[.45, .35], beams=.7, beamH=380,
              keys=[dict(s=s0 + f * sec, d=d, az=az, el=el, **(target or {'at': [x, y, z]})) for f, x, y, z, d, az, el in keys], lines=[[s0 + .5, s0 + 7, place]]), **k})
scene(15, 22, '16:29:20', '16:34:00', 't2', 't2', '4 planes lined up to land.', [(0, -71.0290, 42.3250, 420, 8200, 199, 4), (.5, -71.0260, 42.3330, 330, 6600, 203, 4), (1, -71.0190, 42.3480, 160, 4300, 209, 5)], big=1.6, bigP=1.7, beams=.5, fog=1.6)
scene(13, 21, '7:24:30', '7:28:30', 'mon1', 'am', 'Boston. Rush hour.', [(0, -71.0775, 42.3622, 12, 900, 104, 16), (.5, -71.0750, 42.3618, 12, 860, 114, 14), (1, -71.0725, 42.3613, 12, 980, 126, 15)])
scene(14, 22, '7:08:40', '7:13:00', 'tue', 'am', 'Busiest minute. 469 buses and trains moving.', [(0, -71.0620, 42.3570, 40, 1500, 60, 20), (.5, -71.0620, 42.3560, 50, 2900, 86, 22), (1, -71.0620, 42.3550, 60, 5000, 112, 22)], big=1.4, beams=1.3, beamH=None)
scene(12, 21, '7:49:00', '7:52:30', 'mon2', 'am', 'I-93 and the Red Line.', [(0, -71.0528, 42.3165, 10, 700, 326, 17), (.5, -71.0533, 42.3185, 10, 760, 342, 16), (1, -71.0538, 42.3205, 10, 960, 358, 17)])
scene(15, 21, '17:43:30', '17:49:00', 'm2', 'm2', 'No Blue Line trains downtown. 31 shuttle buses instead.', [(0, -71.0560, 42.3610, 20, 2300, 262, 24), (.45, -71.0570, 42.3622, 10, 760, 238, 27), (1, -71.0568, 42.3620, 10, 520, 206, 30)], big=1.5, hot=['Shuttle-Generic-Blue'])
scene(13, 21, '17:45:20', '17:52:00', 'm2', 'm2', 'A helicopter circles Mattapan.', [(0, 0, 0, 0, 900, 352, 13), (.35, 0, 0, 0, 300, 4, 10), (.7, 0, 0, 0, 340, 22, 11), (1, 0, 0, 0, 760, 36, 16)], big=1.6, bigP=.8, target={'plane': 'N38BZ'})
scene(12, 23, '16:48:40', '16:53:20', 'pm1', 'pm', '10 trains at Park Street and Downtown Crossing.', [(0, -71.0600, 42.3560, 30, 2100, 250, 24), (.5, -71.0615, 42.3560, 20, 950, 272, 31), (1, -71.0615, 42.3560, 20, 620, 296, 38)], big=1.5, beams=.7, xray=1, rail=1)
scene(12, 23, '16:53:20', '17:18:00', 'pm2', 'pm', '', [(0, -71.0610, 42.3560, 40, 1500, 262, 22), (.5, -71.0590, 42.3550, 80, 3400, 246, 20), (1, -71.0590, 42.3530, 80, 6400, 230, 25)], big=1.3, beams=1.4, beamH=None, rail=1, carK=.15, fade=[.45, 1.2])
for h in S:
    if h['beamH'] is None: del h['beamH']
    if not h['lines'][0][2]: h['lines'] = []
assets = {'/fonts/': 'fonts/', **{f'/city{i}.bin': f'{W}/city{i}.bin' for i in range(3)}}; maps = []
for m in ('wide', 'core', 'dot', 'tobin'): assets[f'/{m}.png'] = f'{W}/{m}.png'; maps.append({'url': f'/{m}.png', 'proj': json.load(open(f'{W}/{m}-proj.json'))})
sets = ('am', 'pm', 'm2', 't2')
for n in ('veh', 'planes'): json.dump({k: json.load(open(f'{W}/{n}-{k}.json')) for k in sets}, open(f'{W}/{n}-all.json', 'w'), separators=(',', ':'))
look = {'fps': FPS, 'maps': maps, 'city': [f'/city{i}.bin' for i in range(3)], 'shots': S, 'ss': 1, 'credit': 'recorded mbta and ads-b positions. cars drawn from road speeds.'}
N = int(S[-1]['s1'] * FPS); still = [round(float(x) * FPS) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
json.dump({'page': 'story.html', 'look': look, 'extraJson': {'veh': f'{W}/veh-all.json', 'planes': f'{W}/planes-all.json', 'roads': f'{W}/roads-all.json', 'airport': 'data/airport.json'}, 'assets': assets, 'total': N, 'warm': 1, 'jpegQ': 95,
           'slices': [{'f0': f, 'f1': f + 1, 'warm': 1} for f in still] if still else [{'f0': f, 'f1': min(N, f + 96)} for f in range(0, N, 96)]}, open(out, 'w')); print(N, 'frames', N / FPS, 's')
