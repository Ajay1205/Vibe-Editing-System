"""Nikita 18 -- "Me too vs Me neither" (takes 2-5, 11 Dec). Full frame (user: no more half/half screen), every pause and
break removed (cuts at energy edges, never inside a word), alternating 1.00 / 1.08 punch on every cut so the jump cuts read
as edits. Three looks on the same cut:
  a  text thread  -- her line as a chat message with a NEGATIVE / POSITIVE tag, the friend's reply bubble turns red X / green tick
  b  bold equation -- "NEGATIVE + NEGATIVE REPLY = ME NEITHER" in Anton above her head + bold subtitles of everything she says
  c  sticky notes  -- "YOU SAY" yellow note + "FRIEND" note (red marker circle when wrong), handwritten rule card at the desk
Quiz at the end (answer never shown), follow nudge mid-reel, end screen (recap + comment + follow tap) over her blurred last frame.

  python3 -I build.py prep <a|b|c> [--preview] ; python3 -I mix.py <st> ; hyperframes render overlay_<st> ; python3 -I build.py compose <st> [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita18" / "raw"
WORDS = json.load(open(ROOT / "footage" / "nikita18" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.9
ZOOMS, PIVOT = (1.0, 1.08), (0.5, 0.42)
RANGE = {2: (0.55, 17.32), 3: (0.10, 8.32), 4: (0.20, 12.66), 5: (0.0, 5.62)}
PRE, POST, MERGE = 0.07, 0.14, 0.30


def edl():
    """Pieces (take, a, b) on the 30 fps grid: energy segments padded, gaps shorter than MERGE kept, longer ones cut."""
    out, pos, k = [], 0.0, 0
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
CLIP = E[-1]["end"]; DUR = round(CLIP + TAIL, 3)


def T(tk, s):
    """Source time in take tk -> output time (snaps forward to the next kept piece if s falls in a removed gap)."""
    for e in E:
        if e["take"] != tk: continue
        if s < e["a"]: return round(e["start"], 3)
        if s <= e["b"]: return round(e["start"] + s - e["a"], 3)
    return round(max(e["end"] for e in E if e["take"] == tk), 3)


# ---------------- content (all times = source times in each take) ----------------
NEG, POS = "−", "+"
R = [dict(stmt="I don't like eating chocolates.", sign=NEG, a=T(2, 0.59), b=T(3, 0.12), tag=T(2, 11.38), rule=T(2, 14.10),
          rep=[("Me too", None, T(2, 2.79)), ("Me too", False, T(2, 9.16)), ("Me neither", True, T(2, 16.18))]),
     dict(stmt="I don't like traveling.", sign=NEG, a=T(3, 2.10), b=T(4, 0.2), tag=T(3, 2.32), rule=T(3, 7.47),
          rep=[("Me neither", True, T(3, 7.47))]),
     dict(stmt="I like to have coffee.", sign=POS, a=T(4, 6.10), b=T(5, 0.0), tag=T(4, 6.10), rule=T(4, 3.64),
          rep=[("Me too", True, T(4, 11.92))]),
     dict(stmt="I want to improve my English.", sign=None, a=T(5, 3.60), b=CLIP, tag=None, rule=None,
          rep=[("?", "quiz", T(5, 4.30))])]
LABELS = [("👀 Galti pakdo!", 0.0, T(2, 4.02)), ("🤔 Sahi reply kya hai?", T(2, 4.02), T(3, 0.12)), ("📝 EXAMPLE", T(3, 0.12), T(4, 0.2)),
          ("🙋‍♀️ ME TOO kab?", T(4, 0.2), T(5, 0.0)), ("🧠 QUIZ · aapka reply?", T(5, 0.0), CLIP)]
# chest line for a / c: (html, start, end, kind) kind 'rule' gets the answer colour
NOTES = [("Kya aapko friend ke reply mein kuch galat laga? 🤔", T(2, 4.02), T(2, 7.3), "n"),
         ("Usne <b>Me too</b> bola = galat ❌", T(2, 7.32), T(2, 10.14), "n"),
         ("Kyunki statement <b>negative</b> tha ➖", T(2, 10.14), T(2, 12.3), "n"),
         ("To reply bhi <b>negative</b> hona chahiye ➖", T(2, 12.3), T(2, 15.27), "n"),
         (("➖", "negative", "ME NEITHER"), T(2, 15.27), T(3, 0.12), "rule"),
         ("Friend ko bhi traveling <b>nahi</b> pasand", T(3, 3.93), T(3, 7.47), "n"),
         (("➖", "negative", "ME NEITHER"), T(3, 7.47), T(4, 0.2), "rule"),
         (("➕", "positive", "ME TOO"), T(4, 3.64), T(4, 7.8), "rule"),
         ("Friend ko bhi coffee pasand hai ☕", T(4, 7.8), T(4, 10.86), "n"),
         (("➕", "positive", "ME TOO"), T(4, 10.86), T(5, 0.0), "rule"),
         ("Reply <b>comment</b> mein dijiye 👇", T(5, 1.44), T(5, 3.60), "n"),
         ("<b>Me too</b> ya <b>Me neither</b>? Comment karo 👇", T(5, 4.30), CLIP, "n")]
# subtitles for b: (take, start, end, text) -- *word* = power word (yellow)
SUBS = [(2, 0.59, 2.75, "I *DON'T* LIKE EATING CHOCOLATES."), (2, 2.79, 3.9, "*ME TOO.*"), (2, 4.02, 5.12, "KYA AAPKO MERE FRIEND KE"),
        (2, 5.12, 7.2, "REPLY MEIN KUCH *GALAT* LAGA?"), (2, 7.32, 8.9, "USNE JO *ME TOO* BOLA"), (2, 8.9, 10.1, "YE *GALAT* THA."),
        (2, 10.14, 12.2, "KYUNKI MERA STATEMENT *NEGATIVE* THA."), (2, 12.3, 13.8, "TO MERE FRIEND KA REPLY"),
        (2, 13.8, 15.2, "BHI *NEGATIVE* AANA CHAHIYE."), (2, 15.27, 16.16, "USKA ANSWER HOGA"), (2, 16.16, 17.32, "*ME NEITHER.*"),
        (3, 0.12, 1.9, "AB ISKA EK EXAMPLE DEKHTE HAIN"), (3, 2.10, 3.8, "I *DON'T* LIKE TRAVELING."), (3, 3.93, 5.02, "AB AGAR MERE FRIEND KO"),
        (3, 5.02, 6.3, "BHI TRAVELING *NAHI* PASAND,"), (3, 6.36, 7.47, "TO WO BOLEGA"), (3, 7.47, 8.32, "*ME NEITHER.*"),
        (4, 0.2, 1.2, "AB *ME TOO*"), (4, 1.2, 2.9, "ISKA USE HUM TAB KARTE HAIN"), (4, 3.0, 4.22, "JAB HUM KOI *POSITIVE*"),
        (4, 4.22, 6.0, "STATEMENT BOLTE HAIN, JAISE"), (4, 6.10, 7.6, "I *LIKE* TO HAVE COFFEE."), (4, 7.8, 9.0, "AGAR MERE FRIEND KO BHI"),
        (4, 9.0, 10.7, "COFFEE PEENA PASAND HAI,"), (4, 10.86, 11.9, "TO WO BOLEGA"), (4, 11.9, 12.66, "*ME TOO.*"),
        (5, 0.0, 1.44, "AB JO MAIN SENTENCE BOLUNGI"), (5, 1.44, 3.5, "ISKA REPLY AAP *COMMENT* MEIN DIJIYE"),
        (5, 3.60, 5.62, "I WANT TO IMPROVE MY ENGLISH.")]
NUDGE = (T(4, 0.25), T(4, 0.25) + 2.5)
EMO = {"Me too": "🙋‍♀️", "Me neither": "🙅‍♀️"}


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


def cues(st):
    ins = {"a": "notification", "b": "whoosh-short", "c": "pop"}[st]
    fx = []
    for lab, a, b in LABELS[2:]: fx.append(dict(name="whoosh-short", t=max(0, a - 0.05), lu=-18))
    for r in R:
        fx.append(dict(name=ins, t=r["a"], lu=-16))
        if r["tag"] and r["tag"] - r["a"] > 0.5: fx.append(dict(name="click-soft", t=r["tag"], lu=-15))
        for txt, ok, t in r["rep"]:
            fx.append(dict(name={None: "pop", False: "error", True: "sparkle", "quiz": "pop"}[ok], t=t - 0.02, lu=-15 if ok is not None else -14))
    fx += [dict(name="ping", t=NUDGE[0] + 0.1, lu=-17), dict(name="whoosh-short", t=CLIP - 0.05, lu=-16),
           dict(name="click", t=round(CLIP + 2.75, 3), lu=-14), dict(name="chime", t=round(CLIP + 2.85, 3), lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": DUR, "sfx": fx}, open(HERE / "build" / f"cues_{st}.json", "w"), indent=1)


class O:
    def __init__(s): s.els, s.js = [], []
    def clip(s, i, a, b, tr, inner, z=None):
        st = f' style="z-index:{z}"' if z else ""
        s.els.append(f'<div id="{i}" class="clip"{st} data-start="{a:.3f}" data-duration="{max(.05, b - a):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    def a(s, line): s.js.append(line)
    def pop(s, sel, tt, frm="scale: 0.4", d=0.35, ease="back.out(2)"):
        s.a(f'tl.fromTo("{sel}", {{opacity: 0, {frm}}}, {{opacity: 1, scale: 1, x: 0, y: 0, rotation: 0, duration: {d}, ease: "{ease}", immediateRender: false}}, {tt:.3f});')
        s.a(f'tl.set("{sel}", {{opacity: 0}}, 0);')
    def out(s, sel, tt, d=0.15): s.a(f'tl.to("{sel}", {{opacity: 0, duration: {d}}}, {tt - d:.3f});')


CSS = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}@font-face{font-family:K;src:url(fonts/caveat700.woff2)}
html,body{margin:0;background:transparent}*{box-sizing:border-box}#root{position:relative;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J}
.clip,.layer{position:absolute;inset:0}.layer>div{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 4px 18px rgba(0,0,0,.55),0 2px 4px rgba(0,0,0,.6)}
.cta{padding:22px 40px;border-radius:44px;font:800 44px/1 J;box-shadow:0 12px 30px rgba(0,0,0,.35);color:#fff}
#nudge,#end{z-index:30}
"""
SIGNTAG = {NEG: ("➖ NEGATIVE", "#FEE2E2", "#DC2626"), POS: ("➕ POSITIVE", "#DCFCE7", "#15803D")}


