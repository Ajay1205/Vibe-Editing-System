"""Nikita 24 -- quiz "मुझे इसमें मत घसीटो" -> English? (1 take, 30 Dec). Same layout as Nikita 21 (approved): question on a
yellow card above her head, four options stacked under her chin, each lights blue only as she reads its letter, answer never
shown. User: "only one should be grammatically correct, rest grammatically incorrect" -> C "Don't drag me into this." is the
only correct one. Her natural pauses kept from "Option A" (NATURAL_FROM), pause-free before. Follow nudge + end Follow tap.

  python3 -I build.py prep [--preview] ; python3 -I mix.py n ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita24" / "raw"
WORDS = json.load(open(ROOT / "footage" / "nikita24" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.4
ZOOMS, PIVOT = (1.0, 1.08), (0.5, 0.42)
RANGE = {1: (0.0, 12.15)}
PRE, POST, MERGE = 0.07, 0.14, 0.30
BREAK = 0.6
BREAK_AT, BREAK_GAPS = [], []        # (looped-hold breaks: tried, user preferred her natural pauses instead)
NATURAL_FROM = 7.6                   # user: "use her natural breaks as it is": from "Option A" to D the take plays uncut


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
    # user: "take breaks between A, B, C and D, it goes extremely fast" -> after each letter a BREAK seconds hold made of
    # her own silent frames played back and forth (ping-pong, no freeze), silent audio; the option stays lit meanwhile.
    keep = [e for e in out if e["nb"] / FPS > NATURAL_FROM]
    if len(keep) > 1:
        out = [e for e in out if e not in keep[1:]]; keep[0]["nb"] = keep[-1]["nb"]
    for cut in BREAK_AT:
        f = int(round(cut * FPS))
        for i, e in enumerate(out):
            if e["take"] == 1 and e["na"] < f < e["nb"]:
                out[i:i + 1] = [dict(e, nb=f), dict(e, na=f)]; break
    res = []
    for e in out:
        res.append(e)
        f = e["nb"]
        if any(abs(f - int(round(c * FPS))) <= 1 for c in BREAK_AT) or any(abs(e["b0"] - c) < 0.02 for c in BREAK_AT if "b0" in e):
            pass
    out2 = []
    for i, e in enumerate(out):
        out2.append(e)
        for g0, g1 in BREAK_GAPS:
            if abs(e["nb"] / FPS - g0) < 0.04:
                out2.append(dict(take=0, na=int(round(g0 * FPS)), nb=int(round(g1 * FPS)), hold=int(round(BREAK * FPS))))
    out = out2
    for e in out:
        e["a"], e["b"] = e["na"] / FPS, e["nb"] / FPS
        n = e["hold"] if e["take"] == 0 else e["nb"] - e["na"]
        e["start"] = pos; pos += n / FPS; e["end"] = pos
    zi = 0
    for e in out:
        if e["take"] == 0: e["z"] = out[out.index(e) - 1]["z"]
        else: e["z"] = zi % 2; zi += 1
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


OPTS = [("A", "Don't dragged me into this."), ("B", "Doesn't drag me into this."), ("C", "Don't drag me into this."), ("D", "Not drag me in this.")]
LET = [T(1, 7.80), T(1, 8.58), T(1, 9.22), T(1, 9.86)]                    # she reads "Option A, B, C ya D"
FOUR = T(1, 6.04)                                                         # "isse English mein kaise bologe?"
CH = [(0.0, "🗣️ Jab koi gossip sunane aaye…"), (T(1, 4.16), "☝️ Sahi answer sirf 1!"), (T(1, 10.66), "Comment karo: <b>A, B, C ya D?</b> 👇")]
NUDGE = (T(1, 6.04), T(1, 7.70))
FOLLOW_T, TAP_T = CLIP + 0.3, CLIP + 1.6


def voice():
    (HERE / "build").mkdir(exist_ok=True)
    parts, cache = [], {}
    for e in E:
        if e["take"] == 0:
            parts.append(np.zeros((e["hold"] * SR // FPS, 2), np.float32)); continue
        if e["take"] not in cache:
            pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(RAW / "take.mov"), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            cache[e["take"]] = np.frombuffer(pcm, np.float32).reshape(-1, 2)
        src = cache[e["take"]]; n = (e["nb"] - e["na"]) * SR // FPS
        x = np.zeros((n, 2), np.float32); s = src[e["na"] * SR // FPS: e["na"] * SR // FPS + n]; x[:len(s)] = s
        f = int(0.008 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        parts.append(x)
    x = np.vstack(parts + [np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw_n.wav")], input=x.tobytes(), check=True)


NOTES = [523.25, 587.33, 659.25, 783.99]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.03, lu=-19)]
    for k in range(4): fx.append(dict(name="click-soft", t=0.15 + k * 0.12, lu=-21))
    fx.append(dict(name="pop", t=FOUR, lu=-19))
    for k, t in enumerate(LET):
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx.append(dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=t - 0.02, lu=-16))
    fx += [dict(name="ping", t=CH[0][0], lu=-19), dict(name="pop", t=CH[1][0], lu=-17), dict(name="pop", t=CH[2][0], lu=-16),
           dict(name="ping", t=NUDGE[0] + 0.05, lu=-19), dict(name="pop", t=FOLLOW_T, lu=-16), dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / "cues_n.json", "w"), indent=1)


BL = "#1F5BD8"
CSS = f"""@font-face{{font-family:J;font-weight:800;src:url(fonts/pjs800.woff2)}}@font-face{{font-family:J;font-weight:600;src:url(fonts/pjs600.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:transparent}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J}}
.clip{{position:absolute;inset:0}}.p{{position:absolute;inset:0}}.p>*{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 22px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.45)}}
.opt{{display:flex;align-items:center;gap:20px;width:820px;padding:14px 22px;border-radius:26px;background:#fff;box-shadow:0 12px 28px rgba(0,0,0,.28)}}
.opt b{{flex:none;width:64px;height:64px;border-radius:50%;background:{BL};color:#fff;display:flex;align-items:center;justify-content:center;font:800 30px/1 J}}
.opt span{{font:800 44px/1.1 J;color:#111;text-align:left;white-space:nowrap}}
.opt.on{{background:{BL}}}.opt.on b{{background:#fff;color:{BL}}}.opt.on span{{color:#fff}}
.chip{{padding:14px 28px;border-radius:40px;background:#fff;font:800 36px/1 J;color:#111;box-shadow:0 10px 24px rgba(0,0,0,.3);white-space:nowrap}}.chip b{{color:{BL}}}
"""


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    for sub, src in (("fonts", HERE / "fonts"), ("vendor", None)):
        if not (od / sub).exists() and src: shutil.copytree(src, od / sub)
    (od / "vendor").mkdir(exist_ok=True); shutil.copy(ROOT / "node_modules/gsap/dist/gsap.min.js", od / "vendor/gsap.min.js")
    (od / "hyperframes.json").write_text(json.dumps({"name": "nikita24"}))
    opts = "".join(f'<div class="opt" id="o{k}"><b>{L}</b><span>{t}</span></div>' for k, (L, t) in enumerate(OPTS))
    chips = "".join(f'<div class="c" style="top:612px"><div class="chip" id="ch{k}">{t}</div></div>' for k, (_, t) in enumerate(CH))
    els = (f'<div id="main" class="clip" data-start="0" data-duration="{DUR:.3f}" data-track-index="1"><div class="p">'
           f'<div class="c" id="qz" style="top:268px;padding:10px 22px;border-radius:30px;background:{BL};font:800 26px/1 J;color:#fff;letter-spacing:2px">🧠 QUIZ · SIRF 1 SAHI</div>'
           '<div class="c" id="q" style="top:322px;padding:16px 36px 20px;border-radius:30px;background:#FFD43B;font:800 66px/1.1 J;color:#111;box-shadow:0 14px 34px rgba(0,0,0,.35);transform:rotate(-1.5deg)">“Mujhe isme<br>mat ghasito!” 😤</div>'
           '<div class="c sh" id="qs" style="top:536px;font:600 40px/1 J;color:#fff">English mein kaise bolenge?</div>'
           '<div class="c" id="nd" style="top:528px"><div class="chip" style="background:#E1306C;color:#fff;font-size:32px">🔔 Follow karo for daily English</div></div>'
           '<div class="c" id="fol" style="top:528px"><div class="chip" id="fb" style="background:#E1306C;color:#fff;font-size:34px">👉 Follow karo · roz ek English trick</div></div>'
           '<div id="hand" style="left:780px;top:566px;font-size:84px">👆</div>'
           + chips + f'<div class="c" id="ol" style="top:1160px;display:flex;flex-direction:column;gap:14px">{opts}</div></div></div>')
    js = ['tl.set("#nd, #fol, #hand", {opacity: 0}, 0);',
          'tl.fromTo("#q", {scale: 1.12, rotation: -1.5}, {scale: 1, rotation: -1.5, duration: 0.45, ease: "back.out(2)"}, 0);',
          'tl.fromTo("#ol .opt", {x: -60}, {x: 0, duration: 0.4, stagger: 0.12, ease: "back.out(1.8)"}, 0);',
          f'tl.fromTo("#ol .opt", {{scale: 1}}, {{scale: 1.05, duration: 0.14, yoyo: true, repeat: 1, stagger: 0.08, immediateRender: false}}, {FOUR:.3f});']
    for k, (t, _) in enumerate(CH):
        js += [f'tl.set("#ch{k}", {{opacity: 0}}, 0);',
               f'tl.fromTo("#ch{k}", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", immediateRender: false}}, {t:.3f});']
        if k + 1 < len(CH): js.append(f'tl.to("#ch{k}", {{opacity: 0, duration: 0.15}}, {CH[k + 1][0] - 0.15:.3f});')
    js += [f'tl.to("#qs", {{opacity: 0, duration: 0.15}}, {NUDGE[0] - 0.15:.3f});',
           f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", immediateRender: false}}, {NUDGE[0]:.3f});',
           f'tl.to("#nd", {{opacity: 0, duration: 0.2}}, {NUDGE[1] - 0.2:.3f});', f'tl.to("#qs", {{opacity: 1, duration: 0.2}}, {NUDGE[1]:.3f});']
    for k, t in enumerate(LET):
        js += [f'tl.set("#o{k}", {{attr: {{class: "opt on"}}}}, {t - 0.03:.3f});',
               f'tl.fromTo("#o{k}", {{scale: 1.08}}, {{scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false}}, {t - 0.03:.3f});']
        end = LET[k + 1] - 0.03 if k + 1 < len(LET) else CLIP + 0.1
        js.append(f'tl.set("#o{k}", {{attr: {{class: "opt"}}}}, {end:.3f});')
    js += [f'tl.to("#qs", {{opacity: 0, duration: 0.15}}, {FOLLOW_T - 0.15:.3f});',
           f'tl.fromTo("#fol", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {FOLLOW_T:.3f});',
           f'tl.fromTo("#hand", {{opacity: 0, x: 120, y: 120}}, {{opacity: 1, x: 0, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false}}, {TAP_T - 0.5:.3f});',
           f'tl.to("#fb", {{scale: 0.9, duration: 0.08, yoyo: true, repeat: 1}}, {TAP_T:.3f});',
           f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow", backgroundColor: "#111"}}, {TAP_T + 0.1:.3f});',
           f'tl.to("#hand", {{opacity: 0, duration: 0.3}}, {TAP_T + 0.5:.3f});',
           f'tl.to("#ch2", {{scale: 1.06, duration: 0.45, yoyo: true, repeat: {int((DUR - CH[2][0]) / 0.45) - 1}, ease: "sine.inOut"}}, {CH[2][0] + 0.5:.3f});']
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{els}
</div></div><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page)


def base(preview):
    W, H = (1080, 1920) if preview else (2160, 3840)
    ins, parts = [], []
    z = ZOOMS[1]
    for i, e in enumerate(E):
        ins += ["-ss", f"{e['a']:.4f}", "-t", f"{e['b'] - e['a'] + 0.2:.4f}", "-i", str(RAW / "take.mov")]
        k = e["nb"] - e["na"]
        if e["take"] == 0:
            src = (f"[{i}:v]fps={FPS},trim=end_frame={k},setpts=N/{FPS}/TB,split[pf{i}][pr{i}];[pr{i}]reverse[prr{i}];"
                   f"[pf{i}][prr{i}]concat=n=2:v=1:a=0,loop=loop=-1:size={2 * k},trim=end_frame={e['hold']},setpts=N/{FPS}/TB")
        else:
            src = f"[{i}:v]fps={FPS},trim=end_frame={k},setpts=N/{FPS}/TB"
        fit = (f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{PIVOT[0]}:(ih-ih/{z})*{PIVOT[1]},scale={W}:{H}:flags=lanczos" if e["z"] else f"scale={W}:{H}:flags=lanczos")
        parts.append(f"{src},format=yuv420p,{fit},setsar=1[v{i}]")
    fc = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(len(E))) + f"concat=n={len(E)}:v=1:a=0[vv]"
    return ins, fc


def compose(preview):
    ins, fc = base(preview)
    k = len(E)
    fc += f";[vv]tpad=stop_mode=clone:stop_duration={TAIL}[her];[{k}:v]format=yuva420p[o];[her][o]overlay=0:0:format=yuv420,format=yuv420p[v]"
    W = 1080 if preview else 2160
    out = HERE / "renders" / ("nikita24_preview.mp4" if preview else "nikita24_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix_n.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, LET, CH); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
