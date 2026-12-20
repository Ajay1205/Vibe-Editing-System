"""Manisha 18 -- "Personality words" (6 English words, Hindi meaning + her explanation; 3 takes, 20 Dec). User: "manisha
speaking hindi to english words, we have similar edit done before for nikita -- use same template" -> the Nikita 7/8/10 +
Manisha 17 list: every Hindi meaning on a white pill from frame 1 (hook: "Guess before I say it! 👀"), arrow, the English
word blurred on the right; it pops out of the blur (yellow while current) as she says it, emoji at the row end, counter
00 -> 06. Her explanation ("jo bina kuch soche...") on a white pill at chest height while she says it. End: "Aapke
dost mein kaunsi aadat hai? Comment karo" + follow tap; mid-reel follow nudge. Pause-free cut, alternating 1.00/1.06.

  python3 -I build.py prep [--preview] ; python3 -I mix.py n ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "manisha18" / "raw"
WORDS = json.load(open(ROOT / "footage" / "manisha18" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.6
ZOOMS, PIVOT = (1.0, 1.06), (0.5, 0.5)
RANGE = {1: (0.0, 11.3), 2: (0.0, 9.75), 3: (0.0, 8.45)}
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


# (Hindi meaning, English, emoji, take, English onset, Hindi onset, explanation, expl start, expl end) -- source seconds
G = [("मुँहफट", "Blunt", "😬", 1, 0.30, 1.38, "जो बिना कुछ सोचे, कहीं भी कुछ भी कह देता हो", 2.08, 5.32),
     ("चंचल", "Fickle", "🔄", 1, 5.55, 7.33, "जो अपने decisions बहुत easily change कर देता हो", 8.10, 11.14),
     ("कंजूस", "Stingy", "💰", 2, 0.02, 1.32, "जो अपने पैसे बड़ी कंजूसी से खर्च करता हो", 2.10, 5.08),
     ("भोला-भाला", "Naive", "😇", 2, 5.12, 6.22, "जो बड़ा भोला और decent दिखता हो", 7.20, 9.60),
     ("उतावला", "Impulsive", "⚡", 3, 0.16, 1.56, "जो बिना सोचे-समझे कोई भी decision ले ले", 2.42, 5.40),
     ("बातूनी", "Talkative", "🗣️", 3, 5.53, 6.52, "बहुत बातें करने वाला इंसान", 6.52, 8.38)]
G = [(hi, en, emo, max(0.05, T(tk, et)), T(tk, ht), ex, T(tk, xa), T(tk, xb)) for hi, en, emo, tk, et, ht, ex, xa, xb in G]
NUDGE = (G[3][3] + 0.1, G[3][3] + 2.4)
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


NOTES = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.02, lu=-20)]
    for k, g in enumerate(G):
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx.append(dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=max(0.0, g[3] - 0.02), lu=-16))
        fx.append(dict(name="click-soft", t=g[4], lu=-21))
    fx += [dict(name="ping", t=NUDGE[0] + 0.1, lu=-18), dict(name="pop", t=CMT_T + 0.05, lu=-16), dict(name="pop", t=FOLLOW_T, lu=-17),
           dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / "cues_n.json", "w"), indent=1)


CSS = f"""@font-face{{font-family:Serif;src:url(fonts/fraunces.woff2) format("woff2");font-weight:100 900}}
@font-face{{font-family:Outfit;src:url(fonts/outfit.woff2) format("woff2");font-weight:100 900}}
@font-face{{font-family:Mukta;src:url(fonts/mukta800.woff2) format("woff2");font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:transparent}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0}}
.clip{{position:absolute;inset:0}}.p{{position:absolute;inset:0}}.p>*{{position:absolute}}
.ttl{{left:0;top:262px;width:1080px;text-align:center;font:900 58px/1 Serif;color:#fff;letter-spacing:-1px;-webkit-text-stroke:10px {NAVY};paint-order:stroke fill;text-shadow:0 6px 16px rgba(17,24,39,.35)}}
.ttl b{{color:#FFE14D}}
.cnt{{right:120px;top:338px;padding:6px 16px;border-radius:26px;background:{NAVY};color:#fff;font:800 26px/1 Outfit;letter-spacing:2px}}
.sub{{left:120px;top:338px;padding:6px 16px;border-radius:26px;background:#fff;color:{NAVY};font:800 26px/1 Outfit}}
.list{{left:0;top:384px;width:1080px}}
.row{{position:relative;height:88px;display:flex;align-items:center;white-space:nowrap}}
.yr{{width:400px;flex:none;text-align:right;padding-right:16px}}
.yr>span{{display:inline-block;padding:4px 18px 2px;border-radius:12px;background:#fff;color:{NAVY};font:800 52px/1.2 Mukta, Outfit;box-shadow:0 6px 16px rgba(17,24,39,.28);transform-origin:100% 50%}}
.ar{{width:48px;flex:none;font:900 46px/1 Outfit;color:#fff;-webkit-text-stroke:8px {NAVY};paint-order:stroke fill}}
.en{{display:inline-block;padding-left:8px;color:#fff;font:900 76px/1 Serif;letter-spacing:-.5px;-webkit-text-stroke:13px {NAVY};paint-order:stroke fill;text-shadow:0 6px 16px rgba(17,24,39,.35);transform-origin:0 50%}}
.en.hid{{filter:blur(11px);opacity:.5}}
.row.on .yr>span{{background:#FFE14D}}.row.cur .en{{color:#FFE14D}}
.ok{{display:inline-block;font-size:56px;margin-left:10px;opacity:0}}
.ex{{left:0;width:1080px;top:1452px;text-align:center}}.ex span{{display:inline-block;max-width:900px;padding:14px 26px;border-radius:22px;background:#fff;color:{NAVY};font:800 38px/1.25 Mukta, Outfit;box-shadow:0 8px 22px rgba(0,0,0,.3)}}
.pill{{left:0;width:1080px;text-align:center}}
.pill span{{display:inline-block;padding:12px 26px;border-radius:34px;color:#fff;font:800 36px/1 Outfit;box-shadow:0 8px 20px rgba(0,0,0,.3)}}
"""
FIT = """for(const r of document.querySelectorAll('.row')){const e=r.querySelector('.en'),k=r.querySelector('.ok');let f=76;
while(k.offsetLeft+k.offsetWidth>1040&&f>36){f-=1;e.style.fontSize=f+'px'}}"""


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    if not (od / "fonts").exists(): shutil.copytree(HERE / "fonts", od / "fonts")
    (od / "vendor").mkdir(exist_ok=True); shutil.copy(ROOT / "node_modules/gsap/dist/gsap.min.js", od / "vendor/gsap.min.js")
    (od / "hyperframes.json").write_text(json.dumps({"name": "manisha18"}))
    rows = "".join(f'<div class="row" id="r{k}"><span class="yr"><span>{hi}</span></span><span class="ar">→</span>'
                   f'<span class="en hid">{en}</span><span class="ok">{emo}</span></div>' for k, (hi, en, emo, *_) in enumerate(G))
    exs = "".join(f'<div class="ex" id="x{k}"><span>{g[5]}</span></div>' for k, g in enumerate(G))
    els = (f'<div id="main" class="clip" data-start="0" data-duration="{DUR:.3f}" data-track-index="1"><div class="p">'
           '<div class="ttl">Personality <b>Words</b> 🧠</div><div class="sub" id="sb">Guess before I say it! 👀</div><div class="cnt">0<b id="cn0">0</b> / 06</div>'
           f'<div class="list">{rows}</div>{exs}'
           '<div class="pill" id="nd" style="top:1482px"><span style="background:#E1306C;font-size:32px">🔔 Follow karo · roz ek English trick</span></div>'
           f'<div class="pill" id="cm" style="top:1478px"><span style="background:{NAVY}">Aapke dost mein kaunsi aadat hai? Comment karo 👇</span></div>'
           '<div class="pill" id="fol" style="top:1548px"><span id="fb" style="background:#E1306C;font-size:30px;padding:10px 24px">👉 Follow karo · roz ek English trick</span></div>'
           '<div id="hand" style="left:700px;top:1545px;font-size:72px">👆</div></div></div>')
    js = ['tl.set("#nd, #cm, #fol, #hand, .ex", {opacity: 0}, 0);',
          'tl.fromTo("#main .row .yr > span", {scale: 1.08}, {scale: 1, duration: 0.4, stagger: 0.02, ease: "power2.out"}, 0);']
    for k, (hi, en, emo, t, ht, ex, xa, xb) in enumerate(G):
        R = f"#r{k}"; nxt = G[k + 1][3] if k + 1 < len(G) else CLIP
        js += [f'tl.set("{R}", {{attr: {{class: "row on cur"}}}}, {max(0.0, t - 0.06):.3f});',
               f'tl.fromTo("{R} .yr > span", {{scale: 1.15}}, {{scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false}}, {max(0.0, t - 0.06):.3f});',
               f'tl.to("{R} .en", {{filter: "blur(0px)", opacity: 1, duration: 0.16}}, {t:.3f});',
               f'tl.fromTo("{R} .en", {{scale: 1.3}}, {{scale: 1, duration: 0.35, ease: "back.out(2.6)", immediateRender: false}}, {t:.3f});',
               f'tl.fromTo("{R} .ok", {{opacity: 0, scale: 0.2, rotation: -30}}, {{opacity: 1, scale: 1, rotation: 0, duration: 0.35, ease: "back.out(3)", immediateRender: false}}, {t + 0.12:.3f});',
               f'tl.fromTo("{R} .yr > span", {{scale: 1}}, {{scale: 1.12, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false}}, {ht:.3f});',
               f'tl.set("#cn0", {{textContent: "{k + 1}"}}, {t:.3f});',
               f'tl.fromTo("#main .cnt", {{scale: 1.25}}, {{scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false}}, {t:.3f});',
               f'tl.set("{R}", {{attr: {{class: "row"}}}}, {nxt - 0.06:.3f});',
               f'tl.fromTo("#x{k}", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false}}, {xa:.3f});',
               f'tl.to("#x{k}", {{opacity: 0, duration: 0.2}}, {min(xb + 0.6, nxt - 0.1, CLIP):.3f});']
    js.append(f'tl.to("#sb", {{opacity: 0, duration: 0.3}}, {G[0][3] + 1.5:.3f});')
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
    out = HERE / "renders" / ("manisha18_preview.mp4" if preview else "manisha18_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix_n.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, [(g[1], g[3], g[4], g[6], g[7]) for g in G]); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
