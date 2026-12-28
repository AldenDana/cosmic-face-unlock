#!/bin/sh
# Builds the patched COSMIC lock screen into out/greeter-prod. Takes a while and a few GB of disk.
# JOBS=2 sh build-greeter.sh limits the number of parallel compile jobs.
set -e
cd "$(dirname "$0")"; here=$PWD; commit=55719f95d277c1b2b00aee866dd4aa7ef2fb193e; src=out/cosmic-greeter
mkdir -p out
[ -d $src/.git ] || git clone --filter=blob:none https://github.com/pop-os/cosmic-greeter $src
cd $src; git checkout -q -f $commit; git clean -fdq src; git apply "$here/patches/cosmic-greeter.patch"
[ -n "$PREPARE_ONLY" ] && exit
# The fallback wallpaper is stored in Git LFS; without it, only a placeholder would be built in
want=$(sed -n 's/^oid sha256://p' res/background.png)
if [ -n "$want" ]; then
    curl -fsSL -o res/background.new https://media.githubusercontent.com/media/pop-os/cosmic-greeter/$commit/res/background.png
    echo "$want  res/background.new" | sha256sum -c --status || { echo "wallpaper: wrong checksum" >&2; exit 1; }
    mv res/background.new res/background.png
fi
cargo build --release ${JOBS:+-j$JOBS} -p cosmic-greeter --bin cosmic-greeter
cp target/release/cosmic-greeter "$here/out/greeter${SUFFIX:--prod}"
