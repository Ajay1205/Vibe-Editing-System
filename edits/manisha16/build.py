"""Manisha 16 -- "Much vs Many" (7 takes, 14 Dec), "Broadcast" premium look (board/make.py, approved: "This looks amazing").
- Intro (take 1, her question): her picture BLACK & WHITE with film noise, CRT overlay (scanlines, static, rolling band,
  vignette; no REC / timecode -- user), TV switch-on on frame 1; the question stays IN COLOUR on top (user): "Question of the day",
  "How [yellow blank] friends do you have?", MUCH amber pill / MANY teal pill as she says them. The user's riser
  (assets/intro_sfx.mp3, 3.1 s) is placed so its crest lands on the colour return.
- Colour floods back when she starts explaining (take 2): white flash + RGB glitch strip, CRT layer off.
- MANY (teal): big Instrument Serif title; friends count up 1-5; 7 day tiles light 1-7 on "saat din"; EXCEPTION: a night sky
  over the whole top of the frame, star counter spinning to ∞, "still MANY" stamp; glass sentence card low on her chest.
- MUCH (amber): title + beaker that fills on "measure", salt / water / sugar / time chips, a sentence card per example with
  its chip lit. Summary (take 7): two-column MANY | MUCH card. Follow nudge at the MUCH section, end: summary held + Save
  pill + follow tap. Pause-free cut (Nikita 18 EDL), alternating 1.00 / 1.06 punch per piece.

  python3 -I build.py prep [--preview] ; python3 -I mix.py ; hyperframes render overlay ; python3 -I build.py compose [--preview] [--hevc] [--crf N]
  79 s: H.264 CRF 15 ran past 636 MB, so the master is HEVC CRF 17 (CLAUDE.md: long reels > ~70 s).
"""
import json, subprocess, sys, pathlib, shutil, random
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "manisha16" / "raw"
WORDS = json.load(open(ROOT / "footage" / "manisha16" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.6
ZOOMS, PIVOT = (1.0, 1.06), (0.5, 0.55)
RANGE = {1: (0.25, 4.95), 2: (0.2, 12.5), 3: (0.3, 12.9), 4: (0.1, 16.4), 5: (0.0, 4.5), 6: (0.0, 18.3), 7: (0.45, 11.0)}
PRE, POST, MERGE = 0.07, 0.14, 0.30
TEAL, AMBER, IVORY = "#2DD4BF", "#F5B544", "#FAF7F0"


def edl():
    out, pos = [], 0.0
    for tk, (lo, hi) in RANGE.items():
        segs = [(a, b) for a, b in WORDS[str(tk)]["seg"] if b > lo and a < hi]
        merged = []
        for a, b in segs:
            if merged and a - merged[-1][1] < MERGE: merged[-1][1] = b
            else: merged.append([a, b])
        for i, (a, b) in enumerate(merged):
            a = max(lo, a - PRE); b = min(hi, b + POST)
            if i + 1 < len(merged): b = min(b, (b - POST + merged[i + 1][0]) / 2 + 0.02)
            na, nb = int(np.floor(a * FPS)), int(np.ceil(b * FPS))
            if out and out[-1]["take"] == tk and na <= out[-1]["nb"]:
                out[-1]["nb"] = nb; continue
            out.append(dict(take=tk, na=na, nb=nb))
    for e in out:
        e["a"], e["b"] = e["na"] / FPS, e["nb"] / FPS
        e["start"] = pos; pos += (e["nb"] - e["na"]) / FPS; e["end"] = pos
    for i, e in enumerate(out): e["z"] = i % 2
    return out


E = edl()
CLIP = round(E[-1]["end"], 3); DUR = round(CLIP + TAIL, 3)


def T(tk, s):
    for e in E:
        if e["take"] != tk: continue
        if s < e["a"]: return round(e["start"], 3)
        if s <= e["b"]: return round(e["start"] + s - e["a"], 3)
    nxt = [e["start"] for e in E if e["take"] > tk]
    return round(nxt[0] if nxt else CLIP, 3)


START = {k: T(k, 0) for k in RANGE}
COLOR = START[2]                                   # colour returns as she starts explaining
SEC = dict(many=START[2], days=START[3], exc=START[4], much=START[5], meas=START[6], sum=START[7])
NUDGE = (T(5, 0.3), T(5, 0.3) + 2.6)
FOLLOW_T, TAP_T = CLIP + 0.9, CLIP + 2.1


def voice():
    (HERE / "build").mkdir(exist_ok=True)
    parts, cache = [], {}
    for e in E:
        if e["take"] not in cache:
            pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(RAW / f"take_{e['take']}.mov"), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            cache[e["take"]] = np.frombuffer(pcm, np.float32).reshape(-1, 2)
        src = cache[e["take"]]; n = (e["nb"] - e["na"]) * SR // FPS
        x = np.zeros((n, 2), np.float32); s = src[e["na"] * SR // FPS: e["na"] * SR // FPS + n]; x[:len(s)] = s
        f = int(0.008 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        parts.append(x)
    x = np.vstack(parts + [np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=x.tobytes(), check=True)


def wav(name, x):
    x = np.repeat(np.asarray(x, np.float32)[:, None], 2, 1) if np.ndim(x) == 1 else np.asarray(x, np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / f"{name}.wav")], input=x.tobytes(), check=True)
    return f"build/{name}.wav"


def synth():
    rng = np.random.default_rng(3)
    n = int(COLOR * SR); t = np.arange(n) / SR
    static = rng.standard_normal(n) * (0.5 + 0.5 * (np.sin(2 * np.pi * 9 * t) > 0.7))   # TV static under the question
    static *= np.minimum(1, t / 0.05) * np.minimum(1, (COLOR - t) / 0.08)
    out = {"static": wav("static", static)}
    tt = np.arange(int(0.45 * SR)) / SR
    for k, f0 in enumerate([523.25, 587.33, 659.25, 698.46, 783.99, 880.0, 987.77]):
        x = np.sin(2 * np.pi * f0 * tt) * np.exp(-tt / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * tt) * np.exp(-tt / 0.03)
        out[f"m{k}"] = wav(f"m{k}", x * np.minimum(1, tt / 0.003))
    tp = np.arange(int(1.4 * SR)) / SR                                                     # liquid pour: band noise sweeping up
    pour = rng.standard_normal(len(tp)) * np.minimum(1, tp / 0.1) * np.minimum(1, (1.4 - tp) / 0.3)
    p = HERE / "build" / "pour_raw.wav"; wav("pour_raw", pour)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-af", "bandpass=f=900:w=600,aecho=0.5:0.4:25:0.3,volume=2", str(HERE / "build" / "pour.wav")], check=True)
    out["pour"] = "build/pour.wav"
    return out


def cues():
    s = synth()
    fx = [dict(name="riser", file="assets/intro_sfx.mp3", t=max(0.0, COLOR - 3.1), lu=-2),
          dict(name="static", file=s["static"], t=0.0, lu=-20),
          dict(name="click", t=0.02, lu=-17),
          dict(name="pop", t=T(1, 3.0), lu=-16), dict(name="pop", t=T(1, 4.38), lu=-16),
          dict(name="whoosh-cinematic", t=COLOR - 0.05, lu=-14), dict(name="sparkle", t=COLOR + 0.1, lu=-17),
          dict(name="pop", t=T(2, 0.33), lu=-16)]
    for k in range(5): fx.append(dict(name="click-soft", t=T(2, 6.4) + k * 0.36, lu=-17))
    fx.append(dict(name="whoosh-short", t=T(2, 10.1), lu=-19))
    for k in range(7): fx.append(dict(name=f"m{k}", file=s[f"m{k}"], t=T(3, 6.9) + k * 0.12, lu=-17))
    fx += [dict(name="whoosh-short", t=T(3, 10.25), lu=-19), dict(name="whoosh", t=SEC["exc"], lu=-18),
           dict(name="sparkle", t=T(4, 2.6), lu=-16), dict(name="impact-bass-1", t=T(4, 10.75), lu=-14),
           dict(name="whoosh-short", t=T(4, 13.95), lu=-19), dict(name="whoosh-cinematic", t=SEC["much"] - 0.05, lu=-16),
           dict(name="pop", t=T(5, 0.5), lu=-16), dict(name="ping", t=NUDGE[0] + 0.1, lu=-18),
           dict(name="pour", file=s["pour"], t=T(6, 3.85), lu=-18)]
    for w in (6.34, 7.06, 7.72, 8.48): fx.append(dict(name="pop", t=T(6, w), lu=-17))
    for w in (9.18, 11.34, 13.83, 16.26): fx.append(dict(name="whoosh-short", t=T(6, w), lu=-20))
    fx += [dict(name="whoosh-cinematic", t=SEC["sum"] - 0.05, lu=-17), dict(name="ping", t=T(7, 3.24), lu=-16), dict(name="ping", t=T(7, 6.8), lu=-16),
           dict(name="chime", t=CLIP + 0.2, lu=-17), dict(name="click", t=TAP_T, lu=-14), dict(name="pop", t=TAP_T + 0.1, lu=-16)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


class O:
    def __init__(s): s.els, s.js = [], []
    def clip(s, i, a, b, tr, inner, z=None):
        st = f' style="z-index:{z}"' if z else ""
        s.els.append(f'<div id="{i}" class="clip"{st} data-start="{a:.3f}" data-duration="{max(.05, b - a):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    def a(s, line): s.js.append(line)
    def pop(s, sel, tt, frm="scale: 0.4", d=0.4, ease="back.out(2)"):
        s.a(f'tl.fromTo("{sel}", {{opacity: 0, {frm}}}, {{opacity: 1, scale: 1, x: 0, y: 0, rotation: 0, duration: {d}, ease: "{ease}", immediateRender: false}}, {tt:.3f});')
        s.a(f'tl.set("{sel}", {{opacity: 0}}, 0);')
    def rise(s, sel, tt, d=0.5): s.pop(sel, tt, 'y: 26, filter: "blur(10px)"', d, "power3.out"); s.a(f'tl.set("{sel}", {{filter: "blur(0px)"}}, {tt + d:.3f});')
    def out(s, sel, tt, d=0.25): s.a(f'tl.to("{sel}", {{opacity: 0, duration: {d}}}, {tt - d:.3f});')


CSS = f"""@font-face{{font-family:S;src:url(fonts/iserif.woff2)}}@font-face{{font-family:S;font-style:italic;src:url(fonts/iserif-i.woff2)}}
@font-face{{font-family:V;src:url(fonts/vt323.woff2)}}@font-face{{font-family:I;font-weight:500;src:url(fonts/inter500.woff2)}}
@font-face{{font-family:I;font-weight:600;src:url(fonts/inter600.woff2)}}@font-face{{font-family:I;font-weight:800;src:url(fonts/inter800.woff2)}}
html,body{{margin:0;background:transparent}}*{{box-sizing:border-box}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:I}}
.clip,.layer{{position:absolute;inset:0}}.layer>*{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 22px rgba(0,0,0,.45),0 1px 3px rgba(0,0,0,.5)}}
.glass{{background:rgba(14,14,18,.74);border:1.5px solid rgba(255,255,255,.14);border-radius:30px;box-shadow:0 24px 60px rgba(0,0,0,.35)}}
.lab{{font:600 26px/1 I;letter-spacing:6px;text-transform:uppercase}}
.card{{top:1430px;padding:26px 40px;font:600 50px/1.25 I;color:{IVORY};white-space:nowrap}}
.card em{{font:italic 400 64px/1 S}}
.cta{{padding:20px 38px;border-radius:44px;font:800 40px/1 I;box-shadow:0 12px 30px rgba(0,0,0,.35);color:#fff}}
#nudge,#end{{z-index:30}}
"""


def noise_svg(seed):
    return (f'<svg width="1080" height="1920" style="position:absolute;inset:0"><filter id="n{seed}"><feTurbulence type="fractalNoise" baseFrequency="1.05" numOctaves="2" seed="{seed}"/>'
            f'<feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#n{seed})"/></svg>')


def intro(o):
    A = o.a; X = COLOR
    # CRT layer (over her B&W picture)
    o.clip("crt", 0, X + 0.3, 1, '<div id="crt" style="inset:0">'
           '<div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.26) 0 2px,transparent 2px 5px)"></div>'
           + "".join(f'<div class="nz" id="nz{i}" style="position:absolute;inset:0;opacity:0;mix-blend-mode:overlay">{noise_svg(i + 3)}</div>' for i in range(3)) +
           '<div id="band" style="position:absolute;left:0;right:0;top:-200px;height:150px;background:linear-gradient(transparent,rgba(255,255,255,.16),transparent)"></div>'
           '<div id="line" style="position:absolute;left:0;right:0;top:900px;height:4px;background:rgba(255,255,255,.3)"></div>'
           '<div style="position:absolute;inset:0;background:radial-gradient(ellipse at center,transparent 45%,rgba(0,0,0,.72) 100%)"></div>'
           '</div>')
    for f in range(0, int((X + 0.3) * FPS), 2):
        A(f'tl.set(".nz", {{opacity: 0}}, {f / FPS:.3f}); tl.set("#nz{(f // 2) % 3}", {{opacity: 0.3}}, {f / FPS:.3f});')
    A(f'tl.fromTo("#band", {{y: 0}}, {{y: 2200, duration: 2.2, ease: "none", repeat: 2, immediateRender: false}}, 0.1);')
    A(f'tl.fromTo("#line", {{y: 0}}, {{y: -600, duration: 1.6, ease: "none", repeat: 3, yoyo: true, immediateRender: false}}, 0);')
    A(f'tl.to("#crt", {{opacity: 0, duration: 0.12}}, {X:.3f});')
    # TV switch-on: black halves open from a bright line (the question sits above it, readable from frame 1)
    o.clip("on", 0, 0.5, 2, '<div id="onT" style="left:0;right:0;top:0;height:960px;background:#000"></div><div id="onB" style="left:0;right:0;top:960px;height:960px;background:#000"></div>'
           '<div id="onL" style="left:0;right:0;top:954px;height:12px;background:#fff;box-shadow:0 0 40px 10px #fff;transform:scaleX(0)"></div>')
    A('tl.to("#onL", {scaleX: 1, duration: 0.1, ease: "power2.out"}, 0);')
    A('tl.to("#onT", {y: -960, duration: 0.22, ease: "power2.in"}, 0.08); tl.to("#onB", {y: 960, duration: 0.22, ease: "power2.in"}, 0.08);')
    A('tl.to("#onL", {opacity: 0, scaleY: 6, duration: 0.25}, 0.18);')
    # the question, in colour
    q = (f'<div id="q0" class="c" style="top:380px;padding:6px 22px;border-radius:12px;background:#fff;font:italic 400 56px/1 S;color:#111">Question of the day</div>'
         f'<div id="q1" class="c" style="top:470px;font:800 88px/1.05 I;color:#fff;letter-spacing:-2px;text-shadow:0 6px 24px rgba(0,0,0,.7)">How '
         f'<span id="qb" style="display:inline-block;width:200px;height:84px;border-radius:14px;background:#FFE14D;transform:translateY(12px);box-shadow:0 0 30px rgba(255,225,77,.6)"></span> friends<br>do you have?</div>'
         f'<div class="c" style="top:690px;display:flex;gap:22px;align-items:center;font:800 54px/1 I">'
         f'<span id="qm1" style="padding:12px 30px;border-radius:40px;background:{AMBER};color:#111">MUCH</span><span id="qya" style="color:#fff;font:italic 400 52px/1 S;text-shadow:0 4px 16px rgba(0,0,0,.6)">ya</span>'
         f'<span id="qm2" style="padding:12px 30px;border-radius:40px;background:{TEAL};color:#111">MANY?</span></div>')
    o.clip("q", 0, X + 0.25, 5, q, z=6)
    A('tl.fromTo("#q0", {opacity: 0, y: -14}, {opacity: 1, y: 0, duration: 0.3, immediateRender: false}, 0.15); tl.set("#q0", {opacity: 0}, 0);')
    A('tl.fromTo("#q1", {scale: 1.06}, {scale: 1, duration: 0.5, ease: "power2.out"}, 0);')
    A(f'tl.to("#qb", {{opacity: 0.45, duration: 0.35, yoyo: true, repeat: {int(X / 0.35)}, ease: "sine.inOut"}}, 0.4);')
    o.pop("#qm1", T(1, 3.0), "scale: 0.3", 0.35); o.pop("#qya", T(1, 3.9), "y: 10", 0.25, "power2.out"); o.pop("#qm2", T(1, 4.38), "scale: 0.3", 0.35)
    o.out("#q .layer > *", X + 0.25, 0.25)
    # colour-return hit: white flash + RGB glitch strips
    o.clip("hit", X - 0.06, X + 0.45, 4, '<div id="fl" style="inset:0;background:#fff;opacity:0"></div>'
           '<div id="g1" style="left:0;right:0;top:620px;height:70px;background:rgba(255,40,80,.45);mix-blend-mode:screen;opacity:0"></div>'
           '<div id="g2" style="left:0;right:0;top:1180px;height:46px;background:rgba(40,220,255,.45);mix-blend-mode:screen;opacity:0"></div>', z=20)
    A(f'tl.set("#fl", {{opacity: 0.55}}, {X:.3f}); tl.to("#fl", {{opacity: 0, duration: 0.22, ease: "power2.out"}}, {X + 0.01:.3f});')
    A(f'tl.set(["#g1", "#g2"], {{opacity: 1}}, {X - 0.05:.3f}); tl.to("#g1", {{x: 80, duration: 0.15}}, {X - 0.05:.3f}); tl.to("#g2", {{x: -60, duration: 0.15}}, {X - 0.05:.3f}); tl.set(["#g1", "#g2"], {{opacity: 0}}, {X + 0.12:.3f});')


def card(o, i, a, b, html):
    o.clip(f"cd{i}", a, b, 7, f'<div id="cdb{i}" class="c glass card">{html}</div>')
    o.rise(f"#cdb{i}", a); o.out(f"#cdb{i}", b)


def title(o, i, a, b, word, col, sub, left=None):
    pos = f"left:{left}px" if left else "left:0;right:0;margin:0 auto;width:fit-content;text-align:center"
    o.clip(f"tt{i}", a, b, 3, f'<div id="tl{i}" class="sh" style="{pos};top:262px"><span class="lab" style="color:{col};display:inline-block;padding:10px 18px 9px 22px;border-radius:24px;background:rgba(14,14,18,.78);text-shadow:none">{sub}</span></div>'
           f'<div id="tw{i}" class="sh" style="{pos};top:312px;font:italic 400 170px/1 S;color:{col};letter-spacing:-3px;text-shadow:0 4px 30px rgba(0,0,0,.55),0 2px 6px rgba(0,0,0,.45)">{word}</div>')
    o.rise(f"#tl{i}", a); o.pop(f"#tw{i}", a + 0.05, "scale: 0.85, filter: \"blur(14px)\"", 0.6, "power3.out"); o.a(f'tl.set("#tw{i}", {{filter: "blur(0px)"}}, {a + 0.65:.3f});')
    o.out(f"#tt{i} .layer > *", b)


def sweep(o, i, t, col):
    o.clip(f"sw{i}", t - 0.15, t + 0.5, 4, f'<div id="swb{i}" style="left:-700px;top:-200px;width:500px;height:2400px;background:linear-gradient(90deg,transparent,{col}88,#fff8,{col}88,transparent);transform:rotate(14deg);filter:blur(6px)"></div>', z=19)
    o.a(f'tl.fromTo("#swb{i}", {{x: 0}}, {{x: 2300, duration: 0.6, ease: "power2.inOut", immediateRender: false}}, {t - 0.15:.3f});')


def many(o):
    A = o.a; S = SEC
    sweep(o, 0, S["many"], TEAL)
    title(o, "m", T(2, 0.33), S["exc"], "Many", TEAL, "jinhe gin sakte hain · count")
    av = "".join(f'<div id="av{i}" style="display:flex;flex-direction:column;align-items:center;gap:10px"><div style="width:100px;height:100px;border-radius:50%;background:rgba(14,14,18,.7);border:3px solid {TEAL};font:60px/94px sans-serif;text-align:center">{e}</div>'
                 f'<span class="sh" style="font:800 30px/1 I;color:#fff">{i + 1}</span></div>' for i, e in enumerate(["🧑", "👩", "🧔", "👱‍♀️", "👨"]))
    o.clip("avs", T(2, 6.3), S["days"], 4, f'<div class="c" style="top:500px;display:flex;gap:26px">{av}</div>')
    for k in range(5): o.pop(f"#av{k}", T(2, 6.4) + k * 0.36, "scale: 0.2, y: 20", 0.4)
    o.out("#avs .layer > *", S["days"])
    card(o, 0, T(2, 10.14), S["days"], f'How <em style="color:{TEAL}">many</em> friends do you have?')
    days = "".join(f'<div id="dy{i}" style="width:104px;height:120px;border-radius:20px;background:rgba(14,14,18,.72);border:3px solid rgba(255,255,255,.2);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px">'
                   f'<span style="font:800 38px/1 I;color:#fff">{d}</span><span class="dn" style="font:800 24px/1 I;color:{TEAL};opacity:0">{i + 1}</span></div>' for i, d in enumerate("MTWTFSS"))
    o.clip("dys", T(3, 1.74), S["exc"], 4, f'<div id="dyr" class="c" style="top:500px;display:flex;gap:12px">{days}</div>'
           f'<div id="dyt" class="c sh" style="top:650px;font:italic 400 64px/1 S;color:#fff">= <span style="color:{TEAL}">7</span> days</div>')
    A(f'tl.fromTo("#dyr > div", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, stagger: 0.05, ease: "power3.out", immediateRender: false}}, {T(3, 1.74):.3f}); tl.set("#dyr > div", {{opacity: 0}}, 0);')
    for k in range(7):
        t = T(3, 6.9) + k * 0.12
        A(f'tl.to("#dy{k}", {{borderColor: "{TEAL}", backgroundColor: "rgba(45,212,191,.25)", duration: 0.1}}, {t:.3f}); tl.to("#dy{k} .dn", {{opacity: 1, duration: 0.1}}, {t:.3f});')
        A(f'tl.fromTo("#dy{k}", {{scale: 1}}, {{scale: 1.12, duration: 0.1, yoyo: true, repeat: 1, immediateRender: false}}, {t:.3f});')
    o.pop("#dyt", T(3, 7.4), "scale: 0.6", 0.4); o.out("#dys .layer > *", S["exc"])
    card(o, 1, T(3, 10.29), S["exc"], f'How <em style="color:{TEAL}">many</em> days are there in a week?')
    # exception: the night sky over the whole top of the frame
    rnd = random.Random(7)
    st = "".join(f'<i class="st" style="position:absolute;left:{rnd.randint(30, 1050)}px;top:{rnd.randint(10, 700)}px;width:{s}px;height:{s}px;border-radius:50%;background:#fff;box-shadow:0 0 {s * 3}px #fff"></i>'
                 for s in [rnd.choice([4, 5, 6, 8, 10]) for _ in range(80)])
    o.clip("sky", S["exc"], S["much"] + 0.3, 2, f'<div id="skyb" style="left:0;right:0;top:0;height:820px;background:linear-gradient(rgba(6,9,32,.95) 0%,rgba(8,12,40,.85) 60%,rgba(8,12,40,0) 100%)"></div>{st}')
    A(f'tl.fromTo("#skyb", {{opacity: 0}}, {{opacity: 1, duration: 0.8, immediateRender: false}}, {S["exc"]:.3f}); tl.set("#skyb", {{opacity: 0}}, 0);')
    A(f'tl.fromTo(".st", {{opacity: 0, scale: 0}}, {{opacity: 1, scale: 1, duration: 0.4, stagger: {{each: 0.025, from: "random"}}, immediateRender: false}}, {T(4, 2.55):.3f}); tl.set(".st", {{opacity: 0}}, 0);')
    A(f'tl.to(".st", {{opacity: 0.35, duration: 0.5, yoyo: true, repeat: {int((S["much"] - T(4, 2.55)) / 0.5)}, stagger: {{each: 0.05, from: "random"}}, ease: "sine.inOut"}}, {T(4, 3.6):.3f});')
    A(f'tl.to("#sky .layer > *", {{opacity: 0, duration: 0.3}}, {S["much"]:.3f});')
    o.clip("exc", S["exc"] + 0.1, S["much"], 5, f'<div id="ext" class="c" style="top:262px;padding:8px 20px;border:3px solid {TEAL};border-radius:30px;font:800 28px/1 I;letter-spacing:4px;color:{TEAL}">⚠ EXCEPTION</div>'
           f'<div id="exn" class="c sh" style="top:330px;font:italic 400 150px/1 S;color:#fff"><span id="cnt">0</span> <span style="font-size:90px;color:{TEAL}">stars</span></div>'
           f'<div id="exs" style="right:150px;top:560px;padding:12px 22px;border:5px solid {TEAL};border-radius:14px;color:{TEAL};font:800 34px/1.1 I;transform:rotate(-8deg);background:rgba(8,12,40,.6)">still MANY ⭐<br><span style="font-size:26px">gin nahi sakte, phir bhi</span></div>')
    o.pop("#ext", S["exc"] + 0.15, "y: -10", 0.35)
    o.pop("#exn", T(4, 3.46), "scale: 0.7", 0.4)
    c0, c1 = T(4, 3.5), T(4, 6.0)
    A(f'tl.to({{v: 0}}, {{v: 99999, duration: {c1 - c0:.3f}, ease: "power2.in", onUpdate: function() {{ document.getElementById("cnt").textContent = Math.round(this.targets()[0].v).toLocaleString("en-IN"); }}}}, {c0:.3f});')
    A(f'tl.set("#cnt", {{textContent: "∞"}}, {c1:.3f}); tl.fromTo("#cnt", {{scale: 1.6}}, {{scale: 1, duration: 0.4, ease: "back.out(3)", immediateRender: false}}, {c1:.3f});')
    A(f'tl.fromTo("#exs", {{opacity: 0, scale: 2.2, rotation: -20}}, {{opacity: 1, scale: 1, rotation: -8, duration: 0.3, ease: "power4.in", immediateRender: false}}, {T(4, 10.7):.3f}); tl.set("#exs", {{opacity: 0}}, 0);')
    o.out("#exc .layer > *", S["much"])
    card(o, 2, T(4, 13.98), S["much"], f'How <em style="color:{TEAL}">many</em> stars are there in the sky?')


def much(o):
    A = o.a; S = SEC
    sweep(o, 1, S["much"], AMBER)
    title(o, "u", T(5, 0.45), S["sum"], "Much", AMBER, "measure karte hain", left=460)
    ticks = "".join(f'<div style="position:absolute;left:0;top:{30 + i * 52}px;width:{30 if i % 2 == 0 else 18}px;height:3px;background:rgba(255,255,255,.7)"></div>'
                    f'<div style="position:absolute;left:40px;top:{18 + i * 52}px;font:600 22px/1 I;color:rgba(255,255,255,.85)">{"" if i % 2 else f"{(5 - i // 2) * 100}ml"}</div>' for i in range(8))
    o.clip("bk", T(5, 1.0), S["sum"], 3, f'<div id="bkr" style="left:180px;top:330px;width:230px;height:420px;border:6px solid rgba(255,255,255,.9);border-top:none;border-radius:0 0 40px 40px;overflow:hidden;background:rgba(14,14,18,.35)">'
           f'<div id="liq" style="position:absolute;left:0;right:0;bottom:0;height:62%;background:linear-gradient({AMBER}cc,{AMBER});transform-origin:50% 100%;transform:scaleY(0)"></div>{ticks}</div>')
    o.pop("#bkr", T(5, 1.0), "y: 40", 0.5, "power3.out")
    A(f'tl.to("#liq", {{scaleY: 1, duration: 1.3, ease: "power2.out"}}, {T(6, 3.85):.3f});')
    A(f'tl.to("#liq", {{scaleY: 0.92, duration: 0.6, yoyo: true, repeat: 7, ease: "sine.inOut"}}, {T(6, 5.3):.3f});')
    o.out("#bk .layer > *", S["sum"])
    chips = [("🧂", "salt", 6.34), ("💧", "water", 7.06), ("🍬", "sugar", 7.72), ("⏳", "time", 8.48)]
    o.clip("chp", T(6, 6.2), S["sum"], 4, '<div style="left:470px;top:500px;width:480px;display:flex;flex-wrap:wrap;gap:14px">' +
           "".join(f'<span id="ch{k}" style="padding:14px 22px;border-radius:40px;background:rgba(14,14,18,.72);border:2px solid {AMBER};color:#fff;font:600 36px/1 I">{e} {w}</span>' for k, (e, w, _) in enumerate(chips)) + '</div>')
    for k, (_, _, t) in enumerate(chips): o.pop(f"#ch{k}", T(6, t), "scale: 0.3, y: 20", 0.35)
    o.out("#chp .layer > *", S["sum"])
    ex = [(9.18, 11.34, "sugar", "How <em>much</em> sugar do you need?"), (11.34, 13.83, "salt", "How <em>much</em> salt is in the food?"),
          (13.83, 16.26, "time", "How <em>much</em> time is left?"), (16.26, None, "water", "How <em>much</em> water do you drink?")]
    idx = {w: k for k, (_, w, _) in enumerate(chips)}
    for j, (a, b, w, html) in enumerate(ex):
        ta = T(6, a); tb = T(6, b) if b else S["sum"]
        card(o, 10 + j, ta, tb, html.replace("<em>", f'<em style="color:{AMBER}">'))
        k = idx[w]
        A(f'tl.to("#ch{k}", {{backgroundColor: "{AMBER}", color: "#111", scale: 1.08, duration: 0.2}}, {ta:.3f}); tl.to("#ch{k}", {{backgroundColor: "rgba(14,14,18,.72)", color: "#fff", scale: 1, duration: 0.2}}, {tb - 0.2:.3f});')
    # follow nudge (low, no card during take 5)
    o.clip("nudge", NUDGE[0], NUDGE[1], 8, '<div class="c cta" id="nd" style="top:1440px;font-size:34px;padding:16px 30px;background:#E1306C">🔔 Follow karo · roz ek English trick</div>', z=30)
    o.pop("#nd", NUDGE[0]); o.out("#nd", NUDGE[1], 0.2)


def summary(o):
    A = o.a; S = SEC
    sweep(o, 2, S["sum"], "#ffffff")
    col = lambda w, c, sub, viz, ex, i: (f'<div id="sc{i}" style="flex:1;padding:30px 26px;text-align:center"><div style="font:italic 400 120px/1 S;color:{c}">{w}</div>'
                                         f'<div class="lab" style="color:#fff;margin-top:10px;font-size:22px">{sub}</div><div style="margin:26px 0">{viz}</div>'
                                         f'<div style="font:500 30px/1.4 I;color:rgba(255,255,255,.85)">{ex}</div></div>')
    nums = "".join(f'<span class="nb" style="display:inline-block;width:58px;height:58px;margin:4px;border-radius:14px;border:3px solid {TEAL};color:#fff;font:800 32px/52px I">{i}</span>' for i in (1, 2, 3))
    meas = f'<div style="margin:0 auto;width:150px;height:70px;border:4px solid #fff;border-top:none;border-radius:0 0 18px 18px;position:relative;overflow:hidden"><div id="sl" style="position:absolute;left:0;right:0;bottom:0;height:60%;background:{AMBER};transform-origin:50% 100%;transform:scaleY(0)"></div></div>'
    o.clip("sum", S["sum"] + 0.05, DUR + 0.1, 5, '<div id="sm" class="c glass" style="top:300px;width:900px;display:flex;padding:0">' +
           col("Many", TEAL, "count · gin sakte", nums, "friends · days · stars", 0) + '<div style="width:2px;background:rgba(255,255,255,.18)"></div>' +
           col("Much", AMBER, "measure · naap sakte", meas, "salt · water · sugar · time", 1) + '</div>', z=10)
    o.rise("#sm", S["sum"] + 0.05, 0.6)
    A('tl.set(["#sc0", "#sc1"], {opacity: 0.35}, 0);')
    A(f'tl.to("#sc0", {{opacity: 1, duration: 0.3}}, {T(7, 3.2):.3f}); tl.fromTo("#sc0 .nb", {{scale: 0.3, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.3, stagger: 0.25, ease: "back.out(3)", immediateRender: false}}, {T(7, 4.0):.3f});')
    A(f'tl.to("#sc1", {{opacity: 1, duration: 0.3}}, {T(7, 6.75):.3f}); tl.to("#sl", {{scaleY: 1, duration: 0.9, ease: "power2.out"}}, {T(7, 9.85):.3f});')
    # end: save pill + follow tap, summary stays
    s = CLIP
    o.clip("end", s, DUR + 0.1, 9, '<div class="c cta" id="sv" style="top:1330px;background:#111827">📌 Save karo · Much vs Many</div>'
           '<div class="c cta" id="fb" style="top:1450px;background:#E1306C">👉 Follow karo · roz ek English trick</div>'
           '<div id="hdd" style="left:720px;top:1495px;font:96px/1 sans-serif">👆</div>', z=30)
    o.pop("#sv", s + 0.2); o.pop("#fb", FOLLOW_T)
    A(f'tl.fromTo("#hdd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out", immediateRender: false}}, {TAP_T - 0.55:.3f}); tl.set("#hdd", {{opacity: 0}}, 0);')
    A(f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {TAP_T:.3f});')
    A(f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow", backgroundColor: "#111827"}}, {TAP_T + 0.1:.3f});')
    A(f'tl.to("#hdd", {{opacity: 0, duration: 0.3}}, {TAP_T + 0.5:.3f});')


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    for sub, src in (("fonts", HERE / "fonts"), ("vendor", ROOT / "edits/nikita16/overlay/vendor")):
        if not (od / sub).exists(): shutil.copytree(src, od / sub)
    (od / "hyperframes.json").write_text(json.dumps({"name": "manisha16"}))
    o = O(); intro(o); many(o); much(o); summary(o)
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{chr(10).join(o.els)}
</div></div><script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(o.js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page)


def base(preview):
    W, H = (1080, 1920) if preview else (2160, 3840)
    ins, parts, takes = [], [], list(RANGE)
    for i, tk in enumerate(takes):
        ins += ["-i", str(RAW / f"take_{tk}.mov")]
        pcs = [e for e in E if e["take"] == tk]
        sel = "+".join(f"between(n,{e['na']},{e['nb'] - 1})" for e in pcs)
        t0 = pcs[0]["start"]
        zon = "+".join(f"between(t,{e['start'] - t0:.4f},{e['end'] - t0 - 0.001:.4f})" for e in pcs if e["z"])
        z = ZOOMS[1]
        parts.append(f"[{i}:v]fps={FPS},select='{sel}',setpts=N/{FPS}/TB,scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,split[p{i}][q{i}];"
                     f"[q{i}]crop=iw/{z}:ih/{z}:(iw-iw/{z})*{PIVOT[0]}:(ih-ih/{z})*{PIVOT[1]},scale={W}:{H}:flags=lanczos[z{i}];"
                     f"[p{i}][z{i}]overlay=0:0:enable='{zon or 0}',format=yuv420p[v{i}]")
    fc = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(takes))) + f"concat=n={len(takes)}:v=1:a=0[vv]"
    return ins, fc


def compose(preview):
    ins, fc = base(preview)
    k = len(RANGE); X = COLOR
    # black & white + film grain until she starts explaining, then colour floods back over 0.6 s
    fc += (f";[vv]hue=s='clip((t-{X:.3f})/0.25\\,0\\,1)',"
           f"tpad=stop_mode=clone:stop_duration={TAIL}[her];[{k}:v]format=yuva420p[o];[her][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    W = 1080 if preview else 2160
    out = HERE / "renders" / ("manisha16_preview.mp4" if preview else "manisha16_4k.mp4"); out.parent.mkdir(exist_ok=True)
    crf = sys.argv[sys.argv.index("--crf") + 1] if "--crf" in sys.argv else "17"
    if preview: enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"]
    elif "--hevc" in sys.argv: enc = ["-c:v", "libx265", "-preset", "fast", "-crf", crf, "-tag:v", "hvc1", "-x265-params", "log-level=error"]
    else: enc = ["-c:v", "libx264", "-preset", "medium", "-crf", crf, "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, "starts", START); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