def reply_states(r, last_t):
    """[(text, ok, t0, t1)] for each reply state in a round."""
    reps = r["rep"]
    return [(txt, ok, t, reps[i + 1][2] if i + 1 < len(reps) else last_t) for i, (txt, ok, t) in enumerate(reps)]


# ---------------- A: text thread ----------------
def style_a(o):
    A = o.a
    for i, (lab, a, b) in enumerate(LABELS):
        o.clip(f"lb{i}", a, b, 2, f'<div id="lbt{i}" class="sh" style="left:120px;top:262px;font:800 26px/1 J;letter-spacing:3px;color:#fff">{lab}</div>')
        o.pop(f"#lbt{i}", a + 0.02, "x: -30", 0.3, "power3.out")
    for k, r in enumerate(R):
        tag = ""
        if r["sign"]:
            tx, bg, fg = SIGNTAG[r["sign"]]
            tag = f'<span id="tg{k}" style="display:inline-block;margin-left:10px;padding:3px 10px;border-radius:10px;background:{bg};color:{fg}">{tx}</span>'
        o.clip(f"st{k}", r["a"], r["b"], 3, f'<div id="sb{k}" style="left:120px;top:305px;max-width:840px;padding:22px 28px;border-radius:34px 34px 34px 8px;background:rgba(255,255,255,.97);box-shadow:0 14px 34px rgba(0,0,0,.25);transform-origin:0 100%">'
               f'<div style="font:800 22px/1 J;color:#8A8F98;letter-spacing:2px;margin-bottom:8px">NIKITA{tag}</div><div style="font:800 46px/1.15 J;color:#111">{r["stmt"]}</div></div>')
        o.pop(f"#sb{k}", r["a"], "scale: 0.6, y: 30", 0.35)
        if tag: o.pop(f"#tg{k}", max(r["tag"], r["a"] + 0.2), "scale: 0.2", 0.3)
        o.out(f"#sb{k}", r["b"])
        first = r["rep"][0][2]
        if first - r["a"] > 1.0:  # friend typing
            o.clip(f"ty{k}", r["a"] + 0.7, first, 3, f'<div id="tyb{k}" style="right:120px;top:500px;padding:22px 30px;border-radius:34px 34px 8px 34px;background:#E5E7EB;display:flex;gap:10px">'
                   + "".join(f'<i class="dot{k}" style="width:18px;height:18px;border-radius:50%;background:#6B7280"></i>' for _ in range(3)) + '</div>')
            o.pop(f"#tyb{k}", r["a"] + 0.7, "scale: 0.5", 0.3)
            A(f'tl.to(".dot{k}", {{y: -10, duration: 0.25, yoyo: true, repeat: {max(1, int((first - r["a"] - 0.7) / 0.25) - 1)}, stagger: 0.08, ease: "sine.inOut"}}, {r["a"] + 0.8:.3f});')
        for j, (txt, ok, t0, t1) in enumerate(reply_states(r, r["b"])):
            idn = f"rp{k}_{j}"
            if ok == "quiz":
                body = (f'<div id="{idn}" style="right:120px;top:480px;padding:20px 34px;border-radius:34px 34px 8px 34px;border:5px dashed #fff;background:rgba(17,17,17,.55);font:800 58px/1 J;color:#fff">? ? ?</div>'
                        f'<div id="{idn}s" class="sh" style="right:130px;top:590px;font:800 28px/1 J;color:#fff">Me too ya Me neither? 👇</div>')
            else:
                col = {None: "#3B82F6", False: "#EF4444", True: "#22C55E"}[ok]
                badge = "" if ok is None else (f'<div id="{idn}b" style="right:96px;top:452px;width:64px;height:64px;border-radius:50%;background:#fff;color:{col};font:800 42px/64px J;text-align:center;box-shadow:0 6px 14px rgba(0,0,0,.25)">{"✓" if ok else "✕"}</div>')
                body = (f'<div id="{idn}" style="right:120px;top:480px;padding:20px 30px;border-radius:34px 34px 8px 34px;background:{col};box-shadow:0 14px 34px rgba(0,0,0,.25);font:800 58px/1 J;color:#fff;transform-origin:100% 100%">{txt} {EMO.get(txt, "")}</div>'
                        + badge + (f'<div id="{idn}s" class="sh" style="right:150px;top:585px;font:800 28px/1 J;color:#fff">Galat reply 😬</div>' if ok is False else ""))
            o.clip(idn + "c", t0, t1 if t1 < r["b"] else r["b"], 4, body)
            if ok is False:  # same bubble turns red: shake instead of a new pop
                A(f'tl.fromTo("#{idn}", {{x: -14}}, {{x: 0, duration: 0.4, ease: "elastic.out(1.2,0.3)", immediateRender: false}}, {t0:.3f});')
                o.pop(f"#{idn}b", t0, "scale: 0.2", 0.3); o.pop(f"#{idn}s", t0 + 0.15, "y: -10", 0.25, "power2.out")
            else:
                o.pop(f"#{idn}", t0, "scale: 0.4, y: 30", 0.35)
                if ok: o.pop(f"#{idn}b", t0 + 0.15, "scale: 0.2", 0.3)
                if ok == "quiz":
                    o.pop(f"#{idn}s", t0 + 0.3, "y: -10", 0.25, "power2.out")
                    A(f'tl.to("#{idn}", {{scale: 1.06, duration: 0.45, yoyo: true, repeat: {int((CLIP - t0) / 0.45)}, ease: "sine.inOut"}}, {t0 + 0.4:.3f});')
            if t1 >= r["b"]: o.out(f"#{idn}c .layer > div", r["b"])
    for i, (txt, a, b, kind) in enumerate(NOTES):
        if kind == "rule":
            sg, word, ans = txt
            html = f'{sg} {word} statement → <span style="color:#4ADE80">{ans}</span>'
        else:
            html = txt.replace("<b>", '<span style="color:#FDE047">').replace("</b>", "</span>")
        o.clip(f"nt{i}", a, b, 5, f'<div id="ntb{i}" class="c" style="top:1440px;max-width:860px;padding:16px 30px;border-radius:22px;background:rgba(17,17,17,.82);font:800 40px/1.2 J;color:#fff;text-wrap:balance">{html}</div>')
        o.pop(f"#ntb{i}", a + 0.02, "y: 24", 0.3, "power3.out"); o.out(f"#ntb{i}", b)


