"""used.py FROM [TO] : what all agents and I used between two times (UTC, 2026-12-24T20:40), in million tokens"""
import json,glob,os,sys
a=sys.argv[1]; b=sys.argv[2] if len(sys.argv)>2 else '9'
B='/root/.claude/projects/-home-user-Dead-Sols/4e98a8ed-429f-574c-9cd1-435acf38d7a6'
def one(f):
    seen={}; 
    for l in open(f,errors='ignore'):
        if '"usage"' not in l: continue
        try: d=json.loads(l)
        except Exception: continue
        t=d.get('timestamp','')
        if not (a<=t<b): continue
        m=d.get('message') or {}; u=m.get('usage') or {}
        seen[m.get('id')]=(u.get('output_tokens',0),u.get('cache_creation_input_tokens',0),u.get('cache_read_input_tokens',0))
    return [sum(v[k] for v in seen.values()) for k in range(3)]
rows=[(os.path.basename(f)[6:16],one(f)) for f in glob.glob(B+'/subagents/**/agent-*.jsonl',recursive=True)]
me=one(B+'.jsonl'); s=[sum(r[1][k] for r in rows) for k in range(3)]
cost=lambda v: v[0]*25/1e6+v[1]*6.25/1e6+v[2]*.5/1e6
print('agents: out %.2f  written %.2f  read %.1f   (weight %.0f)'%(*[v/1e6 for v in s],cost(s)),' | me: out %.2f written %.2f read %.1f (weight %.0f)'%(*[v/1e6 for v in me],cost(me)))
for n,v in sorted(rows,key=lambda r:-cost(r[1]))[:int(os.environ.get('TOP',0))]: print('  ',n,'%.2f %.2f %.1f  weight %.0f'%(*[x/1e6 for x in v],cost(v)))
