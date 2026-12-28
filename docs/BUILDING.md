# Building and testing

## Build the package

On Pop!_OS 24.04:

```sh
sudo apt install git curl build-essential pkg-config libclang-dev libdav1d-dev libinput-dev \
    libpam0g-dev libwayland-dev libxkbcommon-dev
# Rust: see https://rustup.rs, the right version is picked automatically

sh fetch-models.sh     # 39 MB, checked against fixed SHA-256 sums
sh build-greeter.sh    # patched lock screen; JOBS=2 limits the load
sh build.sh            # makes face-unlock_<version>_amd64.deb
```

`gentle.sh <command>` runs a command at half a processor core, for laptops that do not cope well with long full load.

## Test

The tests need the packages that `face-unlock` depends on (`python3-opencv`, `python3-numpy`, `python3-gi`) and the models.

```sh
sh tests/run.sh
```

| Test | Checks |
| --- | --- |
| `t_enrol` | Guided setup on a simulated clock: order of the views, ring, hints, small turns, off-centre camera, wrong person |
| `t_scan` | When the camera runs and when it unlocks: walking away, coming back, screen off, sleep, wrong face, dark room |
| `t_login` | The one-time ticket, the choice between the new and the original login page, and closing it quickly |
| `t_keyring` | Opening a keyring, with a separate keyring service and an empty home folder |
| `t_admin` | The root helper's logic, on temporary files |

The other tests use public photos in place of the webcam. Unpack [LFW funneled](https://ndownloader.figshare.com/files/5976015) (about 230 MB) and point `LFW` to it:

```sh
LFW=/path/to/lfw_funneled sh tests/run.sh photos
```

| Test | Checks |
| --- | --- |
| `t_serve` | The login scanner as a real process: loaded in time, refuses others, switches the camera off |
| `t_live` | Owner accepted, other people refused |
| `view` | Draws all states of the scanning picture to `out/test/view.png` |
| `t_window` | The settings window without a camera: stray key presses, reminders. Run it like `t_gui`. |
| `t_gui` | Clicks through the settings app. Run it by hand on a display, with `FU`, `LFW` and `OUT` set as in `run.sh`. |

### Test the lock screen without your webcam

`FACE_UNLOCK_TEST_SCAN` sets another scanner path **at compile time**. Never install such a build.

```sh
LFW=... sh tests/setup-testscan.sh       # photos of one person as the camera
FACE_UNLOCK_TEST_SCAN=$PWD/out/testscan SUFFIX=-test sh build-greeter.sh
```

This writes `out/greeter-test`. Run it inside a nested or headless Wayland compositor that supports `ext-session-lock-v1`. Write `me` or `other` to `out/who` to choose who appears.

## Moving to a newer cosmic-greeter

1. Change `commit` in `build-greeter.sh`.
2. Run `PREPARE_ONLY=1 sh build-greeter.sh`. If the patch does not apply, fix it in `out/cosmic-greeter`, then save it with `git add -N src/face.rs && git diff > ../../patches/cosmic-greeter.patch`.
3. Update the commit in `src/usr/share/doc/face-unlock/copyright`, raise the version in `src/DEBIAN/control`, build and test.
