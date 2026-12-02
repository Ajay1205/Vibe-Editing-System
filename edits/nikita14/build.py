"""Nikita 14 -- "Phrasal Verbs at Home": she ACTS 9 phrasal verbs in 8 short clips. User, 3 Dec: no title hook, start
directly on "come in". Raw framing (the actions need context), no grade. Each phrase: big white verb + the particle in a
yellow box (Anton), Hindi meaning on a dark pill, small counter "PHRASAL VERBS · n/9" from frame 1. End screen over her
blurred last frame: 3x3 recap card + "Aur kaunsa? Comment karo" + Follow tap (standing rule).

  python3 -I build.py all      (voice, overlay, cues; then mix.py; then hyperframes render; then compose)
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita14" / "raw"
FPS, SR, TAIL = 30, 48000, 4.6
# (take, in, out)
SEGS = [(1, 0.20, 2.37), (2, 0.00, 2.00), (3, 0.00, 1.80), (4, 0.10, 1.70), (5, 0.00, 2.85), (6, 0.20, 2.60), (7, 0.00, 1.98), (8, 0.00, 3.03)]
# (take, onset, verb, particle, emoji, meaning)
LOW = {0, 7, 8}  # label rows where she is close to camera (face high in frame): label goes LOW, on her skirt (user: don't cover her face)
PV = [(1, 0.90, "COME", "IN", "🚪", "andar aana"), (2, 0.24, "GO", "OUT", "👋", "bahar jaana"),
      (3, 0.06, "PLUG", "IN", "🔌", "plug lagana"), (4, 0.33, "UN", "PLUG", "🔌", "plug nikaalna"),
      (5, 0.18, "TURN", "ON", "💧", "chalu karna"), (5, 1.65, "TURN", "OFF", "🚫", "band karna"),
      (6, 0.51, "FILL", "UP", "🫗", "poora bharna"), (7, 0.27, "PUT", "ON", "🧴", "(dhakkan) lagana"),
      (8, 0.27, "PUT", "AWAY", "🧊", "rakh dena")]


def edl():
    out, t = [], 0.0
    for tk, a, b in SEGS:
        n = round((b - a) * FPS)
        out.append(dict(take=tk, a=a, n=n, start=t, end=t + n / FPS)); t += n / FPS
    return out


def T(tk, s):
    e = [x for x in edl() if x["take"] == tk][0]
    return round(e["start"] + s - e["a"], 3)


CLIP = edl()[-1]["end"]; DUR = CLIP + TAIL


def voice():
    (HERE / "build").mkdir(exist_ok=True)
    parts = []
    for e in edl():
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{e['a']}", "-i", str(RAW / f"take_{e['take']}.mov"), "-t", f"{e['n'] / FPS:.4f}",
                              "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()[:int(round(e["n"] / FPS * SR))]
        f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        parts.append(x)
    a = np.vstack(parts + [np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=a.tobytes(), check=True)


def cues():
    fx = []
    for e in edl()[1:]:
        fx.append(dict(name="whoosh-short", t=round(e["start"] - 0.08, 3), gain=0.5, lu=-16))
    for tk, on, v, p, em, mn in PV:
        fx.append(dict(name="click-soft" if tk in (3, 4, 5) else "pop", t=T(tk, on), gain=0.5, lu=-12))
    fx.append(dict(name="whoosh-short", t=round(CLIP - 0.05, 3), gain=0.5, lu=-14))
    fx.append(dict(name="chime", t=round(CLIP + 1.0, 3), gain=0.5, lu=-13))
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


def overlay():
    els, js = [], []
    clip = lambda i, s, e, tr, inner: els.append(f'<div id="{i}" class="clip" data-start="{s:.3f}" data-duration="{max(.05, e - s):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    for k, (tk, on, v, p, em, mn) in enumerate(PV):
        s = T(tk, on) - 0.05
        e = (T(PV[k + 1][0], PV[k + 1][1]) - 0.1) if k + 1 < len(PV) else CLIP
        verb = f'<span class="b">{v}</span>{p}' if v == "UN" else f'{v} <span class="b">{p}</span>'
        y = (1175, 1240, 1410) if k in LOW else (262, 345, 515)
        clip(f"p{k}", s, e, 2, f'<div class="cnt" style="top:{y[0]}px">PHRASAL VERBS · <b>{k + 1}</b> / 9</div>'
                               f'<div class="pv" id="v{k}" style="top:{y[1]}px">{verb}<span class="em">{em}</span></div><div class="mn" id="m{k}" style="top:{y[2]}px">= {mn}</div>')
        js.append(f'tl.fromTo("#v{k}", {{opacity: 0, scale: 1.6, filter: "blur(10px)"}}, {{opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.25, ease: "power3.out"}}, {s:.3f});')
        js.append(f'tl.fromTo("#v{k} .b", {{rotation: 0}}, {{rotation: -3, duration: 0.2, ease: "back.out(3)"}}, {s + 0.2:.3f});')
        js.append(f'tl.fromTo("#m{k}", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.25, ease: "power3.out"}}, {s + 0.2:.3f});')
        js.append(f'tl.to("#p{k} .layer > div", {{opacity: 0, duration: 0.12}}, {e - 0.12:.3f});')
    cells = "".join(f'<div>{("<b>Un</b>plug" if v == "UN" else f"{v.capitalize()} <b>{p.lower()}</b>")}<small>{mn}</small></div>' for tk, on, v, p, em, mn in PV)
    clip("end", CLIP, DUR + 0.1, 3, f'<div class="rec" id="rc"><h3>9 PHRASAL VERBS AT HOME 🔖</h3><div class="g">{cells}</div></div>'
                                     '<div class="cta y" id="c1">Aur kaunsa? Comment karo 👇</div><div class="cta f" id="fb">👉 Follow karo · roz ek English trick</div><div class="hand" id="hd">👆</div>')
    s = CLIP
    js += [f'tl.fromTo("#rc", {{opacity: 0, y: 40, scale: 0.94}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)"}}, {s:.3f});',
           f'tl.fromTo("#rc .g div", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.2, stagger: 0.06}}, {s + 0.25:.3f});',
           f'tl.fromTo("#c1", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 1.0:.3f});',
           f'tl.fromTo("#fb", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 1.8:.3f});',
           f'tl.fromTo("#hd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 2.4:.3f});',
           f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.95:.3f});',
           f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💛", backgroundColor: "#111827"}}, {s + 3.05:.3f});',
           f'tl.to("#hd", {{opacity: 0, duration: 0.3}}, {s + 3.4:.3f});']
    board = (HERE / "board" / "index.html").read_text()
    css = board[board.index("<style>") + 7: board.index("</style>")]
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{css}
#root {{ width: 2160px; height: 3840px; }} #stage {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform: scale(2); transform-origin: 0 0; font-family: J; color: #fff; }}
.clip {{ position: absolute; inset: 0; }} .layer {{ position: absolute; inset: 0; }} .layer > div {{ position: absolute; }}
.cnt {{ left: 0; right: 0; margin: 0 auto; width: fit-content; top: 262px; padding: 10px 22px; border-radius: 26px; background: rgba(0,0,0,.55); font: 800 32px/1 J; letter-spacing: 3px; text-shadow: none; }} .cnt b {{ color: var(--y); }} .pv {{ top: 345px; }} .pv .em {{ display: inline-block; margin-left: 16px; font: 96px/1 sans-serif; }}
.mn {{ top: 515px; }} .cta {{ top: 1120px; }} .cta.y {{ background: var(--y); color: #111; }} .cta.f {{ top: 1230px; background: #E1306C; color: #fff; }}
.hand {{ left: 700px; top: 1270px; font: 96px/1 sans-serif; }}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="2160" data-height="3840" data-fps="30"><div id="stage">
{chr(10).join(els)}
</div></div><script>const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (HERE / "overlay" / "index.html").write_text(page)


def compose():
    W, H = 2160, 3840
    ins, parts = [], []
    for i, e in enumerate(edl()):
        ins += ["-ss", f"{e['a']}", "-t", f"{e['n'] / FPS + 0.3:.3f}", "-i", str(RAW / f"take_{e['take']}.mov")]
        parts.append(f"[{i}:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,trim=end_frame={e['n']},setpts=PTS-STARTPTS[v{i}]")
    k = len(SEGS)
    fc = (";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},"
          f"gblur=sigma=34:enable='gte(t,{CLIP:.3f})',eq=brightness=-0.05:enable='gte(t,{CLIP:.3f})',format=yuv420p[b];"
          f"[{k}:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / "nikita14_4k.mp4"; out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / "overlay_2160.webm"), "-i", str(HERE / "build" / "mix.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart",
                    "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "all":
        voice(); overlay(); cues(); print("clip", CLIP, "dur", DUR)
    else:
        {"voice": voice, "overlay": overlay, "cues": cues, "compose": compose}[c]()
