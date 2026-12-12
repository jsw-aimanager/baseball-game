#!/bin/bash
set -eu
# Run from game/v08/review01, preserving sampling policy for both builds.
: "${1:?candidate HTML}" "${2:?name prefix}"
export ROLL
ROLL=$(python -c 'import json; print(json.dumps([[key,3200,1020,1,seed] for seed in [4,23,31,42,73,119,201,331] for key in ["e","q"]]))')
python roll_route.py --candidate "$1" --output "$2-seeds.json"
