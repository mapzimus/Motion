# "Pre-Christmas Boston transit", 90 s, loops: intro 0-8, Monday 8-34, Tuesday 34-60, Wednesday 60-82, outro (Christmas Eve) 82-90.
# Every day opens on the same view at the same time with its share of crowded buses, then that day's oddities. Light and camera run through the loop point;
# the last XF frames are rendered twice (Christmas Eve, and the intro's Tuesday) and dissolved by the build. Every number was checked against the raw recordings.
# usage: python3 make-days.py WORKDIR JOB_OUT [seconds,...]     env VARIANT=1: the closing frames with the intro's vehicles
import json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
W, out = sys.argv[1].rstrip('/'), sys.argv[2]; FPS = 24; Z = ZoneInfo('America/New_York'); END = 90; XF = 14; VAR = os.environ.get('VARIANT')
T = lambda d, hms: int(datetime(2026, 12, d, *map(int, hms.split(':')), tzinfo=Z).timestamp() * 1000)
WHITE, YEL = '#ffffff', '#ffc02e'; S = []
CROWD = 'crowded = few seats left or full, average 7 to 8 am. cars drawn from road speeds.'
def scene(sec, day, a, b, data, snap, keys, lines=(), target=None, **k):   # keys: (second, lon, lat, height, distance, heading, elevation); a key may lie outside the scene to carry the camera through a join
    s0 = S[-1]['s1'] if S else 0
    if 'beamK' in k: k['beamK'] = [[s0 + q, v] for q, v in k['beamK']]
    S.append({**dict(s0=s0, s1=s0 + sec, t0=T(day, a), t1=T(day, b), set=data, snap=snap, fade=[.14, .12], big=1.6, bigP=.65, busK=.3, carK=.3,
              keys=[dict(s=s0 + q, d=d, az=az, el=el, **(target or {'at': [x, y, z]})) for q, x, y, z, d, az, el in keys], lines=[[s0 + l[0], s0 + l[1], *l[2:]] for l in lines]), **k})
