#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
mkdir -p tmp
export PYTHONDONTWRITEBYTECODE=1
python build.py
game=catchball-0.8.2.html
DISTANCES="8 16" python ../v08/verify_pointer_play.py --candidate "$game" --output tmp/verify_pointer_play.json
python ../v08/verify_phase.py --candidate "$game" --output tmp/verify_phase.json
python ../v08/control-tests/check.py --candidate "$game" --output tmp/check.json
CASES='[["e",15,false,3400,0,0,0],["q",16,false,6500,0,0,0]]' python ../v08/recovery/live4.py --candidate "$game" --output tmp/pick.json
python browser.py
node compare.cjs >tmp/compare.json
python summarize.py
