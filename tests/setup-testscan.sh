#!/bin/sh
# Makes out/testscan: the real scanner, but with public photos as the camera (docs/BUILDING.md)
r=$(cd "$(dirname "$0")/.." && pwd); export LFW=$r/tests/data/lfw_funneled FU=$r/src/usr OUT=$r/out; cd "$r/tests"
/usr/bin/python3 -s -c 'from common import *;import json;j=enrol(core.Engine(),person("George_W_Bush")[::2]);assert j.finished;json.dump(j.data(),open(os.environ["OUT"]+"/t.json","w"))'
printf '#!/bin/sh\nexport LFW=%s FU=%s OUT=%s\nexec /usr/bin/python3 -s %s/tests/testscan.py 2>/dev/null\n' "$LFW" "$FU" "$OUT" "$r" > $OUT/testscan; chmod 755 $OUT/testscan; [ -e $OUT/who ] || echo me > $OUT/who
