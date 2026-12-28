# Face Unlock for the COSMIC login and lock screen

Signs you in to [COSMIC](https://github.com/pop-os/cosmic-epoch) on Pop!_OS 24.04, and unlocks the screen, when you look at your webcam. Nothing to press, and your password keeps working the whole time.

<p align="center"><img src="docs/scanning.png" width="760" alt="The scanning circle: a ring that fills during setup, and a node mesh over the face while unlocking"></p>

- **Automatic.** The login page and the lock screen look for you by themselves. No key, no mouse.
- **A front view is enough.** Two clear pictures are enough.
- **Guided setup** with three views (straight, slightly left, slightly right). A ring fills for each view, turns green and plays a sound.
- **Offline.** Recognition runs on your computer. The app has no network code.
- **Login page and lock screen only.** `sudo` and SSH still ask for your password. None of Pop!_OS's own files are changed.
- **Works with an ordinary webcam.** No infrared camera needed. Please read [Security](#security) for what that means.

> [!NOTE]
> **Status: early.** Built for and tested on one laptop (Dell Latitude 7380, Pop!_OS 24.04, `cosmic-greeter` 1.12.0). The login page, the lock screen and the settings app are in use there with the real webcam, but only since 28 December 2026. Keep your password at hand.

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
5. **Restart the computer once**, so that the new login page and lock screen start. After that, switching on and off works at once.

It conflicts with the `howdy` package, so remove that first if you have it.

## Use

Lock the screen as usual, and look at the camera when you want to get back in.

| Situation | What happens |
| --- | --- |
| You lock the screen and stay in front of it | It sees you and unlocks again after a moment. To keep it locked, walk away, close the lid or let it sleep. |
| You come back | It sees you and unlocks. |
| Nobody is there | It keeps looking a few times a second. After 15 minutes the camera switches off, and the mouse, a key or waking the screen starts it again. |
| You press Suspend | It does not unlock until the computer has woken up again. |
| The screen is off or the lid is closed | The camera stays off. |
| A face does not match for 8 seconds | That counts as one failed round and the camera pauses for 5 seconds. After 5 rounds the pauses last 20 seconds. The mouse or a key ends a pause. |
| You switch the computer on | The login page looks for you at once and signs you in. |
| You log out | The login page looks for you too, so it signs you in again if you stay there. If the last face sign-in was less than a minute ago, it waits for the mouse or a key, so that a broken session cannot trap you. |
| You prefer to type | Just type your password, also during a scan. |

<p align="center"><img src="docs/app.png" width="380" alt="The settings window"></p>

**Saved passwords:** Pop!_OS opens the keyring, where apps keep passwords, with the password you type at login. After a face sign-in there is none, so a window asks for it. To avoid that, press **Set up** next to "Open the keyring too" in the app and type your login password once. This needs a security chip (TPM 2). Do it again after changing your password.

In the app, **Test** shows what the lock screen sees without changing anything, **Redo** records your face again, and **Remove** deletes your face data and switches the feature off.

## Security

This is a convenience feature. Know what it does and does not do:

- **It has no protection against photos.** An ordinary webcam sees a flat picture, so a good photo or video of you can unlock the screen. Do not use it if that matters to you.
- The system password is still needed for `sudo` and to change anything in the app.
- Your face is stored as up to 30 lists of 128 numbers in `/etc/face-unlock/users/<you>.json`. The file belongs to root and only your own user group can read it. No pictures are saved.
- On the lock screen, the scanner runs as your user, and only its exit code can unlock the screen.
- On the login page, the scanner is a system service with reduced rights and no network access. It leaves a ticket that PAM accepts once, within 15 seconds. The login page itself cannot make a ticket.
- If you set up the keyring, your login password is stored in `/etc/face-unlock/keyring/<you>.cred`, encrypted with a key inside the security chip and a second one on the disk. The file is useless on another computer. Someone with administrator rights on this one can decrypt it.
- If anything fails (no camera, missing files, a crash in the scanner), the screen waits for the password. If the login page itself fails twice within a minute, the original one starts.

**Measured** on public photos ([LFW](https://vis-www.cs.umass.edu/lfw/)), with the recognition code of version 2.1.0: 99 of 99 front-view photos of the 6 enrolled people were accepted, and 0 of 2,298 attempts by 383 other people. That is a small test with press photos. It says nothing about twins, relatives or poor light.

## What it changes on your system

| Path | Purpose |
| --- | --- |
| `/usr/bin/face-unlock` | The settings app |
| `/usr/lib/face-unlock/` | Scanner, recognition, models and a patched copy of `cosmic-greeter` |
| `/usr/local/bin/cosmic-greeter` | Link to a small script. Your session finds it before `/usr/bin/cosmic-greeter` and starts the patched lock screen. |
| `cosmic-greeter.service.d/face-unlock.conf`, `face-unlock-login.socket` and `.service` in `/usr/lib/systemd/system/` | Start the login page with face unlock |
| `/etc/pam.d/face-unlock-login` | Sign-in rules of that login page: a valid ticket, otherwise Pop!_OS's own rules |
| `face-unlock-keyring@.service` | Opens the keyring after a face sign-in, if you set that up |
| `/etc/face-unlock/` | Your face data, the encrypted keyring password and the on/off marker |

The original `cosmic-greeter` package stays untouched. The script falls back to it when the patched copy does not start. While Face Unlock is off, the patched copy does not start the scanner.

**COSMIC updates:** the patched copy does not update together with COSMIC. After an update of `cosmic-greeter`, this package may need a new build, see [Building](docs/BUILDING.md#moving-to-a-newer-cosmic-greeter).

## Uninstall

```sh
sudo apt remove face-unlock
```

This also deletes your face data. Restart the computer to get the original login page and lock screen.

## Problems

| Problem | Try this |
| --- | --- |
| Nothing happens on the lock screen | Is the switch in the app on? Did you restart after installing? `readlink /proc/$(pgrep -u $USER cosmic-greeter)/exe` should show `/usr/lib/face-unlock/session/cosmic-greeter`. |
| The keyring window still appears | Did you change your password? Press **Turn off** and **Set up** again. `journalctl -b -u 'face-unlock-keyring@*'` shows the reason. |
| "The camera is not available" | Another app is using it. Close it and try again. |
| The wrong camera is used | It picks a device named "Integrated_Webcam", otherwise `/dev/video0`. Change `camera_path()` in `/usr/lib/face-unlock/core.py`. |
| It often does not recognise you | Press **Redo** in the light you normally sit in. |
| "Too dark" | Add some light. An ordinary webcam cannot see in the dark. |
| The login page or lock screen misbehaves | Switch to a text console with <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F3</kbd>, log in with your password and run `sudo apt remove face-unlock`. |

## More

- [How it works](docs/HOW-IT-WORKS.md): the parts, the scanner protocol, the recognition settings
- [Building and testing](docs/BUILDING.md)
- [Changelog](CHANGELOG.md)

## Licences and thanks

Face Unlock is [GPL-3.0-only](LICENSE), like `cosmic-greeter`. It builds on:

- [cosmic-greeter](https://github.com/pop-os/cosmic-greeter) by System76, GPL-3.0-only. The changes are in [`patches/cosmic-greeter.patch`](patches/cosmic-greeter.patch).
- [Howdy](https://github.com/boltgolt/howdy) by boltgolt, MIT, for the idea and approach.
- [YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) (MIT) and [SFace](https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface) (Apache-2.0) from OpenCV Zoo.
