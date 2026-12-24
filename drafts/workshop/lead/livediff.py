# livediff.py VERSION : which files of the page in the current folder differ from the live page, whose file list is in this session's transcript
import json,re,hashlib,os,sys
T='/root/.claude/projects/-home-user-Dead-Sols/4e98a8ed-429f-574c-9cd1-435acf38d7a6.jsonl'; V=sys.argv[1]
def strings(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o,list):
        for v in o: yield from strings(v)
live={}
for line in open(T,errors='replace'):
    if V not in line or 'sha256' not in line: continue
    for s in strings(json.loads(line)):
        if s.startswith('{') and '"files"' in s and 'sha256' in s and V in s:
            try: d=json.loads(s)
            except Exception: continue
            live={f['path']:f['sha256'] for f in d['files']}; print(d['slug'],d['version'],len(live),'files live')
mine={}
for r,_,fs in os.walk('.'):
    for f in fs:
        p=os.path.join(r,f)[2:]; mine[p]=hashlib.sha256(open(p,'rb').read()).hexdigest()
print(len(mine),'files here')
new=[p for p in mine if p not in live]; ch=[p for p in mine if p in live and mine[p]!=live[p]]; gone=[p for p in live if p not in mine]
for n,l in (('new',new),('changed',ch),('gone',gone)): print(n,[(p,os.path.getsize(p) if os.path.exists(p) else None) for p in sorted(l)])
