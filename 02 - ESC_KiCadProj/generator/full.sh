# Finished board from the placed one, checks included; fails when anything is left
cd "$(dirname "$0")"; nice -n 5 bash finish.sh 2>&1 | cut -c1-400; grep gap ${ESC_WORK:-/tmp/escm6}/cc.txt | sort | uniq | head -${1:-12}; python3 drclist.py
