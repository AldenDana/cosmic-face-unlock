#!/bin/sh
# Downloads the two face models from OpenCV Zoo (39 MB) and checks them.
set -e
cd "$(dirname "$0")/src/usr/lib/face-unlock"; mkdir -p models; cd models
zoo=https://media.githubusercontent.com/media/opencv/opencv_zoo
get() {   # file, sha256, address
    if echo "$2  $1" | sha256sum -c --status 2>/dev/null; then echo "$1 is already here"; return; fi
    curl -fL --progress-bar -o "$1.part" "$3"
    echo "$2  $1.part" | sha256sum -c --status || { rm -f "$1.part"; echo "$1: wrong checksum, not kept" >&2; exit 1; }
    mv "$1.part" "$1"; echo "$1 downloaded and checked"
}
get detect.onnx 50ef07f702a31741ca46a4c0d947773b64143b9362780237bf0d427d6c79bab7 \
    $zoo/f7c288143430/models/face_detection_yunet/face_detection_yunet_2022mar.onnx
get recognise.onnx 0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79 \
    $zoo/f7c288143430/models/face_recognition_sface/face_recognition_sface_2021dec.onnx
