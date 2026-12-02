"""Manisha 12 build ("Could · Would · Should"), versions a (full) and b (viral cut).

  M12_VERSION=<v> python3 -I cut.py ; M12_VERSION=<v> python3 -I overlay.py
  npx hyperframes render overlay/<v> --format webm -o build/<v>/overlay_2160.webm
  M12_VERSION=<v> python3 -I build.py cues ; M12_VERSION=<v> python3 -I mix.py ; M12_VERSION=<v> python3 -I build.py compose
Picture: every take scaled to 2160x3840 first (take 1 is 1080p), punched in (Z1/Z2 alternate), 30 fps; no grade.
End screen: her last frame held TAIL s and blurred under the cheat sheet. HEVC CRF 17 by default (long reels).
"""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cut as C  # noqa: E402

HERE = C.HERE


def cues():
    import overlay as O  # noqa: E402
    fx = []

    def add(n, at, lu):
        fx.append(dict(name=n, t=round(max(0.0, at), 3), gain=0.5, lu=lu))
    add("impact-bass-1", 0.05, -12)
    for e in C.edl()[1:]:
        add("whoosh-short", e["start"] - 0.1, -16)
    for u, (tk, m, n, of, title, hin, exs) in enumerate(O.USES):
        add("click-soft", C.take_start(tk) + 0.05, -14)
        for on, en, hi, viral in exs:
            if C.VERSION == "a" or viral:
                add("pop", O.T(tk, on, -0.1), -13)
    add("ping", O.T(11, O.Q["options"], -0.1), -12)
    add("click", O.T(11, O.Q["which"], 0.2), -12)
    end = C.edl()[-1]["end"]
    add("whoosh-short", end - 0.05, -14)
    add("chime", end + 1.0, -13)
    fx.sort(key=lambda x: x["t"])
    kept = []
    for f in fx:
        if not kept or f["t"] - kept[-1]["t"] > 0.12:
            kept.append(f)
    json.dump({"duration": round(C.duration(), 3), "sfx": kept}, open(C.BUILD / "cues.json", "w"), indent=1)
    print(f"cues {C.VERSION}: {len(kept)} sfx")


def compose(crf=17):
    W, H = 2160, 3840
    inputs, parts = [], []
    segs = C.edl()
    for i, e in enumerate(segs):
        z = e["zoom"]
        cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
        x0, y0 = int(round(C.FACE[0] * (W - cw))), int(round(C.FACE[1] * (H - ch)))
        inputs += ["-ss", f"{e['in']:.3f}", "-t", f"{e['n'] / C.FPS + 0.3:.3f}", "-i", str(C.RAW / f"take_{e['take']}.mov")]
        parts.append(f"[{i}:v]fps={C.FPS},scale={W}:{H}:flags=lanczos,crop={cw}:{ch}:{x0}:{y0},scale={W}:{H}:flags=lanczos,"
                     f"setsar=1,format=yuv420p,trim=end_frame={e['n']},setpts=PTS-STARTPTS[v{i}]")
    k = len(segs)
    end = segs[-1]["end"]
    fc = (";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(k)) +
          f"concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration={C.TAIL},"
          f"gblur=sigma=34:enable='gte(t,{end:.3f})',eq=brightness=-0.05:enable='gte(t,{end:.3f})',format=yuv420p[b];"
          f"[{k}:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / f"manisha12_{C.VERSION}_4k.mp4"
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *inputs, "-c:v", "libvpx-vp9", "-i", str(C.BUILD / "overlay_2160.webm"),
                    "-i", str(C.BUILD / "mix.wav"), "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a",
                    "-c:v", "libx265", "-preset", "medium", "-crf", str(crf), "-tag:v", "hvc1", "-pix_fmt", "yuv420p",
                    "-x265-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709:keyint=60:min-keyint=30:log-level=error",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{C.duration():.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    crf = int(sys.argv[sys.argv.index("--crf") + 1]) if "--crf" in sys.argv else 17
    {"cues": cues, "compose": lambda: compose(crf)}[sys.argv[1]]()
