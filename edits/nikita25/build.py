"""Nikita 25 -- POINT: 1 word, 3 meanings (word series part 2 after LEVEL; 5 takes, 31 Dec). Board S3 "Meaning tabs"
picked: three tabs across the top (💬 सही बात · 🎯 मुद्दा · 📍 जगह) light one by one, big Anton "POINT = <meaning>" + dark Hindi
pill above her head, her English sentence on a white card at chest with "point" on sky blue; hook "POINT" + intro pills;
CTA "NEXT WORD? 🤔 / अगला word comment करो". Pause-free cut, alternating 1.00/1.06, no grade. Follow nudge + tap.

  python3 -I build.py prep [--preview] ; python3 -I mix.py n ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita25" / "raw"
WORDS = json.load(open(ROOT / "footage" / "nikita25" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.6
ZOOMS, PIVOT = (1.0, 1.06), (0.5, 0.4)
RANGE = {1: (0.0, 14.1), 2: (0.0, 13.45), 3: (0.0, 6.2), 4: (0.0, 4.75), 5: (0.0, 5.45)}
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








SKY, INK, PK = "#5BC0FF", "#111111", "#E1306C"
LBL = [("💬", "सही बात"), ("🎯", "मुद्दा"), ("📍", "जगह")]
PILLS = [(0.0, "1 word · 3 meanings 🤯"), (T(1, 6.19), "Spelling same · Pronunciation same"),
         (T(1, 11.02), "Meaning? Sentence पर depend 👀"), (T(2, 0.31), "चलिए 3 meanings देखते हैं 👇")]
# per meaning: tab/headline at "First/Second/Third", English card at her sentence, Hindi meaning(s)
MEAN = [dict(tab=T(2, 4.70), en=T(2, 5.58), sent="You have a <b>point</b>.", hi=[(T(2, 7.53), "आपकी बात में दम है"), (T(2, 11.88), "आपकी बात सही है ✓")]),
        dict(tab=T(3, 0.76), en=T(3, 1.55), sent="Let's get straight to the <b>point</b>.", hi=[(T(3, 4.19), "मुद्दे की बात")]),
        dict(tab=T(4, 0.21), en=T(4, 0.87), sent="Let's meet at this <b>point</b>.", hi=[(T(4, 3.22), "जगह (place)")])]
CTA_T = T(5, 0.07)
NUDGE = (MEAN[2]["tab"] + 0.1, MEAN[2]["tab"] + 2.4)
FOLLOW_T, TAP_T = CLIP + 0.3, CLIP + 1.6
NOTES = [587.33, 659.25, 783.99, 880.0]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.02, lu=-20), dict(name="pop", t=PILLS[1][0], lu=-20), dict(name="pop", t=PILLS[2][0], lu=-20)]
    for k, m in enumerate(MEAN):
        fx += [dict(name="whoosh-short", t=max(0, m["tab"] - 0.1), lu=-21), dict(name="pop", t=m["en"], lu=-18)]
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx.append(dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=m["hi"][0][0], lu=-16))
    fx += [dict(name="whoosh-short", t=CTA_T - 0.1, lu=-21), dict(name="ping", t=NUDGE[0] + 0.1, lu=-19),
           dict(name="pop", t=FOLLOW_T, lu=-17), dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / "cues_n.json", "w"), indent=1)


CSS = f"""@font-face{{font-family:A;src:url(fonts/anton-latin-400-normal.woff2)}}
@font-face{{font-family:A;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:transparent}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J}}
.clip{{position:absolute;inset:0}}.p{{position:absolute;inset:0}}.p>*{{position:absolute}}
.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center;white-space:nowrap}}
.an{{font-family:A;color:#fff;text-transform:uppercase;-webkit-text-stroke:12px {INK};paint-order:stroke fill;letter-spacing:1px}}
.tab{{width:270px;padding:14px 0;border-radius:22px;text-align:center;font:800 34px/1 J;background:rgba(255,255,255,.92);color:{INK};opacity:.55;box-shadow:0 8px 20px rgba(0,0,0,.25)}}
.tab.on{{background:{SKY};opacity:1}}.tab.done{{opacity:.92}}
.dk{{display:inline-block;padding:12px 26px;border-radius:20px;background:rgba(17,17,17,.86);color:#fff;font:800 40px/1.25 J}}
.card{{background:#fff;border-radius:28px;box-shadow:0 18px 44px rgba(0,0,0,.3);padding:28px 34px;font:800 60px/1.25 J;color:{INK};white-space:normal;max-width:900px}}
.card b{{background:{SKY};border-radius:12px;padding:0 12px}}
.btn{{display:inline-block;padding:14px 28px;border-radius:40px;color:#fff;font:800 34px/1 J;box-shadow:0 8px 20px rgba(0,0,0,.3)}}
"""


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    if not (od / "fonts").exists(): shutil.copytree(HERE / "fonts", od / "fonts")
    (od / "vendor").mkdir(exist_ok=True); shutil.copy(ROOT / "node_modules/gsap/dist/gsap.min.js", od / "vendor/gsap.min.js")
    (od / "hyperframes.json").write_text(json.dumps({"name": "nikita25"}))
    h, js = [], ['tl.set("#nd, #fol, #hand", {opacity: 0}, 0);']
    A = js.append
    tabs = "".join(f'<div id="t{k}" class="tab">{e} {l}</div>' for k, (e, l) in enumerate(LBL))
    h.append(f'<div class="c" style="top:262px;display:flex;gap:18px">{tabs}</div>')
    # hook headline + pills (take 1-2 intro)
    h.append('<div id="hw" class="c an" style="top:350px;font-size:150px;line-height:1">POINT</div>')
    end_intro = MEAN[0]["tab"]
    A(f'tl.fromTo("#hw", {{scale: 1.12}}, {{scale: 1, duration: 0.5, ease: "back.out(2)"}}, 0); tl.to("#hw", {{opacity: 0, duration: 0.2}}, {end_intro - 0.2:.3f});')
    pass   # tabs on screen from frame 1
    for i, (t, txt) in enumerate(PILLS):
        h.append(f'<div id="pl{i}" class="c" style="top:530px"><span class="dk">{txt}</span></div>')
        nxt = PILLS[i + 1][0] if i + 1 < len(PILLS) else end_intro
        if t > 0: A(f'tl.set("#pl{i}", {{opacity: 0}}, 0); tl.fromTo("#pl{i}", {{opacity: 0, y: 12}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false}}, {t:.3f});')
        A(f'tl.to("#pl{i}", {{opacity: 0, duration: 0.15}}, {nxt - 0.15:.3f});')
    # meanings
    for k, m in enumerate(MEAN):
        e, l = LBL[k]
        nxt = MEAN[k + 1]["tab"] if k + 1 < len(MEAN) else CTA_T
        h.append(f'<div id="m{k}" class="c an" style="top:350px;font-size:110px;line-height:1">POINT = <span style="color:{SKY}">{l}</span></div>')
        h.append(f'<div id="cd{k}" class="c card" style="top:1170px">{m["sent"]}</div>')
        A(f'tl.set("#m{k}, #cd{k}", {{opacity: 0}}, 0);')
        A(f'tl.set("#t{k}", {{attr: {{class: "tab on"}}, opacity: 1}}, {m["tab"]:.3f}); tl.fromTo("#t{k}", {{scale: 1.15}}, {{scale: 1, duration: 0.35, ease: "back.out(3)", immediateRender: false}}, {m["tab"]:.3f});')
        if k: A(f'tl.set("#t{k - 1}", {{attr: {{class: "tab done"}}}}, {m["tab"]:.3f});')
        A(f'tl.fromTo("#m{k}", {{opacity: 0, scale: 0.7}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.2)", immediateRender: false}}, {m["tab"]:.3f});')
        A(f'tl.fromTo("#cd{k}", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false}}, {m["en"]:.3f});')
        A(f'tl.to("#m{k}, #cd{k}", {{opacity: 0, duration: 0.18}}, {nxt - 0.18:.3f});')
        for j, (t, txt) in enumerate(m["hi"]):
            h.append(f'<div id="h{k}_{j}" class="c" style="top:500px"><span class="dk">{txt}</span></div>')
            tn = m["hi"][j + 1][0] if j + 1 < len(m["hi"]) else nxt
            A(f'tl.set("#h{k}_{j}", {{opacity: 0}}, 0); tl.fromTo("#h{k}_{j}", {{opacity: 0, y: 12}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false}}, {t:.3f});')
            A(f'tl.to("#h{k}_{j}", {{opacity: 0, duration: 0.15}}, {tn - 0.15:.3f});')
    # CTA: next word?
    h.append('<div id="cta" class="c an" style="top:350px;font-size:110px;line-height:1">NEXT WORD? 🤔</div>'
             '<div id="cta2" class="c card" style="top:1170px">अगला word <b>comment</b> करो 👇</div>')
    A(f'tl.set("#cta, #cta2", {{opacity: 0}}, 0); tl.set("#t2", {{attr: {{class: "tab done"}}}}, {CTA_T:.3f});')
    A(f'tl.fromTo("#cta", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {CTA_T:.3f});')
    A(f'tl.fromTo("#cta2", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false}}, {CTA_T + 0.3:.3f});')
    # follow nudge + tap
    h.append(f'<div id="nd" class="c" style="top:1430px"><span class="btn" style="background:{PK};font-size:32px">🔔 Follow karo for daily English</span></div>'
             f'<div id="fol" class="c" style="top:1430px"><span id="fb" class="btn" style="background:{PK}">👉 Follow karo · roz ek English trick</span></div>'
             '<div id="hand" style="left:760px;top:1450px;font-size:76px">👆</div>')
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
<div class="clip" data-start="0" data-duration="{DUR:.3f}" data-track-index="1"><div class="p">
{chr(10).join(h)}
</div></div></div></div><script>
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
    out = HERE / "renders" / ("nikita25_preview.mp4" if preview else "nikita25_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix_n.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, [(m["tab"], m["en"]) for m in MEAN], CTA_T); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
