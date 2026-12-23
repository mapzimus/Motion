# Job for "The week wraps up early": the same commute minutes on several days, buses by crowding first, then road traffic.
# usage: python3 make-commute.py WORKDIR JOB_OUT [frame,frame,...]   (frames: stills only)
# WORKDIR holds transit.json, tr/ (prep-traffic.py + roads-from-traffic.py output), bg-hi.png and city.glb.
import json, sys
from datetime import datetime
from zoneinfo import ZoneInfo
W, out = sys.argv[1:3]; W = W.rstrip('/'); FPS = 24
day0 = int(datetime(2026, 12, 21, tzinfo=ZoneInfo('America/New_York')).timestamp() * 1000)
c = lambda d, h, m: f'{24 * d + h}:{m:02d}'
# (from, to, day, minutes past 7:00 at start and end)
SHOTS = [(0, 13, 0, 12, 40), (13, 22.5, 1, 20, 40), (22.5, 32, 2, 20, 40), (32, 44, 0, 32, 60), (44, 53, 1, 40, 60), (53, 62, 2, 40, 60)]
warp = [k for a, b, d, m0, m1 in SHOTS for k in ([a, c(d, 7, m0)], [b, c(d, 7, m1)])]
E = .35; bus, road = [1, 0, 1], [.0, 1, .35]
mix = [[0, 0, 0, .5], [1, *bus]]
for t in (13, 22.5): mix += [[t - E, *bus], [t, 0, 0, 1], [t + E, *bus]]
mix += [[32 - E, *bus], [32, 0, 0, 1], [35, *road]]
for t in (44, 53): mix += [[t - E, *road], [t, 0, .12, .35], [t + E, *road]]
mix += [[62, *road]]
cam = [[0, -71.045, 42.362, -8, 44, 2900], [7, -71.062, 42.356, -14, 50, 1500], [18, -71.064, 42.354, -8, 52, 1380], [31, -71.064, 42.354, -2, 50, 1450], [37, -71.055, 42.358, 0, 40, 2350], [49, -71.055, 42.357, 4, 39, 2300], [62, -71.055, 42.357, 8, 39, 2350]]
lines = [[.6, 6.4, 'Every beam is a subway train. Every pink bus is low on seats.'], [6.9, 12.6, 'Monday, about a hundred of them at once.'], [13.4, 22.1, 'Tuesday, about the same.'], [22.9, 31.6, 'Wednesday, about seventy.'],
         [32.6, 37.6, 'Now the roads, back on Monday.'], [38, 43.6, 'Yellow is slow. Red is jammed.'], [44.4, 52.6, 'Tuesday was a little worse.'], [53.4, 61.9, 'Wednesday, less than half of it was left.']]
look = {'house': True, 'fps': FPS, 'day0': day0, 'warp': warp, 'cam': cam, 'mix': mix, 'lines': lines, 'columns': False, 'ss': 2, 'bgHi': '/bg-hi.png', 'bgRoads': '/bg-roads.png', 'groundTint': '#ffffff',
        'bloom': .22, 'bloomRadius': .3, 'bloomThreshold': .7, 'fogNear': 5000, 'fogFar': 12000, 'crowd': ['#cfe0ff', '#ff2f98', '#ff2f98', '#7d8798'], 'crowdWidth': [1, 1.6, 1.6, 1], 'modeWidth': {k: 1.6 for k in ('red', 'orange', 'blue', 'green', 'cr', 'ferry')}, 'modeColors': {'cr': '#c77bd6'},
        'transitMinPx': 1.6, 'trailSec': 45, 'dots': {'bus': 11, 'crowded': 40, 'rail': 16, 'tail': .4}, 'beams': {'h': .06, 'w': .0032, 'gain': .8},
        'city': {'url': '/city.glb', 'lat0': 42.353, 'lon0': -71.068, 'gain': .5, 'fade': [1100, 1850]},
        'greenA': 0, 'warmA': 0, 'streamFrom': 31, 'roadLines': {}, 'credit': 'mbta vehicle feed, new england 511 traffic, dec 21 to 23'}
N = 62 * FPS; warm = lambda f1: 1
N = 62 * FPS; still = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
job = {'page': 'traffic.html', 'look': look, 'extraJson': {'transit': f'{W}/transit.json', 'traffic': f'{W}/tr/traffic.json', 'roads': f'{W}/tr/roads.json'},
       'assets': {'/fonts/': 'fonts/', '/traffic/': f'{W}/tr/tex/', '/bg-hi.png': f'{W}/bg-hi.png', '/city.glb': f'{W}/city.glb', '/bg-roads.png': f'{W}/bg-roads.png'}, 'total': N, 'warm': N, 'jpegQ': 95,
       'slices': [{'f0': f, 'f1': f + 1, 'warm': warm(f + 1)} for f in still] if still else [{'f0': f, 'f1': min(N, f + 124), 'warm': warm(min(N, f + 124))} for f in range(0, N, 124)]}
json.dump(job, open(out, 'w')); print(N, 'frames,', len(job['slices']), 'slices')
