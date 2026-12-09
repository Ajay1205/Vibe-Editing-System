"""Manisha 15 -- "Rain scale": It's sprinkling / drizzling / raining / pouring / lashing (one 9 s take, 9 Dec).
Push-down sky panel from the start (the user's reference mechanic, as Nikita 17 / Manisha 14); the rain on the panel gets
heavier word by word (drop count, speed, slant), the sky darkens, a puddle grows, a 5-step RAIN METER fills, lightning on
"lashing". Each word lands big with its Hinglish meaning. Synthesised rain bed under her voice that builds with the
scale, thunder on lashing. End: recap ladder + "Aaj aapke yahan kaisa mausam hai? Comment karo" + follow tap. No grade.

  python3 -I build.py prep [--preview] ; python3 -I mix.py ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil, random
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "manisha15" / "raw" / "take.mov"
FPS, SR, IN, OUT, TAIL = 30, 48000, 0.15, 9.45, 4.0
ZOOM, FACE_Y, SHIFT, PANEL_H, PUSH_AT, PUSH_DUR = 1.15, 0.45, 420, 1010, 0.05, 0.45
CLIP = round((OUT - IN) * FPS) / FPS; DUR = CLIP + TAIL
t = lambda s: round(s - IN, 3)
INK = "#0F172A"
# (it's onset, word onset, word, hinglish, emoji, sky top, sky bottom, drops, fall s, slant deg, meter colour)
LV = [(0.30, 0.86, "SPRINKLING", "halki-halki boondein", "💧", "#BAE6FD", "#E0F2FE", 8, 1.3, 0, "#7DD3FC"),
      (2.16, 2.73, "DRIZZLING", "rimjhim baarish", "🌦️", "#93C5FD", "#CBD5E1", 18, 1.1, 4, "#38BDF8"),
      (4.02, 4.62, "RAINING", "baarish ho rahi hai", "🌧️", "#64748B", "#94A3B8", 34, 0.85, 6, "#0EA5E9"),
      (5.85, 6.66, "POURING", "moosladhaar, bahut tez baarish", "☔", "#334155", "#475569", 60, 0.6, 8, "#2563EB"),
      (7.74, 8.40, "LASHING", "tez hawa ke saath zordaar baarish", "⛈️", "#0F172A", "#1E293B", 90, 0.45, 24, "#4338CA")]
NUDGE = (t(5.85), t(8.2))


def voice():
    (HERE / "build").mkdir(exist_ok=True)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{IN}", "-i", str(RAW), "-t", f"{CLIP:.4f}", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()[:int(round(CLIP * SR))]
    f = int(0.02 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    x = np.vstack([x, np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=x.tobytes(), check=True)


def rain_bed():
    """Filtered noise whose level and brightness step up with each word, fading out after the last one."""
    n = int(DUR * SR); rng = np.random.default_rng(7)
    env = np.zeros(n, np.float32)
    lv = [0.08, 0.18, 0.35, 0.65, 1.0]
    for k, L in enumerate(LV):
        a = int(t(L[1]) * SR); b = int((t(LV[k + 1][1]) if k + 1 < len(LV) else CLIP + 1.0) * SR)
        env[a:b] = lv[k]
    env[int((CLIP + 1.0) * SR):] = 0
    env = np.convolve(env, np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same").astype(np.float32)
    noise = rng.standard_normal((n, 2)).astype(np.float32) * env[:, None]
    p = HERE / "build" / "rain_raw.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "highpass=f=400,lowpass=f=7000,aecho=0.6:0.5:40:0.25", str(p)], input=noise.tobytes(), check=True)


def cues():
    rain_bed()
    fx = [dict(name="rain", file="build/rain_raw.wav", t=0.0, lu=-16), dict(name="whoosh-short", t=0.05, lu=-17)]
    for k, L in enumerate(LV):
        fx.append(dict(name="pop", t=t(L[1]) - 0.03, lu=-14))
    fx += [dict(name="impact-bass-2", t=t(8.40) + 0.05, lu=-12), dict(name="ping", t=NUDGE[0] + 0.1, lu=-17),
           dict(name="whoosh-short", t=CLIP - 0.05, lu=-16), dict(name="click", t=round(CLIP + 2.9, 3), lu=-14), dict(name="chime", t=round(CLIP + 3.0, 3), lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


class O:
    def __init__(s): s.els, s.js = [], []
    def clip(s, i, a, b, tr, inner, z=None):
        st = f' style="z-index:{z}"' if z else ""
        s.els.append(f'<div id="{i}" class="clip"{st} data-start="{a:.3f}" data-duration="{max(.05, b - a):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    def a(s, line): s.js.append(line)
    def pop(s, sel, tt, frm="scale: 0.4", d=0.35): s.a(f'tl.fromTo("{sel}", {{opacity: 0, {frm}}}, {{opacity: 1, scale: 1, x: 0, y: 0, duration: {d}, ease: "back.out(2)"}}, {tt:.3f});')


CSS = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}
html,body{margin:0;background:transparent}*{box-sizing:border-box}#root{position:relative;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J}
.clip,.layer{position:absolute;inset:0}.layer>div{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.cta{padding:22px 40px;border-radius:44px;font:800 44px/1 J;box-shadow:0 12px 30px rgba(0,0,0,.35);color:#fff}
.drop{position:absolute;width:6px;border-radius:3px;background:linear-gradient(rgba(37,99,235,0),rgba(37,99,235,.9))}.dk .drop{background:linear-gradient(rgba(255,255,255,0),rgba(219,234,254,.95))}
#nudge,#end{z-index:30}
"""


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    for sub, src in (("fonts", HERE / "fonts"), ("vendor", ROOT / "edits/nikita16/overlay/vendor")):
        if not (od / sub).exists(): shutil.copytree(src, od / sub)
    (od / "hyperframes.json").write_text(json.dumps({"name": "manisha15"}))
    o = O(); A = o.a
    rng = random.Random(3)
    # sky panel with cloud, rain area, puddle
    cloud = "".join(f'<i style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{w}px;border-radius:50%;background:#E5E7EB"></i>'
                    for x, y, w in ((0, 40, 160), (110, 0, 210), (270, 30, 180), (390, 60, 140), (60, 90, 380)))
    drops = []  # each drop is hidden until its level starts (tweens do not render early)
    for i in range(90):
        x = rng.randint(140, 940); h = rng.randint(40, 70)
        drops.append(f'<i class="drop" id="d{i}" style="left:{x}px;top:0;height:{h}px;opacity:0"></i>')
    skies = "".join(f'<div id="sk{k}" style="position:absolute;inset:0;opacity:{1 if k == 0 else 0};background:linear-gradient({L[5]},{L[6]})"></div>' for k, L in enumerate(LV))
    o.clip("pnlc", 0, DUR + 0.1, 1, f'<div id="pnl" style="left:0;right:0;top:0;height:0;overflow:hidden">{skies}'
           f'<div id="cloud" style="position:absolute;left:260px;top:690px;width:560px;height:200px;transform:scale(.8);transform-origin:50% 0">{cloud}</div>'
           f'<div id="rain" style="position:absolute;left:0;right:0;top:800px;height:170px">{"".join(drops)}</div>'
           '<div id="flash" style="position:absolute;inset:0;background:#fff;opacity:0"></div>'
           '<svg id="bolt" style="position:absolute;left:660px;top:760px;opacity:0" width="120" height="260"><polygon points="70,0 20,130 60,130 30,260 110,100 68,100 100,0" fill="#FDE047"/></svg>'
           '<div id="puddle" style="position:absolute;left:180px;top:958px;width:720px;height:44px;border-radius:50%;background:rgba(59,130,246,.55);transform:scaleX(0.15)"></div></div>')
    A(f'tl.to("#pnl", {{height: {PANEL_H}, duration: {PUSH_DUR}, ease: "power2.inOut"}}, {PUSH_AT:.3f});')
    A(f'tl.to("#pnl", {{height: 0, duration: {PUSH_DUR}, ease: "power2.inOut"}}, {CLIP:.3f});')
    # header + meter
    seg = "".join(f'<i id="m{k}" style="display:block;width:150px;height:22px;border-radius:11px;background:rgba(255,255,255,.45);border:2px solid rgba(15,23,42,.25)"></i>' for k in range(5))
    o.clip("hdr", 0.4, CLIP, 9, f'<div class="c" id="hd" style="top:262px;padding:10px 24px;border-radius:30px;background:{INK};color:#fff;font:800 32px/1 J;letter-spacing:2px">🌧️ RAIN METER · baarish kitni tez?</div>'
           f'<div class="c" style="top:330px;display:flex;gap:12px">{seg}</div>', z=10)
    o.pop("#hd", 0.45, "y: -20")
    # one word card per level
    for k, L in enumerate(LV):
        its, w0, word, hi, em, top, bot, nd, fall, slant, mcol = L
        a = max(t(its), PUSH_AT + PUSH_DUR) if k == 0 else t(its); b = t(LV[k + 1][0]) if k + 1 < len(LV) else CLIP
        dark = k >= 2
        o.clip(f"w{k}", a, b, 3, f'<div class="c" id="wt{k}" style="top:385px;font:400 66px/1 A;color:{"#fff" if dark else INK};opacity:.85">IT\'S</div>'
               f'<div class="c" id="ww{k}" style="top:450px;font:400 140px/1 A;letter-spacing:2px;color:{"#fff" if dark else INK};white-space:nowrap">{word} <span style="font-size:110px">{em}</span></div>'
               f'<div class="c" id="wh{k}" style="top:610px;padding:10px 24px;border-radius:18px;background:rgba(15,23,42,.8);color:#fff;font:800 42px/1.1 J">= {hi}</div>')
        A(f'tl.fromTo("#wt{k}", {{opacity: 0}}, {{opacity: .85, duration: 0.2}}, {a:.3f});')
        o.pop(f"#ww{k}", t(w0) - 0.05, "scale: 1.6", 0.3)
        o.pop(f"#wh{k}", t(w0) + 0.25, "y: 20", 0.3)
        A(f'tl.to("#w{k} .layer > div", {{opacity: 0, duration: 0.12}}, {b - 0.12:.3f});')
        # sky, meter, puddle, rain intensity
        if k: A(f'tl.to("#sk{k}", {{opacity: 1, duration: 0.6}}, {t(w0) - 0.1:.3f});')
        if k == 2: A(f'tl.set("#rain", {{className: "dk"}}, {t(w0) - 0.1:.3f});')
        A(f'tl.to("#m{k}", {{backgroundColor: "{mcol}", borderColor: "{mcol}", duration: 0.3}}, {t(w0):.3f});')
        A(f'tl.fromTo("#m{k}", {{scale: 1}}, {{scale: 1.15, duration: 0.15, yoyo: true, repeat: 1}}, {t(w0):.3f});')
        A(f'tl.to("#puddle", {{scaleX: {0.15 + 0.17 * (k + 1):.2f}, duration: 0.8}}, {t(w0):.3f});')
        if k >= 2: A(f'tl.to("#cloud i", {{backgroundColor: "{["#9CA3AF", "#6B7280", "#4B5563"][k - 2]}", duration: 0.5}}, {t(w0):.3f});')
        end = t(LV[k + 1][1]) if k + 1 < len(LV) else CLIP
        for i in range(nd):
            st0 = t(w0) + (i % nd) * fall / nd
            reps = max(1, int((end - st0) / fall))
            A(f'tl.fromTo("#d{i}", {{opacity: 0.9, y: -40, x: 0, rotation: {slant}}}, {{y: 175, x: {-slant * 4}, duration: {fall}, ease: "none", repeat: {reps - 1}, immediateRender: false}}, {st0:.3f});')
    # lightning on lashing
    tl_ = t(8.40)
    A('tl.set(["#flash", "#bolt"], {opacity: 0}, 0);')
    for dt in (0.05, 0.6):
        A(f'tl.set("#flash", {{opacity: 0.85}}, {tl_ + dt:.3f});'); A(f'tl.to("#flash", {{opacity: 0, duration: 0.25}}, {tl_ + dt + 0.01:.3f});')
        A(f'tl.set("#bolt", {{opacity: 1}}, {tl_ + dt:.3f});'); A(f'tl.to("#bolt", {{opacity: 0, duration: 0.3}}, {tl_ + dt + 0.05:.3f});')
    A(f'tl.to(".drop", {{opacity: 0, duration: 0.2}}, {CLIP - 0.1:.3f});')
    # follow nudge (on her chest) + end screen
    o.clip("nudge", NUDGE[0], NUDGE[1], 8, '<div class="c cta" id="nd" style="top:1528px;font-size:36px;padding:18px 32px;background:#E1306C">🔔 Follow karo · roz ek English trick</div>', z=30)
    o.pop("#nd", NUDGE[0]); A(f'tl.to("#nd", {{opacity: 0, duration: 0.15}}, {NUDGE[1] - 0.15:.3f});')
    s = CLIP
    rows = "".join(f'<div style="display:flex;align-items:center;gap:18px;padding:10px 0;border-top:2px solid #E5E7EB">'
                   f'<span style="flex:0 0 54px;height:54px;border-radius:14px;background:{L[10]};color:#fff;font:800 30px/54px J;text-align:center">{k + 1}</span>'
                   f'<span style="font:400 54px/1 A;color:{INK};flex:0 0 330px">{L[2]} {L[4]}</span><span style="font:600 32px/1.15 J;color:#475569">{L[3]}</span></div>' for k, L in enumerate(LV))
    o.clip("end", s, DUR + 0.1, 9, f'<div class="c" id="rc" style="top:290px;width:960px;padding:24px 28px;border-radius:30px;background:#fff;box-shadow:0 18px 50px rgba(0,0,0,.45);text-align:left">'
           f'<div style="text-align:center;font:800 38px/1 J;margin-bottom:12px">📌 SAVE KARO · RAIN SCALE 🌧️</div>{rows}</div>'
           '<div class="c cta" id="c1" style="top:1120px;background:#0EA5E9">Aaj aapke yahan kaisa mausam hai? 👇</div>'
           '<div class="c cta" id="fb" style="top:1240px;background:#E1306C">👉 Follow karo · roz ek English trick</div>'
           '<div id="hdd" style="left:700px;top:1285px;font:96px/1 sans-serif">👆</div>', z=30)
    A(f'tl.fromTo("#rc", {{opacity: 0, y: 40, scale: 0.95}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)"}}, {s + 0.1:.3f});')
    o.pop("#c1", s + 0.8); o.pop("#fb", s + 1.5)
    A(f'tl.fromTo("#hdd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 2.2:.3f});')
    A(f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.85:.3f});')
    A(f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💙", backgroundColor: "#111827"}}, {s + 2.95:.3f});')
    A(f'tl.to("#hdd", {{opacity: 0, duration: 0.3}}, {s + 3.3:.3f});')
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{chr(10).join(o.els)}
</div></div><script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(o.js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page)


def push_expr(d):
    u = f"((t-{PUSH_AT:.3f})/{PUSH_DUR})"; v = f"((t-{CLIP:.3f})/{PUSH_DUR})"
    ss = lambda x: f"(3*{x}*{x}-2*{x}*{x}*{x})"
    return (f"if(lt(t,{PUSH_AT:.3f}),0,if(lt(t,{PUSH_AT + PUSH_DUR:.3f}),{d}*{ss(u)},if(lt(t,{CLIP:.3f}),{d},"
            f"if(lt(t,{CLIP + PUSH_DUR:.3f}),{d}*(1-{ss(v)}),0))))")


def compose(preview):
    W, H = (1080, 1920) if preview else (2160, 3840)
    d = round(SHIFT * W / 1080)
    fc = (f"[0:v]fps={FPS},crop=iw/{ZOOM}:ih/{ZOOM}:(iw-iw/{ZOOM})/2:ih*{FACE_Y}-ih/{ZOOM}*{FACE_Y},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,"
          f"trim=end={CLIP:.4f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={TAIL},gblur=sigma={17 if preview else 34}:enable='gte(t,{CLIP:.3f})'[her];"
          f"color=c=0xE0F2FE:s={W}x{H}:r={FPS}:d={DUR:.3f}[cv];[cv][her]overlay=x=0:y='{push_expr(d)}':eval=frame,format=yuv420p[b];"
          f"[1:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / ("manisha15_preview.mp4" if preview else "manisha15_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", "-ss", f"{IN}", "-i", str(RAW), "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", "2:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
