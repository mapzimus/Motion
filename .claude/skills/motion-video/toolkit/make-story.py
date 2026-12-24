# "Three mornings" job for three/story.html: a full 111 over the Tobin, the same flight landing from both sides, I-93 on two days, and the evening.
# usage: python3 make-story.py WORKDIR JOB_OUT [seconds,seconds,...]   (seconds: stills only)
import json, sys
from datetime import datetime
from zoneinfo import ZoneInfo
W, out = sys.argv[1].rstrip('/'), sys.argv[2]; FPS = 24; Z = ZoneInfo('America/New_York')
T = lambda d, hms: int(datetime(2026, 12, d, *map(int, hms.split(':')), tzinfo=Z).timestamp() * 1000)
K = lambda s, d, az, el, **k: {'s': s, 'd': d, 'az': az, 'el': el, **k}
bus, city = {'veh': 'y1974'}, [-71.0585, 42.3565, 60]
R = json.load(open(f'{W}/roads.json')); best = None
for c in R['ch']:   # the northbound expressway, Neponset to the tunnel
    P = [(a, b) for a, b in zip(c['p'][::2], c['p'][1::2]) if 4226000 < b < 4234600 and -7107500 < a < -7103500]
    if c['k'] == 0 and len(P) > 50 and P[-1][1] - P[0][1] > 4000 and (best is None or len(P) > len(best)): best = P
paths = {'i93n': [v for p in best for v in p]}; import math
L93 = sum(math.hypot((a[0] - b[0]) * .8223, (a[1] - b[1]) * 1.1107) for a, b in zip(best, best[1:])); print('I-93 path %.1f km' % (L93 / 1000))
road = {'id': 'i93n', 'u0': 2300, 'u1': L93 - 1900, 'd': [640, 800], 'el': [22, 19], 'az': [-7, 9]}
S = [
 dict(s0=0, s1=13, t0=T(21, '7:47:05'), t1=T(21, '7:50:20'), set='am', snap='mon1', beams=.8, fade=[.8, 0], keys=[K(0, 230, 14, 13, rel=True, lead=60, **bus), K(5, 330, 4, 13, rel=True, lead=110, **bus), K(9, 480, -8, 17, rel=True, lead=160, **bus), K(13, 900, -14, 24, rel=True, lead=250, **bus)],
      lines=[[1.2, 5.6, 'This bus is full.'], [6, 11.4, 'It’s Monday, and it’s the 111 over the Tobin Bridge.']]),
 dict(s0=13, s1=29, t0=T(21, '7:50:20'), t1=T(21, '7:59:00'), set='am', snap='mon1', fade=[0, .4], keys=[K(9, 480, -8, 17, rel=True, lead=160, hdT=T(21, '7:50:20'), **bus), K(13, 900, -14, 24, rel=True, lead=250, hdT=T(21, '7:50:20'), **bus), K(18.5, 2400, 192, 25, at=[-71.0600, 42.3610, 40]), K(24, 3700, 156, 23, at=[-71.0600, 42.3560, 60]), K(29, 4700, 134, 20, at=[-71.0590, 42.3550, 80])],
      lines=[[14.2, 19.4, 'About a hundred more are running low on seats.'], [20.4, 26.6, 'Every beam of light is a subway train.']]),
 dict(s0=29, s1=42, t0=T(21, '7:40:22'), t1=T(21, '7:42:14'), set='am', snap='mon1', keys=[K(29, 330, -38, 10, rel=True, lead=60, plane='RPA5698'), K(35, 380, -8, 12, rel=True, lead=80, plane='RPA5698'), K(42, 620, 30, 16, rel=True, lead=60, plane='RPA5698')], fade=[.4, .2],
      lines=[[30.2, 35.4, 'Minutes earlier, this flight landed from the north.']]),
 dict(s0=42, s1=55, t0=T(22, '7:24:35'), t1=T(22, '7:26:27'), set='am', snap='tue', keys=[K(42, 330, 38, 10, rel=True, lead=60, plane='RPA5698'), K(48, 380, 8, 12, rel=True, lead=80, plane='RPA5698'), K(55, 620, -30, 16, rel=True, lead=60, plane='RPA5698')], fade=[.2, .4],
      lines=[[43.2, 49, 'Tuesday, the same flight comes in over the harbor.']]),
 dict(s0=55, s1=69, t0=T(21, '7:49:00'), t1=T(21, '7:51:00'), set='am', snap='mon2', path=road, keys=[], fade=[.4, .15], lines=[[56, 61, 'Monday, I-93 into the city.']]),
 dict(s0=69, s1=83, t0=T(23, '7:49:00'), t1=T(23, '7:51:00'), set='am', snap='wed', path=road, keys=[], fade=[.15, .3], lines=[[70, 76, 'Wednesday, the same road at the same minute.']]),
 dict(s0=83, s1=95, t0=T(23, '7:32:00'), t1=T(23, '7:46:00'), set='am', snap='wed', keys=[K(83, 5600, 72, 33, at=[-71.0640, 42.3520, 40]), K(89, 4800, 98, 25, at=[-71.0620, 42.3530, 50]), K(95, 4200, 124, 18, at=[-71.0600, 42.3540, 80])], fade=[.3, .4],
      lines=[[84.2, 90.6, 'By Wednesday, a hundred crowded buses had become seventy.']]),
 dict(s0=95, s1=112, t0=T(23, '16:19:00'), t1=T(23, '17:19:00'), set='pm', snap='pm1', carK=.1, keys=[K(95, 2300, 262, 13, at=[-71.0560, 42.3560, 110]), K(103, 3500, 244, 17, at=[-71.0580, 42.3550, 100]), K(112, 6400, 226, 25, at=[-71.0590, 42.3530, 80])], fade=[.4, 1],
      lines=[[96.4, 102.4, 'But that evening, the buses home were as full as ever.']]),
]
assets = {'/fonts/': 'fonts/', '/city.bin': f'{W}/city.bin'}; maps = []
for k in ('wide', 'core', 'dot', 'tobin'): assets[f'/{k}.png'] = f'{W}/{k}.png'; maps.append({'url': f'/{k}.png', 'proj': json.load(open(f'{W}/{k}-proj.json'))})
look = {'fps': FPS, 'maps': maps, 'city': '/city.bin', 'shots': S, 'paths': paths, 'ss': 1, 'credit': 'mbta, ads-b, new england 511. cars drawn from 511 road speeds. dec 21 to 23'}
json.dump({'am': f'{W}/veh-am.json', 'pm': f'{W}/veh-pm.json'}, open(f'{W}/_v.json', 'w'))
veh = {k: json.load(open(f'{W}/veh-{k}.json')) for k in ('am', 'pm')}; pl = {k: json.load(open(f'{W}/planes-{k}.json')) for k in ('am', 'pm')}
json.dump(veh, open(f'{W}/veh.json', 'w'), separators=(',', ':')); json.dump(pl, open(f'{W}/planes.json', 'w'), separators=(',', ':'))
N = int(S[-1]['s1'] * FPS); still = [round(float(x) * FPS) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
json.dump({'page': 'story.html', 'look': look, 'extraJson': {'veh': f'{W}/veh.json', 'planes': f'{W}/planes.json', 'roads': f'{W}/roads.json', 'airport': 'data/airport.json'}, 'assets': assets, 'total': N, 'warm': 1, 'jpegQ': 95,
           'slices': [{'f0': f, 'f1': f + 1} for f in still] if still else [{'f0': f, 'f1': min(N, f + 96)} for f in range(0, N, 96)]}, open(out, 'w')); print(N, 'frames')
