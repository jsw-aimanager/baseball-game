#!/bin/bash
set -eu
: "${1:?HTML}" "${2:?prefix}"
# All clocks except live_roll and pre_video use deterministic game steps.
html=$1
tag=$2
probe() {
  python "$1.py" --candidate "$html" --output "$2-$tag.json"
}
probe authority authority
probe crouch_target chest
probe freeze freeze
probe bounce_probe bounce
probe preflight preflight
python summarize.py "$tag"