# the camera around the loop point: the outro's last keys and the intro's first ones are the same curve
LOOP = [(-3, -71.0600, 42.3565, 60, 4700, 98, 25), (0, -71.0625, 42.3575, 50, 3900, 100, 22), (2.6, -71.0705, 42.3602, 24, 1500, 103, 15), (5.2, -71.0722, 42.3610, 14, 860, 107, 11), (8.6, -71.0610, 42.3592, 40, 900, 117, 12)]
DAY = [(0, -71.0800, 42.3400, 50, 9600, 60, 41), (4.5, -71.0780, 42.3420, 50, 8400, 66, 38), (9, -71.0750, 42.3450, 50, 7300, 74, 34)]
LOOK = dict(beams=1, busK=0, fullK=1.7, credit=CROWD)
day = lambda d, data, snap, name, share, extra=(), sec=8.5, **k: scene(sec, d, '7:05:00', '7:13:30', data, snap, DAY, [(.25, 5.2 if extra else 8.2, name, WHITE, 'buses crowded', share), *extra], **LOOK, **k)
# intro
scene(8, 22, '7:13:00', '7:21:00', 'am', 'tue', LOOP, [(4.7, 7.8, 'Over 1 million rides\non an average weekday.')], beams=1.2, busK=1, fade=[0, .12], beamK=[[-.01, 0], [.8, 7], [2.6, 1.6], [4, 1]], credit='ridership: mbta, october 2026.')
# Monday
day(21, 'am', 'mon0', 'Monday', '1 in 6')
scene(5.5, 21, '7:49:00', '7:52:00', 'am', 'mon2', [(0, -71.0528, 42.3165, 10, 640, 326, 17), (5.5, -71.0536, 42.3195, 10, 780, 350, 16)], [(.25, 5.2, 'I-93 north: jammed.\nThe Red Line isn’t.')], big=2.2, beams=.8, beamH=380)
scene(7, 21, '17:42:00', '17:48:30', 'm2', 'm2', [(0, -71.0560, 42.3610, 20, 2300, 262, 24), (3.2, -71.0570, 42.3622, 10, 800, 238, 27), (7, -71.0568, 42.3620, 10, 540, 208, 30)], [(.25, 6.7, 'No Blue Line downtown.\n30+ shuttle buses instead.')], hot=['Shuttle-Generic-Blue'], busK=0, big=1.5, beams=.7, beamH=380)
scene(5, 21, '17:45:20', '17:52:20', 'm2', 'm2', [(0, -71.0880, 42.2930, 250, 5200, 8, 42), (5, -71.0910, 42.2850, 280, 3900, 20, 52)], [(.25, 4.7, 'A helicopter circles Mattapan.')], bigP=2.4, heliW=3.2, beams=.4, beamH=500, big=1.4)
# Tuesday
day(22, 'am', 'tue', 'Tuesday', '1 in 6', [(5.4, 8.2, 'Busiest minute:\n469 buses and trains moving.')])
scene(8.5, 22, '7:21:30', '7:30:00', 'am', 'tue', [(0, -71.0200, 42.3620, 120, 4300, 122, 11), (4.5, -71.0040, 42.3585, 80, 2900, 131, 8), (8.5, -71.0010, 42.3575, 80, 2500, 136, 8)], [(.25, 8.2, '20 planes land in one hour.')], bigP=1, beams=1, busK=1, credit='logan arrivals, tuesday 7 to 8 am. ads-b positions.')
scene(9, 22, '16:20:00', '16:29:00', 't2', 't2', [(0, -71.0640, 42.3520, 50, 3300, 226, 24), (4.5, -71.0730, 42.3470, 50, 3600, 240, 21), (9, -71.0850, 42.3430, 50, 3900, 256, 19)], [(.25, 8.7, 'Worst hour: 4 to 5 pm', WHITE, 'buses crowded', '1 in 5')], beams=1, busK=0, fullK=1.7, credit='worst of the 12 hours recorded monday to wednesday. crowded = few seats left or full.')
# Wednesday
day(23, 'am', 'wed0', 'Wednesday', '1 in 9')
scene(7, 23, '16:48:50', '16:52:40', 'pm', 'pm1', [(0, -71.0600, 42.3560, 30, 2100, 246, 24), (3.6, -71.0615, 42.3560, 20, 950, 270, 32), (7, -71.0615, 42.3560, 20, 780, 292, 37)], [(.25, 6.7, '10 trains at Park Street\nand Downtown Crossing.')], big=1.5, beams=.8, beamH=380, xray=1, rail=1)
scene(6.5, 23, '17:00:20', '17:02:30', 'pm', 'pm2', [(0, -71.0610, 42.3545, 20, 1500, 24, 36), (6.5, -71.0640, 42.3500, 20, 1150, 44, 38)], [(.25, 6.2, 'Southbound Orange Line:\nthe last car is the fullest.\nRide up front.')], big=1.7, beams=.8, beamH=300, xray=1, rail=1, lastCar=1, credit='fullest on 119 of 152 southbound trips downtown, monday to wednesday.')
# outro: Christmas Eve, same view, then straight back into the intro
scene(8, 24, '7:05:00', '7:13:00', 't4', 'thu0', [(0, *DAY[0][1:]), (2.4, -71.0788, 42.3412, 50, 8900, 63, 39.5), *[(8 + q[0], *q[1:]) for q in LOOP[:3]]], [(.25, 6.6, 'Christmas Eve', WHITE, 'buses crowded', '1 in 38')], **LOOK, fade=[.14, 0], beamK=[[6.9, 1], [8, 0]])
assert abs(S[-1]['s1'] - END) < 1e-9, S[-1]['s1']
if VAR: S[-1].update(set='am', snap='tue', busK=1, beams=1.2, fullK=1, t0=T(22, '7:05:00'), t1=T(22, '7:13:00'))
assets = {'/fonts/': 'fonts/', **{f'/city{i}.bin': f'{W}/city{i}.bin' for i in range(3)}}; maps = []
for m in ('wide', 'core', 'dot', 'tobin'): assets[f'/{m}.png'] = f'{W}/{m}.png'; maps.append({'url': f'/{m}.png', 'proj': json.load(open(f'{W}/{m}-proj.json'))})
for n in ('veh', 'planes'):
    if not os.path.exists(f'{W}/{n}-days.json'): json.dump({k: json.load(open(f'{W}/{n}-{k}.json')) for k in ('am', 'pm', 'm2', 't2', 't4')}, open(f'{W}/{n}-days.json', 'w'), separators=(',', ':'))
look = {'fps': FPS, 'maps': maps, 'city': [f'/city{i}.bin' for i in range(3)], 'shots': S, 'ss': 1, 'credit': 'recorded mbta and ads-b positions. cars drawn from road speeds.',
        'title': {'s0': -.9, 's1': 4.3, 'wrap': END, 'big': 'Pre-Christmas<br>Boston transit', 'sub': 'real trains, buses and planes<br>recorded dec 21 to 24'}}
N = END * FPS; still = [min(N - 1, round(float(x) * FPS)) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
sl = [{'f0': f, 'f1': f + 1, 'warm': 1} for f in still] if still else [{'f0': N - XF, 'f1': N}] if VAR else [{'f0': f, 'f1': min(N, f + 72)} for f in range(0, N, 72)]
json.dump({'page': 'story.html', 'look': look, 'extraJson': {'veh': f'{W}/veh-days.json', 'planes': f'{W}/planes-days.json', 'roads': f'{W}/roads-all.json', 'airport': 'data/airport.json'}, 'assets': assets, 'total': N, 'warm': 1, 'jpegQ': 95, 'slices': sl}, open(out, 'w'))
print(N, 'frames', [round(h['s0'], 1) for h in S])
