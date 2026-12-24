# "Pre-Christmas Boston transit": long-exposure version. The city starts dark and its trains, buses and planes draw it in light,
# then short scenes for the oddities, then all three days in one picture. usage: python3 make-lights.py WORKDIR JOB_OUT [seconds,...]
import json, sys
from datetime import datetime
from zoneinfo import ZoneInfo
W, out = sys.argv[1].rstrip('/'), sys.argv[2]; FPS = 24; Z = ZoneInfo('America/New_York')
T = lambda d, hms: int(datetime(2026, 12, d, *map(int, hms.split(':')), tzinfo=Z).timestamp() * 1000)
WHITE, YEL, ICE, BLUE = '#ffffff', '#ffb81c', '#cfe6ff', '#6aa8ff'; S = []
def scene(sec, day, a, b, data, keys, lines=(), target=None, **k):   # keys: (second, lon, lat, height, distance, heading, elevation); lines: (from, to, text, colour)
    s0 = S[-1]['s1'] if S else 0; f = lambda v: [v[0], v[1], *[s0 + q for q in v[2:]]] if isinstance(v, (list, tuple)) else v
    for n in ('dim',): k[n] = f(k[n]) if n in k else 1
    if 'lay' in k: k['lay'] = {n: s0 + q for n, q in k['lay'].items()}
    if 'lightS' in k: k['lightS'] = [s0 + q for q in k['lightS']]
    for e in k.get('trails', []):
        if 'sweep' in e: e['sweep'] = [s0 + q for q in e['sweep']]
        if 'gain' in e: e['gain'] = f(e['gain'])
    S.append({**dict(s0=s0, s1=s0 + sec, t0=T(day, a), t1=T(day, b), set=data, fade=[.3, .25],
              keys=[dict(s=s0 + q, d=d, az=az, el=el, **(target or {'at': [x, y, z]})) for q, x, y, z, d, az, el in keys], lines=[[s0 + l[0], s0 + l[1], l[2], *(l[3:4])] for l in lines]), **k})
# 1. the city draws itself: Wednesday 7 to 9 am
scene(29, 23, '7:00:20', '8:58:00', 'am', [(0, -71.0610, 42.3570, 0, 6500, 26, 46), (4, -71.0620, 42.3570, 0, 9500, 14, 54), (10, -71.0700, 42.3500, 0, 19000, -4, 62), (16.5, -71.0700, 42.3520, 0, 15500, -22, 47), (22.5, -71.0350, 42.3610, 250, 9000, 58, 15), (29, -71.0560, 42.3560, 80, 5000, 122, 19)],
      [(4.3, 9.6, 'Trains.', WHITE), (10.9, 16.4, 'Buses.', YEL), (17.6, 22.6, 'Planes.', ICE), (23.8, 28.6, 'All of it.', WHITE)],
      lay={'trains': .3, 'buses': 10.3, 'ferries': 10.3, 'planes': 17.2}, trails=[{'k': 'wed1', 'base': [.20, .035, .16, .12], 'hot': [1.5, .8, 1.4, .5], 'tau': [140, 80, 130, 200], 'px': [3.4, 2.4, 3, 2.4]}],
      lightT=[T(23, '6:12:00'), T(23, '7:32:00')], lightS=[18, 28], dim=[.22, 1, 17, 27], dots=1, fog=3, rail=.0, beams=.5, beamH=900, fade=[0, .25])
# 2. long exposure of Logan
scene(8, 22, '16:16:00', '16:50:00', 't2', [(0, -71.0150, 42.3500, 350, 15500, 292, 24), (8, -71.0130, 42.3560, 200, 9800, 318, 17)], [(.4, 7, '34 minutes of planes.')],
      trails=[{'k': 'tue2', 'base': [.05, .012, .55, .05], 'hot': [.5, .3, 1.6, .2], 'tau': [60, 40, 50, 60], 'px': [2.4, 2, 3.4, 2], 'from': T(22, '16:16:00')}], bigP=1.3, nowake=1, beams=.35, beamH=600, fog=1.6, big=1.4)
# 3. the highway
scene(5.5, 21, '7:49:00', '7:52:00', 'am', [(0, -71.0528, 42.3165, 10, 640, 326, 17), (5.5, -71.0536, 42.3195, 10, 760, 350, 16)], [(.3, 5, 'I-93 and the Red Line. 7:50 am.')], snap='mon2', big=2.2, bigP=1.2, beams=.7, beamH=380)
# 4. the Blue Line that stayed closed
scene(9.5, 21, '17:18:00', '17:49:00', 'm2', [(0, -71.0300, 42.3730, 0, 7600, 262, 40), (4, -71.0440, 42.3680, 0, 4200, 256, 36), (9.5, -71.0572, 42.3624, 10, 760, 226, 30)], [(.3, 5, 'The Blue Line was supposed to reopen Monday. It didn’t.'), (5.3, 9.1, '30+ shuttle buses.', BLUE)],
      trails=[{'k': 'mon2', 'base': [.03, .008, .0, .16], 'hot': [.5, .15, .5, 1.5], 'tau': [50, 40, 50, 240], 'px': [2.4, 2, 2.4, 4], 'from': T(21, '17:00:00')}], snap='m2', hot=['Shuttle-Generic-Blue'], big=1.4, beams=.5, dim=.75, carK=.2)