# ---------------- B: bold equation + subtitles ----------------
def style_b(o):
    A = o.a
    box = lambda txt, bg, strike=False: (f'<span style="display:inline-block;padding:4px 26px;background:{bg};color:#111;transform:rotate(-2deg);'
                                        + ("text-decoration:line-through;text-decoration-color:#EF4444;text-decoration-thickness:14px" if strike else "") + f'">{txt}</span>')
    # top states: (t0, t1, header, big html, sub line)
    S = [(0.0, R[0]["rep"][0][2], "", box("GALTI PAKDO 👀", "#FFD43B").replace("<span style=\"", "<span style=\"font-size:112px;"), "")]
    r = R[0]; rp = r["rep"]
    S += [(rp[0][2], rp[1][2], "FRIEND KA REPLY 🙋‍♀️", box("ME TOO", "#fff") + " ?", ""),
          (rp[1][2], r["tag"], "FRIEND KA REPLY", box("ME TOO", "#fff", True) + " ❌", "Galat reply! 😬"),
          (r["tag"], r["rule"], "👎 NEGATIVE STATEMENT", box("ME TOO", "#fff", True) + " ❌", "Statement negative tha 🤔"),
          (r["rule"], rp[2][2], "👎 NEGATIVE + 👎 REPLY", "= " + box("?", "#fff"), ""),
          (rp[2][2], r["b"], "👎 NEGATIVE + 👎 REPLY", "= " + box("ME NEITHER", "#FFD43B"), "")]
    r = R[1]
    S += [(R[0]["b"], r["tag"], "📝 EXAMPLE", "", ""),
          (r["tag"], r["rep"][0][2], "👎 NEGATIVE + 👎 REPLY", "= " + box("?", "#fff"), ""),
          (r["rep"][0][2], r["b"], "👎 NEGATIVE + 👎 REPLY", "= " + box("ME NEITHER", "#FFD43B"), "")]
    r = R[2]
    S += [(R[1]["b"], r["rule"], "🙋‍♀️ ME TOO KAB?", "", ""),
          (r["rule"], r["rep"][0][2], "👍 POSITIVE + 👍 REPLY", "= " + box("?", "#fff"), ""),
          (r["rep"][0][2], r["b"], "👍 POSITIVE + 👍 REPLY", "= " + box("ME TOO", "#FFD43B"), "")]
    r = R[3]
    S += [(R[2]["b"], r["rep"][0][2], "COMMENT MEIN REPLY KARO 👇", box("🧠 QUIZ", "#FFD43B"), ""),
          (r["rep"][0][2], CLIP, "🧠 QUIZ · AAPKA REPLY?", "= " + box("? ? ?", "#fff"), "Me too ya Me neither? Comment karo 👇")]
    prev_big = None
    for i, (t0, t1, hd, big, sub) in enumerate(S):
        h = ""
        if hd: h += f'<div id="eh{i}" class="c sh" style="top:262px;font:800 34px/1 J;letter-spacing:3px;color:#fff">{hd}</div>'
        if big: h += f'<div id="eb{i}" class="c sh" style="top:318px;font:400 140px/1 A;color:#fff;white-space:nowrap">{big}</div>'
        if sub: h += f'<div id="es{i}" class="c sh" style="top:500px;font:800 40px/1 J;color:#fff">{sub}</div>'
        o.clip(f"eq{i}", t0, t1, 3, h)
        if hd: A(f'tl.fromTo("#eh{i}", {{opacity: 0}}, {{opacity: 1, duration: 0.15, immediateRender: false}}, {t0:.3f});')
        if big and big != prev_big: o.pop(f"#eb{i}", t0, "scale: 1.5", 0.3, "back.out(1.6)")
        elif big: A(f'tl.set("#eb{i}", {{opacity: 1}}, {t0:.3f});')
        if sub: o.pop(f"#es{i}", t0 + 0.1, "y: -12", 0.25, "power2.out")
        prev_big = big
    for i, (tk, a, b, txt) in enumerate(SUBS):
        a, b = T(tk, a), T(tk, b)
        # *...* marks power words (may span two tokens: "*ME TOO.*")
        html, on = [], False
        for w in txt.split():
            s = w.startswith("*"); e = "*" in w[1:] if s else "*" in w
            if s: on = True
            html.append(f'<span style="color:{"#FFD43B" if on else "#fff"}">{w.replace("*", "")}</span>')
            if e: on = False
        o.clip(f"sb{i}", a, b, 6, f'<div id="sbt{i}" class="c" style="top:1400px;max-width:860px;font:800 58px/1.15 J;color:#fff;-webkit-text-stroke:10px #111;paint-order:stroke fill;text-wrap:balance">{" ".join(html)}</div>')
        o.pop(f"#sbt{i}", a, "scale: 0.85", 0.18, "back.out(2)")


