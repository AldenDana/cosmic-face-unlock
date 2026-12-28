# Changelog

## 2.4.0
Much faster.
- Login page: the scanner starts together with the login page, so the models and the camera are ready when it appears.
- Two very clear pictures are enough. A less clear match still needs five.
- The camera opens with all settings at once.
- Login page: no more wait of 10 seconds when the display program crashes while closing. The page also stops drawing before it closes.
- Lock screen: the mouse and keys count from 1.5 seconds after locking (was 3), and waking the screen is noticed sooner.

## 2.3.0
- Face unlock on the login page, with the same scanning picture.
- Falls back to the original login page if the new one fails twice within a minute.
- The fallback wallpaper was missing from earlier builds.

## 2.2.1 (2026-12-28)
- A stray key press while the window opens can no longer turn face unlock off.
- Each password window says what it is for, for example "turn face unlock OFF".
- Switching on or off works from the next lock. Before, it needed a new session.
- The app says so when you still need to log out and in after installing.

## 2.2.0 (2026-12-28)
First public version.
- New application ID, licence files for the models, documentation and build scripts.

## 2.1.1
- Setup needs a much smaller turn, measured from the user's own straight view.
- A sound for each finished view, and the next instruction waits until the user looks back.

## 2.1.0
- A front view is enough to unlock; the head turn was removed.
- Guided setup with three views and a ring that fills and turns green.
- Node mesh in place of the sweeping line.

## 2.0.0
- Automatic scanning on the lock screen with a live picture, in a patched copy of `cosmic-greeter`.
- No more changes to PAM files. Upgrading removes the ones from version 1.

## 1.0.0
- Face unlock through PAM, started with a key press.
