"""Face Unlock core: camera, recognition, face profile and the scanning picture.

Based on ideas from Howdy (MIT, (c) 2018 boltgolt). Runs fully offline.
"""
import glob
import json
import os
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.realpath(__file__))
USERS = "/etc/face-unlock/users"
DIM = 128
MATCH = 0.50      # cosine similarity needed to count as you
CLEAR = 0.62      # a clear match...
CLEAR_FRAMES = 2  # ...needs only this many frames
SAME = 0.36       # below this in any frame, the attempt starts over
GOOD_FRAMES = 5   # frames that must reach MATCH...
WINDOW = 8        # ...among this many latest frames
DARK = 35         # mean brightness below this is too dark


def camera_path():
    found = sorted(glob.glob("/dev/v4l/by-id/*Integrated_Webcam*-video-index0"))
    return found[0] if found else "/dev/video0"


def template_path(user):
    return os.path.join(USERS, user + ".json")


def load_template(user):
    with open(template_path(user)) as f:
        return check_template(json.load(f))


def check_template(data):
    """Return a clean Nx128 unit-vector array, or raise ValueError."""
    a = np.asarray(data["faces"], dtype=np.float32)
    if a.ndim != 2 or a.shape[1] != DIM or not 1 <= len(a) <= 30 or not np.isfinite(a).all():
        raise ValueError("bad face data")
    n = np.linalg.norm(a, axis=1, keepdims=True)
    if (n < 1e-6).any():
        raise ValueError("bad face data")
    return a / n


