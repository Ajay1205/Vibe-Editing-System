"""Nikita 19 -- "Going to" (4 takes, 13 Dec). Full frame, every pause removed (cuts at energy edges, never inside a word),
alternating 1.00 / 1.08 punch per piece. Two looks (user picked A + B from board_opts):
  a  colour match  -- Hindi line on the wall, English on a white card; "ja rahi hoon" and "going to" share yellow,
                      the verb phrase shares mint ("dekhne" = "watch"), meaning pills under the card. Full length.
  b  plan timeline -- ABHI -> plan icon line above her head (a walker heads to the plan), English card with "going to"
                      blue and the V1 boxed; formula card AM / IS / ARE + GOING TO + V1. SHORT cut (user: one reel a few
                      seconds shorter): drops "Chaliye dekhte hain iske kuch examples" and the "walk" line from take 1.
Quiz at the end (answer never shown), follow nudge mid-reel, end screen with recap + comment + follow tap.

  python3 -I build.py prep <a|b> [--preview] ; python3 -I mix.py <st> ; hyperframes render overlay_<st> ; python3 -I build.py compose <st> [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita19" / "raw"
WORDS = json.load(open(ROOT / "footage" / "nikita19" / "words.json"))
FPS, SR, TAIL = 30, 48000, 3.9
ZOOMS, PIVOT = (1.0, 1.08), (0.5, 0.42)
RANGE = {1: (0.25, 13.58), 2: (0.12, 7.62), 3: (0.05, 7.98), 4: (0.08, 13.62)}
PRE, POST, MERGE = 0.07, 0.14, 0.30
ST = sys.argv[2] if len(sys.argv) > 2 else "a"
SHORT = ST == "b"
EXCLUDE = {1: [(4.6, 6.1), (11.3, 13.6)]} if SHORT else {}


def edl():
    out, pos = [], 0.0
    for tk, (lo, hi) in RANGE.items():
        ex = EXCLUDE.get(tk, [])
        segs = [(a, b) for a, b in WORDS[str(tk)]["seg"] if b > lo and a < hi and not any(a >= x0 and b <= x1 for x0, x1 in ex)]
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


# ---------------- content (source times per take) ----------------
# take, hindi onset, hindi html, english onset (None = she does not say it: shown as translation), english html, icon,
# meaning pills (hindi verb phrase = english verb) -- <g> = going to colour, <v> = verb-phrase colour
ITEMS = [(1, 3.24, "Main <v>bahar</v> <g>ja rahi hoon</g>", None, "I am <g>going</g> <v>out</v>.", "🚪", None),
         (1, 4.68, "Main <v>walk ke liye</v> <g>ja rahi hoon</g>", None, "I am <g>going</g> <v>for a walk</v>.", "🚶‍♀️", None),
         (1, 6.36, "Main <v>school</v> <g>ja rahi hoon</g>", None, "I am <g>going</g> to <v>school</v>.", "🏫", None),
         (2, 0.21, "Main <v>school</v> <g>ja rahi hoon</g>", 1.59, "I am <g>going to</g> <v>school</v>.", "🏫", None),
         (2, 3.81, "Main <v>khana khane</v> <g>ja rahi hoon</g>", 5.40, "I am <g>going to</g> <v>eat</v> the food.", "🍽️", ("khane", "eat")),
         (3, 0.12, "Main <v>movie dekhne</v> <g>ja rahi hoon</g>", 1.53, "I am <g>going to</g> <v>watch</v> a movie.", "🎬", ("dekhne", "watch")),
         (3, 4.02, "Main mere <v>friend se milne</v> <g>ja rahi hoon</g>", 5.79, "I am <g>going to</g> <v>meet</v> my friend.", "☕", ("milne", "meet"))]
if SHORT: ITEMS = [it for it in ITEMS if it[1] != 4.68]
HOOK_END = T(1, 3.24)
LIST_END = T(1, 7.77)                     # take-1 list ends, "in sentences mein ... going to"
SENT_END = T(1, 11.34)                    # "chaliye dekhte hain examples" (full only)
EX_START = T(2, 0.21)
RULE = dict(a=T(4, 0.15), q=T(4, 1.2), going=T(4, 5.06), first=T(4, 6.06), end=T(4, 8.43))
QUIZ = dict(a=T(4, 8.43), hi=T(4, 10.77), ask=T(4, 12.06))
NUDGE = (T(3, 0.12), T(3, 0.12) + 2.5)
READ_HOLD = 0.7


def item_times():
    """[(hindi_t, english_t, top_end, card_end)] in output time."""
    out = []
    for i, it in enumerate(ITEMS):
        tk, h, _, e, *_ = it
        ht = T(tk, h); et = T(tk, e) if e is not None else ht + 0.35
        if i + 1 < len(ITEMS):
            n = ITEMS[i + 1]; nh = T(n[0], n[1])
            ne = T(n[0], n[3]) if n[3] is not None else nh + 0.35
            top_end = nh
            card_end = min(nh + READ_HOLD, ne - 0.05)
        else:
            top_end = card_end = RULE["a"]
        if it[0] == 1 and (i + 1 == len(ITEMS) or ITEMS[i + 1][0] != 1):
            top_end = LIST_END; card_end = EX_START  # take-1 list stays through "in sentences mein ..."
        if it[0] == 1 and i + 1 < len(ITEMS) and ITEMS[i + 1][0] == 1:
            card_end = EX_START
        out.append((ht, et, top_end, card_end))
    return out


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
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / f"voice_raw_{ST}.wav")], input=x.tobytes(), check=True)


def cues(st):
    fx = [dict(name="whoosh-short", t=0.05, lu=-18)]
    for (ht, et, te, ce), it in zip(item_times(), ITEMS):
        fx.append(dict(name="click-soft", t=ht, lu=-17))
        fx.append(dict(name="pop", t=et - 0.02, lu=-15))
        if st == "b" and it[3] is not None: fx.append(dict(name="whoosh-short", t=et + 0.05, lu=-20))
    fx += [dict(name="whoosh-short", t=EX_START - 0.05, lu=-18), dict(name="whoosh-short", t=RULE["a"] - 0.05, lu=-17),
           dict(name="impact-bass-2", t=RULE["going"], lu=-14), dict(name="sparkle", t=RULE["first"], lu=-16),
           dict(name="whoosh", t=QUIZ["a"], lu=-17), dict(name="pop", t=QUIZ["hi"], lu=-15), dict(name="ping", t=QUIZ["ask"], lu=-16),
           dict(name="ping", t=NUDGE[0] + 0.1, lu=-17), dict(name="whoosh-short", t=CLIP - 0.05, lu=-16),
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
@font-face{font-family:A;src:url(fonts/anton.woff2)}
html,body{margin:0;background:transparent}*{box-sizing:border-box}#root{position:relative;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J}
.clip,.layer{position:absolute;inset:0}.layer>div{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 4px 18px rgba(0,0,0,.55),0 2px 4px rgba(0,0,0,.6)}
.cta{padding:22px 40px;border-radius:44px;font:800 44px/1 J;box-shadow:0 12px 30px rgba(0,0,0,.35);color:#fff}
.card{padding:24px 30px;border-radius:28px;background:#fff;box-shadow:0 16px 40px rgba(0,0,0,.35);color:#111}
#nudge,#end{z-index:30}
"""
Y, M, BL = "#FFD43B", "#5EEAD4", "#60A5FA"


