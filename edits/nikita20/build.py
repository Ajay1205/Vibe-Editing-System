"""Nikita 20 -- "Wrong English -> Right English" (4 takes, 14 Dec). Board v3 approved (board_opts/make_rows.py): the
Positive-Words list layout. Every wrong sentence sits on a white pill from frame 1 (hook: "Guess the right English! 👀"),
an arrow, and the right English blurred on the right; as she says the wrong one the pill turns coral, and the right one
pops out of the blur (yellow while current, then white) with a ✅; counter 00 -> 07; her quiz is the last row
("Return back the book" -> ? ? ?) + "Sahi answer comment karo". Pause-free cut (Nikita 18 EDL), alternating 1.00 / 1.08
punch per piece, held last frame for the Follow tap; soft marimba note per answer (rising), click on each wrong line.

  python3 -I build.py prep [--preview] ; python3 -I mix.py n ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita20" / "raw"
WORDS = json.load(open(ROOT / "footage" / "nikita20" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.4
ZOOMS, PIVOT = (1.0, 1.08), (0.5, 0.42)
RANGE = {1: (0.25, 8.55), 2: (0.05, 7.62), 3: (0.08, 8.72), 4: (0.15, 6.85)}
PRE, POST, MERGE = 0.07, 0.14, 0.30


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


# (wrong, right, take, wrong onset, right onset) -- source times
P = [("I didn't went", "I didn't go", 1, 0.33, 2.80), ("She don't know", "She doesn't know", 1, 4.55, 7.16),
     ("I am having two brothers", "I have two brothers", 2, 0.12, 2.45), ("He is more taller", "He is taller", 2, 4.42, 6.36),
     ("Discuss about it", "Discuss it", 3, 0.15, 1.68), ("Return back", "Return", 3, 2.92, 4.40),
     ("One of my friend", "One of my friends", 3, 5.66, 7.16)]
P = [(w, r, T(tk, a), T(tk, b)) for w, r, tk, a, b in P]
WRONG_SAID = [T(1, 1.88), T(1, 6.24)]          # she says "wrong" after the first two
QUIZ_T, QCMT_T = T(4, 0.25), T(4, 5.55)          # "Return back the book" / "... comment mein bataiye"
NUDGE = (T(3, 0.15) + 0.2, T(3, 0.15) + 2.7)
CMT_T, FOLLOW_T, TAP_T = CLIP + 0.1, CLIP + 0.6, CLIP + 1.9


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


NOTES = [523.25, 587.33, 659.25, 698.46, 783.99, 880.0, 987.77]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.05, lu=-19)]
    for k, (w, r, wt, rt) in enumerate(P):
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx.append(dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=rt - 0.02, lu=-15))
        fx.append(dict(name="click-soft", t=wt, lu=-18))
    for t in WRONG_SAID: fx.append(dict(name="error", t=t, lu=-19))
    fx += [dict(name="whoosh", t=QUIZ_T - 0.05, lu=-17), dict(name="pop", t=QUIZ_T + 0.1, lu=-15), dict(name="ping", t=QCMT_T, lu=-16),
           dict(name="ping", t=NUDGE[0] + 0.1, lu=-18), dict(name="pop", t=FOLLOW_T, lu=-16),
           dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / "cues_n.json", "w"), indent=1)


CSS = """@font-face{font-family:Serif;src:url(fonts/fraunces.woff2) format("woff2");font-weight:100 900}
@font-face{font-family:Outfit;src:url(fonts/outfit.woff2) format("woff2");font-weight:100 900}
:root{--plum:#2A1533;--coral:#FF5A5F;--red:#E11D2E;--green:#22C55E}
*{margin:0;padding:0;box-sizing:border-box}html,body{background:transparent}#root{position:relative;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0}
.clip{position:absolute;inset:0}.p{position:absolute;inset:0}.p>*{position:absolute}
.ttl{left:0;top:262px;width:1080px;text-align:center;font:900 58px/1 Serif;color:#fff;letter-spacing:-1px;-webkit-text-stroke:10px var(--plum);paint-order:stroke fill;text-shadow:0 6px 16px rgba(42,21,51,.35)}
.ttl .w{color:#FFB4B8}.ttl .r{color:#B8F5C9}
.cnt{right:120px;top:342px;padding:6px 16px;border-radius:26px;background:var(--green);color:#fff;font:800 26px/1 Outfit;letter-spacing:2px}
.list{left:0;top:400px;width:1080px}
.row{position:relative;height:118px;display:flex;align-items:center;white-space:nowrap}
.wr{width:470px;flex:none;text-align:right;padding-right:18px}
.wr>span{display:inline-block;padding:6px 16px;border-radius:14px;background:#fff;color:var(--plum);font:800 30px/1.2 Outfit;box-shadow:0 6px 16px rgba(42,21,51,.28)}
.wr>span .x{display:inline-block;color:var(--red);margin-left:8px}
.ar{width:46px;flex:none;font:900 42px/1 Outfit;color:#fff;-webkit-text-stroke:8px var(--plum);paint-order:stroke fill}
.en{display:inline-block;padding-left:8px;font:800 54px/1 Serif;color:#fff;-webkit-text-stroke:8px var(--plum);paint-order:stroke fill;text-shadow:0 6px 16px rgba(42,21,51,.35);transform-origin:0 50%}
.en.hid{filter:blur(11px);opacity:.55}
.row.on .wr>span{background:var(--coral);color:#fff}.row.on .wr>span .x{color:#fff}.row.cur .en{color:#FFE14D}
.ok{display:inline-block;font-size:44px;margin-left:10px;opacity:0}
.q .wr>span{background:#FFE14D}.q .en{color:var(--coral);letter-spacing:8px}
.gs{left:0;top:1400px;width:1080px;text-align:center;font:800 40px/1 Outfit;color:#fff;-webkit-text-stroke:8px var(--plum);paint-order:stroke fill}
.pill{left:0;width:1080px;text-align:center}
.pill span{display:inline-block;padding:12px 26px;border-radius:34px;color:#fff;font:800 36px/1 Outfit;box-shadow:0 8px 20px rgba(0,0,0,.3)}
"""
FIT = """for(const r of document.querySelectorAll('.row')){const e=r.querySelector('.en'),k=r.querySelector('.ok');let f=54;
while(k.offsetLeft+k.offsetWidth>1040&&f>30){f-=1;e.style.fontSize=f+'px'}}"""


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    for sub, src in (("fonts", HERE / "fonts"), ("vendor", ROOT / "edits/nikita16/overlay/vendor")):
        if not (od / sub).exists(): shutil.copytree(src, od / sub)
    (od / "hyperframes.json").write_text(json.dumps({"name": "nikita20"}))
    rows = "".join(f'<div class="row" id="r{k}"><span class="wr"><span>{w}<b class="x">✗</b></span></span><span class="ar">→</span>'
                   f'<span class="en hid">{r}</span><span class="ok">✅</span></div>' for k, (w, r, _, _) in enumerate(P))
    rows += '<div class="row q" id="rq"><span class="wr"><span>Return back the book 🧠</span></span><span class="ar">→</span><span class="en">? ? ?</span><span class="ok"></span></div>'
    els = (f'<div id="main" class="clip" data-start="0" data-duration="{DUR:.3f}" data-track-index="1"><div class="p">'
           '<div class="ttl"><span class="w">Wrong</span> → <span class="r">Right</span> English</div><div class="cnt"><b id="cn">00</b> / 07</div>'
           f'<div class="list">{rows}</div><div class="gs" id="gs">Guess the right English! 👀</div>'
           '<div class="pill" id="nd" style="top:1460px"><span style="background:#E1306C;font-size:34px">🔔 Follow karo · roz ek English trick</span></div>'
           '<div class="pill" id="cm" style="top:1388px"><span style="background:var(--coral)">Sahi answer comment karo 👇</span></div>'
           '<div class="pill" id="fol" style="top:1480px"><span id="fb" style="background:#E1306C">👉 Follow karo · roz ek English trick</span></div>'
           '<div id="hand" style="left:700px;top:1500px;font-size:90px">👆</div></div></div>')
    js = ['tl.set("#rq, #nd, #cm, #fol, #hand", {opacity: 0}, 0);',
          'tl.fromTo("#main .row .wr > span", {scale: 1.08}, {scale: 1, duration: 0.4, stagger: 0.03, ease: "power2.out"}, 0);',
          'tl.fromTo("#gs", {scale: 1.12}, {scale: 1, duration: 0.4, ease: "back.out(2)"}, 0);',
          f'tl.to("#gs", {{opacity: 0, duration: 0.25}}, {P[0][3] - 0.15:.3f});']
    for k, (w, r, wt, rt) in enumerate(P):
        R = f"#r{k}"
        js += [f'tl.set("{R}", {{attr: {{class: "row on"}}}}, {wt:.3f});',
               f'tl.fromTo("{R} .wr > span", {{scale: 1.2}}, {{scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false}}, {wt:.3f});',
               f'tl.set("{R}", {{attr: {{class: "row on cur"}}}}, {rt - 0.04:.3f});',
               f'tl.to("{R} .en", {{filter: "blur(0px)", opacity: 1, duration: 0.18}}, {rt - 0.04:.3f});',
               f'tl.fromTo("{R} .en", {{scale: 1.3}}, {{scale: 1, duration: 0.35, ease: "back.out(2.6)", immediateRender: false}}, {rt - 0.04:.3f});',
               f'tl.fromTo("{R} .ok", {{opacity: 0, scale: 0.2, rotation: -30}}, {{opacity: 1, scale: 1, rotation: 0, duration: 0.35, ease: "back.out(3)", immediateRender: false}}, {rt + 0.1:.3f});',
               f'tl.set("#cn", {{textContent: "0{k + 1}"}}, {rt:.3f});',
               f'tl.fromTo("#main .cnt", {{scale: 1.25}}, {{scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false}}, {rt:.3f});']
        nxt = P[k + 1][2] if k + 1 < len(P) else QUIZ_T
        js.append(f'tl.set("{R}", {{attr: {{class: "row"}}}}, {nxt:.3f});')
    for t in WRONG_SAID:
        js.append(f'tl.to("#r{WRONG_SAID.index(t)} .x", {{scale: 1.8, duration: 0.15, yoyo: true, repeat: 1}}, {t:.3f});')
    js += [f'tl.fromTo("#rq", {{opacity: 0, x: -40}}, {{opacity: 1, x: 0, duration: 0.35, ease: "back.out(2)", immediateRender: false}}, {QUIZ_T:.3f});',
           f'tl.to("#rq .en", {{scale: 1.12, duration: 0.45, yoyo: true, repeat: {int((DUR - QUIZ_T) / 0.45)}, ease: "sine.inOut"}}, {QUIZ_T + 0.4:.3f});',
           f'tl.fromTo("#cm", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {QCMT_T:.3f});',
           f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", immediateRender: false}}, {NUDGE[0]:.3f});',
           f'tl.to("#nd", {{opacity: 0, duration: 0.2}}, {NUDGE[1] - 0.2:.3f});',
           f'tl.fromTo("#fol", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {FOLLOW_T:.3f});',
           f'tl.fromTo("#hand", {{opacity: 0, x: 120, y: 120}}, {{opacity: 1, x: 0, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false}}, {TAP_T - 0.5:.3f});',
           f'tl.to("#fb", {{scale: 0.9, duration: 0.08, yoyo: true, repeat: 1}}, {TAP_T:.3f});',
           f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow", backgroundColor: "#2A1533"}}, {TAP_T + 0.1:.3f});',
           f'tl.to("#hand", {{opacity: 0, duration: 0.3}}, {TAP_T + 0.5:.3f});']
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{els}
</div></div><script>{FIT}
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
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
    out = HERE / "renders" / ("nikita20_preview.mp4" if preview else "nikita20_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix_n.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, [(round(a, 2), round(b, 2)) for _, _, a, b in P], QUIZ_T, QCMT_T); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
