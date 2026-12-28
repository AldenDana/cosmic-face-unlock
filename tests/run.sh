#!/bin/sh
# sh tests/run.sh              quick tests, no photos or webcam needed
# LFW=<folder> sh tests/run.sh photos   also the tests on public photos (see docs/BUILDING.md)
cd "$(dirname "$0")"; r=$(cd .. && pwd); export FU=$r/src/usr OUT=$r/out/test PYTHONDONTWRITEBYTECODE=1; mkdir -p "$OUT"; bad=0
t="t_enrol t_scan t_admin t_login t_keyring"; [ "$1" = photos ] && t="$t view t_serve t_live"
for i in $t; do echo "== $i"; /usr/bin/python3 -s $i.py || bad=1; done
[ $bad = 0 ] && echo "all passed" || { echo "SOMETHING FAILED"; exit 1; }
