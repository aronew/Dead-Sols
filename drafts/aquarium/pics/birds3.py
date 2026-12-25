"""Every flock of the room file against every sign and against the marks of the hole, both ways round: in how many of 100 runs, and for how long, a bird is in front of a
sign that lies before her in the picture. The flight is that of game/src/birds.gd, her way is the one of pics/trace.js. python3 pics/birds3.py ["x,height,count;…"]"""
import json, sys, numpy as np
P = json.load(open('pics/trace.json')); D = json.load(open('game/rooms/aquarium_01.json')); rng = np.random.default_rng(7)
SIGNS = {'hall': (17.5, 20.3, 3.22, 4.32, 7.9, 0), 'foot': (37.7, 40.5, 3.75, 4.6, 2.4, 0), 'cove': (49.35, 51.75, 3.85, 4.85, 4.4, 0), 'tunnel end': (53.9, 56.85, 7.42, 8.32, 2.9, 0), 'rock': (60.68, 63.44, 7.3, 8.3, 4.0, 0),
         'lift': (15.7, 18.3, 13.35, 14.35, 1.3, 0), 'landing': (16.0, 18.6, 20.5, 21.5, 1.3, 0), 'doors': (8.92, 11.32, 5.44, 6.42, -1.6, 2), 'diver': (69.53, 72.17, 17.53, 20.17, 2.3, 2), 'edge at the bridge': (65.0, 66.0, 15.5, 16.1, -1.5, 0), 'edge at the terrace': (69.0, 70.0, 15.5, 16.1, -1.5, 0), 'hatch': (66.0, 69.0, 16.0, 18.2, 2.2, 0)}
def runs(way, home, h, n, tries=150):
    path = P['normal' if way == 1 else 'turned']; sums = {k: [] for k in SIGNS}
    for _ in range(tries):
        B = [dict(p=np.array([home + (i - (n - 1) / 2) * 0.7 + rng.uniform(-.2, .2), h]), wait=-1, fly=False, size=1.0) for i in range(n)]; cov = dict.fromkeys(SIGNS, 0)
        for hx, hz, s in path:
            if abs(hx - home) > 19: continue
            for b in B:
                if not b['fly'] and b['wait'] < 0:
                    q = np.hypot(b['p'][0] - hx, b['p'][1] - hz)
                    if q < 3.5: b['wait'] = int(q * 2) + rng.integers(0, 11); b['away'] = np.sign(b['p'][0] - hx) if abs(b['p'][0] - hx) > .5 else rng.choice((-1, 1))
                elif not b['fly']:
                    b['wait'] -= 1
                    if b['wait'] < 0:
                        b.update(fly=True, t=0, beat=0, dir=b['away'] if rng.random() < .86 else -b['away'], fast=rng.uniform(.10, .19), goal=rng.uniform(.62, 1) if rng.random() < .7 else rng.uniform(1.1, 1.5)); b['v'] = np.array([b['dir'] * rng.uniform(.03, .07), rng.uniform(.09, .15)]); b['p'][1] += .16
                        for o in B:
                            if not o['fly'] and o['wait'] < 0 and abs(o['p'][0] - b['p'][0]) < 2.4: o['wait'] = rng.integers(2, 13); o['away'] = b['away']
                else:
                    b['t'] += 1
                    if b['t'] % (2 if b['t'] < 30 else 3) == 0:
                        b['beat'] = (b['beat'] + 1) % 4
                        if b['beat'] == 2: b['v'][1] += .032
                    b['v'][1] = max(b['v'][1] - .0033, -.02); b['v'][0] += (b['dir'] * b['fast'] - b['v'][0]) * .045; b['p'] = b['p'] + b['v']; b['size'] += (b['goal'] - b['size']) * .012
            B = [b for b in B if not b['fly'] or (abs(b['p'][0] - hx) < 16 and b['p'][1] - hz < 12)]
            ex, ez = hx + 2.3 * s, hz + 3.37
            for k, (a, b_, c, e, y, only) in SIGNS.items():
                if only and only != (1 if way == 1 else 2): continue
                f = 16 / (16 + y); x0, x1, z0, z1 = ex + (a - ex) * f, ex + (b_ - ex) * f, ez + (c - ez) * f, ez + (e - ez) * f
                if k == 'tunnel end' and ez + (7 - ez) * 16 / 14.5 > z0 + 0.3: continue            # the balcony itself is in front of it
                if x0 > ex - 11.5 and x1 < ex + 11.5 and z1 < ez + 6.5 and z0 > ez - 6.5 and (min(x0, x1) - hx) * s > (-1.5 if s > 0 else 0):
                    cov[k] += any(x0 - .28 * b['size'] < b['p'][0] < x1 + .28 * b['size'] and z0 - .28 * b['size'] < b['p'][1] + (0 if b['fly'] else .2) < z1 + .28 * b['size'] for b in B)
        for k in SIGNS: sums[k].append(cov[k])
    return ', '.join(f"{k} {100 * np.mean(np.array(v) > 0):.0f} % ({np.mean(v):.0f} ticks)" for k, v in sums.items() if np.mean(np.array(v) > 0) > 0.03) or '-'
flocks = [(x, 27 - r, n) for x, r, n in D['birds']] if len(sys.argv) < 2 else [tuple(float(q) for q in s.split(',')) for s in sys.argv[1].split(';')]
for x, h, n in flocks: print(f"x {x:5} height {h:4}, {int(n)} birds | up: {runs(1, x, h, int(n))} | back: {runs(-1, x, h, int(n))}")
