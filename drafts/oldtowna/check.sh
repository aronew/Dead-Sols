#!/bin/bash
# all checks of the plan, both ways round
cd "$(dirname "$0")"; B=../bin; REPO=$PWD python3 plan.py > /dev/null
bash $B/ways.sh oldtowna
echo; echo "NORMAL, a wall over the whole height at: lane, yard, roof right, tin roof, bridge left, wagon, bridge end, slipway, quay"
bash $B/skips.sh oldtowna "34,19,26" "48,19,25" "46,11,18" "32,11,16" "33,2,10" "44,0,9" "58,0,10" "76,6,29" "84,0,28"
echo; echo "TURNED, at: passage, loading arm, bridge right, wagon, bridge left, street under the leap, noodle stand"
bash $B/skips.sh "oldtowna~" "6,20,28" "20,0,29" "33,0,10" "46,0,9" "58,0,10" "76,0,25" "84,0,25"
echo; echo "TURNED, the other way (roofs and lane instead of the leap); 'still reached' is right here"
bash $B/skips.sh "oldtowna~" "68,0,10" "45,11,18" "56,19,26"
echo; node leaps.js; echo; node gap.js | grep "gap 7, arm 5"
