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
FPS, SR, IN, OUT, TAIL = 30, 48000, 0.10, 7.75, 2.6
N = round((OUT - IN) * FPS); CLIP = N / FPS; DUR = CLIP + TAIL
t = lambda s: round(s - IN, 3)
WORDS = [("I", 0.24), ("saw", 0.42), ("BLANK", 0.72), ("sun", 1.26), ("shining", 1.72), ("brightly", 2.36), ("in", 2.82), ("the", 3.10), ("sky.", 3.26)]
OPT = {"opts": 3.63, "A": 4.0, "THE": 5.64, "comment": 6.30}


def voice():
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{IN}", "-i", str(RAW), "-t", f"{CLIP:.4f}", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()[:int(round(CLIP * SR))]
    f = int(0.02 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    x = np.vstack([x, np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=x.tobytes(), check=True)


def cues():
    fx = [dict(name="pop", t=t(0.24), lu=-13), dict(name="whoosh-short", t=t(OPT["opts"] - 0.1), lu=-15),
          dict(name="pop", t=t(OPT["A"]), lu=-12), dict(name="pop", t=t(OPT["THE"]), lu=-12), dict(name="ping", t=t(OPT["comment"]), lu=-12),
          dict(name="click", t=round(CLIP + 1.05, 3), lu=-12)]
    for f in fx: f["gain"] = 0.5
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


def overlay():
    sen = " ".join('<span class="bl" id="bl"></span>' if w == "BLANK" else f'<span class="w" id="w{i}">{w}</span>' for i, (w, _) in enumerate(WORDS))
    js = ['tl.fromTo("#chip", {scale: 0.8}, {scale: 1, duration: 0.35, ease: "back.out(2.6)"}, 0);', f'tl.fromTo("#cd", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.2}}, {t(0.24) - 0.12:.3f});']
    for i, (w, s) in enumerate(WORDS):
        sel = "#bl" if w == "BLANK" else f"#w{i}"
        js.append(f'tl.fromTo("{sel}", {{opacity: 0, y: 12}}, {{opacity: 1, y: 0, duration: 0.18, ease: "power2.out"}}, {t(s) - 0.05:.3f});')
    js.append(f'tl.to("#bl", {{scale: 1.08, duration: 0.4, yoyo: true, repeat: 15, ease: "sine.inOut"}}, {t(1.3):.3f});')
    js.append(f'tl.fromTo("#op", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.25}}, {t(OPT["opts"]) - 0.05:.3f});')
    for k in ("A", "THE"):
        js.append(f'tl.fromTo("#o{k}", {{opacity: 0.35, scale: 0.85}}, {{opacity: 1, scale: 1.08, duration: 0.2, ease: "back.out(3)"}}, {t(OPT[k]) - 0.05:.3f});')
        js.append(f'tl.to("#o{k}", {{scale: 1, duration: 0.2}}, {t(OPT[k]) + 0.2:.3f});')
    js.append(f'tl.fromTo("#ct", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {t(OPT["comment"]):.3f});')
    s = CLIP
    js += [f'tl.fromTo("#fb", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s - 0.3:.3f});',
           f'tl.fromTo("#hd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 0.5:.3f});',
           f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 1.0:.3f});',
           f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💛", backgroundColor: "#111827"}}, {s + 1.1:.3f});',
           f'tl.to("#hd", {{opacity: 0, duration: 0.3}}, {s + 1.5:.3f});']
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>
@font-face {{ font-family: J; src: url(fonts/pjs800.woff2); font-weight: 800; }}
@font-face {{ font-family: Anton; src: url(fonts/anton.woff2); }}
html, body {{ margin: 0; background: transparent; }}
#root {{ position: relative; width: 2160px; height: 3840px; overflow: hidden; }}
#stage {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform: scale(2); transform-origin: 0 0; font-family: J; color: #111; }}
#stage > div {{ position: absolute; }}
.chip {{ left: 120px; top: 1040px; padding: 12px 22px; border-radius: 30px; background: #FFD43B; font: 800 32px/1 J; letter-spacing: 2px; }}
.card {{ left: 90px; top: 1110px; width: 900px; box-sizing: border-box; padding: 30px 30px; border-radius: 30px; background: #fff; text-align: center; box-shadow: 0 18px 44px rgba(0,0,0,.35);
  font: 800 60px/1.25 J; }}
.w {{ display: inline-block; }}
.bl {{ display: inline-block; width: 150px; height: 58px; vertical-align: -10px; border-radius: 14px; border: 5px dashed #E1306C; background: rgba(225,48,108,.1); }}
.op {{ left: 0; top: 1385px; width: 1080px; display: flex; justify-content: center; gap: 24px; }}
.op span {{ display: inline-block; padding: 16px 40px; border-radius: 40px; background: #111827; color: #fff; font: 800 52px/1 J; box-shadow: 0 10px 24px rgba(0,0,0,.35); }}
.op span em {{ font-style: normal; color: #FFD43B; margin-right: 12px; font-size: 36px; }}
.ct {{ left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1500px; padding: 14px 30px; border-radius: 40px; background: #FFD43B; font: 800 44px/1 J; }}
.fb {{ left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1500px; padding: 16px 32px; border-radius: 44px; background: #E1306C; color: #fff; font: 800 42px/1 J; opacity: 0; }}
.hand {{ left: 700px; top: 1520px; font: 96px/1 sans-serif; opacity: 0; }}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="2160" data-height="3840" data-fps="30"><div id="stage">
<div class="chip" id="chip">QUIZ 🧠 · A ya THE?</div>
<div class="card" id="cd">{sen}</div>
<div class="op" id="op"><span id="oA"><em>A</em>a</span><span id="oTHE"><em>B</em>the</span></div>
<div class="ct" id="ct">Sahi answer comment karo 👇</div>
<div class="fb" id="fb">👉 Follow karo · roz ek English trick</div><div class="hand" id="hd">👆</div>
</div></div><script>const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.to("#ct", {{opacity: 0, duration: 0.2}}, {CLIP - 0.35:.3f});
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
