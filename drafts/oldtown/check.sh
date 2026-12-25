#!/bin/bash
# all checks of the plan, both ways round: bash check.sh > checks.txt
cd "$(dirname "$0")"; B=../bin; REPO=$PWD python3 plan.py > /dev/null
bash $B/ways.sh oldtown
echo; echo "NORMAL, a wall over the whole height at: lane, gangway, roof, tin roof, long piece left, wagon, broken end, canal, slipway, quay, passage"
bash $B/skips.sh oldtown "36,19,26" "48,11,20" "43,11,18" "33,11,16" "33,0,10" "44,0,9" "57,0,9" "66,0,29" "78,0,29" "85,0,28" "88,20,28"
echo; echo "TURNED (x from its own left), at: passage, arm, bridge right, wagon, long piece left, street under the leap, noodle stand"
bash $B/skips.sh "oldtown~" "3,20,28" "18,0,29" "34,0,9" "48,0,9" "58,0,10" "78,0,25" "85,0,25"
echo; echo "TURNED, the two ways down (over the cat's island and the leap, or roofs and lane): 'still reached' is right here, because the other one is open"
bash $B/skips.sh "oldtown~" "66,0,10" "48,11,18" "55,19,26"
echo; node sweep.js; echo; node leaps.js; echo; node gap.js | grep 'arm 3 higher\|arm 5 higher, gap 7'; cat pics/real.txt
