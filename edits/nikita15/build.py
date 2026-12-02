"""Nikita 15 -- article quiz "I saw ___ sun shining brightly in the sky. A or The?" (one 8 s take). User: "very fast easy".
Her face fills the top half, so everything sits LOW on a white card (teaching rule: readable, one accent). Sentence types
in word by word with a pulsing blank, options A / THE light up as she says them, "Comment karo", then the follow tap
(standing rule) on a 2.6 s hold. Answer never shown. No grade, raw framing.
  python3 -I build.py all ; python3 -I mix.py ; hyperframes render overlay ; python3 -I build.py compose
"""
import json, subprocess, sys, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parents[1] / "footage" / "nikita15" / "raw" / "take.mov"
FPS, SR, IN, OUT, TAIL = 30, 48000, 0.10, 7.75, 3.4
N = round((OUT - IN) * FPS); CLIP = N / FPS; DUR = CLIP + TAIL
t = lambda s: round(s - IN, 3)
WORDS = [("I", 0.24), ("saw", 0.42), ("BLANK", 0.72), ("sun", 1.26), ("shining", 1.72), ("brightly", 2.36), ("in", 2.82), ("the", 3.10), ("sky.", 3.26)]
OPT = {"opts": 3.63, "A": 4.14, "AN": 4.92, "THE": 5.64, "comment": 6.30}  # she says "Options 1: A, 2: AN, 3: THE"