def mk(html, st, where):
    """<g>/<v> markup -> styled spans. where: 'wall' (white text on the wall) or 'card' (black on white)."""
    if st == "a":
        g = f'<span style="background:{Y};color:#111;padding:0 12px;border-radius:12px;text-shadow:none">'
        v = f'<u style="text-decoration-color:{M};text-decoration-thickness:8px;text-underline-offset:10px">'
        return html.replace("<g>", g).replace("</g>", "</span>").replace("<v>", v).replace("</v>", "</u>")
    if where == "wall":
        return (html.replace("<g>", f'<span style="background:{BL};color:#0B1B33;padding:0 10px;border-radius:10px;text-shadow:none">')
                .replace("</g>", "</span>").replace("<v>", "").replace("</v>", ""))
    return (html.replace("<g>", '<span style="color:#2563EB">').replace("</g>", "</span>")
            .replace("<v>", '<span style="border:4px solid #111;border-radius:12px;padding:0 10px">').replace("</v>", "</span>"))


def hook(o, st):
    box = {"a": f"background:{Y};color:#111", "b": f"background:{BL};color:#0B1B33"}[st]
    o.clip("hk", 0, HOOK_END, 2, '<div id="hk1" class="c sh" style="top:262px;font:800 32px/1 J;letter-spacing:3px;color:#fff">ENGLISH MEIN</div>'
           f'<div id="hk2" class="c sh" style="top:318px;font:400 110px/1.05 A;color:#fff;white-space:nowrap"><span style="{box};padding:0 18px">GOING TO</span></div>'
           '<div id="hk3" class="c sh" style="top:448px;font:400 70px/1 A;color:#fff">KAB USE KAREIN? 🤔</div>')
    o.out("#hk .layer > div", HOOK_END)
    A = o.a
    A('tl.set("#hk2", {scale: 1}, 0);')
    A(f'tl.fromTo("#hk2", {{scale: 1}}, {{scale: 1.06, duration: 0.35, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false}}, 0.6);')
    o.pop("#hk3", 0.25, "y: 20", 0.3, "power3.out")
    card = (f'I am <span style="background:{Y};padding:0 10px;border-radius:10px">going to</span> ...?' if st == "a"
            else 'Plan bana liya? Toh bolo <span style="color:#2563EB">going to</span> 🗓️')
    o.clip("hkc", 0.5, HOOK_END, 3, f'<div id="hkcb" class="c card" style="top:1180px;font:800 46px/1.3 J">{card}</div>')
    o.pop("#hkcb", 0.5, "y: 30", 0.35); o.out("#hkcb", HOOK_END)


