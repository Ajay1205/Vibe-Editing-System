"""Nikita 22 -- "had to" (मुझे ___ पड़ा -> I had to + V1; 2 takes, 22 Dec). Board design C "Word Bridge" (user: "C one i feel
is good", "the connectors is a good idea"): Hindi word chips and English word chips on her chest, coloured connector
lines draw from each Hindi word to the English word it becomes (पड़ा -> had to yellow, verb -> V1 blue). Intro: her three
Hindi lines, then "पड़ा = had to" + "important / routine काम"; 4 examples with the English sentence above her head (n/4);
quiz "मुझे मीटिंग कैंसल करनी पड़ी" -> "I ? ? ? cancel the meeting" (user: translate cancel, blank only had to; answer
never shown). Connector paths are baked after measuring the chips in a browser (two-pass overlay). Pause-free cut.

  python3 -I build.py prep [--preview] ; python3 -I mix.py n ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita22" / "raw"
WORDS = json.load(open(ROOT / "footage" / "nikita22" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.6
ZOOMS, PIVOT = (1.0, 1.06), (0.5, 0.4)
RANGE = {1: (0.0, 19.5), 2: (0.0, 19.95)}
PRE, POST, MERGE = 0.07, 0.14, 0.30
NAVY = "#111827"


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




W1, W2, Y1 = "#fff", "#1F5BD8", "#FFD43B"
INK = "#111111"
INTRO = dict(lines=[(1, 0.0, 'मुझे जाना <span class="y">पड़ा</span>'), (1, 1.94, 'मुझे पढ़ना <span class="y">पड़ा</span>'),
                    (1, 3.62, 'मुझे वो काम करना <span class="y">पड़ा</span>')],
             hadto=T(1, 9.42), imp=T(1, 13.54), rout=T(1, 15.66), exs=T(1, 17.12))
INTRO["lines"] = [(T(tk, t), h) for tk, t, h in INTRO["lines"]]
STD = [(0, 0), (3, 1), (2, 2), (1, 3)]
# bridges: (id, hindi chips, english chips, links, hindi time, english time, sentence above head, emoji)
B = [dict(id="g0", hi=[("मुझे", W1), ("___ना", W2), ("पड़ा", Y1)], en=[("I", W1), ("had to", Y1), ("V1", W2)], links=[(0, 0), (2, 1), (1, 2)],
          ht=T(1, 9.42), et=T(1, 9.42) + 0.5, top=None, emo=""),
     dict(id="g1", hi=[("मुझे", W1), ("स्कूल", W1), ("जाना", W2), ("पड़ा", Y1)], en=[("I", W1), ("had to", Y1), ("go", W2), ("to school", W1)], links=STD,
          ht=T(2, 0.13), et=T(2, 1.92), top="I had to go to school.", emo="🏫"),
     dict(id="g2", hi=[("मुझे", W1), ("खाना", W1), ("बनाना", W2), ("पड़ा", Y1)], en=[("I", W1), ("had to", Y1), ("cook", W2), ("food", W1)], links=STD,
          ht=T(2, 3.71), et=T(2, 5.54), top="I had to cook food.", emo="🍳"),
     dict(id="g3", hi=[("मुझे", W1), ("जल्दी", W1), ("उठना", W2), ("पड़ा", Y1)], en=[("I", W1), ("had to", Y1), ("wake up", W2), ("early", W1)], links=STD,
          ht=T(2, 7.33), et=T(2, 9.18), top="I had to wake up early.", emo="⏰"),
     dict(id="g4", hi=[("मुझे", W1), ("होमवर्क", W1), ("करना", W2), ("पड़ा", Y1)], en=[("I", W1), ("had to", Y1), ("do", W2), ("the homework", W1)], links=STD,
          ht=T(2, 11.40), et=T(2, 13.04), top="I had to do the homework.", emo="📚"),
     dict(id="g5", hi=[("मुझे", W1), ("मीटिंग", W1), ("कैंसल करनी", W2), ("पड़ी", Y1)], en=[("I", W1), ("? ? ?", Y1), ("cancel", W2), ("the meeting", W1)], links=STD,
          ht=T(2, 17.87), et=T(2, 18.9), top=None, emo="")]
for k, b in enumerate(B): b["end"] = B[k + 1]["ht"] if k + 1 < len(B) else CLIP + 0.1
QUIZ_T = T(2, 14.92)
B[0]["end"] = B[1]["ht"] - 0.05
B[4]["end"] = QUIZ_T
B[5]["end"] = None   # quiz stays to the very end (set after DUR is known)
NUDGE = (B[3]["et"] + 0.1, B[3]["et"] + 2.4)
CMT_T, FOLLOW_T, TAP_T = CLIP + 0.1, CLIP + 0.8, CLIP + 2.0
B[5]["end"] = DUR + 0.1
NOTES = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.02, lu=-20)]
    for t, _ in INTRO["lines"][1:]: fx.append(dict(name="pop", t=t, lu=-20))
    fx += [dict(name="chime", t=INTRO["hadto"], lu=-17), dict(name="pop", t=INTRO["imp"], lu=-19), dict(name="pop", t=INTRO["rout"], lu=-19),
           dict(name="whoosh-short", t=INTRO["exs"], lu=-21)]
    for k, b in enumerate(B[1:5]):
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx += [dict(name="click-soft", t=b["ht"], lu=-20), dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=b["et"] - 0.02, lu=-16)]
    fx += [dict(name="ping", t=QUIZ_T, lu=-17), dict(name="pop", t=B[5]["ht"], lu=-18), dict(name="pop", t=B[5]["et"], lu=-17),
           dict(name="ping", t=NUDGE[0] + 0.1, lu=-18), dict(name="pop", t=CMT_T + 0.05, lu=-16), dict(name="pop", t=FOLLOW_T, lu=-17),
           dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / "cues_n.json", "w"), indent=1)


CSS = f"""@font-face{{font-family:J;font-weight:800;src:url(fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:transparent}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J}}
.clip{{position:absolute;inset:0}}.p{{position:absolute;inset:0}}.p>*{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 20px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.4)}}
.y{{background:{Y1};color:{INK};border-radius:12px;padding:0 10px;text-shadow:none}}
.row{{white-space:nowrap}}
.chip{{display:inline-block;margin:0 8px;padding:10px 20px;border-radius:18px;font:800 46px/1.15 J;box-shadow:0 8px 20px rgba(0,0,0,.25)}}
.pill{{display:inline-block;padding:10px 24px;border-radius:30px;background:#fff;color:{INK};font:800 44px/1.2 J;box-shadow:0 8px 20px rgba(0,0,0,.25)}}
.btn{{display:inline-block;padding:12px 26px;border-radius:34px;color:#fff;font:800 34px/1 J;box-shadow:0 8px 20px rgba(0,0,0,.3)}}
"""
HI_TOP, SV_TOP, SV_H, EN_TOP = 1060, 1132, 176, 1308


def chip(t, c, i):
    return f'<span id="{i}" class="chip" style="background:{c};color:{INK if c != W2 else "#fff"}">{t}</span>'


def bridge_html(b, paths=None):
    g = b["id"]
    hi = "".join(chip(t, c, f"{g}h{i}") for i, (t, c) in enumerate(b["hi"]))
    en = "".join(chip(t, c, f"{g}e{i}") for i, (t, c) in enumerate(b["en"]))
    svg = ""
    if paths:
        for k, (d, col) in enumerate(paths):
            for j, (c, w) in enumerate((("#fff", 13), (col, 7))):
                svg += (f'<path class="{g}p{k}" d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" '
                        'pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>')
    return (f'<div id="{g}H" class="c row" style="top:{HI_TOP}px">{hi}</div>'
            f'<svg id="{g}S" style="left:0;top:{SV_TOP}px" width="1080" height="{SV_H}">{svg}</svg>'
            f'<div id="{g}E" class="c row" style="top:{EN_TOP}px">{en}</div>')


def measure(od):
    """Chip centres in stage px (fonts loaded), for the connector paths."""
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});"
          f"await p.goto('file://{od}/measure.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);"
          "const r=await p.evaluate(()=>{const o={};for(const e of document.querySelectorAll('.chip')){const q=e.getBoundingClientRect();o[e.id]=[q.left+q.width/2,q.width];}return o;});"
          "console.log(JSON.stringify(r));await b.close();})();")
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout
    return json.loads(out.strip().splitlines()[-1])


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    if not (od / "fonts").exists(): shutil.copytree(HERE / "fonts", od / "fonts")
    (od / "vendor").mkdir(exist_ok=True); shutil.copy(ROOT / "node_modules/gsap/dist/gsap.min.js", od / "vendor/gsap.min.js")
    (od / "hyperframes.json").write_text(json.dumps({"name": "nikita22"}))
    # pass 1: measure chip positions
    (od / "measure.html").write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div id="stage">'
                                     + "".join(f'<div class="p">{bridge_html(b)}</div>' for b in B) + '</div></body></html>')
    pos = measure(od)
    els = []
    js = ['tl.set("#nd, #cm, #fol, #hand", {opacity: 0}, 0);']
    A = js.append
    # intro: hook title + her three Hindi lines
    i0 = INTRO
    els.append(f'<div class="clip" data-start="0" data-duration="{B[1]["ht"]:.3f}" data-track-index="2"><div class="p">'
               '<div id="t0" class="c sh" style="top:270px;font:800 62px/1.2 J;color:#fff">‘करना <span class="y">पड़ा</span>’ English में? 🤔</div>'
               f'<div id="t1" class="c sh" style="top:270px;font:800 92px/1.1 J;color:#fff"><span class="y">पड़ा</span> = <span class="y">had to</span></div>'
               '<div class="c" style="top:410px;display:flex;gap:16px"><span id="t2" class="pill" style="font-size:36px">✅ important काम</span>'
               '<span id="t3" class="pill" style="font-size:36px">🔁 routine काम</span></div>'
               '<div id="t4" class="c sh" style="top:500px;font:800 40px/1 J;color:#fff">चलिए examples देखते हैं 👇</div>'
               + "".join(f'<div id="l{k}" class="c" style="top:{1080 + k * 100}px"><span class="pill">{h}</span></div>' for k, (_, h) in enumerate(i0["lines"]))
               + '</div></div>')
    A(f'tl.fromTo("#t0", {{opacity: 0, scale: 1.1}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)"}}, 0);')
    A(f'tl.to("#t0", {{opacity: 0, duration: 0.2}}, {i0["hadto"] - 0.2:.3f});')
    A(f'tl.set("#t1, #t2, #t3, #t4", {{opacity: 0}}, 0);')
    A(f'tl.fromTo("#t1", {{opacity: 0, scale: 0.5}}, {{opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2.2)", immediateRender: false}}, {i0["hadto"]:.3f});')
    for sel, t in (("#t2", i0["imp"]), ("#t3", i0["rout"]), ("#t4", i0["exs"])):
        A(f'tl.fromTo("{sel}", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.35, ease: "back.out(2)", immediateRender: false}}, {t:.3f});')
    for k, (t, _) in enumerate(i0["lines"]):
        A(f'tl.fromTo("#l{k}", {{opacity: 0, x: -60}}, {{opacity: 1, x: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false}}, {t:.3f});')
        if t > 0: A(f'tl.set("#l{k}", {{opacity: 0}}, 0);')
    A(f'tl.to("#l0, #l1, #l2", {{opacity: 0, y: -20, duration: 0.25}}, {i0["hadto"] - 0.25:.3f});')
    A(f'tl.to("#t1, #t2, #t3, #t4", {{opacity: 0, duration: 0.25}}, {B[1]["ht"] - 0.25:.3f});')
    # bridges
    for n, b in enumerate(B):
        g = b["id"]; paths = []
        for hi_i, en_i in b["links"]:
            x1, _ = pos[f"{g}h{hi_i}"]; x2, _ = pos[f"{g}e{en_i}"]
            col = b["en"][en_i][1]; col = "#9CA3AF" if col == W1 else col
            paths.append((f"M{x1:.1f} 8 C {x1:.1f} 92, {x2:.1f} 84, {x2:.1f} {SV_H - 8}", col))
        top = ""
        if b["top"]:
            top = (f'<div class="c" style="right:auto;left:auto;top:268px;width:1080px"><div style="position:absolute;right:120px;top:0;padding:8px 16px;'
                   f'border-radius:20px;background:#fff;font:800 26px/1 J;color:{INK}">{n} / 4</div></div>'
                   f'<div id="{g}T" class="c sh" style="top:330px;font:800 64px/1.2 J;color:#fff">{b["top"]} {b["emo"]}</div>')
        if b["id"] == "g5":
            top = (f'<div id="{g}Q" class="c" style="top:280px"><span class="btn" style="background:{Y1};color:{INK}">🧠 YOUR TURN</span></div>'
                   f'<div id="{g}C" class="c" style="top:370px"><span class="btn" style="background:#E1306C">Answer comment karo 👇</span></div>')
        start = QUIZ_T if b["id"] == "g5" else b["ht"]
        els.append(f'<div class="clip" data-start="{start:.3f}" data-duration="{b["end"] - start:.3f}" data-track-index="3"><div class="p">{top}{bridge_html(b, paths)}</div></div>')
        A(f'tl.set("#{g}H .chip, #{g}E .chip", {{opacity: 0}}, 0);')
        A(f'tl.fromTo("#{g}H .chip", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: 0.3, stagger: 0.07, ease: "back.out(2)", immediateRender: false}}, {b["ht"]:.3f});')
        A(f'tl.fromTo("#{g}E .chip", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.3, stagger: 0.07, ease: "back.out(2)", immediateRender: false}}, {b["et"]:.3f});')
        for k in range(len(paths)):
            A(f'tl.to(".{g}p{k}", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.45, ease: "power2.inOut"}}, {b["et"] + 0.1 + k * 0.08:.3f});')
        if b["top"]:
            A(f'tl.set("#{g}T", {{opacity: 0}}, 0); tl.fromTo("#{g}T", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.35, ease: "power2.out", immediateRender: false}}, {b["et"]:.3f});')
        if b["id"] == "g5":
            A(f'tl.fromTo("#{g}Q, #{g}C", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, stagger: 0.15, ease: "back.out(2.2)", immediateRender: false}}, {QUIZ_T:.3f});')
            A(f'tl.set("#{g}Q, #{g}C", {{opacity: 0}}, 0);')
            A(f'tl.to("#{g}e1", {{scale: 1.12, duration: 0.45, yoyo: true, repeat: {int((DUR - b["et"]) / 0.45)}, ease: "sine.inOut"}}, {b["et"] + 0.6:.3f});')
        elif n:
            A(f'tl.to("#{g}H, #{g}E, #{g}S, #{g}T", {{opacity: 0, duration: 0.2}}, {b["end"] - 0.2:.3f});')
        else:
            A(f'tl.to("#{g}H, #{g}E, #{g}S", {{opacity: 0, duration: 0.25}}, {b["end"] - 0.25:.3f});')
    # follow nudge, comment, follow tap
    els.append(f'<div class="clip" data-start="0" data-duration="{DUR:.3f}" data-track-index="5"><div class="p">'
               '<div id="nd" class="c" style="top:1440px"><span class="btn" style="background:#E1306C;font-size:32px">🔔 Follow karo for daily English</span></div>'
               '<div id="fol" class="c" style="top:1440px"><span id="fb" class="btn" style="background:#E1306C;font-size:32px">👉 Follow karo · roz ek English trick</span></div>'
               '<div id="hand" style="left:740px;top:1460px;font-size:76px">👆</div></div></div>')
    js += [f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", immediateRender: false}}, {NUDGE[0]:.3f});',
           f'tl.to("#nd", {{opacity: 0, duration: 0.2}}, {NUDGE[1] - 0.2:.3f});',
           f'tl.fromTo("#fol", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {FOLLOW_T:.3f});',
           f'tl.fromTo("#hand", {{opacity: 0, x: 120, y: 120}}, {{opacity: 1, x: 0, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false}}, {TAP_T - 0.5:.3f});',
           f'tl.to("#fb", {{scale: 0.9, duration: 0.08, yoyo: true, repeat: 1}}, {TAP_T:.3f});',
           f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow", backgroundColor: "{INK}"}}, {TAP_T + 0.1:.3f});',
           f'tl.to("#hand", {{opacity: 0, duration: 0.3}}, {TAP_T + 0.5:.3f});']
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{chr(10).join(els)}
</div></div><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page)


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
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw_n.wav")], input=x.tobytes(), check=True)


NOTES = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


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
        parts.append(f"[{i}:v]fps={FPS},select='{sel}',setpts=N/{FPS}/TB,setsar=1,format=yuv420p,split[p{i}][q{i}];"
                     f"[p{i}]scale={W}:{H}:flags=lanczos[s{i}];"
                     f"[q{i}]crop=iw/{z}:ih/{z}:(iw-iw/{z})*{PIVOT[0]}:(ih-ih/{z})*{PIVOT[1]},scale={W}:{H}:flags=lanczos[z{i}];"
                     f"[s{i}][z{i}]overlay=0:0:enable='{zon or 0}',format=yuv420p[v{i}]")
    fc = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(takes))) + f"concat=n={len(takes)}:v=1:a=0[vv]"
    return ins, fc


def compose(preview):
    ins, fc = base(preview)
    k = len(RANGE)
    fc += f";[vv]tpad=stop_mode=clone:stop_duration={TAIL}[her];[{k}:v]format=yuva420p[o];[her][o]overlay=0:0:format=yuv420,format=yuv420p[v]"
    W = 1080 if preview else 2160
    out = HERE / "renders" / ("nikita22_preview.mp4" if preview else "nikita22_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix_n.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, [(b["id"], b["ht"], b["et"]) for b in B]); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
