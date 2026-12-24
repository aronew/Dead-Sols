"""edit.py FILE : replaces whole top-level functions in art/blender/aquarium.py by those in FILE; new ones go before the calls. A block '#CALLS' replaces the list of calls."""
import re, sys
T = 'art/blender/aquarium.py'; s = open(T).read(); new = open(sys.argv[1]).read()
calls = None
if '#CALLS' in new: new, calls = new.split('#CALLS\n', 1)
mark = '# ================================================================== everything'
if mark not in s: s = s.replace('far_water(); weeds()', mark + '\nfar_water(); weeds()')
blocks = re.split(r'(?m)^(?=def )', new)
pre, blocks = blocks[0], blocks[1:]
for b in blocks:
    n = re.match(r'def (\w+)', b).group(1); b = b.rstrip() + '\n\n\n'
    m = re.search(r'(?ms)^def %s\(.*?(?=^(?:def |# =====|[A-Z]+ = |if __name__))' % n, s)
    if m: s = s[:m.start()] + b + s[m.end():]
    else: s = s.replace(mark, b + mark)
if pre.strip(): 
    for l in pre.strip().split('\n'):
        k = l.split(' = ')[0]
        if re.search(r'(?m)^%s = .*$' % re.escape(k), s): s = re.sub(r'(?m)^%s = .*$' % re.escape(k), lambda _: l, s, count=1)
        else: s = s.replace('\n\ndef at(line', '\n' + l + '\n\n\ndef at(line', 1)
if calls: s = re.sub(r'(?ms)(?<=# ={66} everything\n).*?(?=\nif __name__)', lambda _: calls.rstrip() + '\n', s)
open(T, 'w').write(s)
