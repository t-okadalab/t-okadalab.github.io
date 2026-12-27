#!/bin/sh
# Rebuild the research-page videos and posters. Usage: sh _video_src/build.sh [output folder]
# Default output: assets/videos. Needs python3 (numpy, matplotlib), ffmpeg and the Helvetica Neue font (macOS).
set -e
src=$(cd "$(dirname "$0")" && pwd)
out=${1:-$src/../assets/videos}; mkdir -p "$out"; out=$(cd "$out" && pwd)
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp "$src"/*.py "$src"/*.npy "$tmp"; cd "$tmp"
python3 draw_offspring.py en offspring.mp4 & a=$!
python3 draw_crn.py & b=$!
python3 draw_info.py & c=$!
python3 draw_epi.py & d=$!
wait $a; wait $b; wait $c; wait $d
for p in offspring:offspring_drift crn:reaction_network info:information_transmission epi:transmission_inference; do
  n=${p##*:}; cp "${p%%:*}.mp4" "$out/$n.mp4"
  ffmpeg -y -loglevel error -sseof -0.2 -i "$out/$n.mp4" -frames:v 1 -q:v 3 "$out/${n}_poster.jpg"
done