class Engine:
    def __init__(self):
        cv2.setNumThreads(2)
        m = os.path.join(HERE, "models")
        self.det = cv2.FaceDetectorYN.create(os.path.join(m, "detect.onnx"), "", (320, 240), 0.8)
        self.rec = cv2.FaceRecognizerSF.create(os.path.join(m, "recognise.onnx"), "")

    def find(self, frame):
        """Largest face in the frame, or None."""
        h, w = frame.shape[:2]
        s = 320.0 / max(h, w)
        small = cv2.resize(frame, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
        self.det.setInputSize((small.shape[1], small.shape[0]))
        faces = self.det.detect(small)[1]
        if faces is None:
            return None
        f = max(faces, key=lambda r: r[2] * r[3]).copy()
        f[:14] /= s
        return f if f[2] >= 60 else None

    def embed(self, frame, face):
        v = self.rec.feature(self.rec.alignCrop(frame, face)).flatten()
        return v / max(np.linalg.norm(v), 1e-6)

    def warm_up(self):
        """The first run is slower than the rest; get it over with before anyone waits."""
        self.find(np.zeros((480, 640, 3), np.uint8))
        self.rec.feature(np.zeros((112, 112, 3), np.uint8))


def turn(face):
    """Nose position along the eye line, in eye distances. 0 = facing the camera."""
    a, b, n = face[4:6], face[6:8], face[8:10]
    d = b - a
    return float(np.dot(n - (a + b) / 2, d) / max(np.dot(d, d), 1e-6))


class Check:
    """Feed frames in; returns "done" once the face has matched in enough recent frames."""

    def __init__(self, engine, template):
        self.e, self.t = engine, template
        self.reset()

    def reset(self):
        self.hits, self.box, self.face = [], None, None

    def feed(self, frame):
        face = self.e.find(frame)
        if face is None:
            self.reset()
            return "noface"
        # A sudden jump means someone or something else is in front of the camera
        c = np.array([face[0] + face[2] / 2, face[1] + face[3] / 2])
        if self.box is not None and np.linalg.norm(c - self.box) > face[2] * 0.6:
            self.reset()
        self.box, self.face = c, face
        score = float(np.max(self.t @ self.e.embed(frame, face)))
        if score < SAME:
            self.hits = []
            return "nomatch"
        self.hits = self.hits[1 - WINDOW:] + [score]
        sure = sum(s >= CLEAR for s in self.hits) >= CLEAR_FRAMES
        return "done" if sure or sum(s >= MATCH for s in self.hits) >= GOOD_FRAMES else "match"


class Camera:
    def __init__(self):
        # All settings in one go: changing them afterwards restarts the camera each time
        self.c = cv2.VideoCapture(camera_path(), cv2.CAP_V4L2, [
            cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"), cv2.CAP_PROP_FRAME_WIDTH, 640,
            cv2.CAP_PROP_FRAME_HEIGHT, 480, cv2.CAP_PROP_BUFFERSIZE, 1])
        if not self.c.isOpened():
            raise OSError("camera unavailable")

    def read(self):
        ok, f = self.c.read()
        return f if ok else None

    def close(self):
        self.c.release()


# A simple 3D face: x to the side, y down, z towards the camera, in eye distances.
# The first five nodes are what the detector finds: eyes, nose tip, mouth corners.
MARKS = [(-.5, 0, .05), (.5, 0, .05), (0, .65, .62), (-.4, 1.12, .12), (.4, 1.12, .12)]
MIDDLE = [(-1.15, .05), (-.75, .2), (-.35, .25), (0, .2), (.33, .42), (.84, .35), (1.0, .35),
          (1.12, .32), (1.27, .33), (1.5, .2), (1.85, .2)]
SIDE = [(.5, -1.1, 0), (.95, -.85, -.3), (.45, -.7, .15), (.85, -.5, -.1), (1.12, -.4, -.55),
        (.2, -.3, .22), (.5, -.36, .18), (.8, -.24, 0), (.24, .02, .05), (.5, -.12, .1),
        (.75, 0, -.05), (.5, .11, .06), (1.18, .05, -.65), (1.15, .5, -.65), (1.05, .95, -.55),
        (.85, 1.35, -.35), (.5, 1.7, -.05), (.17, .4, .25), (.25, .7, .25), (.5, .42, .15),
        (.85, .32, -.05), (.55, .8, .15), (.85, .8, -.15), (.18, 1.0, .3), (.2, 1.24, .28),
        (.28, 1.5, .15), (.58, 1.36, .02)]


class Mesh:
    """Fits the 3D face to the five detected points, so that it turns with the head."""

    def __init__(self):
        self.p = np.array(MARKS + [(0, y, z) for y, z in MIDDLE] + [(k * x, y, z) for x, y, z in SIDE for k in (-1, 1)],
                          np.float64)
        flat = np.float32(self.p[:, :2])
        sub = cv2.Subdiv2D((-3, -3, 6, 6))
        for q in flat:
            sub.insert((float(q[0]), float(q[1])))
        tri = []
        for t in sub.getTriangleList().reshape(-1, 3, 2):
            d = np.linalg.norm(flat[None] - t[:, None], axis=2)
            if d.min(axis=1).max() < 1e-3:       # leaves out the helper corners
                i, j, k = d.argmin(axis=1)
                u, v = flat[j] - flat[i], flat[k] - flat[i]
                tri.append((i, j, k) if u[0] * v[1] - u[1] * v[0] > 0 else (i, k, j))
        self.tri = np.array(tri)
        # Distance from the nose tip, 0..1: the order in which nodes appear and pulse
        d = np.linalg.norm(self.p[:, :2] - self.p[2, :2], axis=1)
        self.far = d / d.max()
        self.near = np.exp(-(((self.p[:, None, :2] - self.p[None, :5, :2]) ** 2).sum(axis=2)) / 0.18)

    def fit(self, marks):
        """marks: 5x2 picture points. Returns node positions and the edges that face the camera."""
        a, am, bm = self.p[:5], self.p[:5].mean(axis=0), marks.mean(axis=0)
        m = np.linalg.lstsq(a - am, marks - bm, rcond=None)[0].T
        u, k, vt = np.linalg.svd(m, full_matrices=False)
        q = (self.p - am) @ (k.mean() * (u @ vt)).T + bm      # closest scaled rotation
        q += self.near @ (marks - q[:5])                        # sit exactly on eyes, nose and mouth
        e1, e2 = q[self.tri[:, 1]] - q[self.tri[:, 0]], q[self.tri[:, 2]] - q[self.tri[:, 0]]
        t = self.tri[e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] > 0]
        edges = np.sort(np.concatenate([t[:, :2], t[:, 1:], t[:, ::2]]), axis=1)
        return q, np.unique(edges, axis=0) if len(edges) else edges


