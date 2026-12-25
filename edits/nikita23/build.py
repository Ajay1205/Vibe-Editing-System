"""Nikita 23 -- PUSH vs PULL (6 takes in order, 25 Dec). V1 quiz hook ("दरवाज़े को अपनी तरफ़ खींचना: pull or push?" -> answer
pull), V2 retention ("end tak dekhiye, comment PDF, DM mein quizzes") in BLACK AND WHITE with no sound effects (user), V3 push
meaning + examples, V4 pull meaning + examples, V5 "yaad rakhiye" (away from you / towards you), V6 pull the chair / push the box.
Board v2 design D "Bold Box" (user: "d is better" after v1 arrows / door signs / tug meter "arent good"): Anton word in a tilted
colour box above her head + dark Hindi pill, a small moving graphic under her chin (parcel shoved away / chair pulled in),
English example big in Anton with the verb boxed + Hindi meaning pill. Pause-free cut, alternating 1.00/1.06.

  python3 -I build.py prep [--preview] ; python3 -I mix.py n ; hyperframes render overlay ; python3 -I build.py compose [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita23" / "raw"
WORDS = json.load(open(ROOT / "footage" / "nikita23" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.6
ZOOMS, PIVOT = (1.0, 1.06), (0.5, 0.4)
RANGE = {1: (0.0, 10.4), 2: (0.0, 10.3), 3: (0.0, 12.4), 4: (0.0, 9.6), 5: (0.0, 10.4), 6: (0.0, 12.3)}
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






BW = {2}          # V2 = black and white retention beat (user), no sound effects over it
PU, PL, INK, YE, PK, GN = "#FF5A36", "#2F6BFF", "#111111", "#FFD43B", "#E1306C", "#1FBF6A"


def S(tk):
    """Output start/end of take tk."""
    p = [e for e in E if e["take"] == tk]
    return round(p[0]["start"], 3), round(p[-1]["end"], 3)


SEC = {k: S(k) for k in RANGE}
HOOK = dict(ans=T(1, 6.62), learn=T(1, 8.04))
BWT = dict(end=T(2, 0.11), pdf=T(2, 2.44), dm=T(2, 4.16), doubt=T(2, 8.98))
PUSH = dict(title=T(3, 0.17), pill=T(3, 1.34), move=T(3, 3.98), bounce=T(3, 5.80),
            ex=[(T(3, 7.44), "Push", "the door 🚪", "दरवाज़े को खोलना"), (T(3, 9.46), "Push", "the trolley 🛒", "trolley को आगे move करना")])
PULL = dict(title=T(4, 0.10), pill=T(4, 1.74), move=T(4, 1.74), bounce=T(4, 3.82),
            ex=[(T(4, 5.74), "Pull", "the rope 🪢", "रस्सी खींचना"), (T(4, 7.72), "Pull", "the drawer 🗄️", "drawer खोलना")])
RULE = dict(chip=T(5, 0.25), push=T(5, 2.81), away=T(5, 5.34), pull=T(5, 6.58), tow=T(5, 9.02))
EX6 = [dict(t=T(6, 3.62), m=T(6, 4.72), v="Pull", rest="the chair 🪑", hi="chair को अपनी तरफ़ लाना", col=PL, g="chair"),
       dict(t=T(6, 7.24), m=T(6, 8.59), v="Push", rest="the box 📦", hi="box को अपने आप से दूर करना", col=PU, g="box")]
NUDGE = (SEC[5][0] + 0.2, SEC[5][0] + 2.6)
CMT_T, FOLLOW_T, TAP_T = CLIP + 0.1, CLIP + 0.8, CLIP + 2.0
NOTES = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]


def marimba(f0):
    t = np.arange(int(0.45 * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.16) + 0.18 * np.sin(2 * np.pi * 4 * f0 * t) * np.exp(-t / 0.03)
    x *= np.minimum(1, t / 0.003) * np.minimum(1, (t[-1] - t) / 0.05)
    return np.repeat(x.astype(np.float32)[:, None], 2, 1)


def cues():
    fx = [dict(name="whoosh-short", t=0.02, lu=-20), dict(name="ping", t=HOOK["ans"], lu=-17)]
    for k in (3, 4, 5, 6): fx.append(dict(name="whoosh-short", t=SEC[k][0], lu=-21))
    fx += [dict(name="pop", t=PUSH["title"] + 0.05, lu=-18), dict(name="pop", t=PULL["title"] + 0.05, lu=-18),
           dict(name="pop", t=RULE["push"], lu=-19), dict(name="pop", t=RULE["pull"], lu=-19)]
    exs = [e[0] for e in PUSH["ex"]] + [e[0] for e in PULL["ex"]] + [e["t"] for e in EX6]
    for k, t in enumerate(exs):
        p = HERE / "build" / f"mar{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=marimba(NOTES[k]).tobytes(), check=True)
        fx.append(dict(name=f"mar{k}", file=f"build/mar{k}.wav", t=t, lu=-16))
    fx += [dict(name="ping", t=NUDGE[0] + 0.1, lu=-18), dict(name="pop", t=CMT_T + 0.05, lu=-16), dict(name="pop", t=FOLLOW_T, lu=-17),
           dict(name="click", t=TAP_T, lu=-14), dict(name="chime", t=TAP_T + 0.1, lu=-15)]
    lo, hi = SEC[2]
    fx = [f for f in fx if not (lo - 0.3 <= f["t"] < hi)]           # V2 stays clean: voice only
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
.clip{{position:absolute;inset:0}}.p{{position:absolute;inset:0}}.g{{position:absolute;inset:0}}.g>*,.p>*{{position:absolute}}
.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center;white-space:nowrap}}
.sh{{text-shadow:0 4px 20px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.4)}}
.an{{font-family:A;color:#fff;text-transform:uppercase;-webkit-text-stroke:12px {INK};paint-order:stroke fill;letter-spacing:1px}}
.box{{display:inline-block;padding:2px 22px 6px;border-radius:14px;color:#fff;-webkit-text-stroke:0;transform:rotate(-3deg);box-shadow:0 10px 26px rgba(0,0,0,.35)}}
.dk{{display:inline-block;padding:12px 26px;border-radius:20px;background:rgba(17,17,17,.84);color:#fff;font:800 40px/1.25 J}}
.btn{{display:inline-block;padding:14px 28px;border-radius:40px;color:#fff;font:800 36px/1 J;box-shadow:0 8px 20px rgba(0,0,0,.3)}}
.tick{{display:inline-block;margin-left:10px;width:64px;height:64px;border-radius:32px;background:{GN};color:#fff;font:800 42px/64px J;text-align:center;
  -webkit-text-stroke:0;vertical-align:middle;transform:rotate(0)}}
"""