# ---------------- C: sticky notes ----------------
def style_c(o):
    A = o.a
    for i, (lab, a, b) in enumerate(LABELS):
        o.clip(f"lb{i}", a, b, 2, f'<div id="lbt{i}" class="c sh" style="top:252px;font:700 50px/1 K;color:#fff">{lab}</div>')
        o.pop(f"#lbt{i}", a + 0.02, "y: -16", 0.3, "power3.out")
    for k, r in enumerate(R):
        sg = ""
        if r["sign"]:
            tx, bg, fg = SIGNTAG[r["sign"]]
            sg = f'<span id="tg{k}" style="display:inline-block;margin-left:8px;padding:2px 10px;border-radius:8px;background:{fg};color:#fff">{tx}</span>'
        o.clip(f"st{k}", r["a"], r["b"], 3, f'<div id="sn{k}" style="left:110px;top:330px;width:450px;padding:24px 24px 28px;background:#FFE45C;transform:rotate(-3deg);box-shadow:0 18px 30px rgba(0,0,0,.28)">'
               '<i style="position:absolute;left:50%;top:-14px;width:120px;margin-left:-60px;height:30px;background:rgba(255,255,255,.6)"></i>'
               f'<div style="font:800 22px/1 J;letter-spacing:3px;color:rgba(0,0,0,.6);margin-bottom:10px">YOU SAY{sg}</div><div style="font:700 60px/1.02 K;color:#1a1a1a">{r["stmt"]}</div></div>')
        A(f'tl.fromTo("#sn{k}", {{opacity: 0, scale: 1.4, rotation: -12}}, {{opacity: 1, scale: 1, rotation: -3, duration: 0.3, ease: "power3.in", immediateRender: false}}, {r["a"]:.3f});')
        A(f'tl.set("#sn{k}", {{opacity: 0}}, 0);')
        if sg: o.pop(f"#tg{k}", max(r["tag"], r["a"] + 0.25), "scale: 0.2", 0.3)
        o.out(f"#sn{k}", r["b"])
        for j, (txt, ok, t0, t1) in enumerate(reply_states(r, r["b"])):
            idn = f"rn{k}_{j}"
            col = {None: "#BFE3FF", False: "#FFB4B4", True: "#9EF0C2", "quiz": "#FFFFFF"}[ok]
            mark = {None: "", False: " ✗", True: " ✓", "quiz": ""}[ok]
            t = "? ? ?" if ok == "quiz" else f"{txt}!"
            ring = (f'<svg id="{idn}r" style="position:absolute;left:615px;top:335px;overflow:visible" width="330" height="190"><ellipse cx="165" cy="95" rx="160" ry="80" fill="none" stroke="#E11D48" stroke-width="9" '
                    f'stroke-dasharray="800" stroke-dashoffset="800" transform="rotate(-6 165 95)"/></svg>') if ok is False else ""
            extra = (f'<div id="{idn}q" class="sh" style="left:610px;top:560px;font:700 44px/1 K;color:#fff">Me too ya Me neither? 👇</div>') if ok == "quiz" else ""
            o.clip(idn + "c", t0, min(t1, r["b"]), 4,
                   f'<div id="{idn}" style="left:610px;top:350px;width:360px;padding:24px 24px 28px;background:{col};transform:rotate(4deg);box-shadow:0 18px 30px rgba(0,0,0,.28)">'
                   '<i style="position:absolute;left:50%;top:-14px;width:110px;margin-left:-55px;height:30px;background:rgba(255,255,255,.6)"></i>'
                   f'<div style="font:800 22px/1 J;letter-spacing:3px;color:rgba(0,0,0,.6);margin-bottom:8px">FRIEND</div><div style="font:700 {66 if len(t) > 8 else 76}px/1.02 K;color:#1a1a1a">{t}{mark}</div></div>' + ring + extra)
            if ok is False:
                A(f'tl.set("#{idn}", {{opacity: 1}}, {t0:.3f});')
                A(f'tl.to("#{idn}r ellipse", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.45, ease: "power2.out"}}, {t0 + 0.05:.3f});')
            else:
                A(f'tl.fromTo("#{idn}", {{opacity: 0, scale: 1.4, rotation: 14}}, {{opacity: 1, scale: 1, rotation: 4, duration: 0.3, ease: "power3.in", immediateRender: false}}, {t0:.3f});')
                A(f'tl.set("#{idn}", {{opacity: 0}}, 0);')
            if ok == "quiz":
                o.pop(f"#{idn}q", t0 + 0.35, "y: -10", 0.25, "power2.out")
                A(f'tl.to("#{idn}", {{rotation: 1, duration: 0.5, yoyo: true, repeat: {int((CLIP - t0) / 0.5)}, ease: "sine.inOut"}}, {t0 + 0.4:.3f});')
            if t1 >= r["b"]: o.out(f"#{idn}c .layer > *", r["b"])
    for i, (txt, a, b, kind) in enumerate(NOTES):
        if kind == "rule":
            sg, word, ans = txt
            html = f'{sg} {word} → <span style="background:linear-gradient(transparent 55%,#FFE45C 55%)">{ans.lower()}</span>'
            fs = 66
        else:
            html = txt.replace("<b>", '<span style="background:linear-gradient(transparent 55%,#FFE45C 55%)">').replace("</b>", "</span>"); fs = 50
        o.clip(f"nt{i}", a, b, 5, f'<div id="ntb{i}" class="c" style="top:1440px;max-width:860px;padding:14px 30px 18px;background:#fff;transform:rotate(-1deg);box-shadow:0 12px 26px rgba(0,0,0,.25);font:700 {fs}px/1.05 K;color:#111;text-wrap:balance">{html}</div>')
        A(f'tl.fromTo("#ntb{i}", {{opacity: 0, y: 30, rotation: -4}}, {{opacity: 1, y: 0, rotation: -1, duration: 0.3, ease: "back.out(1.8)", immediateRender: false}}, {a + 0.02:.3f});')
        A(f'tl.set("#ntb{i}", {{opacity: 0}}, 0);'); o.out(f"#ntb{i}", b)


