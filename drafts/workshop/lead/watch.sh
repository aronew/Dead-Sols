#!/bin/bash
# watch.sh N [SECONDS] : waits until the swarm has N answers (or the reviewer has reported), then says which
D=/root/.claude/projects/-home-user-Dead-Sols/4e98a8ed-429f-574c-9cd1-435acf38d7a6/subagents/workflows; end=$((SECONDS + ${2:-1500}))
c() { grep -c '"type":"result"' $D/$1/journal.jsonl; }
r0=$(c wf_8861de2a-4ec)
while [ $SECONDS -lt $end ] && [ $(c wf_67aabe79-b6c) -lt $1 ] && [ $(c wf_8861de2a-4ec) = $r0 ]; do sleep 5; done
date -u +%H:%M:%S; python3 - <<'P'
import json
D='/root/.claude/projects/-home-user-Dead-Sols/4e98a8ed-429f-574c-9cd1-435acf38d7a6/subagents/workflows/'
for w in ('wf_67aabe79-b6c','wf_8861de2a-4ec'):
    lab={}; s=[]; d=[]
    for l in open(D+w+'/journal.jsonl'):
        j=json.loads(l)
        if j.get('type')=='started': lab[j['agentId']]=j.get('label'); s.append(j['agentId'])
        if j.get('type')=='result': d.append(j['agentId'])
    print(w,'done:',', '.join(lab.get(a,a) for a in d) or '-','| running:',', '.join(lab[a] for a in s if a not in d) or '-')
P
