#!/bin/bash
set -eu
: "${1:?candidate HTML}" "${2:?name prefix}"
export ROLL
ROLL=$(python -c 'import json; print(json.dumps([[key,t,1020,1,15] for t in range(2600,5001,200) for key in ["e","q"]]))')
python roll_route.py --candidate "$1" --output "$2-timing.json"
