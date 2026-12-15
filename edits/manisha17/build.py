"""Manisha 17 -- "Har Generation ka naam" (3 takes, 15 Dec). Nikita 7 / 20 list layout over her, styled after the user's
reference reel: every birth-year range on a white pill from frame 1 (the hook: "Aap kaunsi generation ho? 🤔"), arrow,
the generation's name blurred on the right; as she says it the name pops out of the blur in ITS OWN colour (reference:
one bright colour per generation) with a navy outline so it reads on her wall and pink top; counter 00 -> 11.
Take 1's flub ("yaad main bhool gayi...", 5.6-7.3 s) is cut. End: "Aap kaunsi generation ho? Comment karo" + follow tap.
Year ranges = the reference (Pew up to Gen Z, then the common 15-year projection for Alpha..Delta).

  python3 -I build.py prep [--preview] ; python3 -I mix.py n ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "manisha17" / "raw"
WORDS = json.load(open(ROOT / "footage" / "manisha17" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.6
ZOOMS, PIVOT = (1.0, 1.06), (0.5, 0.5)
RANGE = {1: (0.2, 5.2), 2: (0.0, 7.62), 3: (0.0, 3.7)}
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


# (years, name, colour, take, onset)
G = [("1883–1900", "Lost Generation", "#FFB020", 1, 0.36), ("1901–1927", "Greatest Generation", "#FFE14D", 1, 2.0),
     ("1928–1945", "Silent Generation", "#FF4D4D", 1, 3.87), ("1946–1964", "Baby Boomers", "#7CFC6A", 2, 0.09),
     ("1965–1980", "Gen X", "#FFB3C7", 2, 1.5), ("1981–1996", "Millennials", "#38BDF8", 2, 2.4),
     ("1997–2012", "Gen Z", "#FF5CE1", 2, 3.3), ("2013–2024", "Gen Alpha", "#4ADE80", 2, 4.62),
     ("2025–2039", "Gen Beta", "#3BA9FF", 2, 6.24), ("2040–2054", "Gen Gamma", "#FF4FA3", 3, 0.0),
     ("2055–2069", "Gen Delta", "#FFE14D", 3, 2.49)]
G = [(y, n, c, max(0.05, T(tk, s))) for y, n, c, tk, s in G]
NUDGE = (G[6][3] + 0.3, G[6][3] + 2.6)
CMT_T, FOLLOW_T, TAP_T = CLIP + 0.1, CLIP + 0.8, CLIP + 2.0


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


NOTES = [392.0, 440.0, 493.88, 523.25, 587.33, 659.25, 698.46, 783.99, 880.0, 987.77, 1046.5]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.02, lu=-20)]
    for k, (_, _, _, t) in enumerate(G):
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx.append(dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=max(0.0, t - 0.02), lu=-16))
    fx += [dict(name="ping", t=NUDGE[0] + 0.1, lu=-18), dict(name="pop", t=CMT_T + 0.05, lu=-16), dict(name="pop", t=FOLLOW_T, lu=-17),
           dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / "cues_n.json", "w"), indent=1)


CSS = f"""@font-face{{font-family:Serif;src:url(fonts/fraunces.woff2) format("woff2");font-weight:100 900}}
@font-face{{font-family:Outfit;src:url(fonts/outfit.woff2) format("woff2");font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:transparent}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0}}
.clip{{position:absolute;inset:0}}.p{{position:absolute;inset:0}}.p>*{{position:absolute}}
.ttl{{left:0;top:262px;width:1080px;text-align:center;font:900 58px/1 Serif;color:#fff;letter-spacing:-1px;-webkit-text-stroke:10px {NAVY};paint-order:stroke fill;text-shadow:0 6px 16px rgba(17,24,39,.35)}}
.ttl b{{color:#FFE14D}}
.cnt{{right:120px;top:338px;padding:6px 16px;border-radius:26px;background:{NAVY};color:#fff;font:800 26px/1 Outfit;letter-spacing:2px}}
.sub{{left:120px;top:338px;padding:6px 16px;border-radius:26px;background:#fff;color:{NAVY};font:800 26px/1 Outfit}}
.list{{left:0;top:392px;width:1080px}}
.row{{position:relative;height:98px;display:flex;align-items:center;white-space:nowrap}}
.yr{{width:390px;flex:none;text-align:right;padding-right:16px}}
.yr>span{{display:inline-block;padding:6px 18px;border-radius:12px;background:#fff;color:{NAVY};font:900 44px/1.12 Serif;box-shadow:0 6px 16px rgba(17,24,39,.28);transform-origin:100% 50%}}
.ar{{width:44px;flex:none;font:900 40px/1 Outfit;color:#fff;-webkit-text-stroke:8px {NAVY};paint-order:stroke fill}}
.en{{display:inline-block;padding-left:8px;font:900 64px/1 Serif;letter-spacing:-.5px;-webkit-text-stroke:10px {NAVY};paint-order:stroke fill;text-shadow:0 6px 16px rgba(17,24,39,.35);transform-origin:0 50%}}
.en.hid{{filter:blur(11px);opacity:.5}}
.row.on .yr>span{{background:#FFE14D}}
.pill{{left:0;width:1080px;text-align:center}}
.pill span{{display:inline-block;padding:12px 26px;border-radius:34px;color:#fff;font:800 36px/1 Outfit;box-shadow:0 8px 20px rgba(0,0,0,.3)}}
"""
FIT = """for(const r of document.querySelectorAll('.row')){const e=r.querySelector('.en');let f=64;
while(e.offsetLeft+e.offsetWidth>1040&&f>38){f-=1;e.style.fontSize=f+'px'}}"""


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    for sub, src in (("fonts", HERE / "fonts"), ("vendor", ROOT / "edits/nikita16/overlay/vendor")):
        if not (od / sub).exists(): shutil.copytree(src, od / sub)
    (od / "hyperframes.json").write_text(json.dumps({"name": "manisha17"}))
    rows = "".join(f'<div class="row" id="r{k}"><span class="yr"><span>{y}</span></span><span class="ar">→</span>'
                   f'<span class="en hid" style="color:{c}">{n}</span></div>' for k, (y, n, c, _) in enumerate(G))
    els = (f'<div id="main" class="clip" data-start="0" data-duration="{DUR:.3f}" data-track-index="1"><div class="p">'
           '<div class="ttl">Har <b>Generation</b> ka naam</div><div class="sub" id="sb">Aap kaunsi ho? 🤔</div><div class="cnt"><b id="cnA">0</b><b id="cn0">0</b> / 11</div>'
           f'<div class="list">{rows}</div>'
           '<div class="pill" id="nd" style="top:1482px"><span style="background:#E1306C;font-size:32px">🔔 Follow karo · roz ek English trick</span></div>'
           f'<div class="pill" id="cm" style="top:1478px"><span style="background:{NAVY}">Aap kaunsi generation ho? Comment karo 👇</span></div>'
           '<div class="pill" id="fol" style="top:1548px"><span id="fb" style="background:#E1306C;font-size:30px;padding:10px 24px">👉 Follow karo · roz ek English trick</span></div>'
           '<div id="hand" style="left:700px;top:1545px;font-size:72px">👆</div></div></div>')
    js = ['tl.set("#nd, #cm, #fol, #hand", {opacity: 0}, 0);',
          'tl.fromTo("#main .row .yr > span", {scale: 1.08}, {scale: 1, duration: 0.4, stagger: 0.02, ease: "power2.out"}, 0);']
    for k, (y, n, c, t) in enumerate(G):
        R = f"#r{k}"; nxt = G[k + 1][3] if k + 1 < len(G) else CLIP
        js += [f'tl.set("{R}", {{attr: {{class: "row on"}}}}, {max(0.0, t - 0.08):.3f});',
               f'tl.fromTo("{R} .yr > span", {{scale: 1.15}}, {{scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false}}, {max(0.0, t - 0.08):.3f});',
               f'tl.to("{R} .en", {{filter: "blur(0px)", opacity: 1, duration: 0.16}}, {t:.3f});',
               f'tl.fromTo("{R} .en", {{scale: 1.3}}, {{scale: 1, duration: 0.35, ease: "back.out(2.6)", immediateRender: false}}, {t:.3f});',
               f'tl.set("#cn0", {{textContent: "{(k + 1) % 10}"}}, {t:.3f});',
               f'tl.fromTo("#main .cnt", {{scale: 1.25}}, {{scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false}}, {t:.3f});',
               f'tl.set("{R}", {{attr: {{class: "row"}}}}, {nxt - 0.08:.3f});']
        if k == 9: js.append(f'tl.set("#cnA", {{textContent: "1"}}, {t:.3f});')
    js += [f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", immediateRender: false}}, {NUDGE[0]:.3f});',
           f'tl.to("#nd", {{opacity: 0, duration: 0.2}}, {NUDGE[1] - 0.2:.3f});',
           f'tl.fromTo("#cm", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {CMT_T:.3f});',
           f'tl.fromTo("#fol", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {FOLLOW_T:.3f});',
           f'tl.fromTo("#hand", {{opacity: 0, x: 120, y: 120}}, {{opacity: 1, x: 0, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false}}, {TAP_T - 0.5:.3f});',
           f'tl.to("#fb", {{scale: 0.9, duration: 0.08, yoyo: true, repeat: 1}}, {TAP_T:.3f});',
           f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow", backgroundColor: "{NAVY}"}}, {TAP_T + 0.1:.3f});',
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
    out = HERE / "renders" / ("manisha17_preview.mp4" if preview else "manisha17_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix_n.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, [round(t, 2) for *_, t in G]); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