def items_a(o):
    A = o.a; tt = item_times()
    ex = [(it, t) for it, t in zip(ITEMS, tt) if it[0] != 1]
    t1 = [(it, t) for it, t in zip(ITEMS, tt) if it[0] == 1]
    # take-1 list: Hindi on the wall, English rows build up in one card
    for i, (it, (ht, et, te, ce)) in enumerate(t1):
        o.clip(f"h1_{i}", ht, te, 2, f'<div id="h1t{i}" class="c sh" style="top:300px;max-width:860px;font:800 60px/1.25 J;color:#fff">{mk(it[2], "a", "wall")}</div>')
        o.pop(f"#h1t{i}", ht, "y: -20", 0.3, "power3.out"); o.out(f"#h1t{i}", te)
    rows = "".join(f'<div id="r1_{i}" style="padding:8px 0;font:800 50px/1.2 J">{it[5]} {mk(it[4], "a", "card")}</div>' for i, (it, _) in enumerate(t1))
    o.clip("l1", t1[0][1][1], EX_START, 3, f'<div id="l1c" class="c card" style="top:1120px;width:860px;text-align:left"><div style="font:800 24px/1 J;letter-spacing:3px;color:#9CA3AF;margin-bottom:8px">ENGLISH MEIN</div>{rows}</div>')
    o.pop("#l1c", t1[0][1][1] - 0.05, "y: 30", 0.3, "power3.out"); o.out("#l1c", EX_START)
    for i, (it, (ht, et, te, ce)) in enumerate(t1):
        if i: o.pop(f"#r1_{i}", et, "x: -30", 0.3, "power3.out")
    # "in sentences mein hum GOING TO use karte hain"
    o.clip("sent", LIST_END, SENT_END if not SHORT else EX_START, 2, f'<div id="sn1" class="c sh" style="top:300px;font:800 44px/1.2 J;color:#fff">In sentences mein</div>'
           f'<div id="sn2" class="c sh" style="top:370px;font:400 110px/1.05 A;color:#fff"><span style="background:{Y};color:#111;padding:0 18px">GOING TO</span> ✨</div>')
    o.pop("#sn1", LIST_END, "y: -16", 0.3, "power3.out"); o.pop("#sn2", T(1, 9.0), "scale: 1.5", 0.3, "back.out(1.6)")
    if not SHORT:
        o.clip("exl", SENT_END, EX_START, 2, '<div id="exl1" class="c sh" style="top:330px;font:400 96px/1 A;color:#fff">CHALIYE EXAMPLES 👇</div>')
        o.pop("#exl1", SENT_END, "scale: 1.4", 0.3, "back.out(1.6)")
    # examples
    for i, (it, (ht, et, te, ce)) in enumerate(ex):
        o.clip(f"hx{i}", ht, te, 2, f'<div class="c sh" style="top:262px;font:800 28px/1 J;letter-spacing:3px;color:#fff">HINDI</div>'
               f'<div id="hxt{i}" class="c sh" style="top:300px;max-width:860px;font:800 60px/1.25 J;color:#fff;text-wrap:balance">{mk(it[2], "a", "wall")}</div>'
               f'<div id="hxa{i}" class="c sh" style="top:{470 if len(it[2]) > 60 else 400}px;font:800 50px/1 J;color:#fff">⬇</div>')
        o.pop(f"#hxt{i}", ht, "y: -20", 0.3, "power3.out"); o.out(f"#hx{i} .layer > div", te)
        A(f'tl.fromTo("#hxa{i}", {{opacity: 0, y: -10}}, {{opacity: 1, y: 0, duration: 0.3, repeat: 3, yoyo: true, immediateRender: false}}, {et - 0.6:.3f});'); A(f'tl.set("#hxa{i}", {{opacity: 0}}, 0);')
        pills = f'<span style="padding:10px 18px;border-radius:30px;background:{Y};color:#111">ja rahi hoon = going to</span>'
        if it[6]: pills += f'<span style="padding:10px 18px;border-radius:30px;background:{M};color:#111">{it[6][0]} = {it[6][1]}</span>'
        o.clip(f"cx{i}", et, ce, 3, f'<div id="cxc{i}" class="c card" style="top:1150px;width:880px"><div style="font:800 24px/1 J;letter-spacing:3px;color:#9CA3AF;margin-bottom:12px">ENGLISH</div>'
               f'<div style="font:800 58px/1.25 J">{mk(it[4], "a", "card")}</div></div>'
               f'<div id="cxp{i}" class="c" style="top:1430px;display:flex;gap:16px;font:800 30px/1 J">{pills}</div>')
        o.pop(f"#cxc{i}", et - 0.03, "y: 30, scale: 0.9", 0.35); o.pop(f"#cxp{i}", et + 0.5, "y: 16", 0.3, "power3.out"); o.out(f"#cx{i} .layer > div", ce)
    # rule
    r = RULE
    o.clip("ru", r["a"], r["end"], 2, '<div id="ru1" class="c sh" style="top:262px;font:800 32px/1 J;letter-spacing:3px;color:#fff">📌 YAAD RAKHIYE</div>'
           '<div id="ru2" class="c sh" style="top:310px;font:800 54px/1.2 J;color:#fff">Going to se sentence banana ho?</div>'
           f'<div id="ru3" class="c sh" style="top:318px;font:400 110px/1.05 A;color:#fff;white-space:nowrap"><span style="background:{Y};color:#111;padding:0 18px">GOING TO</span> + V1</div>'
           '<div id="ru4" class="c sh" style="top:458px;font:800 40px/1.2 J;color:#fff">verb ki first form: eat · watch · meet</div>')
    o.pop("#ru1", r["a"], "y: -16", 0.3, "power3.out"); o.pop("#ru2", r["q"], "y: -16", 0.3, "power3.out"); o.out("#ru2", r["going"])
    o.pop("#ru3", r["going"], "scale: 1.5", 0.3, "back.out(1.6)"); o.pop("#ru4", r["first"], "y: 16", 0.3, "power3.out"); o.out("#ru .layer > div", r["end"])
    v = lambda w: f'<u style="text-decoration-color:{M};text-decoration-thickness:8px;text-underline-offset:10px">{w}</u>'
    gt = f'<span style="background:{Y};padding:0 10px;border-radius:10px">going to</span>'
    o.clip("ruc", r["first"], r["end"], 3, f'<div id="rucb" class="c card" style="top:1170px;width:880px;font:800 50px/1.4 J">I am {gt} {v("eat")} the food.<br>I am {gt} {v("watch")} a movie.<br>I am {gt} {v("meet")} my friend.</div>')
    o.pop("#rucb", r["first"] + 0.1, "y: 30", 0.35); o.out("#rucb", r["end"])


