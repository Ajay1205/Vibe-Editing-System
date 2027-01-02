"""Nikita 26 -- LEVEL: 1 word, 3 meanings (re-shoot, 7 takes, 2 Jan). User: "refreshing editing, new colors, something like
wh question of nikitas video" -> Nikita 6 WH Family mechanic in board palette T3 "Sunset": three squircle tiles above her
head start as "?" (chocolate) and flip to tangerine / rose / butter faces (📊 कितना ज़्यादा · 🚀 अगला पड़ाव · 🙋 अपना नज़रिया),
Baloo 2 + Quicksand, "n/3 STRESS LEVEL" title, her sentence on a cream card with "level" on the tile colour, her Hindi
translation then "level = ..." on a chocolate pill. User: "make Nikita's face a little brighter without altering quality"
-> GRADE = gentle midtone curve (+ sat 1.03), highlights untouched, compared side by side with the raw. Pause-free cut.

  python3 -I build.py prep [--preview] ; python3 -I mix.py n ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita26" / "raw"
WORDS = json.load(open(ROOT / "footage" / "nikita26" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.6
ZOOMS, PIVOT = (1.0, 1.06), (0.5, 0.4)
RANGE = {1: (0.0, 8.85), 2: (0.0, 5.5), 3: (0.0, 12.3), 4: (0.0, 10.7), 5: (0.0, 9.85), 6: (0.0, 8.15), 7: (0.0, 5.55)}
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








GRADE = "curves=all='0/0 0.25/0.30 0.5/0.56 0.75/0.79 1/1',eq=saturation=1.03"   # user: face a little brighter (compared with raw)


TILE = ["#FFB36B", "#FF8FA3", "#FFE49A"]
BACK, INK, ACC, CARD, PK = "#4A2A1C", "#4A2A1C", "#FF7A3D", "#FFFBF2", "#E1306C"
M = [dict(ic="📊", nm="STRESS LEVEL", hi="कितना ज़्यादा", tab=T(3, 0.74), en=T(3, 1.68), sent="My stress <b>level</b> is very high these days.",
          tr=(T(3, 4.41), "इन दिनों मेरा stress बहुत ज़्यादा है"), mean=(T(3, 7.46), "level = amount / degree · <b>कितना ज़्यादा</b>")),
     dict(ic="🚀", nm="NEXT LEVEL", hi="अगला पड़ाव", tab=T(4, 0.76), en=T(4, 1.90), sent="I think I'm ready for the next <b>level</b>.",
          tr=(T(4, 4.48), "मैं अगले stage के लिए ready हूँ"), mean=(T(4, 7.82), "level = <b>अगला पड़ाव</b>")),
     dict(ic="🙋", nm="PERSONAL LEVEL", hi="अपना नज़रिया", tab=T(5, 1.04), en=T(5, 1.81), sent="On a personal <b>level</b>, I agree with you.",
          tr=(T(5, 4.09), "personally मैं आपसे agree करती हूँ"), mean=(T(5, 6.56), "level = आपका <b>अपना नज़रिया</b>"))]
HOOK2 = T(1, 6.08)            # "...pronunciation और spelling exact same"
WORD_T = T(2, 2.06)           # "Level"
THREE_T = T(2, 2.98)          # "एक ही word लेकिन तीन अलग meanings"
RECAP_T, SERIES_T = T(6, 0.02), T(7, 0.12)
NUDGE = (M[2]["tab"] + 0.1, M[2]["tab"] + 2.4)
FOLLOW_T, TAP_T = SERIES_T + 1.0, CLIP + 1.4
NOTES = [523.25, 659.25, 783.99, 1046.5]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.02, lu=-20), dict(name="pop", t=HOOK2, lu=-20), dict(name="pop", t=WORD_T, lu=-17)]
    for k, m in enumerate(M):
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx += [dict(name="whoosh-short", t=max(0, m["tab"] - 0.12), lu=-21), dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=m["tab"], lu=-16),
               dict(name="pop", t=m["en"], lu=-19), dict(name="click-soft", t=m["mean"][0], lu=-20)]
    p = HERE / "build" / "mar3.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[3]).tobytes(), check=True)
    fx += [dict(name="mar3", file="build/mar3.wav", t=RECAP_T, lu=-16), dict(name="ping", t=NUDGE[0] + 0.1, lu=-19),
           dict(name="pop", t=FOLLOW_T, lu=-17), dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / "cues_n.json", "w"), indent=1)


CSS = f"""@font-face{{font-family:B;src:url(fonts/baloo.woff2) format("woff2");font-weight:400 800}}
@font-face{{font-family:Q;src:url(fonts/quicksand.woff2) format("woff2");font-weight:300 700}}
@font-face{{font-family:B;font-weight:400 800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:Q;font-weight:300 700;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:transparent}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:Q}}
.clip{{position:absolute;inset:0}}.p{{position:absolute;inset:0}}.p>*{{position:absolute}}
.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center;white-space:nowrap}}
.tl{{position:relative;width:230px;height:200px}}
.face{{position:absolute;inset:0;border-radius:56px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;box-shadow:0 12px 28px rgba(0,0,0,.3)}}
.q{{background:{BACK};border:5px solid rgba(255,255,255,.55);font:800 110px/1 B;color:#fff}}
.f{{transform:scaleX(0)}} .f i{{font-style:normal;font-size:64px;line-height:1}} .f s{{text-decoration:none;font:800 32px/1 B;color:{INK}}}
.ttl{{font:800 80px/1 B;color:#fff;text-shadow:0 5px 0 {BACK},0 10px 24px rgba(0,0,0,.35)}}
.num{{padding:8px 20px;border-radius:24px;background:{BACK};font:800 32px/1 B;color:#fff}}
.card{{max-width:940px;padding:24px 34px;border-radius:32px;background:{CARD};box-shadow:0 16px 40px rgba(0,0,0,.3);font:700 54px/1.28 Q;color:{INK};white-space:normal}}
.card b{{font-family:B;font-weight:800;padding:0 16px;border-radius:18px}}
.sub{{padding:10px 24px;border-radius:22px;background:rgba(74,42,28,.9);color:#fff;font:700 38px/1.25 Q}}
.sub b{{color:#FFE49A;font-family:B;font-weight:800}}
.btn{{display:inline-block;padding:14px 28px;border-radius:40px;color:#fff;font:800 34px/1 B;box-shadow:0 8px 20px rgba(0,0,0,.3)}}
"""


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    if not (od / "fonts").exists(): shutil.copytree(HERE / "fonts", od / "fonts")
    (od / "vendor").mkdir(exist_ok=True); shutil.copy(ROOT / "node_modules/gsap/dist/gsap.min.js", od / "vendor/gsap.min.js")
    (od / "hyperframes.json").write_text(json.dumps({"name": "nikita26"}))
    h, js = [], ['tl.set("#nd, #fol, #hand", {opacity: 0}, 0);']
    A = js.append
    tiles = "".join(f'<div class="tl" id="tile{k}"><div class="face q" id="q{k}">?</div><div class="face f" id="f{k}" style="background:{TILE[k]}"><i>{m["ic"]}</i><s>{m["hi"]}</s></div></div>'
                    for k, m in enumerate(M))
    h.append(f'<div class="c" style="top:430px;display:flex;gap:26px">{tiles}</div>')
    # hook titles
    h.append(f'<div id="h0" class="c ttl" style="top:268px">1 WORD · <span style="color:#FFE49A">3 MEANINGS</span> 🤯</div>')
    h.append(f'<div id="h1" class="c" style="top:256px;font:800 110px/1 B"><span style="background:{ACC};padding:0 30px;border-radius:32px;color:#fff;box-shadow:0 10px 26px rgba(0,0,0,.3)">LEVEL</span></div>')
    h.append(f'<div id="hc0" class="c card" style="top:1240px">Spelling <b style="background:{TILE[0]}">same</b> · Pronunciation <b style="background:{TILE[2]}">same</b></div>')
    h.append(f'<div id="hc1" class="c card" style="top:1240px">एक ही word · <b style="background:{TILE[1]}">3 meanings</b> 👇</div>')
    A('tl.fromTo("#h0", {scale: 1.1}, {scale: 1, duration: 0.45, ease: "back.out(2)"}, 0);')
    A(f'tl.to("#h0", {{opacity: 0, duration: 0.2}}, {WORD_T - 0.2:.3f}); tl.set("#h1", {{opacity: 0}}, 0);')
    A(f'tl.fromTo("#h1", {{opacity: 0, scale: 0.4, rotation: -8}}, {{opacity: 1, scale: 1, rotation: -3, duration: 0.5, ease: "back.out(2.6)", immediateRender: false}}, {WORD_T:.3f});')
    A(f'tl.to("#h1", {{opacity: 0, duration: 0.2}}, {M[0]["tab"] - 0.2:.3f});')
    for i, (t0, t1) in enumerate(((HOOK2, THREE_T), (THREE_T, M[0]["tab"]))):
        A(f'tl.set("#hc{i}", {{opacity: 0}}, 0); tl.fromTo("#hc{i}", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false}}, {t0:.3f});')
        A(f'tl.to("#hc{i}", {{opacity: 0, duration: 0.15}}, {t1 - 0.15:.3f});')
    A(f'tl.to("#tile0, #tile1, #tile2", {{y: -14, duration: 0.18, yoyo: true, repeat: 1, stagger: 0.08, ease: "power2.out"}}, {THREE_T:.3f});')
    # meanings
    for k, m in enumerate(M):
        nxt = M[k + 1]["tab"] if k + 1 < len(M) else RECAP_T
        h.append(f'<div id="m{k}" class="c" style="top:262px;display:flex;gap:16px;align-items:center"><span class="num">{k + 1}/3</span><span class="ttl">{m["nm"]}</span></div>')
        h.append(f'<div id="cd{k}" class="c card" style="top:1230px">{m["sent"].replace("<b>", f"<b style=background:{TILE[k]}>")}</div>')
        h.append(f'<div id="tr{k}" class="c sub" style="top:1450px">{m["tr"][1]}</div>')
        h.append(f'<div id="mn{k}" class="c sub" style="top:1450px">{m["mean"][1]}</div>')
        A(f'tl.set("#m{k}, #cd{k}, #tr{k}, #mn{k}", {{opacity: 0}}, 0);')
        # flip the tile: ? face folds, coloured face opens, tile pops
        A(f'tl.to("#q{k}", {{scaleX: 0, duration: 0.14, ease: "power2.in"}}, {m["tab"]:.3f});')
        A(f'tl.to("#f{k}", {{scaleX: 1, duration: 0.2, ease: "back.out(2)"}}, {m["tab"] + 0.14:.3f});')
        A(f'tl.fromTo("#tile{k}", {{scale: 1}}, {{scale: 1.12, rotation: -3, duration: 0.3, ease: "back.out(2)", immediateRender: false}}, {m["tab"]:.3f});')
        A(f'tl.to("#tile{k}", {{scale: 0.94, rotation: 0, duration: 0.3, ease: "power2.out"}}, {nxt - 0.1:.3f});')
        A(f'tl.fromTo("#m{k}", {{opacity: 0, y: -16}}, {{opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)", immediateRender: false}}, {m["tab"]:.3f});')
        A(f'tl.fromTo("#cd{k}", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false}}, {m["en"]:.3f});')
        A(f'tl.fromTo("#tr{k}", {{opacity: 0, y: 12}}, {{opacity: 1, y: 0, duration: 0.3, immediateRender: false}}, {m["tr"][0]:.3f}); tl.to("#tr{k}", {{opacity: 0, duration: 0.15}}, {m["mean"][0] - 0.15:.3f});')
        A(f'tl.fromTo("#mn{k}", {{opacity: 0, scale: 0.7}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", immediateRender: false}}, {m["mean"][0]:.3f});')
        A(f'tl.to("#m{k}, #cd{k}, #mn{k}", {{opacity: 0, duration: 0.18}}, {nxt - 0.18:.3f});')
    # recap + series
    h.append('<div id="rc" class="c ttl" style="top:262px">LEVEL = 3 MEANINGS ✅</div>')
    h.append(f'<div id="rcc" class="c card" style="top:1240px">Same spelling, <b style="background:{TILE[1]}">meaning अलग</b> · Save करो 📌</div>')
    h.append(f'<div id="se" class="c card" style="top:1240px">ऐसे words की <b style="background:{TILE[0]}">Reel Series</b> आ रही है 🔔</div>')
    A(f'tl.set("#rc, #rcc, #se", {{opacity: 0}}, 0);')
    A(f'tl.fromTo("#rc", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {RECAP_T:.3f});')
    A(f'tl.to("#tile0, #tile1, #tile2", {{scale: 1.08, duration: 0.2, yoyo: true, repeat: 1, stagger: 0.12, ease: "power2.out"}}, {RECAP_T + 0.2:.3f});')
    A(f'tl.fromTo("#rcc", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false}}, {RECAP_T + 0.4:.3f}); tl.to("#rcc", {{opacity: 0, duration: 0.15}}, {SERIES_T - 0.15:.3f});')
    A(f'tl.fromTo("#se", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false}}, {SERIES_T:.3f});')
    # follow
    h.append(f'<div id="nd" class="c" style="top:1450px"><span class="btn" style="background:{PK};font-size:32px">🔔 Follow karo for daily English</span></div>'
             f'<div id="fol" class="c" style="top:1450px"><span id="fb" class="btn" style="background:{PK}">👉 Follow karo · roz ek English trick</span></div>'
             '<div id="hand" style="left:760px;top:1470px;font-size:76px">👆</div>')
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
        parts.append(f"[{i}:v]fps={FPS},select='{sel}',setpts=N/{FPS}/TB,setsar=1,format=yuv420p,{GRADE},split[p{i}][q{i}];"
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
    out = HERE / "renders" / ("nikita26_preview.mp4" if preview else "nikita26_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix_n.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, [(m["tab"], m["en"], m["mean"][0]) for m in M], RECAP_T, SERIES_T); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
