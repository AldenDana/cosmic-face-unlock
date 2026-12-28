# Face Unlock for the COSMIC lock screen

Unlocks the [COSMIC](https://github.com/pop-os/cosmic-epoch) lock screen on Pop!_OS 24.04 when you look at your webcam. Nothing to press, and your password keeps working the whole time.

<p align="center"><img src="docs/scanning.png" width="760" alt="The scanning circle: a ring that fills during setup, and a node mesh over the face while unlocking"></p>

- **Automatic.** The lock screen starts looking for you when you come back, move the mouse or wake the screen.
- **A front view is enough.** It takes about half a second of a clear match.
- **Guided setup** with three views (straight, slightly left, slightly right). A ring fills for each view, turns green and plays a sound.
- **Offline.** Recognition runs on your computer. The app has no network code.
- **Lock screen only.** The login screen, `sudo` and SSH still ask for your password, and no PAM files are changed.
- **Works with an ordinary webcam.** No infrared camera needed. Please read [Security](#security) for what that means.

> [!NOTE]
> **Status: early.** Built for and tested on one laptop (Dell Latitude 7380, Pop!_OS 24.04, `cosmic-greeter` 1.12.0). The settings app has been used with a real webcam. The lock screen part has been tested in a separate test session with photos as the camera, and not yet in daily use. Keep your password at hand.

> [!NOTE]
> **This project is AI-assisted.** The code and documentation were written with an AI coding assistant, under my direction.

This is an independent project. It is not made or endorsed by System76.

## Install

You need Pop!_OS 24.04 with COSMIC, a 64-bit Intel or AMD computer, and a webcam.

1. Download `face-unlock_<version>_amd64.deb` from [Releases](../../releases).
2. Install it:

   ```sh
   sudo apt install ./face-unlock_*_amd64.deb
   ```

3. Open **Face Unlock** from the launcher, press **Add** and follow the ring. Keep your sound on: you hear when each view is done.
4. Switch on **Unlock with your face**. It checks that it recognises you first.
5. **Log out and back in once**, so that your session starts the new lock screen. After that, switching on and off works from the next lock.

It conflicts with the `howdy` package, so remove that first if you have it.

## Use

Lock the screen as usual, and look at the camera when you want to get back in.

| Situation | What happens |
| --- | --- |
| You lock the screen and stay in front of it | It does not unlock again straight away. It waits until you have left the picture, or until you move the mouse or press a key more than 3 seconds after locking. |
| You come back | It sees you and unlocks. |
| Nobody is there for 60 seconds | The camera switches off. The mouse, a key or waking the screen starts it again. |
| The screen is off or the lid is closed | The camera stays off. |
| A face does not match for 8 seconds | That counts as one failed round and the camera switches off until the next mouse or key activity. After 5 rounds it stays off until the next lock. |
| You prefer to type | Just type your password, also during a scan. |

<p align="center"><img src="docs/app.png" width="380" alt="The settings window"></p>

In the app, **Test** shows what the lock screen sees without changing anything, **Redo** records your face again, and **Remove** deletes your face data and switches the feature off.

## Security

This is a convenience feature. Know what it does and does not do:

- **It has no protection against photos.** An ordinary webcam sees a flat picture, so a good photo or video of you can unlock the screen. Do not use it if that matters to you.
- The system password is still needed to log in after a restart, for `sudo`, and to change anything in the app.
- Your face is stored as up to 30 lists of 128 numbers in `/etc/face-unlock/users/<you>.json`. The file belongs to root and only your own user group can read it. No pictures are saved.
- The scanner runs as your user, not as root. Only its exit code can unlock the screen.
- If anything fails (no camera, missing files, a crash in the scanner), the screen stays locked and waits for the password.

**Measured** on public photos ([LFW](https://vis-www.cs.umass.edu/lfw/)), with the recognition code of version 2.1.0: 99 of 99 front-view photos of the 6 enrolled people were accepted, and 0 of 2,298 attempts by 383 other people. That is a small test with press photos. It says nothing about twins, relatives or poor light.

## What it changes on your system

| Path | Purpose |
| --- | --- |
| `/usr/bin/face-unlock` | The settings app |
| `/usr/lib/face-unlock/` | Scanner, recognition, models and a patched copy of `cosmic-greeter` |
| `/usr/local/bin/cosmic-greeter` | Link to a small script. Your session finds it before `/usr/bin/cosmic-greeter` and starts the patched lock screen. |
| `/etc/face-unlock/` | Your face data and the on/off marker |

The original `cosmic-greeter` package stays untouched. The script falls back to it when the patched copy does not start. While Face Unlock is off, the patched copy does not start the scanner.

**COSMIC updates:** the patched copy does not update together with COSMIC. After an update of `cosmic-greeter`, this package may need a new build, see [Building](docs/BUILDING.md#moving-to-a-newer-cosmic-greeter).

## Uninstall

```sh
sudo apt remove face-unlock
```

This also deletes your face data. Log out and back in to get the original lock screen.

## Problems

| Problem | Try this |
| --- | --- |
| Nothing happens on the lock screen | Is the switch in the app on? Did you log out and in after installing? `readlink /proc/$(pgrep -u $USER cosmic-greeter)/exe` should show `/usr/lib/face-unlock/session/cosmic-greeter`. Then move the mouse a few seconds after locking. |
| "The camera is not available" | Another app is using it. Close it and try again. |
| The wrong camera is used | It picks a device named "Integrated_Webcam", otherwise `/dev/video0`. Change `camera_path()` in `/usr/lib/face-unlock/core.py`. |
| It often does not recognise you | Press **Redo** in the light you normally sit in. |
| "Too dark" | Add some light. An ordinary webcam cannot see in the dark. |
| The lock screen misbehaves | Switch to a text console with <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F3</kbd>, log in with your password and run `sudo apt remove face-unlock`. |

## More

- [How it works](docs/HOW-IT-WORKS.md): the parts, the scanner protocol, the recognition settings
- [Building and testing](docs/BUILDING.md)
- [Changelog](CHANGELOG.md)

## Licences and thanks

Face Unlock is [GPL-3.0-only](LICENSE), like `cosmic-greeter`. It builds on:

- [cosmic-greeter](https://github.com/pop-os/cosmic-greeter) by System76, GPL-3.0-only. The changes are in [`patches/cosmic-greeter.patch`](patches/cosmic-greeter.patch).
- [Howdy](https://github.com/boltgolt/howdy) by boltgolt, MIT, for the idea and approach.
- [YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) (MIT) and [SFace](https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface) (Apache-2.0) from OpenCV Zoo.