def items_b(o):
    A = o.a; tt = item_times()
    def tline(i, t0, t1, icon, lab, prog0, prog1, tmove, head):
        o.clip(f"tl{i}", t0, t1, 2, f'<div id="th{i}" class="c sh" style="top:262px;max-width:880px;font:800 40px/1.3 J;color:#fff;text-wrap:balance">{head}</div>'
               f'<div id="tw{i}" style="left:140px;right:140px;top:375px;height:170px">'
               f'<div style="position:absolute;left:0;right:0;top:60px;height:8px;border-radius:4px;background:rgba(255,255,255,.35)"></div>'
               f'<div id="tp{i}" style="position:absolute;left:0;width:{prog0}%;top:60px;height:8px;border-radius:4px;background:{BL}"></div>'
               f'<div style="position:absolute;left:-14px;top:46px;width:36px;height:36px;border-radius:50%;background:#fff;border:6px solid {BL}"></div>'
               f'<div class="sh" style="position:absolute;left:-30px;top:100px;font:800 28px/1 J;color:#fff">ABHI</div>'
               f'<div id="ti{i}" style="position:absolute;right:-30px;top:14px;width:104px;height:104px;border-radius:30px;background:#fff;font:64px/104px sans-serif;text-align:center;box-shadow:0 10px 24px rgba(0,0,0,.3)">{icon}</div>'
               f'<div class="sh" style="position:absolute;right:-40px;top:128px;font:800 28px/1 J;color:#fff;white-space:nowrap">{lab}</div>'
               f'<div id="tk{i}" style="position:absolute;left:{min(prog0, 88)}%;top:30px;margin-left:-34px;font:60px/1 sans-serif">🚶‍♀️</div></div>')
        o.pop(f"#th{i}", t0, "y: -16", 0.3, "power3.out"); o.pop(f"#ti{i}", t0 + 0.1, "scale: 0.3", 0.35)
        A(f'tl.to("#tp{i}", {{width: "{prog1}%", duration: 0.9, ease: "power2.inOut"}}, {tmove:.3f});')
        A(f'tl.to("#tk{i}", {{left: "{min(prog1, 88)}%", duration: 0.9, ease: "power2.inOut"}}, {tmove:.3f});')
        o.out(f"#tl{i} .layer > div", t1)
    t1 = [(it, t) for it, t in zip(ITEMS, tt) if it[0] == 1]
    ex = [(it, t) for it, t in zip(ITEMS, tt) if it[0] != 1]
    for i, (it, (ht, et, te, ce)) in enumerate(t1):
        tline(f"a{i}", ht, te, it[5], "JAGAH", 0, 88, ht + 0.2, mk(it[2], "b", "wall"))
    rows = "".join(f'<div id="r1_{i}" style="padding:8px 0;font:800 50px/1.2 J">{it[5]} {mk(it[4], "b", "card")}</div>' for i, (it, _) in enumerate(t1))
    o.clip("l1", t1[0][1][1], EX_START, 3, f'<div id="l1c" class="c card" style="top:1120px;width:860px;text-align:left"><div style="font:800 24px/1 J;letter-spacing:3px;color:#9CA3AF;margin-bottom:8px">ENGLISH MEIN</div>{rows}</div>')
    o.pop("#l1c", t1[0][1][1] - 0.05, "y: 30", 0.3, "power3.out"); o.out("#l1c", EX_START)
    for i, (it, (ht, et, te, ce)) in enumerate(t1):
        if i: o.pop(f"#r1_{i}", et, "x: -30", 0.3, "power3.out")
    o.clip("sent", LIST_END, SENT_END if not SHORT else EX_START, 2, f'<div id="sn1" class="c sh" style="top:300px;font:800 44px/1.2 J;color:#fff">In sentences mein</div>'
           f'<div id="sn2" class="c sh" style="top:370px;font:400 110px/1.05 A;color:#fff"><span style="background:{BL};color:#0B1B33;padding:0 18px">GOING TO</span> ✨</div>')
    o.pop("#sn1", LIST_END, "y: -16", 0.3, "power3.out"); o.pop("#sn2", T(1, 9.0), "scale: 1.5", 0.3, "back.out(1.6)")
    for i, (it, (ht, et, te, ce)) in enumerate(ex):
        tline(f"x{i}", ht, te, it[5], "PLAN", 8, 88, et - 0.1, "🗓️ PLAN: " + mk(it[2], "b", "wall"))
        sub = f'going to + <b style="color:#111">V1</b> ({it[6][1]})' if it[6] else "going to + jagah (place)"
        o.clip(f"cx{i}", et, ce, 3, f'<div id="cxc{i}" class="c card" style="top:1150px;width:880px"><div style="font:800 58px/1.25 J">{mk(it[4], "b", "card")}</div>'
               f'<div style="margin-top:12px;font:600 32px/1 J;color:#6B7280">{sub}</div></div>')
        o.pop(f"#cxc{i}", et - 0.03, "y: 30, scale: 0.9", 0.35); o.out(f"#cxc{i}", ce)
    r = RULE
    tline("r", r["a"], r["end"], "🗓️", "PLAN", 0, 100, r["going"] - 0.3, "📌 YAAD RAKHIYE")
    o.clip("ruc", r["q"], r["end"], 3, '<div id="ruq" class="c card" style="top:1170px;font:800 48px/1.3 J">Going to se sentence banana ho? 🤔</div>'
           f'<div id="ruf" class="c" style="top:1150px;padding:26px 40px;border-radius:28px;background:#0B1B33;border:3px solid {BL};text-align:center">'
           f'<div style="font:400 74px/1 A;color:#fff">AM / IS / ARE + <span style="color:{BL}">GOING TO</span> + V1</div>'
           '<div id="rus" style="margin-top:14px;font:600 34px/1.2 J;color:#CBD5E1">V1 = verb ki first form: eat · watch · meet</div></div>')
    o.pop("#ruq", r["q"], "y: 30", 0.35); o.out("#ruq", r["going"])
    o.pop("#ruf", r["going"], "scale: 1.3", 0.35, "back.out(1.6)"); o.pop("#rus", r["first"], "y: 12", 0.3, "power3.out"); o.out("#ruc .layer > div", r["end"])


