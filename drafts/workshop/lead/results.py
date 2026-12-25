"""results.py RUN_ID [N] : what the finished agents of a workflow gave back (label, then the answer), N = only the last N"""
import json, sys, glob
d = glob.glob('/root/.claude/projects/-home-user-Dead-Sols/*/subagents/workflows/' + sys.argv[1])[0]
rows = [json.loads(l) for l in open(d + '/journal.jsonl')]
done = [r for r in rows if r.get('type') == 'result' or 'result' in r]
for r in done[-int(sys.argv[2]) if len(sys.argv) > 2 else 0:]:
    q = r.get('result'); print('=====', r.get('label') or r.get('agentId') or r.get('key', '')[:12]); print(q if isinstance(q, str) else json.dumps(q, indent=1, ensure_ascii=False))
print(len(done), 'finished of', len({r.get('agentId') for r in rows if r.get('agentId')}))
