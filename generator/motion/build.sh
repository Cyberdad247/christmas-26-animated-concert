#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
for file in ../../Christmas26-Bifrost.mp4 ../../"mr.grinch pilot.mp4" ../../"Rudolph red nose pilot.mp4" ../../"what's this pilot.mp4" fonts/Montserrat_700Bold.ttf fonts/PlayfairDisplay_400Regular_Italic.ttf;do
 test -f "$file" || { echo "Missing $file";exit 1; }
done
for dir in work out filmwork;do
 test ! -e "$dir" || { echo "Start with a clean checkout. $dir exists."; exit 1; }
done
mkdir work out filmwork
cp "../../mr.grinch pilot.mp4" work/pilot04.mp4
cp "../../Rudolph red nose pilot.mp4" work/pilot08.mp4
cp "../../what's this pilot.mp4" work/pilot19.mp4
npm ci --ignore-scripts --no-audit --no-fund
python3 meshes.py
g++ -O3 -march=native -ffast-math -std=c++17 stage3d.cpp -o show
python3 prep.py $(seq 1 24)
python3 interlude.py
python3 run.py
python3 previews.py
python3 assemble.py
python3 inspect_film.py Christmas26-Film
python3 inspect_film.py Christmas26-Full-540p
