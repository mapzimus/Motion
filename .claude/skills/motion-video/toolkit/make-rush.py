# "Pre-Christmas Boston transit": one morning, one continuous flight, one second = one minute. Tuesday December 22 from before sunrise,
# through the busiest minute recorded (7:10:53 am, 469 buses and trains moving), to the planes landing at Logan. usage: python3 make-rush.py WORKDIR JOB_OUT [seconds,...]
import json, sys
from datetime import datetime
from zoneinfo import ZoneInfo
W, out = sys.argv[1].rstrip('/'), sys.argv[2]; FPS = 24; Z = ZoneInfo('America/New_York')
T = lambda hms: int(datetime(2026, 12, 22, *map(int, hms.split(':')), tzinfo=Z).timestamp() * 1000)
SEC = 34
K = [(0, -71.0775, 42.3622, 12, 900, 104, 15), (4, -71.0740, 42.3616, 14, 880, 106, 14), (9, -71.0640, 42.3575, 40, 2500, 92, 22), (14.5, -71.0590, 42.3560, 60, 5200, 96, 25),   # (second, lon, lat, height, distance, heading, elevation)
     (20, -71.0200, 42.3620, 120, 4300, 122, 11), (25, -71.0020, 42.3580, 80, 2900, 132, 8), (34, -71.0590, 42.3565, 70, 5600, 107, 18)]
shot = dict(s0=0, s1=SEC, t0=T('7:02:30'), t1=T('7:36:30'), set='am', snap='tue', big=1.6, bigP=1.7, beams=1.1, busK=1, carK=.3, fade=[0, .0],
            keys=[dict(s=s, at=[x, y, z], d=d, az=az, el=el) for s, x, y, z, d, az, el in K],
            lines=[[7, 11.6, 'Busiest minute. 469 buses and trains moving.'], [19, 24, 'Planes landing at Logan.'], [28.4, 33.8, '3 days before Christmas.']])
assets = {'/fonts/': 'fonts/', **{f'/city{i}.bin': f'{W}/city{i}.bin' for i in range(3)}}; maps = []
for m in ('wide', 'core', 'dot', 'tobin'): assets[f'/{m}.png'] = f'{W}/{m}.png'; maps.append({'url': f'/{m}.png', 'proj': json.load(open(f'{W}/{m}-proj.json'))})
look = {'fps': FPS, 'maps': maps, 'city': [f'/city{i}.bin' for i in range(3)], 'shots': [shot], 'ss': 1, 'credit': 'recorded mbta and ads-b positions. cars drawn from road speeds.',
        'title': {'s0': 0, 's1': 3.6, 'big': 'Pre-Christmas<br>Boston transit', 'sub': 'real trains, buses and planes<br>1 second = 1 minute'}}
N = SEC * FPS; still = [round(float(x) * FPS) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
json.dump({'page': 'story.html', 'look': look, 'extraJson': {'veh': f'{W}/veh-all.json', 'planes': f'{W}/planes-all.json', 'roads': f'{W}/roads-all.json', 'airport': 'data/airport.json'}, 'assets': assets, 'total': N, 'warm': 1, 'jpegQ': 95,
           'slices': [{'f0': f, 'f1': f + 1, 'warm': 1} for f in still] if still else [{'f0': f, 'f1': min(N, f + 68)} for f in range(0, N, 68)]}, open(out, 'w')); print(N, 'frames', N / FPS, 's')