def quiz(o, st):
    q = QUIZ
    acc = Y if st == "a" else BL
    o.clip("qz", q["a"], CLIP, 4, '<div id="qz1" class="c sh" style="top:262px;font:800 34px/1 J;letter-spacing:3px;color:#fff">🧠 QUIZ · AAPKI BAARI</div>'
           '<div id="qz2" class="c sh" style="top:305px;font:800 48px/1.2 J;color:#fff">Iska translation comment karo 👇</div>'
           f'<div id="qz3" class="c sh" style="top:310px;font:800 72px/1.2 J;color:#fff">"Main <span style="background:{acc};color:#111;padding:0 10px;border-radius:10px;text-shadow:none">sone</span> ja rahi hoon" 😴</div>')
    o.pop("#qz1", q["a"], "y: -16", 0.3, "power3.out"); o.pop("#qz2", q["a"] + 0.15, "y: -16", 0.3, "power3.out"); o.out("#qz2", q["hi"])
    o.pop("#qz3", q["hi"], "scale: 1.4", 0.35, "back.out(1.6)")
    o.clip("qzc", q["ask"], CLIP, 5, '<div id="qzcb" class="c card" style="top:1170px;text-align:center"><div style="font:800 40px/1.2 J">English mein kaise bolenge? 🤔</div>'
           '<div id="qzb" style="display:inline-block;margin-top:16px;padding:8px 40px;border:5px dashed #111;border-radius:18px;font:800 56px/1 J">? ? ?</div>'
           '<div style="margin-top:14px;font:800 34px/1 J;color:#E1306C">Comment karo 👇</div></div>')
    o.pop("#qzcb", q["ask"], "y: 30", 0.35)
    o.a(f'tl.to("#qzb", {{scale: 1.08, duration: 0.45, yoyo: true, repeat: {int((CLIP - q["ask"]) / 0.45)}, ease: "sine.inOut"}}, {q["ask"] + 0.4:.3f});')
    o.out("#qz .layer > div", CLIP); o.out("#qzcb", CLIP)