def voice():
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{IN}", "-i", str(RAW), "-t", f"{CLIP:.4f}", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()[:int(round(CLIP * SR))]
    f = int(0.02 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    x = np.vstack([x, np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=x.tobytes(), check=True)


def cues():
    fx = [dict(name="pop", t=t(0.24), lu=-13), dict(name="whoosh-short", t=t(OPT["opts"] - 0.1), lu=-15),
          dict(name="pop", t=t(OPT["A"]), lu=-11), dict(name="pop", t=t(OPT["AN"]), lu=-11), dict(name="pop", t=t(OPT["THE"]), lu=-11),
          dict(name="ping", t=t(OPT["comment"]), lu=-11), dict(name="click-soft", t=round(CLIP + 0.1, 3), lu=-13),
          dict(name="click-soft", t=round(CLIP + 0.7, 3), lu=-13), dict(name="click-soft", t=round(CLIP + 1.3, 3), lu=-13),
          dict(name="click", t=round(CLIP + 2.35, 3), lu=-12)]
    for f in fx: f["gain"] = 0.5
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


def overlay():
    """Game-show quiz (user, 2 Dec: the first design was "really bad, no one comments"): dark quiz panel across the lower
    half (never her face), challenge chip, sentence typed word by word with a pulsing yellow blank, three big numbered
    tiles 1 A / 2 AN / 3 THE popping as she says them, then a 3-2-1 countdown and a big pulsing "Comment karo: 1, 2 ya 3?"
    and the follow tap. Answer never shown."""
    sen = " ".join('<span class="bl" id="bl">?</span>' if w == "BLANK" else f'<span class="w" id="w{i}">{w}</span>' for i, (w, _) in enumerate(WORDS))
    js = ['tl.fromTo("#chip", {scale: 0.85}, {scale: 1, duration: 0.4, ease: "back.out(2.6)"}, 0);',
          f'tl.fromTo(".panel", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.25}}, {t(0.24) - 0.15:.3f});']
    for i, (w, s) in enumerate(WORDS):
        sel = "#bl" if w == "BLANK" else f"#w{i}"
        js.append(f'tl.fromTo("{sel}", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.18, ease: "power2.out"}}, {t(s) - 0.05:.3f});')
    js.append(f'tl.to("#bl", {{scale: 1.12, duration: 0.35, yoyo: true, repeat: 23, ease: "sine.inOut"}}, {t(1.3):.3f});')
    for k in ("A", "AN", "THE"):
        js.append(f'tl.fromTo("#o{k}", {{opacity: 0, y: 50, scale: 0.6}}, {{opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2.8)"}}, {t(OPT[k]) - 0.08:.3f});')
    js.append(f'tl.fromTo("#ct", {{opacity: 0, scale: 0.5}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.6)"}}, {t(OPT["comment"]):.3f});')
    js.append(f'tl.to("#ct", {{scale: 1.08, duration: 0.3, yoyo: true, repeat: 15, ease: "sine.inOut"}}, {t(OPT["comment"]) + 0.4:.3f});')
    s = CLIP
    for i, n in enumerate("321"):
        js.append(f'tl.fromTo("#cd{n}", {{opacity: 0, scale: 2}}, {{opacity: 1, scale: 1, duration: 0.2, ease: "power3.out"}}, {s + 0.1 + 0.6 * i:.3f});')
        js.append(f'tl.to("#cd{n}", {{opacity: 0, scale: 0.6, duration: 0.15}}, {s + 0.55 + 0.6 * i:.3f});')
    js += [f'tl.fromTo("#fb", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 1.9:.3f});',
           f'tl.fromTo("#hd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.4, ease: "power2.out"}}, {s + 2.1:.3f});',
           f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.35:.3f});',
           f'tl.set("#fb", {{textContent: "Following ✓ · roz ek English quiz 💛", backgroundColor: "#111827"}}, {s + 2.45:.3f});',
           f'tl.to("#hd", {{opacity: 0, duration: 0.3}}, {s + 2.8:.3f});']
    tiles = "".join(f'<div class="tile" id="o{k}"><b>{n}</b><span>{k}</span></div>' for n, k in ((1, "A"), (2, "AN"), (3, "THE")))
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>
@font-face {{ font-family: J; src: url(fonts/pjs800.woff2); font-weight: 800; }}
@font-face {{ font-family: Anton; src: url(fonts/anton.woff2); }}
html, body {{ margin: 0; background: transparent; }}
#root {{ position: relative; width: 2160px; height: 3840px; overflow: hidden; }}
#stage {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform: scale(2); transform-origin: 0 0; font-family: J; color: #fff; }}
#stage > div {{ position: absolute; }}
.panel {{ left: 40px; top: 1010px; width: 1000px; height: 600px; opacity: 0; border-radius: 36px; background: rgba(12,14,24,.86); box-shadow: 0 20px 50px rgba(0,0,0,.4); }}
.chip {{ left: 0; right: 0; margin: 0 auto; width: fit-content; top: 975px; padding: 12px 26px; border-radius: 30px; background: #FFD43B; color: #111; font: 800 34px/1 J; }}
.sen {{ left: 70px; top: 1060px; width: 940px; text-align: center; font: 800 58px/1.3 J; }}
.w {{ display: inline-block; }}
.bl {{ display: inline-block; width: 130px; text-align: center; border-radius: 14px; border: 5px dashed #FFD43B; color: #FFD43B; font: 400 54px/58px Anton; vertical-align: 2px; }}
.tiles {{ left: 80px; top: 1250px; width: 920px; display: flex; gap: 22px; }}
.tile {{ flex: 1; height: 150px; border-radius: 26px; background: #fff; color: #111; display: flex; align-items: center; justify-content: center; gap: 16px;
  box-shadow: 0 12px 26px rgba(0,0,0,.35); opacity: 0; }}
.tile b {{ width: 64px; height: 64px; border-radius: 50%; background: #FFD43B; font: 800 38px/64px J; text-align: center; }}
.tile span {{ font: 400 86px/1 Anton; letter-spacing: 1px; }}
.ct {{ left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1440px; padding: 18px 34px; border-radius: 44px; background: #FFD43B; color: #111; font: 800 50px/1 J; opacity: 0; }}
.cd {{ left: 0; top: 1522px; width: 1080px; height: 70px; }}
.cd span {{ position: absolute; left: 0; width: 1080px; top: 0; text-align: center; font: 800 46px/70px J; color: #fff; opacity: 0; }}
.fb {{ left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1522px; padding: 16px 32px; border-radius: 44px; background: #E1306C; color: #fff; font: 800 40px/1 J; opacity: 0; }}
.hand {{ left: 690px; top: 1545px; font: 90px/1 sans-serif; opacity: 0; }}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="2160" data-height="3840" data-fps="30"><div id="stage">
<div class="panel" id="pn"></div>
<div class="chip" id="chip">🧠 QUIZ · Sirf 1 answer sahi hai 👀</div>
<div class="sen" id="sn">{sen}</div>
<div class="tiles">{tiles}</div>
<div class="ct" id="ct">Comment karo: A, An ya The? 👇</div>
<div class="cd"><span id="cd3">⏱️ 3</span><span id="cd2">⏱️ 2</span><span id="cd1">⏱️ 1</span></div>
<div class="fb" id="fb">👉 Follow karo · roz ek English quiz</div><div class="hand" id="hd">👆</div>
</div></div><script>const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (HERE / "overlay" / "index.html").write_text(page)


def compose():
    fc = (f"[0:v]fps={FPS},scale=2160:3840:flags=lanczos,setsar=1,format=yuv420p,trim=end_frame={N},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={TAIL}[b];"
          "[1:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / "nikita15_4k.mp4"; out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{IN}", "-t", f"{CLIP + 0.3:.3f}", "-i", str(RAW), "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / "overlay_2160.webm"),
                    "-i", str(HERE / "build" / "mix.wav"), "-filter_complex", fc, "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "medium", "-crf", "15",
                    "-profile:v", "high", "-level", "5.2", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "all":
        voice(); cues(); overlay()
    else:
        {"compose": compose, "overlay": overlay}[c]()
