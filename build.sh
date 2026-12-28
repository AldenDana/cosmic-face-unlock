#!/bin/sh
# Packs everything into face-unlock_<version>_amd64.deb. Run fetch-models.sh and build-greeter.sh first.
set -e
cd "$(dirname "$0")"; V=$(sed -n 's/^Version: //p' src/DEBIAN/control); L=usr/lib/face-unlock
for f in out/greeter-prod src/$L/models/detect.onnx src/$L/models/recognise.onnx; do
    [ -e $f ] || { echo "$f is missing, see docs/BUILDING.md" >&2; exit 1; }
done
rm -rf build; cp -r src build; find build -name __pycache__ -prune -exec rm -r {} +
install -D -s out/greeter-prod build/$L/session/cosmic-greeter
cp patches/cosmic-greeter.patch build/usr/share/doc/face-unlock/
find build -type d -exec chmod 755 {} +; find build -type f -exec chmod 644 {} +
(cd build; chmod 755 DEBIAN/p* usr/bin/face-unlock $L/scan $L/admin $L/keyring $L/lock-screen $L/login-* $L/session/cosmic-greeter)
dpkg-deb -Zgzip -z${LEVEL:-6} --root-owner-group --build build "face-unlock_${V}_amd64.deb"; rm -rf build
