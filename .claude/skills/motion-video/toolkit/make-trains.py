# "Trains": ride each subway line on a real Monday morning train, then see the whole system. Uses three/story.html and make-story.py's data.
# usage: python3 make-trains.py WORKDIR JOB_OUT [seconds,...]
import json, sys
from datetime import datetime
from zoneinfo import ZoneInfo
W, out = sys.argv[1].rstrip('/'), sys.argv[2]; FPS = 24; Z = ZoneInfo('America/New_York')
T = lambda hms: int(datetime(2026, 12, 21, *map(int, hms.split(':')), tzinfo=Z).timestamp() * 1000)
C = {'red': '#ff4a3d', 'green': '#28d47e', 'orange': '#ff9a1f', 'blue': '#5b9dff'}
S = []
def ride(sec, veh, a, b, snap, line, where, cam):
    s0 = S[-1]['s1'] if S else 0; K = [dict(s=s0 + f * sec, d=d, az=az, el=el, rel=True, lead=ld, up=6, veh=veh) for f, d, az, el, ld in cam]
    S.append(dict(s0=s0, s1=s0 + sec, t0=T(a), t1=T(b), set='am', snap=snap, keys=K, fade=[.35, .25], beams=.4, beamH=420, lines=[[s0 + .3, s0 + min(sec - 1, 7.5), line.title() + ' Line', C[line], where]]))
ride(17, 'R-548D2EE3', '7:29:26', '7:30:42', 'mon1', 'red', 'Kendall to Charles/MGH', [(0, 250, 8, 24, 70), (.3, 250, 20, 15, 50), (.7, 280, -8, 12, 80), (1, 400, -18, 17, 120)])
ride(17, 'G-10036', '7:37:34', '7:39:56', 'mon1', 'green', 'Lechmere to Science Park', [(0, 170, -40, 11, -10), (.4, 210, -14, 11, 30), (.75, 270, 8, 13, 60), (1, 380, 18, 18, 90)])
ride(17, 'O-548D45FA', '7:39:05', '7:42:05', 'mon1', 'orange', 'Assembly to North Station', [(0, 210, 34, 11, 0), (.4, 260, 10, 12, 60), (.75, 330, -8, 14, 100), (1, 470, -14, 19, 140)])
s0 = S[-1]['s1']; pk = lambda f, d, az, el: dict(s=s0 + f * 14, d=d, az=az, el=el, rel=True, lead=60, plane='RPA5698')
S.append(dict(s0=s0, s1=s0 + 14, t0=T('7:40:32'), t1=T('7:42:12'), set='am', snap='mon1', fade=[.35, .25], beams=.8, keys=[pk(0, 260, -46, 9), pk(.45, 300, -14, 10), pk(.8, 360, 8, 12), pk(1, 480, 26, 15)], lines=[[s0 + .3, s0 + 7, 'Logan', '#ffffff', 'Runway 22L']]))
ride(14, 'R-548D45F2', '7:43:02', '7:44:46', 'mon1', 'red', 'Savin Hill to JFK/UMass', [(0, 240, -34, 14, 0), (.4, 290, -12, 14, 60), (1, 460, 10, 19, 120)])
ride(17, 'B-548D45CD', '7:46:50', '7:52:50', 'mon2', 'blue', 'Revere Beach to Orient Heights', [(0, 230, 40, 11, 0), (.4, 280, 16, 12, 60), (.75, 360, -4, 14, 100), (1, 560, -12, 19, 140)])
s0 = S[-1]['s1']; k = lambda s, d, az, el, at: dict(s=s0 + s, d=d, az=az, el=el, at=at)
S.append(dict(s0=s0, s1=s0 + 19, t0=T('7:53:20'), t1=T('8:03:20'), set='am', snap='mon2', fade=[.35, 1], beams=1.6, rail=1, keys=[k(0, 1700, 214, 19, [-71.0600, 42.3620, 50]), k(7, 3000, 180, 24, [-71.0600, 42.3580, 50]), k(14, 4600, 146, 25, [-71.0600, 42.3550, 60]), k(19, 6800, 122, 25, [-71.0600, 42.3540, 60])],
              lines=[[s0 + .8, s0 + 9, 'Every subway train in Boston.'], [s0 + 10, s0 + 17, 'Monday, 8 am.']]))
assets = {'/fonts/': 'fonts/', '/city.bin': f'{W}/city.bin'}; maps = []
for m in ('wide', 'core', 'dot', 'tobin'): assets[f'/{m}.png'] = f'{W}/{m}.png'; maps.append({'url': f'/{m}.png', 'proj': json.load(open(f'{W}/{m}-proj.json'))})
look = {'fps': FPS, 'maps': maps, 'city': '/city.bin', 'shots': S, 'ss': 1, 'credit': 'mbta and ads-b positions, dec 21. cars drawn from road speeds.'}
N = int(S[-1]['s1'] * FPS); still = [round(float(x) * FPS) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
json.dump({'page': 'story.html', 'look': look, 'extraJson': {'veh': f'{W}/veh.json', 'planes': f'{W}/planes.json', 'roads': f'{W}/roads.json', 'airport': 'data/airport.json'}, 'assets': assets, 'total': N, 'warm': 1, 'jpegQ': 95,
           'slices': [{'f0': f, 'f1': f + 1, 'warm': 1} for f in still] if still else [{'f0': f, 'f1': min(N, f + 96)} for f in range(0, N, 96)]}, open(out, 'w')); print(N, 'frames', N / FPS, 's')
