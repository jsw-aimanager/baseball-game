#!/bin/bash
# Short, fixed regression set chosen before implementation. Use separate output directories.
set -eu
: "${1:?HTML path}" "${2:?output prefix}"
export PROBE_CASES='[["v60-t990",60,0,990],["v60-t1010",60,0,1010],["v50-t1660",50,800,1660],["v50-t1700",50,800,1700],["v58-aim640",58,640,0],["v60-aim160",60,160,0],["v62-aim0",62,0,0]]'
export TRANSITIONS='entry-60-128 entry-60-160 entry-60-200 entry-62-128 rise-60-32 turn-60-160 turn-60-200 turn-62-128 turn-62-160'
python moving.py --candidate "$1" --output "moving-$2.json"
python transition.py --candidate "$1" --output "transition-$2.json"