def common(o, st):
    A = o.a
    o.clip("nudge", NUDGE[0], NUDGE[1], 8, '<div class="c cta" id="nd" style="top:1040px;font-size:34px;padding:16px 30px;background:#E1306C">🔔 Follow karo · roz ek English trick</div>', z=30)
    o.pop("#nd", NUDGE[0]); o.out("#nd", NUDGE[1])
    s = CLIP
    acc = f"background:{Y};color:#111" if st == "a" else f"background:{BL};color:#0B1B33"
    gt = f'<span style="{acc};padding:0 8px;border-radius:8px">going to</span>'
    rows = "".join(f'<div style="padding:12px 0;border-top:2px solid #E5E7EB;font:800 36px/1.2 J">{ic} I am {gt} <b>{v}</b> {rest}</div>'
                   for ic, v, rest in (("🍽️", "eat", "the food."), ("🎬", "watch", "a movie."), ("☕", "meet", "my friend.")))
    o.clip("end", s, DUR + 0.1, 9, f'<div class="c" id="rc" style="top:280px;width:960px;padding:26px 30px 16px;border-radius:30px;background:#fff;box-shadow:0 18px 50px rgba(0,0,0,.45);text-align:left">'
           f'<div style="text-align:center;font:800 40px/1 J;margin-bottom:16px">📌 SAVE KARO · <span style="{acc};padding:2px 12px;border-radius:8px">GOING TO + V1</span></div>{rows}'
           '<div style="padding:14px 0 4px;border-top:2px solid #E5E7EB;font:800 34px/1.2 J;text-align:center">🧠 "Main sone ja rahi hoon" → <span style="border:4px dashed #111;border-radius:12px;padding:0 14px">?</span></div></div>'
           '<div class="c cta" id="c1" style="top:1080px;background:#111827">Answer comment karo 👇</div>'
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
    (od / "hyperframes.json").write_text(json.dumps({"name": f"nikita19_{st}"}))
    o = O()
    hook(o, st); {"a": items_a, "b": items_b}[st](o); quiz(o, st); common(o, st)
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{chr(10).join(o.els)}
</div></div><script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(o.js)}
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


def compose(st, preview):
    ins, fc = base(preview)
    k = len(RANGE)
    fc += (f";[vv]tpad=stop_mode=clone:stop_duration={TAIL},gblur=sigma={17 if preview else 34}:enable='gte(t,{CLIP:.3f})'[her];"
           f"[{k}:v]format=yuva420p[o];[her][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    W = 1080 if preview else 2160
    out = HERE / "renders" / (f"nikita19_{st}_preview.mp4" if preview else f"nikita19_{st}_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{st}_{W}.webm"), "-i", str(HERE / "build" / f"mix_{st}.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "edl":
        for e in E: print(e["take"], f'{e["a"]:.3f}-{e["b"]:.3f}', f'-> {e["start"]:.3f}-{e["end"]:.3f}', "z" if e["z"] else "")
        print("clip", CLIP, "dur", DUR, [tuple(round(x, 2) for x in t) for t in item_times()]); sys.exit()
    if c == "prep": voice(); cues(ST); overlay(ST, pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(ST, pv)
    else: compose(ST, pv)