def parcel():
    return ('<svg width="460" height="150" viewBox="0 0 460 150"><g class="spd" stroke="#fff" stroke-width="8" stroke-linecap="round">'
            '<line x1="40" y1="50" x2="150" y2="50"/><line x1="70" y1="80" x2="160" y2="80"/><line x1="40" y1="110" x2="150" y2="110"/></g>'
            f'<g class="obj"><rect x="190" y="25" width="120" height="110" rx="10" fill="#C98A4B" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M190 62 H310" stroke="{INK}" stroke-width="6"/></g>'
            f'<path class="arw" d="M335 80 H420 M398 58 L424 80 L398 102" stroke="{PU}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def chair():
    return ('<svg width="460" height="160" viewBox="0 0 460 160">'
            f'<path class="arw" d="M130 80 H34 M58 56 L30 80 L58 104" stroke="{PL}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<g class="obj" stroke="{INK}" stroke-width="7" fill="#8A5A3B"><rect x="170" y="20" width="26" height="80" rx="6"/><rect x="170" y="82" width="110" height="24" rx="6"/>'
            '<line x1="182" y1="106" x2="182" y2="150"/><line x1="268" y1="106" x2="268" y2="150"/></g>'
            '<g class="spd" stroke="#fff" stroke-width="8" stroke-linecap="round"><line x1="310" y1="60" x2="430" y2="60"/><line x1="320" y1="95" x2="420" y2="95"/>'
            '<line x1="310" y1="130" x2="430" y2="130"/></g></svg>')


def overlay(preview):
    W = 1080 if preview else 2160
    od = HERE / "overlay"; od.mkdir(exist_ok=True)
    if not (od / "fonts").exists(): shutil.copytree(HERE / "fonts", od / "fonts")
    (od / "vendor").mkdir(exist_ok=True); shutil.copy(ROOT / "node_modules/gsap/dist/gsap.min.js", od / "vendor/gsap.min.js")
    (od / "hyperframes.json").write_text(json.dumps({"name": "nikita23"}))
    h, js = [], ['tl.set("#nd, #cm, #cm2, #fol, #hand", {opacity: 0}, 0);']
    A = js.append

    def group(gid, t0, t1, inner, fade=0.2):
        h.append(f'<div class="g" id="{gid}">{inner}</div>')
        if t0 > 0: A(f'tl.set("#{gid}", {{opacity: 0}}, 0); tl.to("#{gid}", {{opacity: 1, duration: {fade}}}, {t0:.3f});')
        A(f'tl.to("#{gid}", {{opacity: 0, duration: {fade}}}, {t1 - fade:.3f});')

    def pop(sel, t, s0=0.5, d=0.4):
        A(f'tl.set("{sel}", {{opacity: 0}}, 0); tl.fromTo("{sel}", {{opacity: 0, scale: {s0}}}, {{opacity: 1, scale: 1, duration: {d}, ease: "back.out(2.2)", immediateRender: false}}, {t:.3f});')

    def bounce(sel, t):
        A(f'tl.fromTo("{sel}", {{scale: 1}}, {{scale: 1.14, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false}}, {t:.3f});')

    # S1 hook (on screen from frame 1)
    s0, s1 = SEC[1]
    group("hk", 0, s1, f'<div id="hq" class="c an" style="top:262px;font-size:104px;line-height:1.05"><span id="hpu" class="box" style="background:{PU}">PUSH</span> या '
                       f'<span id="hpl" class="box" style="background:{PL}">PULL</span>?<span id="htk" class="tick">✓</span></div>'
                       '<div class="c" style="top:420px"><span class="dk">दरवाज़े को अपनी तरफ़ खींचना 🚪</span></div>'
                       '<div id="h90" class="c sh" style="top:520px;font:800 36px/1.2 J;color:#fff">90% लोग यहाँ confuse होते हैं 😬</div>'
                       '<div id="hlr" class="c" style="top:520px"><span class="btn" style="background:#fff;color:#111;font-size:34px">आज दोनों का meaning सीखते हैं 📚</span></div>')
    A('tl.set("#htk, #hlr", {opacity: 0}, 0);')
    A(f'tl.fromTo("#htk", {{opacity: 0, scale: 0.2, rotation: -40}}, {{opacity: 1, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(3)", immediateRender: false}}, {HOOK["ans"]:.3f});')
    A(f'tl.to("#hpu", {{opacity: 0.35, duration: 0.25}}, {HOOK["ans"]:.3f}); tl.fromTo("#hpl", {{scale: 1}}, {{scale: 1.16, duration: 0.3, ease: "back.out(3)", immediateRender: false}}, {HOOK["ans"]:.3f});')
    A(f'tl.to("#h90", {{opacity: 0, duration: 0.2}}, {HOOK["learn"] - 0.2:.3f});')
    pop("#hlr", HOOK["learn"])
    # S2 black and white retention
    s0, s1 = SEC[2]
    group("bw", s0, s1, f'<div id="b1" class="c an" style="top:270px;font-size:96px;line-height:1.05">END तक <span class="box" style="background:{YE};color:#111">देखिए</span> 👀</div>'
                        f'<div id="b2" class="c" style="top:420px"><span class="btn" style="background:{PK};font-size:48px;padding:18px 34px">Comment “PDF” 📩</span></div>'
                        '<div id="b3" class="c sh" style="top:530px;font:800 38px/1.3 J;color:#fff">Push / Pull quizzes सीधे DM में ✍️</div>'
                        '<div id="b4" class="c" style="top:1330px"><span class="dk" style="font-size:44px">Push और Pull में कभी doubt नहीं 💯</span></div>', fade=0.12)
    pop("#b1", BWT["end"]); pop("#b2", BWT["pdf"]); pop("#b3", BWT["dm"], 0.8); pop("#b4", BWT["doubt"], 0.7)

    # S3 PUSH / S4 PULL
    def teach(gid, d, word, col, mean, svg, tk):
        s0, s1 = SEC[tk]
        ex = "".join(f'<div id="{gid}x{k}" class="c an" style="top:1340px;font-size:84px;line-height:1.1"><span class="box" style="background:{col}">{v}</span> {rest}</div>'
                     f'<div id="{gid}m{k}" class="c" style="top:1460px"><span class="dk" style="font-size:34px;padding:8px 20px">{hi}</span></div>'
                     for k, (t, v, rest, hi) in enumerate(d["ex"]))
        group(gid, s0, s1, f'<div id="{gid}t" class="c an" style="top:262px;font-size:150px;line-height:1"><span class="box" style="background:{col}">{word}</span></div>'
                           f'<div id="{gid}p" class="c" style="top:450px"><span class="dk">{mean}</span></div>'
                           f'<div id="{gid}g" class="c" style="top:1170px">{svg}</div>{ex}')
        pop(f"#{gid}t", d["title"], 0.4, 0.45); pop(f"#{gid}p", d["pill"], 0.8); bounce(f"#{gid}t", d["bounce"])
        sign = 1 if word == "PUSH" else -1
        A(f'tl.set("#{gid}g", {{opacity: 0}}, 0); tl.to("#{gid}g", {{opacity: 1, duration: 0.2}}, {d["move"]:.3f});')
        A(f'tl.fromTo("#{gid}g .obj", {{x: {-70 * sign}}}, {{x: {50 * sign}, duration: 0.7, ease: "power3.out", immediateRender: false}}, {d["move"]:.3f});')
        A(f'tl.fromTo("#{gid}g .spd", {{opacity: 0, x: {-30 * sign}}}, {{opacity: 1, x: 0, duration: 0.35, immediateRender: false}}, {d["move"]:.3f});')
        A(f'tl.fromTo("#{gid}g .arw", {{opacity: 0}}, {{opacity: 1, duration: 0.3, repeat: 5, yoyo: true, immediateRender: false}}, {d["move"] + 0.3:.3f});')
        for k, (t, *_r) in enumerate(d["ex"]):
            nxt = d["ex"][k + 1][0] if k + 1 < len(d["ex"]) else s1
            pop(f"#{gid}x{k}", t, 0.6); pop(f"#{gid}m{k}", t + 0.25, 0.8)
            A(f'tl.to("#{gid}x{k}, #{gid}m{k}", {{opacity: 0, duration: 0.15}}, {nxt - 0.15:.3f});')
    teach("ps", PUSH, "PUSH", PU, "force लगाकर अपने से दूर करना", parcel(), 3)
    teach("pl", PULL, "PULL", PL, "अपनी तरफ़ खींचना", chair(), 4)
    # S5 rule
    s0, s1 = SEC[5]
    group("ru", s0, s1, f'<div id="rc" class="c" style="top:262px"><span class="btn" style="background:#fff;color:#111;font-size:32px;padding:10px 22px">📌 याद रखिए</span></div>'
                        f'<div id="r1" class="c an" style="top:330px;font-size:84px;line-height:1.05"><span class="box" style="background:{PU}">PUSH</span> = AWAY ➜</div>'
                        f'<div id="r1h" class="c" style="top:432px"><span class="dk" style="font-size:32px;padding:8px 20px">अपने आप से दूर · away from you</span></div>'
                        f'<div id="r2" class="c an" style="top:500px;font-size:84px;line-height:1.05"><span class="box" style="background:{PL}">PULL</span> = TOWARDS ⬅</div>'
                        f'<div id="r2h" class="c" style="top:602px"><span class="dk" style="font-size:32px;padding:8px 20px">अपनी तरफ़ · towards you</span></div>')
    pop("#rc", RULE["chip"], 0.8); pop("#r1", RULE["push"], 0.5); pop("#r1h", RULE["away"], 0.8); pop("#r2", RULE["pull"], 0.5); pop("#r2h", RULE["tow"], 0.8)
    # S6 English examples
    s0, s1 = SEC[6]
    inner = f'<div id="ec" class="c" style="top:262px"><span class="btn" style="background:#fff;color:#111;font-size:32px;padding:10px 22px">English examples 👇</span></div>'
    for k, e in enumerate(EX6):
        inner += (f'<div id="e{k}t" class="c an" style="top:262px;font-size:150px;line-height:1"><span class="box" style="background:{e["col"]}">{e["v"]}</span></div>'
                  f'<div id="e{k}p" class="c" style="top:450px"><span class="dk">{e["hi"]}</span></div>'
                  f'<div id="e{k}g" class="c" style="top:1170px">{chair() if e["g"] == "chair" else parcel()}</div>'
                  f'<div id="e{k}x" class="c an" style="top:1340px;font-size:84px;line-height:1.1"><span class="box" style="background:{e["col"]}">{e["v"]}</span> {e["rest"]}</div>')
    group("ex", s0, s1, inner)
    pop("#ec", s0 + 0.05, 0.8); A(f'tl.to("#ec", {{opacity: 0, duration: 0.15}}, {EX6[0]["t"] - 0.15:.3f});')
    for k, e in enumerate(EX6):
        end = EX6[k + 1]["t"] if k + 1 < len(EX6) else s1 + 0.1
        sign = -1 if e["g"] == "chair" else 1
        pop(f"#e{k}x", e["t"], 0.6); pop(f"#e{k}t", e["t"] + 0.05, 0.4, 0.45); pop(f"#e{k}p", e["m"], 0.8)
        A(f'tl.set("#e{k}g", {{opacity: 0}}, 0); tl.to("#e{k}g", {{opacity: 1, duration: 0.2}}, {e["m"]:.3f});')
        A(f'tl.fromTo("#e{k}g .obj", {{x: {-70 * sign}}}, {{x: {50 * sign}, duration: 0.7, ease: "power3.out", immediateRender: false}}, {e["m"]:.3f});')
        A(f'tl.fromTo("#e{k}g .spd", {{opacity: 0}}, {{opacity: 1, duration: 0.35, immediateRender: false}}, {e["m"]:.3f});')
        if k + 1 < len(EX6):
            A(f'tl.to("#e{k}t, #e{k}p, #e{k}g, #e{k}x", {{opacity: 0, duration: 0.15}}, {end - 0.15:.3f});')
    # follow nudge, end CTA, follow tap
    h.append(f'<div id="nd" class="c" style="top:1340px"><span class="btn" style="background:{PK};font-size:32px">🔔 Follow karo for daily English</span></div>'
             f'<div id="cm" class="c an" style="top:262px;font-size:92px;line-height:1.05">PDF <span class="box" style="background:{YE};color:#111">चाहिए?</span></div>'
             f'<div id="cm2" class="c" style="top:400px"><span class="btn" style="background:{PK};font-size:48px;padding:18px 34px">Comment “PDF” 📩</span></div>'
             f'<div id="fol" class="c" style="top:1300px"><span id="fb" class="btn" style="background:{PK};font-size:34px">👉 Follow karo · roz ek English trick</span></div>'
             '<div id="hand" style="left:740px;top:1320px;font-size:76px">👆</div>')
    js += [f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", immediateRender: false}}, {NUDGE[0]:.3f});',
           f'tl.to("#nd", {{opacity: 0, duration: 0.2}}, {NUDGE[1] - 0.2:.3f});',
           f'tl.fromTo("#cm", {{opacity: 0, scale: 0.5}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {CMT_T:.3f});',
           f'tl.fromTo("#cm2", {{opacity: 0, scale: 0.5}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.4)", immediateRender: false}}, {CMT_T + 0.2:.3f});',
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
        parts.append(f"[{i}:v]fps={FPS},select='{sel}',setpts=N/{FPS}/TB,setsar=1,format=yuv420p{',hue=s=0,eq=contrast=1.08' if tk in BW else ''},split[p{i}][q{i}];"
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
    out = HERE / "renders" / ("nikita23_preview.mp4" if preview else "nikita23_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{W}.webm"), "-i", str(HERE / "build" / "mix_n.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, SEC); sys.exit()
    if c == "prep": voice(); cues(); overlay(pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(pv)
    else: compose(pv)
