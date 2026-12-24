#!/bin/bash
# until.sh PATTERN N : waits until N agents of the swarm whose name fits the pattern have answered, then says where everybody is
B=/root/.claude/projects/-home-user-Dead-Sols/4e98a8ed-429f-574c-9cd1-435acf38d7a6/subagents/workflows/wf_67aabe79-b6c/journal.jsonl
count() { python3 - "$1" <<P
import json,re,sys
lab={}; n=0
for l in open('$B'):
    try: j=json.loads(l)
    except ValueError: continue
    if j.get('type')=='started': lab[j['agentId']]=j.get('label') or ''
    if j.get('type')=='result' and re.search(sys.argv[1], lab.get(j['agentId'],'')): n+=1
print(n)
P
}
while [ "$(count "$1")" -lt "$2" ]; do sleep 10; done
/tmp/claude-0/s/214224207069/scratchpad/dr/watch.sh 0 1
