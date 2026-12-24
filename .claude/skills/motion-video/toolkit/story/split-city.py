# The renderer hands files to the page in one message, which fails above roughly 100 MB. Splits a bake-boston.py .bin into parts.
# usage: python3 story/split-city.py IN.bin OUT_PREFIX N  -> OUT_PREFIX0.bin ...
import json, struct, sys
b = open(sys.argv[1], 'rb').read(); hl, = struct.unpack('<I', b[:4]); C = json.loads(b[4:4 + hl])['cells']; o = 4 + hl; n = int(sys.argv[3]); parts = [[[], []] for _ in range(n)]; size = [0] * n
for c in C:
    L = c['nv'] * 20 + c['ni'] * 4; k = size.index(min(size)); parts[k][0].append(c); parts[k][1].append(b[o:o + L]); size[k] += L; o += L
for k, (h, d) in enumerate(parts):
    j = json.dumps({'cells': h}).encode(); j += b' ' * (-len(j) % 4); open(f'{sys.argv[2]}{k}.bin', 'wb').write(struct.pack('<I', len(j)) + j + b''.join(d))
print([round(s / 1e6) for s in size], 'MB')
