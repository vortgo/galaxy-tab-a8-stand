#!/bin/bash
set -eu
cd "$(dirname "$0")"
P=${CAD_PYTHON:-python}
"$P" stand.py >stand.log 2>&1 & first=$!
"$P" cradle10.py >cradle.log 2>&1 & second=$!
wait "$first";wait "$second"
"$P" samples.py >samples.log
"$P" layout10.py >plates.log
python3 slice.py >slice.log & first=$!
"$P" travel10.py >travel.log & second=$!
"$P" viewer10.py && python3 browser_test.py >browser.log
wait "$first";wait "$second"
"$P" assembly10.py >checks.log
"$P" locks.py >locks.log
python3 figures.py
"$P" assembly00/mechanics.py check pack
"$P" assembly00/flex.py >assembly00/flex-checks.txt
python3 assembly00/check_view.py >assembly00/browser-check.txt
python3 assembly00/check_controls.py >assembly00/playback.txt
python3 release.py
python3 release_test.py
