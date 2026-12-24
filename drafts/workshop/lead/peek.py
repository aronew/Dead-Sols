"""peek.py [N] ID… : the last N things an agent said or did, short"""
import sys, json, glob, os
a=sys.argv[1:]; n=int(a.pop(0)) if a[0].isdigit() and len(a[0])<4 else 6
for i in a:
    fs=glob.glob(f'/root/.claude/projects/-home-user-Dead-Sols/4e98a8ed-429f-574c-9cd1-435acf38d7a6/subagents/**/agent-{i}*.jsonl',recursive=True)
    for f in fs:
        out=[]; tok=0
        with open(f,'rb') as h:
            h.seek(max(0,os.path.getsize(f)-1500000)); 
            for l in h.read().decode('utf8','ignore').split('\n')[1:]:
                try: d=json.loads(l)
                except Exception: continue
                m=d.get('message') or {}
                if d.get('type')!='assistant': continue
                for c in m.get('content') or []:
                    if c.get('type')=='text' and c['text'].strip(): out.append((d.get('timestamp','')[11:19],'SAYS '+c['text'].strip().replace('\n',' ')[:260]))
                    if c.get('type')=='tool_use': out.append((d.get('timestamp','')[11:19],c['name']+' '+str(c['input'].get('description') or c['input'].get('file_path') or list(c['input'].values())[:1])[:150]))
        print('==',i,os.path.basename(f)); [print('  ',t,s) for t,s in out[-n:]]
