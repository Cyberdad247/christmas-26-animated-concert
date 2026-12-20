#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
npm ci --ignore-scripts --no-audit --no-fund
node_modules/.bin/sculta eval --strict --critique --out frost.obj frost.sculta
node_modules/.bin/sculta eval --strict --out work-frost.glb frost.sculta
mkdir -p work out
g++ -O3 -std=c++17 show.cpp -o show -l:libcairo.so.2
python3 prep.py 24
if [ -f out/24-This-Christmas.mp4 ]; then echo "Move the previous render before rebuilding."; exit 1; fi
python3 render.py 24
python3 qc.py out/24-This-Christmas.mp4
ffmpeg -v error -xerror -i out/24-This-Christmas.mp4 -f null -
