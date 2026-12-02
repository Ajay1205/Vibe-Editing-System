"""Manisha 12 ("Could · Would · Should") rough cut, two versions (M12_VERSION=a|b):
  a = full lesson (every example, her Hinglish "matlab..." kept)
  b = viral cut (one example per use, English line only: the card shows the meaning)
Order: t1 intro, t10 "end tak dekhiye", COULD t2-t4, WOULD t5-t7, SHOULD t8-t9, quiz t11. Edges sit in silence
(energy-checked). Take 1 is 1080p (scaled up in compose); some takes are 600/19 fps (made 30 fps).
"""

import pathlib
import subprocess

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import os
RAW = ROOT / "footage" / "manisha12" / "raw"
VERSION = os.environ.get("M12_VERSION", "a")
BUILD = HERE / "build" / VERSION
FPS = 30
SR = 48000
FACE = (0.50, 0.35)
TAIL = 4.4  # end screen: cheat sheet + save + follow tap over her blurred last frame

Z1, Z2 = 1.30, 1.18
FULL = [(1, 0.30, 8.40), (10, 0.45, 5.90), (2, 0.15, 24.40), (3, 0.20, 16.85), (4, 0.15, 16.95), (5, 0.00, 18.25),
        (6, 0.30, 20.95), (7, 0.15, 14.25), (8, 0.10, 19.25), (9, 0.00, 16.75), (11, 0.30, 8.60)]
VIRAL = [(1, 0.30, 8.40), (10, 0.45, 5.90), (2, 0.15, 11.85), (3, 0.20, 9.30), (4, 0.15, 9.05), (5, 0.00, 9.65),
         (6, 0.30, 9.10), (7, 0.15, 6.25), (8, 0.10, 10.30), (9, 0.00, 7.80), (11, 0.30, 8.60)]
SEGS = [(tk, a, b, Z1 if i % 2 == 0 else Z2) for i, (tk, a, b) in enumerate(FULL if VERSION == "a" else VIRAL)]


def edl():
    out, t = [], 0.0
    for k, (tk, a, b, z) in enumerate(SEGS):
        n = round((b - a) * FPS)
        out.append({"i": k, "take": tk, "in": a, "out": a + n / FPS, "start": t, "end": t + n / FPS, "n": n, "zoom": z})
        t += n / FPS
    return out


def duration():
    return edl()[-1]["end"] + TAIL


def T(take, s):
    for e in edl():
        if e["take"] == take and e["in"] - 1e-6 <= s <= e["out"] + 1e-6:
            return round(e["start"] + s - e["in"], 3)
    raise ValueError(f"take {take} @ {s} is cut out")


def take_start(take):
    return min(e["start"] for e in edl() if e["take"] == take)


def take_end(take):
    return max(e["end"] for e in edl() if e["take"] == take)


def zoom_of(take):
    return [e["zoom"] for e in edl() if e["take"] == take][-1]


def stage(x, y, take):
    """A point measured on the unzoomed 1080x1920 frame -> where it lands in this take's zoomed picture."""
    z = zoom_of(take)
    cx, cy = FACE[0] * 1080, FACE[1] * 1920
    return round(cx + (x - cx) * z), round(cy + (y - cy) * z)


def voice():
    BUILD.mkdir(parents=True, exist_ok=True)
    parts = []
    for e in edl():
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{e['in']:.3f}", "-i", str(RAW / f"take_{e['take']}.mov"),
                              "-t", f"{e['n'] / FPS:.4f}", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()
        want = int(round(e["n"] / FPS * SR))
        a = a[:want] if len(a) >= want else np.vstack([a, np.zeros((want - len(a), 2), np.float32)])
        f = int(0.006 * SR)
        a[:f] *= np.linspace(0, 1, f)[:, None]
        a[-f:] *= np.linspace(1, 0, f)[:, None]
        db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)  # noqa: E731
        print(f"  seg {e['i']} take {e['take']} {e['in']:6.2f}-{e['out']:6.2f} -> {e['start']:6.2f}-{e['end']:6.2f} "
              f"edge dB in {db(a[:int(.06 * SR)]):6.1f} out {db(a[-int(.06 * SR):]):6.1f}")
        parts.append(a)
    a = np.vstack(parts + [np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    str(BUILD / "voice_raw.wav")], input=a.tobytes(), check=True)
    print(BUILD / "voice_raw.wav", f"{len(a) / SR:.2f}s")


if __name__ == "__main__":
    voice()
