"""Manisha 20 -- 5 daily phrases (3 takes, 26 Dec): You got this! / That makes sense / What a shame / What's the catch? /
So far so good, each followed by her Hindi meaning; take 1 opens with her intro ("ye 5 phrases aap har din use kar sakte ho"),
take 3 ends with her follow line. User: TWO videos -- a = edited freely (with her intro), b = starts at 0:03 straight on
"You got this" -- in board design G "Tear-off Calendar": a cream desk-calendar page per phrase above her head ("DAILY
PHRASE 01/05", berry header + rings, Fraunces English, Hindi meaning in red, "🗣️ kab bolein" chip); the page tears away
(swings down, falls) to reveal the next; recap page with all 5 during her follow line. Pause-free cut.

  python3 -I build.py prep <a|b> [--preview] ; python3 -I mix.py <a|b> ; hyperframes render overlay_<v> ; python3 -I build.py compose <a|b> [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "manisha20" / "raw"
WORDS = json.load(open(ROOT / "footage" / "manisha20" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.6
ZOOMS, PIVOT = (1.0, 1.06), (0.5, 0.5)
V = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] in ("a", "b") else "a"   # a = her intro first, b = starts on "You got this" (0:03)
RANGE = {1: (0.0 if V == "a" else 3.12, 9.6), 2: (0.0, 7.9), 3: (0.0, 9.9)}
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




BE, CR, INK, RE, GO, PK = "#C2185B", "#FFF8EE", "#1E1B2E", "#D7263D", "#FFC94A", "#E1306C"
# (English, Hindi meaning, when to use, take, English onset, Hindi onset) -- source seconds
P = [("You got this!", "तुम कर लोगे 💪", "जब कोई nervous हो", 1, 3.30, 4.48),
     ("That makes sense", "बात तो सही है 👍", "जब बात समझ आ जाए", 1, 6.40, 7.69),
     ("What a shame", "बड़ी शर्म की बात है 😔", "जब कुछ बुरा हो जाए", 2, 0.10, 1.48),
     ("What's the catch?", "मामला क्या है? 🤨", "जब offer too good लगे", 2, 3.85, 6.05),
     ("So far so good", "अब तक सब सही चल रहा है ✅", "जब कोई पूछे: कैसा चल रहा है?", 3, 0.17, 1.86)]
P = [(en, hi, use, max(0.0, T(tk, et)), T(tk, ht)) for en, hi, use, tk, et, ht in P]
if V == "b": P[0] = (*P[0][:3], 0.0, P[0][4])
INTRO = V == "a"
OUTRO = T(3, 4.20)                    # her "aise hi kuch phrases seekhne ke liye... follow kijiye"
NUDGE = (P[3][3] + 0.2, P[3][3] + 2.5)
FOLLOW_T, TAP_T = OUTRO + 0.2, max(OUTRO + 2.0, CLIP + 0.6)
NOTES = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.02, lu=-21)]
    for k, (en, hi, use, et, ht) in enumerate(P):
        if et > 0.1: fx.append(dict(name="whoosh-short", t=max(0.0, et - 0.12), lu=-22))
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx.append(dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=ht, lu=-17))
    fx += [dict(name="whoosh-short", t=OUTRO - 0.1, lu=-22), dict(name="ping", t=NUDGE[0] + 0.1, lu=-19), dict(name="pop", t=FOLLOW_T, lu=-17),
           dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / f"cues_{V}.json", "w"), indent=1)


CSS = f"""@font-face{{font-family:A;src:url(fonts/anton-latin-400-normal.woff2)}}
@font-face{{font-family:S;src:url(fonts/fraunces.woff2) format("woff2");font-weight:100 900}}
@font-face{{font-family:S;font-weight:100 900;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:transparent}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J}}
.clip{{position:absolute;inset:0}}.p{{position:absolute;inset:0}}.p>*{{position:absolute}}
.pg{{left:160px;top:262px;width:760px;border-radius:26px;background:{CR};box-shadow:0 22px 50px rgba(0,0,0,.35);overflow:hidden;transform-origin:0 0}}
.hd{{height:88px;background:{BE};display:flex;align-items:center;justify-content:space-between;padding:0 34px;color:#fff}}
.hd .l{{font:800 26px/1 J;letter-spacing:3px}} .hd .r{{font:400 40px/1 A}} .hd .r i{{font-style:normal;opacity:.6;font-size:26px}}
.rings{{position:absolute;left:0;right:0;top:78px;display:flex;justify-content:space-around}}
.rings i{{width:22px;height:22px;border-radius:11px;background:#5a1030}}
.bd{{padding:30px 36px 32px;text-align:center}}
.en{{font:800 76px/1.08 S;color:{INK};letter-spacing:-1px;white-space:nowrap}}
.hi{{margin-top:16px;font:800 46px/1.2 J;color:{RE}}}
.use{{margin-top:18px;display:inline-block;padding:8px 18px;border-radius:20px;background:#F3E6D6;font:600 30px/1.2 J;color:#6B5B4B}}
.rc{{display:flex;align-items:center;gap:16px;padding:9px 0;border-bottom:2px dashed #E7D9C6;text-align:left}}
.rc b{{flex:none;width:44px;height:44px;border-radius:22px;background:{BE};color:#fff;font:400 26px/44px A;text-align:center}}
.rc span{{font:800 36px/1.15 S;color:{INK}}} .rc em{{font-style:normal;margin-left:auto;font:800 26px/1.2 J;color:{RE}}}
.btn{{display:inline-block;padding:14px 28px;border-radius:40px;color:#fff;font:800 34px/1 J;box-shadow:0 8px 20px rgba(0,0,0,.3)}}
.cc{{left:0;width:1080px;text-align:center}}
"""


def page(pid, label, right, body):
    return (f'<div class="pg" id="{pid}"><div class="hd"><span class="l">{label}</span><span class="r">{right}</span></div>'
            '<div class="rings">' + '<i></i>' * 6 + f'</div><div class="bd">{body}</div></div>')


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / f"overlay_{V}"; od.mkdir(exist_ok=True)
    if not (od / "fonts").exists(): shutil.copytree(HERE / "fonts", od / "fonts")
    (od / "vendor").mkdir(exist_ok=True); shutil.copy(ROOT / "node_modules/gsap/dist/gsap.min.js", od / "vendor/gsap.min.js")
    (od / "hyperframes.json").write_text(json.dumps({"name": f"manisha20{V}"}))
    pages, js = [], ['tl.set("#nd, #fol, #hand", {opacity: 0}, 0);']
    A = js.append
    # stack: later pages BELOW earlier ones (z-index), so tearing the top page reveals the next
    order = []
    if INTRO:
        order.append(("pi", 0.0, P[0][3], page("pi", "EVERYDAY ENGLISH", "📅",
                      f'<div style="font:900 130px/1 S;color:{BE}">5</div><div style="font:800 64px/1.1 S;color:{INK}">phrases</div>'
                      f'<div class="hi" style="font-size:40px">जो आप हर दिन use कर सकते हो</div>')))
    for k, (en, hi, use, et, ht) in enumerate(P):
        nxt = P[k + 1][3] if k + 1 < len(P) else OUTRO
        order.append((f"p{k}", et, nxt, page(f"p{k}", "DAILY PHRASE", f"{k + 1:02d}<i> / 05</i>",
                      f'<div class="en" id="p{k}e">{en}</div><div class="hi" id="p{k}h">{hi}</div><div class="use" id="p{k}u">🗣️ {use}</div>')))
    recap = "".join(f'<div class="rc"><b>{k + 1}</b><span>{en}</span><em>{hi.rsplit(" ", 1)[0]}</em></div>' for k, (en, hi, *_r) in enumerate(P))
    order.append(("pr", OUTRO, DUR + 1, page("pr", "आज के 5 PHRASES", "✅", f'<div style="margin-top:-6px">{recap}</div>'
                  '<div style="margin-top:16px;font:800 30px/1.2 J;color:#6B5B4B">📌 Save karo · roz practice karo</div>')))
    for z, (pid, t0, t1, html) in enumerate(order):
        pages.append(html.replace(f'id="{pid}"', f'id="{pid}" style="z-index:{100 - z}"', 1))
    for z, (pid, t0, t1, html) in enumerate(order):
        if z == 0:
            pass   # first page is fully on screen from frame 1 (readable hook)
        else:
            A(f'tl.set("#{pid}", {{opacity: 0}}, 0); tl.set("#{pid}", {{opacity: 1}}, {t0 - 0.05:.3f});')
        if t1 < DUR:   # tear off: the page swings down from its top-left corner and drops away
            A(f'tl.to("#{pid}", {{rotation: -9, y: 120, x: -30, opacity: 0, duration: 0.38, ease: "power2.in"}}, {t1 - 0.05:.3f});')
    for k, (en, hi, use, et, ht) in enumerate(P):
        A(f'tl.set("#p{k}h, #p{k}u", {{opacity: 0}}, 0);')
        if et >= 0.05: A(f'tl.set("#p{k}e", {{opacity: 0}}, 0);')   # b: phrase 1 is on screen from frame 1
        if et >= 0.05: A(f'tl.fromTo("#p{k}e", {{opacity: 0, y: 18, scale: 0.92}}, {{opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false}}, {et + 0.02:.3f});')
        A(f'tl.fromTo("#p{k}h", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false}}, {ht:.3f});')
        A(f'tl.fromTo("#p{k}u", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false}}, {ht + 0.45:.3f});')
    if V == "b":
        pages.append(f'<div id="bh" class="cc" style="top:700px;z-index:200"><span class="btn" style="background:{GO};color:{INK};font-size:32px">5 phrases · हर दिन use करो 📌</span></div>')
        A(f'tl.to("#bh", {{opacity: 0, duration: 0.25}}, {P[1][3] - 0.3:.3f});')
    pages.append(f'<div id="nd" class="cc" style="top:1440px"><span class="btn" style="background:{PK};font-size:32px">🔔 Follow karo for daily English</span></div>'
                 f'<div id="fol" class="cc" style="top:1440px"><span id="fb" class="btn" style="background:{PK}">👉 Follow karo · roz ek English trick</span></div>'
                 '<div id="hand" style="left:740px;top:1460px;font-size:76px">👆</div>')
    js += [f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", immediateRender: false}}, {NUDGE[0]:.3f});',
           f'tl.to("#nd", {{opacity: 0, duration: 0.2}}, {NUDGE[1] - 0.2:.3f});',
           f'tl.fromTo("#fol", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {FOLLOW_T:.3f});',
           f'tl.fromTo("#hand", {{opacity: 0, x: 120, y: 120}}, {{opacity: 1, x: 0, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false}}, {TAP_T - 0.5:.3f});',
           f'tl.to("#fb", {{scale: 0.9, duration: 0.08, yoyo: true, repeat: 1}}, {TAP_T:.3f});',
           f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow", backgroundColor: "{INK}"}}, {TAP_T + 0.1:.3f});',
           f'tl.to("#hand", {{opacity: 0, duration: 0.3}}, {TAP_T + 0.5:.3f});']
    page_html = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
<div class="clip" data-start="0" data-duration="{DUR:.3f}" data-track-index="1"><div class="p">
{chr(10).join(pages)}
</div></div></div></div><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page_html)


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
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / f"voice_raw_{V}.wav")], input=x.tobytes(), check=True)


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
    out = HERE / "renders" / (f"manisha20{V}_preview.mp4" if preview else f"manisha20{V}_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{V}_{W}.webm"), "-i", str(HERE / "build" / f"mix_{V}.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, [(p[0], p[3], p[4]) for p in P], "outro", OUTRO); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