class View:
    """Draws the round camera picture with a node mesh on the face and a ring around it (RGBA)."""
    COLOURS = {"scan": (120, 225, 235), "got": (90, 220, 120), "ok": (90, 220, 120), "bad": (240, 110, 100)}   # RGB

    def __init__(self, size=280):
        self.n, self.c, self.mesh, self.marks, self.since, self.fill = size, None, Mesh(), None, 0, 0.0
        yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) - (size - 1) / 2
        self.r = np.sqrt(xx * xx + yy * yy)
        self.alpha = (np.clip(size / 2 - self.r, 0, 1) * 255).astype(np.uint8)
        self.thin = np.clip(3.0 - np.abs(self.r - (size / 2 - 4)), 0, 1)[..., None]
        self.wide = np.clip(size / 50 - np.abs(self.r - (size / 2 - size / 50 - 1)), 0, 1)[..., None]
        self.angle = np.arctan2(xx, -yy) / (2 * np.pi) % 1.0          # 0..1 clockwise from the top

    def draw(self, frame, face, state="scan", now=None, progress=None, side=0):
        """progress: 0..1 makes the ring fill up. side: 1 / -1 shows arrows to the user's left / right."""
        now = time.monotonic() if now is None else now
        h, w = frame.shape[:2]
        # Follow the face smoothly; without one, show the whole middle of the picture
        want = np.array([w / 2, h / 2, min(h, w)]) if face is None else np.array(
            [face[0] + face[2] / 2, face[1] + face[3] / 2, min(max(face[2], face[3]) * 1.7, h, w)])
        self.c = want if self.c is None else self.c + (want - self.c) * 0.25
        cx, cy, side_px = self.c
        cx, cy = np.clip(cx, side_px / 2, w - side_px / 2), np.clip(cy, side_px / 2, h - side_px / 2)
        x, y, s = max(int(cx - side_px / 2), 0), max(int(cy - side_px / 2), 0), int(side_px)
        img = cv2.resize(frame[y:y + s, x:x + s], (self.n, self.n), interpolation=cv2.INTER_LINEAR)
        img = img[:, ::-1, ::-1].astype(np.float32)
        colour = np.array(self.COLOURS[state], np.float32)
        if face is None:
            self.marks = None
        else:
            marks = np.array(face[4:14], np.float64).reshape(5, 2)
            if self.marks is None or np.abs(marks - self.marks).max() > face[2] * 0.4:
                self.marks, self.since = marks, now
            self.marks = self.marks + (marks - self.marks) * 0.6
            k = self.nodes((self.marks - (x, y)) * self.n / s, now, state)[..., None]
            img = img * (0.8 - 0.8 * k) + colour * k
        if state == "ok":
            a, b, c = ((int(self.n * u), int(self.n * v)) for u, v in ((.33, .52), (.45, .64), (.68, .38)))
            img = np.ascontiguousarray(img)
            cv2.polylines(img, [np.array([a, b, c])], False, (255, 255, 255), max(4, self.n // 28), cv2.LINE_AA)
        if side and state == "scan":
            img = self.arrows(np.ascontiguousarray(img), side, now)
        if progress is None:
            img = img * (1 - self.thin) + colour * self.thin
        else:
            self.fill = 0.0 if progress < self.fill - 0.5 else self.fill + (progress - self.fill) * 0.35
            full = state in ("ok", "got")
            on = 1.0 if full else np.clip((self.fill - self.angle) * self.n * 2, 0, 1)[..., None]
            ring = colour * on + np.array((75, 80, 88), np.float32) * (1 - on)
            img = img * (1 - self.wide) + ring * self.wide
        return np.dstack([np.clip(img, 0, 255).astype(np.uint8), self.alpha])

    def nodes(self, marks, now, state):
        """Strength (0..1) of the mesh for every picture point."""
        q, edges = self.mesh.fit(marks)
        q[:, 0] = self.n - 1 - q[:, 0]                       # mirror, like the picture
        far, age = self.mesh.far, now - self.since
        show = np.clip((age / 0.35 - far) * 4 + 1, 0, 1)       # grows outwards from the nose
        wave = np.exp(-(((now * 0.8) % 1.4 - far) / 0.16) ** 2) if state == "scan" else np.full(len(q), .5)
        out = np.zeros((self.n, self.n), np.uint8)
        at = np.round(np.clip(q, -self.n, 2 * self.n) * 16).astype(int)
        for i, j in edges:
            v = min(show[i], show[j]) * (70 + 110 * (wave[i] + wave[j]) / 2)
            cv2.line(out, tuple(map(int, at[i])), tuple(map(int, at[j])), int(v), 1, cv2.LINE_AA, 4)
        size = self.n / 280
        for i in np.unique(edges):
            cv2.circle(out, tuple(map(int, at[i])), int((1.7 + 1.3 * wave[i]) * size * 16),
                       int(show[i] * (190 + 65 * wave[i])), -1, cv2.LINE_AA, 4)
        return out.astype(np.float32) / 255

    def arrows(self, img, side, now):
        n, d = self.n, -side                                    # the user's left is on the left of the mirror
        for i in range(3):
            glow = 0.35 + 0.65 * max(0.0, np.cos((now * 1.4 - i * 0.18) * 2 * np.pi))
            x, y, a = n / 2 + d * n * (0.33 + i * 0.045), n / 2, n * 0.03
            pts = np.array([(x - d * a / 2, y - a), (x + d * a / 2, y), (x - d * a / 2, y + a)]).astype(int)
            cv2.polylines(img, [pts], False, tuple(float(255 * glow) for _ in range(3)), max(2, n // 90), cv2.LINE_AA)
        return img


class Enrol:
    """Builds the face profile from three views. The ring fills for each view, turns green, then the next one starts."""
    STEPS = (("Look straight at the camera", 0), ("Turn your head slightly to the left", 1),
             ("Now slightly to the right", -1))
    EACH = 8          # samples per view
    SIDE = 0.08       # how far to turn, from the user's own straight view (roughly 8 degrees)
    BACK = 4.0        # start the next view after this long, even if the user has not looked back

    def __init__(self, engine, gap=0.18, hold=1.0, clock=time.monotonic):
        self.e, self.gap, self.hold, self.clock = engine, gap, hold, clock
        self.step, self.count, self.faces, self.face = 0, 0, [], None
        self.got, self.last, self.began = None, -1e9, None       # got: when the current view was completed
        self.turns, self.zero = [], 0.0                            # zero: turn() when looking straight

    @property
    def finished(self):
        return len(self.faces) >= len(self.STEPS) * self.EACH

    @property
    def state(self):
        return "ok" if self.finished else "scan" if self.got is None else "got"

    @property
    def side(self):
        return self.STEPS[self.step][1]

    @property
    def text(self):
        if self.finished:
            return "Done"
        if self.got is not None:
            return "Got it, look back at the screen" if self.side else "Got it"
        return self.STEPS[self.step][0]

    @property
    def tip(self):
        return "You will hear a sound when it is done" if self.side and self.got is None else None

    @property
    def progress(self):
        return self.count / self.EACH

    def feed(self, frame):
        """Returns a hint to show, or None when the frame was fine."""
        if self.finished:
            return None
        now = self.clock()
        self.began = now if self.began is None else self.began
        if self.got is not None:
            face = self.face = self.e.find(frame)
            back = not self.side or (face is not None and abs(turn(face) - self.zero) < self.SIDE)
            if now - self.got < (self.hold if back else self.BACK):
                return None              # wait until the next instruction can be read
            self.step, self.count, self.got, self.began = self.step + 1, 0, None, now
        if frame.mean() < DARK:
            self.face = None
            return "Too dark, add some light"
        face = self.face = self.e.find(frame)
        if face is None:
            return "Not that far, turn back a little" if self.side else "No face found, move closer"
        t = turn(face)              # above 0: turned to the user's left
        far, slow = (t - self.zero) * self.side, now - self.began > 2
        if self.side == 0:
            if abs(t) >= 0.12:
                return "Face the camera"
        elif far <= self.SIDE:
            return None if not slow else "The other way" if far < -self.SIDE else "A tiny bit further"
        elif far >= 0.45:
            return "Not that far, turn back a little"
        if now - self.last < self.gap:
            return None
        v = self.e.embed(frame, face)
        if self.faces and max(float(v @ f) for f in self.faces) < SAME:
            return "That looks like a different face"
        self.faces.append(v)
        self.count, self.last = self.count + 1, now
        if self.side == 0:
            self.turns.append(t)
            self.zero = float(np.median(self.turns))
        if self.count >= self.EACH:
            self.got = now
        return None

    def data(self):
        return {"version": 1, "faces": [[round(float(x), 6) for x in f] for f in self.faces]}
