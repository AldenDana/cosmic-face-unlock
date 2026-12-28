# How it works

```
cosmic-session
  └─ cosmic-greeter            found through PATH in /usr/local/bin
       └─ lock-screen          script: patched copy or original?
            └─ session/cosmic-greeter     the patched lock screen
                 ├─ PAM password prompt   unchanged, always active
                 └─ scan                  started on every lock, killed on unlock
```

## The parts

| File | Role |
| --- | --- |
| `lock-screen` | Starts the patched lock screen only for a normal user (uid 1000 or higher), when the patched program answers `--version`. In every other case it starts `/usr/bin/cosmic-greeter`. |
| `session/cosmic-greeter` | `cosmic-greeter` with [`cosmic-greeter.patch`](../patches/cosmic-greeter.patch). |
| `scan` | Watches the camera and decides. Runs as the user and refuses to run as root or without `/etc/face-unlock/enabled`. |
| `core.py` | Camera, detection, recognition, guided setup and all drawing. Shared by the app and the scanner. |
| `admin` | Small root helper, started through `pkexec`: `save`, `delete`, `enable`, `disable`, and `migrate` for upgrades from version 1. It checks all face data before writing it. |
| `face-unlock` | The GTK 4 settings app. |

## The login page

```
cosmic-greeter.service
  └─ login-service            greetd with Pop!_OS's settings, two lines replaced; or the original
       └─ greetd
            ├─ login-screen → cosmic-comp → session/cosmic-greeter     runs as the user cosmic-greeter
            │                                 │ /run/face-unlock/login.sock
            │                                 └─ face-unlock-login.service: scan --login     root
            └─ PAM service face-unlock-login
                 ├─ login-ticket              accepts the scanner's ticket once
                 └─ @include cosmic-greeter   otherwise the password, as always
```

`cosmic-greeter.service` starts the scanner service at the same time as the login page. It loads the models and opens the camera. Then it waits for a visitor on the socket. It ends after a successful scan or after 60 seconds without a visitor, and the socket starts it again when needed.

1. The login page connects to the socket and sends the name of the selected user.
2. The scanner sends pictures and text, as on the lock screen. When it recognises the user, it writes `/run/face-unlock/ticket-<user>` and sends `U`.
3. The login page cancels the waiting password prompt and starts a new sign-in. PAM calls `login-ticket`, which deletes the ticket and accepts it if it is at most 15 seconds old. No prompt appears and the session starts.

`login-screen` runs the display program (`cosmic-comp`) and `login-page` inside it. When the page has closed, the display program gets 0.4 seconds to end by itself and is then stopped. Without this, a crash there makes greetd wait 10 seconds before it opens the session.

The login page is not trusted: it can ask for a scan, but it cannot write a ticket. `login-service` notes each start in `/run/face-unlock/starts`. From the third start within a minute it uses the original login page.

Every scan starts at once, except when the last sign-in by face was less than a minute ago (`/run/face-unlock/used`). Then the session has probably failed, and the page waits for the mouse or a key.

## The keyring

gnome-keyring opens with the password typed at login. For a face sign-in, the app can save that password: it first tries it on the keyring, then `admin keyring-save` encrypts it with `systemd-creds` (`host+tpm2`, not bound to PCRs, so firmware updates do not break it).

After accepting a ticket, `login-ticket` starts `face-unlock-keyring@<user>.service` in the background. systemd decrypts the password for that one process, which runs as the user and sends it to gnome-keyring's control socket, like gnome-keyring's own PAM module.

## The patch

The patch is small on purpose. The lock screen knows nothing about faces: it starts a helper, shows the pictures and text the helper sends, and unlocks if the helper exits with 0. If `/usr/lib/face-unlock/scan` does not exist, it behaves like the original.

- `src/greeter.rs` does the same for the login page, through the socket.
- `src/face.rs` starts the helper or connects to the service, reads its messages and tells it about user activity (at most twice a second).
- `src/locker.rs` runs it next to the password prompt and shows the picture in place of the user icon.

One trap for anyone changing the layout: `Column::push` in libcosmic's iced drops children with a fixed size of 0, and iced matches widget state by position. If the number of elements above the password field changes, the field gets another widget's state and the lock screen panics. That is why the hidden user name keeps a height of 1 pixel.

## Scanner protocol

**Scanner to lock screen (stdout):** 1 type byte, 4 bytes length (little endian), data.

| Type | Data |
| --- | --- |
| `F` | A square RGBA picture, 280 × 280 |
| `T` | UTF-8 text to show under the password field |
| `H` | Empty. Hide picture and text. |
| `U` | Empty. Login page only: recognised, a ticket is waiting. |

**Lock screen to scanner (stdin):** one byte for each mouse, touch or keyboard activity. No key contents are sent. End of file means the lock screen is gone, and the scanner stops.

**Exit code:** 0 means recognised. Anything else leaves the screen locked.

## Recognition

1. YuNet finds the largest face and five points: eyes, nose, mouth corners.
2. SFace turns the aligned face into 128 numbers.
3. These are compared with your saved samples (cosine similarity, best match counts).

| Setting in `core.py` | Value | Meaning |
| --- | --- | --- |
| `MATCH` | 0.50 | A frame counts as you from here. OpenCV's own suggestion for SFace is 0.363; this is stricter. |
| `CLEAR`, `CLEAR_FRAMES` | 0.62, 2 | With this many very clear frames, you are recognised at once. |
| `SAME` | 0.36 | Below this, all counted frames are dropped. |
| `GOOD_FRAMES`, `WINDOW` | 5 of 8 | Otherwise this many of the latest frames must match. |

A face that jumps to another place in the picture also starts the count again.

## Setup

The app collects 8 samples from each of three views. How far your head is turned is read from the position of the nose between the eyes, measured from your own straight view. A turn of roughly 8 degrees is enough. After a side view it waits until you look back at the screen, or for 4 seconds, before it asks for the next one.

## The mesh

The mesh is decoration, and recognition does not use it. It is a fixed 3D face of 70 nodes, fitted to the five detected points, so that it turns with your head.

## Timing

The constants at the top of `scan` control when the camera runs:

| Setting | Value | Meaning |
| --- | --- | --- |
| `CALM` | 10 s | Nobody there for this long: look only a few times a second |
| `IDLE` | 15 min | Camera off after this long without a face |
| `WRONG` | 8 s | A non-matching face for this long is one failed round |
| `REST` | 5 s | Pause after a failed round |
| `AGAIN` | 60 s | Login page: no second automatic sign-in within this time |
| `UNSURE` | 0.4 | An unclear face counts this much of a non-matching one |
| `ROUNDS`, `LONG_REST` | 5, 20 s | After this many failed rounds, the pauses get this long |