# 5. x-ray
scene(7.5, 23, '16:49:20', '16:53:00', 'pm', [(0, -71.0600, 42.3560, 30, 2100, 246, 24), (4, -71.0615, 42.3560, 20, 900, 270, 32), (7.5, -71.0615, 42.3560, 20, 820, 294, 38)], [(.3, 6.8, '10 trains at Park Street and Downtown Crossing.')], snap='pm1', big=1.5, beams=.7, beamH=380, xray=1, rail=1)
# 6. the helicopter
scene(7.5, 21, '17:39:00', '17:55:30', 'm2', [(0, -71.0850, 42.3050, 200, 9500, 6, 34), (4, -71.0910, 42.2860, 300, 5200, 14, 48), (7.5, -71.0920, 42.2840, 300, 4300, 24, 56)], [(.3, 6.8, 'A helicopter circles Mattapan.')],
      trails=[{'k': 'mon2', 'base': [.05, .012, 1.8, .05], 'hot': [.4, .3, 2.4, .2], 'tau': [50, 40, 60, 60], 'px': [2.2, 1.8, 6.5, 2], 'from': T(21, '17:30:00')}], bigP=2.6, nowake=1, dim=1, beams=.3, beamH=500, big=1.3)
# 7. three days in one picture
scene(11.5, 23, '17:00:00', '17:01:00', 'pm', [(0, -71.0600, 42.3570, 0, 5200, 62, 24), (6, -71.0600, 42.3570, 0, 13500, 24, 48), (11.5, -71.0640, 42.3540, 0, 21000, 2, 66)], [(.5, 5, 'Monday to Wednesday.'), (5.4, 11, '12 hours in one picture.')],
      trails=[{'k': f'{d}{i}', 'base': [.07, .012, .07, .05], 'hot': [.9, .35, .9, .3], 'tau': [420, 260, 300, 400], 'px': [2.8, 2.1, 2.6, 2.1], 'sweep': [.2, 9]} for d in ('mon', 'tue', 'wed') for i in (1, 2)], live=False, noclock=1, lightT=T(23, '5:50:00'), dim=.18, fog=3, rail=0, fade=[.3, 0])
S[0]['title'] = {'s0': 0, 's1': 3.7, 'big': 'Pre-Christmas<br>Boston transit', 'sub': 'real trains, buses and planes<br>recorded dec 21 to 23'}
assets = {'/fonts/': 'fonts/', **{f'/city{i}.bin': f'{W}/city{i}.bin' for i in range(3)}}; maps = []
for m in ('wide', 'core', 'dot', 'tobin'): assets[f'/{m}.png'] = f'{W}/{m}.png'; maps.append({'url': f'/{m}.png', 'proj': json.load(open(f'{W}/{m}-proj.json'))})
trails = {}
for i, d in enumerate(('mon', 'tue', 'wed')):
    for q, h in ((1, '7:00:00'), (2, '16:00:00')): assets[f'/trail-{d}{q}.bin'] = f'{W}/trail-{d}{q}.bin'; trails[f'{d}{q}'] = {'url': f'/trail-{d}{q}.bin', 't0': T(21 + i, h), 'len': 7200}
look = {'fps': FPS, 'maps': maps, 'city': [f'/city{i}.bin' for i in range(3)], 'trails': trails, 'title': S[0].pop('title'), 'shots': S, 'ss': 1, 'credit': 'recorded mbta and ads-b positions. cars drawn from road speeds.'}
N = int(S[-1]['s1'] * FPS); still = [round(float(x) * FPS) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
json.dump({'page': 'story.html', 'look': look, 'extraJson': {'veh': f'{W}/veh-all.json', 'planes': f'{W}/planes-all.json', 'roads': f'{W}/roads-all.json', 'airport': 'data/airport.json'}, 'assets': assets, 'total': N, 'warm': 1, 'jpegQ': 95,
           'slices': [{'f0': f, 'f1': f + 1, 'warm': 1} for f in still] if still else [{'f0': f, 'f1': min(N, f + 72)} for f in range(0, N, 72)]}, open(out, 'w')); print(N, 'frames', N / FPS, 's', [round(h['s0'], 1) for h in S])
