"""merge_area.py : holograms (sw/holo/merge) and far cities (sw/cities) into sw/area, each exactly once; new files replace old ones, nothing is written through a hard link"""
import json, os, shutil, subprocess, sys
S = '/tmp/claude-0/s/214224207069/scratchpad'; SW = S + '/sw'; A = SW + '/area'; M = SW + '/holo/merge'; C = SW + '/cities'
def put(a, b):
    os.makedirs(os.path.dirname(b), exist_ok=True)
    if os.path.exists(b):
        if open(a, 'rb').read() == open(b, 'rb').read(): return 0
        os.unlink(b)
    shutil.copyfile(a, b); return 1
n = 0
for top in ('art', 'docs', 'game'):
    for d, _, fs in os.walk(f'{M}/{top}'):
        for f in fs: p = os.path.join(d, f); n += put(p, A + p[len(M):])
for f in ('far_parts', 'harbour_city', 'towers_city', 'oldtown_city'): n += put(f'{C}/art/blender/{f}.py', f'{A}/art/blender/{f}.py')
for a in ('harbour', 'towers', 'oldtown'):
    f = f'{A}/art/areas/{a}.json'; s = open(f).read(); os.unlink(f); open(f, 'w').write(s)          # its own file from here on
    subprocess.run([sys.executable, f'{C}/tools_city/{a}_rows.py'], check=True, env={**os.environ, 'ROOT': A}, stdout=subprocess.DEVNULL)
    d = json.load(open(f)); rows = json.load(open(f'{M}/rows/{a}.json')); d['rows'] = {**{k: v for k, v in d['rows'].items() if k not in rows}, **rows}
    text = open(f).read(); json.dump(d, open(f, 'w'), indent=1, ensure_ascii=False); print(a, len(d['rows']), 'rows', list(d['rows'])[-3:])
print(n, 'files new or changed')
