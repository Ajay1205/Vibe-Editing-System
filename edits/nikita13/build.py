"""Nikita 13 build ("Thank You: 6 better ways", Clean List).

  python3 -I cut.py ; python3 -I overlay.py
  npx hyperframes render overlay --format webm -o build/overlay_2160.webm   (proxy env vars)
  python3 -I build.py cues ; python3 -I mix.py ; python3 -I build.py compose [--crf N]   -> renders/nikita11_4k.mp4
Picture: the takes are variable frame rate (600/19 fps); cut from the raw 4K and resampled to a steady 30 fps; her colour
untouched (no grade: the Nikita 6 grade washed her skin out on this bright footage). H.264 CRF 15 (33 s reel).
"""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cut as C  # noqa: E402

HERE = C.HERE
# user, 27 Nov: "nikita is looking a bit dark, just adjust that too" -- a GENTLE midtone lift only (the Nikita 6 curve made
# her look "extremely white" in Nikita 11); compared side by side with the raw on her face before rendering
GRADE = "eq=gamma=1.18:saturation=1.04"  # user, 29 Nov: "make the speaker's face look bright" (compared with the raw)


def cues():
    import overlay as O  # noqa: E402
    fx = []

    def add(n, at, lu):
        fx.append(dict(name=n, t=round(max(0.0, at), 3), gain=0.5, lu=lu))
    for e in C.edl()[1:]:
        add("whoosh-short", e["start"] - 0.1, -15)
    for t_, a, kw, en, hi in O.OFFICE + O.CASUAL:
        add("pop", O.T(t_, a, -0.12), -13)
    add("chime", C.take_start(4) + 0.2, -13)
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": round(C.duration(), 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)
    print(f"cues: {len(fx)} sfx")


def compose(crf=15):
    W, H = 2160, 3840
    inputs, parts = [], []
    segs = C.edl()
    for i, e in enumerate(segs):
        z = e["zoom"]
        cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
        x0, y0 = int(round(C.FACE[0] * W - C.FACE[0] * cw)), int(round(C.FACE[1] * H - C.FACE[1] * ch))
        inputs += ["-ss", f"{e['in']:.3f}", "-t", f"{e['n'] / C.FPS + 0.3:.3f}", "-i", str(C.RAW / f"take_{e['take']}.mov")]
        crop = f"crop={cw}:{ch}:{x0}:{y0},scale={W}:{H}:flags=lanczos," if z != 1.0 else ""
        parts.append(f"[{i}:v]fps={C.FPS},{crop}setsar=1,format=yuv420p,trim=end_frame={e['n']},setpts=PTS-STARTPTS[v{i}]")
    k = len(segs)
    fc = (";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(k)) +
          f"concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration={C.TAIL},{GRADE},format=yuv420p[b];"
          f"[{k}:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / "nikita13_4k.mp4"
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *inputs, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / "overlay_2160.webm"),
                    "-i", str(HERE / "build" / "mix.wav"), "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-profile:v", "high", "-level", "5.2",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{C.duration():.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    crf = int(sys.argv[sys.argv.index("--crf") + 1]) if "--crf" in sys.argv else 15
    {"cues": cues, "compose": lambda: compose(crf)}[sys.argv[1]]()