ACC = {"a": ("#3B82F6", "J"), "b": ("#FFD43B", "A"), "c": ("#FFE45C", "K")}


def common(o, st):
    A = o.a
    ny = 1250 if st == "b" else 1450
    o.clip("nudge", NUDGE[0], NUDGE[1], 8, f'<div class="c cta" id="nd" style="top:{ny}px;font-size:36px;padding:18px 32px;background:#E1306C">🔔 Follow karo · roz ek English trick</div>', z=30)
    o.pop("#nd", NUDGE[0]); o.out("#nd", NUDGE[1])
    s = CLIP; acc, fnt = ACC[st]
    row = lambda sg, col, stmt, ans: (f'<div style="display:flex;align-items:center;gap:16px;padding:16px 0;border-top:2px solid #E5E7EB">'
                                      f'<span style="flex:0 0 60px;height:60px;border-radius:50%;background:{col};color:#fff;font:800 40px/60px J;text-align:center">{sg}</span>'
                                      f'<span style="font:600 34px/1.15 J;color:#334155;flex:1">{stmt}</span><span style="font:800 40px/1 J;color:#111;white-space:nowrap">→ {ans}</span></div>')
    o.clip("end", s, DUR + 0.1, 9, f'<div class="c" id="rc" style="top:280px;width:960px;padding:26px 30px 14px;border-radius:30px;background:#fff;box-shadow:0 18px 50px rgba(0,0,0,.45);text-align:left">'
           f'<div style="text-align:center;font:800 38px/1 J;margin-bottom:16px">📌 SAVE KARO · <span style="background:{acc};{"color:#fff;" if st == "a" else ""}padding:2px 12px;border-radius:8px">ME TOO vs ME NEITHER</span></div>'
           + row("−", "#DC2626", "I don't like traveling.", "Me neither 🙅‍♀️") + row("+", "#16A34A", "I like to have coffee.", "Me too 🙋‍♀️")
           + '<div style="padding:16px 0 6px;border-top:2px solid #E5E7EB;font:800 36px/1.2 J;color:#111;text-align:center">🧠 "I want to improve my English." → <span style="border:4px dashed #111;border-radius:12px;padding:0 14px">?</span></div></div>'
           '<div class="c cta" id="c1" style="top:1080px;background:#111827">Aapka reply comment karo 👇</div>'
           '<div class="c cta" id="fb" style="top:1210px;background:#E1306C">👉 Follow karo · roz ek English trick</div>'
           '<div id="hdd" style="left:700px;top:1255px;font:96px/1 sans-serif">👆</div>', z=30)
    A(f'tl.fromTo("#rc", {{opacity: 0, y: 40, scale: 0.95}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)", immediateRender: false}}, {s + 0.1:.3f});')
    A('tl.set("#rc", {opacity: 0}, 0);')
    o.pop("#c1", s + 0.7); o.pop("#fb", s + 1.3)
    A(f'tl.fromTo("#hdd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out", immediateRender: false}}, {s + 2.1:.3f});')
    A('tl.set("#hdd", {opacity: 0}, 0);')
    A(f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.7:.3f});')
    A(f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💙", backgroundColor: "#111827"}}, {s + 2.8:.3f});')
    A(f'tl.to("#hdd", {{opacity: 0, duration: 0.3}}, {s + 3.2:.3f});')


def overlay(st, preview):
    W = 1080 if preview else 2160
    od = HERE / f"overlay_{st}"; od.mkdir(exist_ok=True)
    for sub, src in (("fonts", HERE / "fonts"), ("vendor", ROOT / "edits/nikita16/overlay/vendor")):
        if not (od / sub).exists(): shutil.copytree(src, od / sub)
    (od / "hyperframes.json").write_text(json.dumps({"name": f"nikita18_{st}"}))
    o = O()
    {"a": style_a, "b": style_b, "c": style_c}[st](o)
    common(o, st)
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{chr(10).join(o.els)}
</div></div><script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(o.js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page)


def base(preview):
    """Her picture: each take decoded once, kept frames selected, odd pieces punched in to 1.08 around the face."""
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


def compose(st, preview):
    W, H = (1080, 1920) if preview else (2160, 3840)
    ins, fc = base(preview)
    k = len(RANGE)
    fc += (f";[vv]tpad=stop_mode=clone:stop_duration={TAIL},gblur=sigma={17 if preview else 34}:enable='gte(t,{CLIP:.3f})'[her];"
           f"[{k}:v]format=yuva420p[o];[her][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / (f"nikita18_{st}_preview.mp4" if preview else f"nikita18_{st}_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{st}_{W}.webm"), "-i", str(HERE / "build" / f"mix_{st}.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR); sys.exit()
    st = sys.argv[2]; pv = "--preview" in sys.argv
    if c == "prep": voice(); cues(st); overlay(st, pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(st, pv)
    else: compose(st, pv)
