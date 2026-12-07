"""Nikita 17 -- "IN or ON? (vehicles)": take 1 quiz hook (I am ___ the train -> ON), take 2 big vehicles = ON (stand + walk,
examples), take 3 small vehicles = IN (only sit), take 4 her quiz (I am ___ the van, comment). User, 7 Dec: four editing
styles to compare, as low-res previews first:
  a = colour-coded rule (ON blue / IN orange, Anton titles above her head, white card at chest)
  c = picture it (drawn train where people stand + walk = ON, small car where you only sit = IN)
  d = black top half: her picture in the lower half, all animations big on black above
  r = copy of the user's reference reel (cream graph-paper panel, pastel tiles, numbered chips, white subtitle boxes with
      an orange key word, "YOUR TURN" quiz card + "COMMENT YOUR ANSWER")
Every style: hook readable on frame 1, follow nudge at the small-vehicles section, follow tap at the end. No grade.

  python3 -I build.py prep <s> [--preview] ; python3 -I mix.py ; hyperframes render overlay_<s> ; python3 -I build.py compose <s> [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita17" / "raw"
FPS, SR, TAIL = 30, 48000, 3.4
ZOOM, FACE_Y = 1.2, 0.42
SEGS = [(1, 0.25, 13.88), (2, 0.10, 23.24), (3, 0.30, 13.84), (4, 0.55, 6.45)]  # edges in silence (audio energy)
ONC, INC, INK = "#2563EB", "#F97316", "#111827"


def edl():
    out, t = [], 0.0
    for tk, a, b in SEGS:
        n = round((b - a) * FPS); out.append(dict(take=tk, a=a, n=n, start=t, end=t + n / FPS)); t += n / FPS
    return out


E = edl()
def T(seg, s): return round(E[seg]["start"] + s - E[seg]["a"], 3)
CLIP = E[-1]["end"]; DUR = CLIP + TAIL
# beats (output seconds)
B = dict(
    q_opts_in=T(0, 3.86), q_opts_on=T(0, 4.80), q_most=T(0, 5.92), q_most_in=T(0, 8.20), q_but=T(0, 9.52), q_reveal=T(0, 12.04),
    big=E[1]["start"], big_khade=T(1, 1.10), big_walk=T(1, 2.46), big_plane=T(1, 4.34), big_ship=T(1, 5.52), big_bus=T(1, 6.56),
    big_rule=T(1, 11.20), big_ON=T(1, 13.22), ex=[(T(1, a), T(1, b)) for a, b in ((16.30, 16.94), (18.26, 18.82), (20.06, 20.66), (21.74, 22.36))],
    small=E[2]["start"], small_car=T(2, 1.68), small_taxi=T(2, 3.12), sm_ex=[(T(2, 5.58), T(2, 6.06)), (T(2, 7.26), T(2, 7.98))],
    small_rule=T(2, 9.54), small_sit=T(2, 11.12), small_walk=T(2, 12.94),
    quiz=E[3]["start"], quiz_q=T(3, 1.17), quiz_on=T(3, 3.16), quiz_in=T(3, 4.12), quiz_cta=T(3, 4.84))
BIGV = [("🚆", "train"), ("✈️", "plane"), ("🚢", "ship"), ("🚌", "bus")]
SMALLV = [("🚗", "car"), ("🚕", "taxi")]
NUDGE = (B["small"] + 0.05, B["small"] + 2.6)


def voice():
    (HERE / "build").mkdir(exist_ok=True)
    parts = []
    for e in E:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{e['a']}", "-i", str(RAW / f"take_{e['take']}.mov"), "-t", f"{e['n'] / FPS:.4f}",
                              "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        L = int(round(e["n"] / FPS * SR)); x = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()[:L]
        x = np.vstack([x, np.zeros((L - len(x), 2), np.float32)])
        f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; parts.append(x)
    a = np.vstack(parts + [np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=a.tobytes(), check=True)


def cues():
    fx = [dict(name="whoosh-short", t=round(e["start"] - 0.08, 3), lu=-17) for e in E[1:]]
    fx += [dict(name="pop", t=B["q_opts_in"], lu=-14), dict(name="pop", t=B["q_opts_on"], lu=-14), dict(name="error", t=B["q_most_in"], lu=-18),
           dict(name="ping", t=B["q_reveal"], lu=-12), dict(name="click-soft", t=B["big_khade"], lu=-15), dict(name="click-soft", t=B["big_walk"], lu=-15),
           dict(name="pop", t=B["big_plane"], lu=-15), dict(name="pop", t=B["big_ship"], lu=-15), dict(name="pop", t=B["big_bus"], lu=-15),
           dict(name="impact-bass-1", t=B["big_ON"], lu=-13), dict(name="pop", t=B["small_car"], lu=-15), dict(name="pop", t=B["small_taxi"], lu=-15),
           dict(name="click-soft", t=B["small_sit"], lu=-15), dict(name="error", t=B["small_walk"], lu=-18), dict(name="ping", t=NUDGE[0] + 0.1, lu=-16),
           dict(name="pop", t=B["quiz_on"], lu=-14), dict(name="pop", t=B["quiz_in"], lu=-14), dict(name="ping", t=B["quiz_cta"], lu=-13),
           dict(name="click", t=round(CLIP + 2.35, 3), lu=-14), dict(name="chime", t=round(CLIP + 2.45, 3), lu=-15)]
    for a, b in B["ex"] + B["sm_ex"]:
        fx.append(dict(name="click-soft", t=b, lu=-15))
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


BASE_CSS = f"""@font-face{{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}}@font-face{{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}}
@font-face{{font-family:A;src:url(fonts/anton.woff2)}}
html,body{{margin:0;background:transparent}}*{{box-sizing:border-box}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J;color:#fff}}
.clip,.layer{{position:absolute;inset:0}}.layer>div{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 3px 4px rgba(0,0,0,.55),0 10px 30px rgba(0,0,0,.5)}}.st{{-webkit-text-stroke:9px {INK};paint-order:stroke fill}}
.box{{display:inline-block;line-height:1;padding:8px 18px 2px;border-radius:14px;-webkit-text-stroke:0;color:#fff}}.onb{{background:{ONC}}}.inb{{background:{INC}}}
.hl{{display:inline-block;padding:2px 14px 6px;border-radius:12px;color:#fff;line-height:1.1}}
.card{{left:70px;right:70px;padding:24px 28px;border-radius:28px;background:#fff;color:{INK};text-align:center;box-shadow:0 16px 40px rgba(0,0,0,.35)}}
.em{{font:84px/1 sans-serif;display:inline-block}}
.cta{{padding:22px 40px;border-radius:44px;font:800 44px/1 J;box-shadow:0 12px 30px rgba(0,0,0,.35)}}
#hook,#nudge{{z-index:20}}#end{{z-index:30}}
"""


class O:
    def __init__(s): s.els, s.js = [], []
    def clip(s, i, a, b, tr, inner, z=None):
        st = f' style="z-index:{z}"' if z else ""
        s.els.append(f'<div id="{i}" class="clip"{st} data-start="{a:.3f}" data-duration="{max(.05, b - a):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    def a(s, line): s.js.append(line)
    def fin(s, cid, t): s.a(f'tl.to("#{cid} .layer > div", {{opacity: 0, duration: 0.12}}, {t - 0.12:.3f});')
    def pop(s, sel, t, frm="scale: 0.5", d=0.32): s.a(f'tl.fromTo("{sel}", {{opacity: 0, {frm}}}, {{opacity: 1, scale: 1, x: 0, y: 0, duration: {d}, ease: "back.out(2)"}}, {t:.3f});')
    def fade(s, sel, t, d=0.3): s.a(f'tl.fromTo("{sel}", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: {d}, ease: "power3.out"}}, {t:.3f});')


def follow_end(o, top=1250, accent=ONC):
    s = CLIP
    o.clip("end", s, DUR + 0.1, 9, f'<div class="c cta" id="fb" style="top:{top}px;background:#E1306C">👉 Follow karo · roz ek English trick</div>'
           f'<div id="hd" style="left:700px;top:{top + 45}px;font:96px/1 sans-serif">👆</div>', z=30)
    o.pop("#fb", s + 0.05)
    o.a(f'tl.fromTo("#hd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 1.6:.3f});')
    o.a(f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.25:.3f});')
    o.a(f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💛", backgroundColor: "#111827"}}, {s + 2.35:.3f});')
    o.a(f'tl.to("#hd", {{opacity: 0, duration: 0.3}}, {s + 2.7:.3f});')


def recap(o, theme="light", top=300):
    """End cheat-sheet (an addition over both references): ON | IN split with every vehicle, shown over her blurred last frame."""
    bg, fg, sub, onc, inc, line = {"light": ("#fff", INK, "#6B7280", ONC, INC, "#E5E7EB"), "dark": ("#141416", "#fff", "#9CA3AF", "#FFE14D", "#7FB2FF", "#2C2C2E"),
                                   "cream": ("#FBF3E8", "#1F2937", "#6B7280", "#3B82F6", "#F26B1D", "#E9DCC8")}[theme]
    col = lambda c, word, why, vs: (f'<div style="flex:1;text-align:center"><div style="font:400 120px/1 A;color:{c}">{word}</div>'
                                    f'<div style="margin:8px 0 14px;font:800 30px/1.2 J;color:{sub}">{why}</div><div style="font:76px/1.25 sans-serif">{vs}</div></div>')
    o.clip("recap", CLIP, DUR + 0.1, 8, f'<div class="c" id="rcp" style="top:{top}px;width:940px;padding:30px 30px 34px;border-radius:34px;background:{bg};color:{fg};box-shadow:0 18px 50px rgba(0,0,0,.45)">'
           f'<div style="text-align:center;font:800 40px/1 J;letter-spacing:2px">📌 SAVE KARO · <span style="color:{onc}">ON</span> vs <span style="color:{inc}">IN</span></div>'
           f'<div style="display:flex;gap:20px;margin-top:22px">' + col(onc, "ON", "khade + walk ho sakte", "🚆 ✈️<br>🚢 🚌") +
           f'<div style="width:4px;border-radius:2px;background:{line}"></div>' + col(inc, "IN", "sirf baith sakte", "🚗<br>🚕") + '</div></div>', z=25)
    o.a(f'tl.fromTo("#rcp", {{opacity: 0, y: 40, scale: 0.94}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)"}}, {CLIP:.3f});')


def nudge(o, top):
    o.clip("nudge", NUDGE[0], NUDGE[1], 8, f'<div class="c cta" id="nd" style="top:{top}px;background:#E1306C">🔔 Follow karo · roz ek English trick</div>', z=20)
    o.pop("#nd", NUDGE[0]); o.fin("nudge", NUDGE[1])


def sentence_html(word, cls, blank=False, veh="train", emoji="🚆"):
    w = '<span class="blank">____</span>' if blank else f'<span class="hl {cls}">{word}</span>'
    return f'I am {w} the {veh}. {emoji}'


# ---------------- style A: colour-coded rule ----------------
def style_a(o):
    t0, t1 = 0.0, E[1]["start"]
    o.clip("hook", t0, t1, 3, '<div class="c sh st" id="hq" style="top:262px;font:400 100px/1 A">I AM ___ THE TRAIN 🚆</div>'
           f'<div class="c" style="top:405px;display:flex;gap:26px"><span class="box inb" id="oin" style="font:400 76px/1 A;padding:10px 26px 4px">IN?</span>'
           f'<span class="box onb" id="oon" style="font:400 76px/1 A;padding:10px 26px 4px">ON?</span></div>'
           f'<div class="c sh" id="most" style="top:1230px;padding:14px 26px;border-radius:20px;background:rgba(17,24,39,.88);font:800 44px/1.2 J">90% log yahan <span style="color:{INC}">IN</span> bolte hain 😬</div>'
           f'<div class="card" id="rev" style="top:1220px"><div style="font:800 40px/1 J;color:#16A34A">✅ Correct answer</div><div style="margin-top:12px;font:800 62px/1.2 J">I am <span class="hl onb">on</span> the train.</div></div>')
    o.a(f'tl.fromTo("#oin", {{scale: 1}}, {{scale: 1.15, duration: 0.15, yoyo: true, repeat: 1}}, {B["q_opts_in"]:.3f});')
    o.a(f'tl.fromTo("#oon", {{scale: 1}}, {{scale: 1.15, duration: 0.15, yoyo: true, repeat: 1}}, {B["q_opts_on"]:.3f});')
    o.fade("#most", B["q_most"]); o.a(f'tl.to("#most", {{opacity: 0, duration: 0.2}}, {B["q_reveal"] - 0.6:.3f});')
    o.a(f'tl.set("#rev", {{opacity: 0}}, 0);'); o.pop("#rev", B["q_reveal"] - 0.25, "y: 40")
    o.a(f'tl.to("#oin", {{opacity: 0.35, scale: 0.85, duration: 0.25}}, {B["q_reveal"]:.3f});')
    o.a(f'tl.to("#oon", {{scale: 1.25, duration: 0.25, ease: "back.out(3)"}}, {B["q_reveal"]:.3f});')
    o.fin("hook", t1)
    # big vehicles
    a, b = E[1]["start"], E[1]["end"]
    vs = "".join(f'<span class="em" id="bv{i}">{e}</span>' for i, (e, n) in enumerate(BIGV))
    rows = "".join(f'<div id="bx{i}" style="font:800 52px/1.45 J">I am <span class="hl onb">on</span> the {n}. {e}</div>' for i, (e, n) in enumerate(BIGV))
    o.clip("big", a, b, 2, f'<div class="c sh st" id="bt" style="top:262px;font:400 100px/1 A">BADE VEHICLES = <span class="box onb" id="bON">ON</span></div>'
           f'<div class="c" style="top:405px;display:flex;gap:26px">{vs}</div>'
           '<div class="card" id="bw" style="top:1200px"><div style="display:flex;justify-content:center;gap:28px;font:800 44px/1.3 J;white-space:nowrap">'
           '<span id="bk">🧍 Khade ho sakte ✅</span><span id="bwk">🚶 Chal sakte ✅</span></div>'
           '<div id="bwhy" style="margin-top:14px;font:600 36px/1.2 J;color:#6B7280">isliye ON 👆</div></div>'
           f'<div class="card" id="bex" style="top:1130px;padding:20px 28px">{rows}</div>')
    o.fade("#bt", a); o.pop("#bv0", a + 0.2)
    for i, k in ((1, "big_plane"), (2, "big_ship"), (3, "big_bus")): o.pop(f"#bv{i}", B[k])
    o.pop("#bw", B["big_khade"] - 0.1, "y: 40"); o.a(f'tl.set("#bwk", {{opacity: 0}}, 0);'); o.pop("#bwk", B["big_walk"])
    o.a(f'tl.set("#bwhy", {{opacity: 0}}, 0);'); o.fade("#bwhy", B["big_rule"])
    o.a(f'tl.fromTo("#bON", {{scale: 1}}, {{scale: 1.3, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out"}}, {B["big_ON"]:.3f});')
    o.a(f'tl.to("#bw", {{opacity: 0, duration: 0.2}}, {B["ex"][0][0] - 0.3:.3f});')
    o.a(f'tl.set("#bex", {{opacity: 0}}, 0);'); o.a(f'tl.to("#bex", {{opacity: 1, duration: 0.2}}, {B["ex"][0][0] - 0.1:.3f});')
    for i, (s0, s1) in enumerate(B["ex"]):
        o.a(f'tl.set("#bx{i}", {{opacity: 0.0}}, 0);'); o.fade(f"#bx{i}", s0 - 0.05)
        o.a(f'tl.fromTo("#bx{i} .hl", {{scale: 1}}, {{scale: 1.2, duration: 0.15, yoyo: true, repeat: 1}}, {s1:.3f});')
    o.fin("big", b)
    # small vehicles
    a, b = E[2]["start"], E[2]["end"]
    vs = "".join(f'<span class="em" id="sv{i}">{e}</span>' for i, (e, n) in enumerate(SMALLV))
    rows = "".join(f'<div id="sx{i}" style="font:800 56px/1.45 J">I am <span class="hl inb">in</span> the {n}. {e}</div>' for i, (e, n) in enumerate(SMALLV))
    o.clip("small", a, b, 2, f'<div class="c sh st" id="stt" style="top:262px;font:400 96px/1 A">CHHOTE VEHICLES = <span class="box inb">IN</span></div>'
           f'<div class="c" style="top:405px;display:flex;gap:26px">{vs}</div>'
           f'<div class="card" id="sex" style="top:1180px">{rows}</div>'
           '<div class="card" id="sw" style="top:1200px"><div style="display:flex;justify-content:center;gap:28px;font:800 44px/1.3 J;white-space:nowrap">'
           '<span id="ss">🪑 Sirf baith sakte ✅</span><span id="swk">🚶 Chal nahi sakte ❌</span></div><div style="margin-top:14px;font:600 36px/1.2 J;color:#6B7280">isliye IN 👆</div></div>')
    o.fade("#stt", a); o.pop("#sv0", B["small_car"]); o.pop("#sv1", B["small_taxi"])
    o.a(f'tl.set("#sex", {{opacity: 0}}, 0);'); o.a(f'tl.to("#sex", {{opacity: 1, duration: 0.2}}, {B["sm_ex"][0][0] - 0.1:.3f});')
    for i, (s0, s1) in enumerate(B["sm_ex"]):
        o.a(f'tl.set("#sx{i}", {{opacity: 0}}, 0);'); o.fade(f"#sx{i}", s0 - 0.05)
        o.a(f'tl.fromTo("#sx{i} .hl", {{scale: 1}}, {{scale: 1.2, duration: 0.15, yoyo: true, repeat: 1}}, {s1:.3f});')
    o.a(f'tl.to("#sex", {{opacity: 0, duration: 0.2}}, {B["small_sit"] - 0.35:.3f});')
    o.a(f'tl.set("#sw", {{opacity: 0}}, 0);'); o.pop("#sw", B["small_sit"] - 0.15, "y: 40"); o.a(f'tl.set("#swk", {{opacity: 0}}, 0);'); o.pop("#swk", B["small_walk"])
    o.fin("small", b)
    quiz_generic(o)
    nudge(o, 1080); recap(o); follow_end(o, 1360)


def quiz_generic(o, title_top=262):
    a = E[3]["start"]
    o.clip("quiz", a, DUR + 0.1, 3, f'<div class="c" style="top:{title_top}px;padding:10px 22px;border-radius:24px;background:#FFD43B;color:#111;font:800 32px/1 J" id="qc">🧠 YOUR TURN</div>'
           f'<div class="c sh st" id="qq" style="top:{title_top + 70}px;font:400 104px/1 A">I AM ___ THE VAN 🚐</div>'
           f'<div class="c" style="top:{title_top + 205}px;display:flex;gap:26px"><span class="box onb" id="qon" style="font:400 76px/1 A;padding:10px 26px 4px">ON?</span>'
           f'<span class="box inb" id="qin" style="font:400 76px/1 A;padding:10px 26px 4px">IN?</span></div>'
           '<div class="c cta" id="qcta" style="top:1240px;background:#fff;color:#111">Sahi answer comment karo 👇</div>', z=10)
    o.fade("#qc", a); o.fade("#qq", B["quiz_q"] - 0.1); o.pop("#qon", B["quiz_on"]); o.pop("#qin", B["quiz_in"]); o.pop("#qcta", B["quiz_cta"])
    o.a(f'tl.to("#quiz .layer > div", {{opacity: 0, duration: 0.2}}, {CLIP:.3f});')


# ---------------- animated story shared by C / D / R (user, 7 Dec: "add more animations, make it explanatory") ----------------
# Her picture moves down SHIFT px so the top of the screen is a stage; drawn vehicles act out the rule as she says it:
# people stand + walk inside big vehicles (ON), in a small car the person can only sit and bumps the roof if they stand (IN).
SHIFT = {"c": 420, "d": 420, "r": 420}   # how far her picture is pushed down while the panel is in
PANEL_H = 950                              # panel height when in (covers the wall above her head)
PUSH_IN, PUSH_DUR = None, 0.45             # set after B (panel slides in on the quiz answer, out at the end)
CANVAS = {"c": "0xBBF7D0", "d": "0x000000", "r": "0xFBF3E8"}
D_SHIFT = 380
STG = 380          # top of the scene box (stage px); header/chips at 262, labels at 330
PUSH_IN = B["q_reveal"] - 0.15                     # the answer moment (train drives on)
PUSH_AT = {"c": PUSH_IN, "d": 0.05, "r": 0.05}   # user, 7 Dec: in D and R the panel pushes her down right at the start
WHL = 'position:absolute;width:{d}px;height:{d}px;border-radius:50%;background:#111827;border:{b}px solid #9CA3AF;top:{t}px;left:{l}px'


def veh(kind, vid, top=None):
    """A drawn vehicle 900x300 (centred), with a person inside. Walker id {vid}w, stander {vid}s, sitter {vid}p, wheels .wh."""
    P = lambda i, x, y, e, sz=120: f'<div id="{vid}{i}" style="position:absolute;left:{x}px;top:{y}px;font:{sz}px/1 sans-serif">{e}</div>'
    W = lambda l, t, d=56, b=9: f'<i class="wh" style="{WHL.format(d=d, b=b, t=t, l=l)}"></i>'
    win = lambda n, x0, step, top, w, h, r=14, c="#DBEAFE": "".join(f'<i style="position:absolute;top:{top}px;left:{x0 + j * step}px;width:{w}px;height:{h}px;border-radius:{r}px;background:{c}"></i>' for j in range(n))
    if kind == "train":
        body = (f'<div style="position:absolute;left:0;width:900px;top:40px;height:200px;border-radius:40px 90px 18px 18px;background:#2563EB;box-shadow:0 16px 40px rgba(0,0,0,.35)">'
                f'{win(5, 40, 160, 24, 120, 70)}<i style="position:absolute;left:24px;right:24px;bottom:30px;height:8px;border-radius:4px;background:#fff"></i></div>'
                + "".join(W(80 + j * 220, 222) for j in range(4)) + P("s", 120, 112, "🧍") + P("w", 330, 112, "🚶"))
    elif kind == "bus":
        body = (f'<div style="position:absolute;left:70px;width:760px;top:30px;height:220px;border-radius:34px;background:#FACC15;box-shadow:0 16px 40px rgba(0,0,0,.35)">'
                f'{win(4, 30, 150, 26, 120, 80, 12, "#FEF9C3")}<i style="position:absolute;left:640px;top:26px;width:90px;height:170px;border-radius:10px;background:#FEF3C7"></i>'
                '<i style="position:absolute;left:20px;right:20px;bottom:26px;height:8px;border-radius:4px;background:#fff"></i></div>'
                + W(170, 222, 70, 12) + W(640, 222, 70, 12) + P("s", 150, 100, "🧍") + P("w", 330, 100, "🚶"))
    elif kind == "plane":
        body = ('<div style="position:absolute;left:40px;top:0;width:0;height:0;border-left:70px solid transparent;border-right:40px solid transparent;border-bottom:110px solid #93C5FD"></div>'
                '<div style="position:absolute;left:20px;width:860px;top:90px;height:150px;border-radius:70px 120px 120px 50px;background:#F1F5F9;box-shadow:0 16px 40px rgba(0,0,0,.35)">'
                f'{win(9, 150, 72, 26, 40, 40, 20, "#93C5FD")}<i style="position:absolute;left:60px;right:90px;bottom:24px;height:8px;border-radius:4px;background:#CBD5E1"></i></div>'
                '<div style="position:absolute;left:330px;top:205px;width:260px;height:60px;border-radius:12px;background:#64748B;transform:skewX(-35deg)"></div>'
                + P("s", 200, 150, "🧍", 100) + P("w", 380, 150, "🚶", 100))
    elif kind == "ship":
        body = ('<div style="position:absolute;left:250px;top:20px;width:400px;height:120px;border-radius:16px 16px 0 0;background:#F8FAFC;box-shadow:0 10px 30px rgba(0,0,0,.25)">'
                f'{win(4, 26, 92, 26, 60, 44, 10, "#BFDBFE")}</div><div style="position:absolute;left:560px;top:-30px;width:60px;height:70px;background:#DC2626;border-radius:6px"></div>'
                '<div style="position:absolute;left:0;width:900px;top:140px;height:120px;background:#1E3A8A;clip-path:polygon(0 0,100% 0,88% 100%,8% 100%);box-shadow:0 16px 40px rgba(0,0,0,.35)"></div>'
                '<i style="position:absolute;left:60px;right:60px;top:146px;height:8px;border-radius:4px;background:#fff"></i>'
                '<div style="position:absolute;left:-20px;right:-20px;top:250px;height:40px;border-radius:20px;background:rgba(59,130,246,.55)"></div>'
                + P("s", 150, 36, "🧍", 110) + P("w", 300, 36, "🚶", 110))
    elif kind in ("car", "taxi", "van"):
        col = {"car": "#F97316", "taxi": "#FACC15", "van": "#E5E7EB"}[kind]
        w = 640 if kind == "van" else 560
        x0 = (900 - w) // 2
        roof = (f'<div style="position:absolute;left:{x0 + 90}px;width:{w - 200}px;top:30px;height:120px;border-radius:70px 70px 0 0;background:{col}"></div>'
                f'<div style="position:absolute;left:{x0 + 125}px;top:52px;width:{(w - 290) // 2}px;height:92px;border-radius:44px 10px 0 0;background:#FFEDD5"></div>'
                f'<div style="position:absolute;left:{x0 + 145 + (w - 290) // 2}px;top:52px;width:{(w - 290) // 2}px;height:92px;border-radius:10px 44px 0 0;background:#FFEDD5"></div>')
        if kind == "van":
            roof = (f'<div style="position:absolute;left:{x0 + 40}px;width:{w - 80}px;top:20px;height:140px;border-radius:40px 70px 0 0;background:{col}"></div>'
                    f'{win(3, x0 + 80, 160, 44, 120, 90, 14, "#E0F2FE")}')
        sign = f'<div style="position:absolute;left:{x0 + w // 2 - 70}px;top:0;width:140px;height:40px;border-radius:10px;background:#111827;color:#FACC15;font:800 26px/40px J;text-align:center">TAXI</div>' if kind == "taxi" else ""
        q = '<div style="position:absolute;left:0;right:0;top:150px;text-align:center;font:400 90px/1 A;color:#111827">?</div>' if kind == "van" else ""
        body = (roof + sign + P("p", x0 + 150, 52, "🧑", 100) +
                f'<div style="position:absolute;left:{x0}px;width:{w}px;top:140px;height:110px;border-radius:30px;background:{col};box-shadow:0 16px 40px rgba(0,0,0,.35)"></div>{q}'
                + W(x0 + 60, 210, 80, 13) + W(x0 + w - 140, 210, 80, 13)
                + f'<div id="{vid}b" style="position:absolute;left:{x0 + 150}px;top:-10px;font:80px/1 sans-serif;opacity:0">💥</div>')
    return f'<div class="c" id="{vid}" style="top:{top or STG}px;width:900px;height:300px">{body}</div>'


def panel(o, st):
    """The coloured panel that slides down from the top and pushes her picture down (compose moves her picture in sync)."""
    look = {"c": ('background:linear-gradient(#7DD3FC 0,#E0F2FE 560px,#E0F2FE 590px,#4B5563 590px,#4B5563 690px,#BBF7D0 690px)',
                  '<i style="position:absolute;left:0;right:0;top:636px;height:8px;background:repeating-linear-gradient(90deg,#fff 0 60px,transparent 60px 120px)"></i>'),
            "d": ('background:#000', '<i id="pfade" style="position:absolute;left:0;right:0;bottom:-110px;height:110px;opacity:0;background:linear-gradient(#000,rgba(0,0,0,0))"></i>'),
            "r": ('background-color:#FBF3E8;background-image:linear-gradient(rgba(0,0,0,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(0,0,0,.06) 1px,transparent 1px);'
                  'background-size:44px 44px;border-bottom:8px solid #F26B1D', '')}[st]
    o.clip("pnlc", 0, DUR + 0.1, 1, f'<div id="pnl" style="left:0;right:0;top:0;height:0;overflow:{"visible" if st == "d" else "hidden"};{look[0]}">{look[1]}</div>')
    o.a(f'tl.to("#pnl", {{height: {PANEL_H}, duration: {PUSH_DUR}, ease: "power2.inOut"}}, {PUSH_AT[st]:.3f});')
    o.a(f'tl.to("#pnl", {{height: 0, duration: {PUSH_DUR}, ease: "power2.inOut"}}, {CLIP:.3f});')
    if st == "d":
        o.a(f'tl.to("#pfade", {{opacity: 1, duration: 0.2}}, {PUSH_AT[st] + 0.1:.3f});'); o.a(f'tl.to("#pfade", {{opacity: 0, duration: 0.2}}, {CLIP:.3f});')


def drive_in(o, vid, t, frm=1100):
    o.a(f'tl.fromTo("#{vid}", {{x: {frm}, opacity: 1}}, {{x: 0, duration: 0.7, ease: "power3.out"}}, {t:.3f});')
    o.a(f'tl.fromTo("#{vid} .wh", {{rotation: 0}}, {{rotation: -720, duration: 0.7, ease: "power3.out"}}, {t:.3f});')


def walk(o, vid, t, dist=360, dur=2.2):
    o.a(f'tl.fromTo("#{vid}w", {{x: 0}}, {{x: {dist}, duration: {dur}, ease: "none", yoyo: true, repeat: 1}}, {t:.3f});')


def stand_bob(o, vid, t):
    o.a(f'tl.fromTo("#{vid}s", {{y: 0}}, {{y: -24, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out"}}, {t:.3f});')


def bonk(o, vid, t):
    o.a(f'tl.to("#{vid}p", {{y: -70, duration: 0.25, ease: "power2.out"}}, {t:.3f});')
    o.a(f'tl.set("#{vid}b", {{opacity: 1}}, {t + 0.25:.3f});')
    o.a(f'tl.fromTo("#{vid}b", {{scale: 0.4}}, {{scale: 1.2, duration: 0.2, ease: "back.out(3)"}}, {t + 0.25:.3f});')
    o.a(f'tl.to("#{vid}p", {{y: 0, duration: 0.3, ease: "bounce.out"}}, {t + 0.55:.3f});')
    o.a(f'tl.to("#{vid}b", {{opacity: 0, duration: 0.2}}, {t + 0.9:.3f});')


THEMES = {
    "c": dict(on=ONC, inc=INC, text="#0F172A", sub=dict(bg="rgba(17,24,39,.78)", fg="#fff", b="#93C5FD", i="#FDBA74"),
              say='background:#fff;color:#111827;border-radius:26px;box-shadow:0 14px 36px rgba(0,0,0,.25)', lab="#0F172A"),
    "d": dict(on="#FFE14D", inc="#7FB2FF", text="#fff", sub=dict(bg="rgba(0,0,0,.62)", fg="#fff", b="#FFE14D", i="#7FB2FF"),
              say='background:#1C1C1E;color:#fff;border-radius:22px', lab="#9CA3AF"),
    "r": dict(on="#2563EB", inc="#F26B1D", text="#1F2937", sub=dict(bg="#fff", fg="#1F2937", b="#2563EB", i="#F26B1D"),
              say='background:#fff;color:#1F2937;border-radius:24px;box-shadow:0 10px 26px rgba(0,0,0,.15)', lab="#6B7280"),
}


def story(o, st):
    th = THEMES[st]; ON, IN = th["on"], th["inc"]
    tsh = ""
    say = lambda i, top, html, extra="": f'<div class="c" id="{i}" style="top:{top}px;padding:14px 30px;font:800 58px/1.15 J;{th["say"]};{extra}">{html}</div>'
    onw = lambda w="on": f'<span style="color:{"#111" if st == "d" else "#fff"};background:{ON};padding:0 12px 4px;border-radius:12px">{w}</span>'
    inw = lambda w="in": f'<span style="color:#fff;background:{IN};padding:0 12px 4px;border-radius:12px">{w}</span>'
    lab = lambda i, top, txt: f'<div class="c" id="{i}" style="top:{top}px;font:800 30px/1 J;letter-spacing:4px;color:{th["lab"]};text-transform:uppercase;{tsh}">{txt}</div>'
    # ---- subtitles of everything she says, ON / IN colour-coded (learn while watching)
    sb = th["sub"]
    for k, (seg, t, h) in enumerate(K_SUBS):
        a = T(seg, t); nxt = [T(sg, tt) for sg, tt, _ in K_SUBS[k + 1:k + 2]]
        b = min(nxt[0] if nxt else CLIP, a + 3.2)
        if seg + 1 < len(E) and b > E[seg + 1]["start"]: b = E[seg + 1]["start"]
        h2 = h.replace("<b>", f'<b style="color:{sb["b"]}">').replace("<i>", f'<i style="color:{sb["i"]};font-style:normal;font-weight:800">')
        o.clip(f"ks{k}", a, b, 7, f'<div class="c" id="ksb{k}" style="top:1490px;padding:12px 26px;border-radius:18px;background:{sb["bg"]};color:{sb["fg"]};font:700 44px/1.25 J;white-space:nowrap;box-shadow:0 8px 20px rgba(0,0,0,.2)">{h2}</div>', z=12)
        o.a(f'tl.fromTo("#ksb{k}", {{opacity: 0, y: 10}}, {{opacity: 1, y: 0, duration: 0.15}}, {a:.3f});')
    # ---- hook (her full screen, question above her head); on the answer the panel pushes in and the train drives on
    t1 = E[1]["start"]
    onp = PUSH_AT[st] < 1
    hsh = "" if onp else "text-shadow:0 3px 4px rgba(0,0,0,.6),0 10px 30px rgba(0,0,0,.5);"
    hcol = th["text"] if onp else "#fff"
    o.clip("hook", 0, t1, 3,
           f'<div class="c" style="top:{385 if onp else 262}px;font:800 92px/1.1 J;color:{hcol};white-space:nowrap;{hsh}" id="hq">I am <span style="color:{"#FDE68A" if not onp or st == "d" else IN}">____</span> the train. 🚆</div>'
           f'<div class="c" id="hopts" style="top:{545 if onp else 400}px;display:flex;gap:40px;align-items:center"><div id="oin" style="position:relative;padding:12px 46px;border-radius:24px;background:{IN};color:#fff;font:800 76px/1 J">in'
           '<svg id="rg" style="position:absolute;left:-34px;top:-30px;overflow:visible;opacity:0" width="220" height="160"><ellipse cx="110" cy="80" rx="104" ry="68" fill="none" stroke="#EF4444" stroke-width="8" stroke-dasharray="560" stroke-dashoffset="560" transform="rotate(-8 110 80)"/></svg></div>'
           f'<div id="oon" style="padding:12px 46px;border-radius:24px;background:{ON};color:{"#111" if st == "d" else "#fff"};font:800 76px/1 J">on</div>'
           f'<div id="gal" style="font:800 44px/1 J;color:#fff;background:#EF4444;padding:10px 18px;border-radius:14px;opacity:0">✕ Galat</div></div>'
           + veh("train", "hv") + say("hs", 705, f'I am {onw()} the train. 🚆') +
           '<div class="c" id="sahi" style="top:810px;padding:10px 24px;border-radius:16px;background:#22C55E;color:#052e16;font:800 42px/1 J;opacity:0">✓ Sahi! khade + walk = ON</div>')
    o.a('tl.set(["#hv", "#hs"], {opacity: 0}, 0);')
    if onp:  # the question lands on the panel once it has slid in
        o.a(f'tl.fromTo(["#hq", "#hopts"], {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}}, {PUSH_AT[st] + 0.3:.3f});')
    o.a(f'tl.fromTo("#oin", {{scale: 1}}, {{scale: 1.15, duration: 0.15, yoyo: true, repeat: 1}}, {B["q_opts_in"]:.3f});')
    o.a(f'tl.fromTo("#oon", {{scale: 1}}, {{scale: 1.15, duration: 0.15, yoyo: true, repeat: 1}}, {B["q_opts_on"]:.3f});')
    o.a(f'tl.set("#rg", {{opacity: 1}}, {B["q_most_in"] - 0.01:.3f});'); o.a(f'tl.to("#rg ellipse", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.45, ease: "power2.out"}}, {B["q_most_in"]:.3f});')
    o.a(f'tl.to("#gal", {{opacity: 1, duration: 0.2}}, {B["q_but"]:.3f});')
    o.a(f'tl.to(["#hq", "#hopts"], {{opacity: 0, duration: 0.15}}, {PUSH_IN - 0.05:.3f});')
    drive_in(o, "hv", PUSH_IN + 0.3); walk(o, "hv", PUSH_IN + 1.0, 300, 0.9)
    o.pop("#hs", PUSH_IN + 0.4, "y: 30", 0.25)
    o.a(f'tl.to("#sahi", {{opacity: 1, duration: 0.25}}, {PUSH_IN + 0.8:.3f});')
    o.fin("hook", t1)
    # ---- big vehicles: train with people standing + walking; icons for plane/ship/bus; then one scene per example
    a, b = E[1]["start"], E[1]["end"]
    icons = "".join(f'<span id="bi{i}" style="display:inline-block;font:76px/1 sans-serif;opacity:0">{e}</span>' for i, (e, n) in enumerate(BIGV))
    scenes = "".join(veh(n, f"ev{i}") for i, (e, n) in enumerate(BIGV))
    says = "".join(say(f"es{i}", 705, f'I am {onw()} the {n}. {e}') for i, (e, n) in enumerate(BIGV))
    o.clip("big", a, b, 2, lab("bl", 330, "BADE VEHICLES = KHADE + WALK") + veh("train", "bv") + scenes +
           f'<div class="c" id="bicons" style="top:700px;display:flex;gap:30px">{icons}</div>'
           f'<div class="c" id="bk" style="top:800px;display:flex;gap:30px;font:800 46px/1 J;color:{th["text"]};{tsh}"><span id="bk1" style="opacity:0">🧍 khade ✅</span><span id="bk2" style="opacity:0">🚶 walk ✅</span>'
           f'<span id="bk3" style="opacity:0">= {onw("ON")}</span></div>' + says)
    o.a('tl.set(["#ev0", "#ev1", "#ev2", "#ev3"], {opacity: 0}, 0);')
    for i in range(4): o.a(f'tl.set("#es{i}", {{opacity: 0}}, 0);')
    drive_in(o, "bv", a + 0.05); o.pop("#bi0", a + 0.4)
    stand_bob(o, "bv", B["big_khade"]); o.a(f'tl.to("#bk1", {{opacity: 1, duration: 0.2}}, {B["big_khade"]:.3f});')
    walk(o, "bv", B["big_walk"], 380, 2.0); o.a(f'tl.to("#bk2", {{opacity: 1, duration: 0.2}}, {B["big_walk"]:.3f});')
    for i, k in ((1, "big_plane"), (2, "big_ship"), (3, "big_bus")): o.pop(f"#bi{i}", B[k])
    walk(o, "bv", B["big_bus"] + 1.0, 380, 1.6)
    o.a(f'tl.to("#bk3", {{opacity: 1, duration: 0.2}}, {B["big_rule"]:.3f});')
    o.a(f'tl.fromTo("#bk3", {{scale: 1}}, {{scale: 1.3, duration: 0.18, yoyo: true, repeat: 1}}, {B["big_ON"]:.3f});')
    o.a(f'tl.to(["#bv", "#bicons", "#bk"], {{opacity: 0, duration: 0.2}}, {B["ex"][0][0] - 0.25:.3f});')
    o.a(f'tl.to("#bl", {{opacity: 0, duration: 0.1}}, {B["ex"][0][0] - 0.25:.3f});')
    for i, (s0, s1) in enumerate(B["ex"]):
        end = B["ex"][i + 1][0] - 0.1 if i < 3 else b - 0.1
        drive_in(o, f"ev{i}", s0 - 0.15, 1100 if i % 2 == 0 else -1100); walk(o, f"ev{i}", s0 + 0.5, 340, 0.9)
        o.pop(f"#es{i}", s0, "y: 30", 0.25); o.a(f'tl.fromTo("#es{i} span", {{scale: 1}}, {{scale: 1.2, duration: 0.15, yoyo: true, repeat: 1}}, {s1:.3f});')
        if i < 3: o.a(f'tl.to(["#ev{i}", "#es{i}"], {{opacity: 0, duration: 0.12}}, {end:.3f});')
    o.fin("big", b)
    # ---- small vehicles: car, then taxi; you can only sit -> stand up = bump the roof
    a, b = E[2]["start"], E[2]["end"]
    o.clip("small", a, b, 2, lab("sl", 330, "CHHOTE VEHICLES = SIRF BAITHO") + veh("car", "cv") + veh("taxi", "tv") +
           say("cs0", 705, f'I am {inw()} the car. 🚗') + say("cs1", 705, f'I am {inw()} the taxi. 🚕') +
           f'<div class="c" id="sk" style="top:705px;display:flex;gap:30px;font:800 46px/1 J;color:{th["text"]};{tsh}"><span id="sk1" style="opacity:0">💺 sirf baitho ✅</span>'
           f'<span id="sk2" style="opacity:0">🚶 walk ❌</span><span id="sk3" style="opacity:0">= {inw("IN")}</span></div>')
    o.a('tl.set(["#tv", "#cs0", "#cs1"], {opacity: 0}, 0);')
    drive_in(o, "cv", a + 0.05, -1100)
    o.a(f'tl.to("#cv", {{opacity: 0, duration: 0.15}}, {B["small_taxi"] - 0.15:.3f});'); drive_in(o, "tv", B["small_taxi"] - 0.05)
    o.a(f'tl.to("#tv", {{opacity: 0, duration: 0.15}}, {B["sm_ex"][0][0] - 0.25:.3f});'); drive_in(o, "cv", B["sm_ex"][0][0] - 0.2, -1100)
    o.pop("#cs0", B["sm_ex"][0][0], "y: 30", 0.25); o.a(f'tl.to(["#cs0", "#cv"], {{opacity: 0, duration: 0.12}}, {B["sm_ex"][1][0] - 0.15:.3f});')
    drive_in(o, "tv", B["sm_ex"][1][0] - 0.1); o.pop("#cs1", B["sm_ex"][1][0], "y: 30", 0.25)
    o.a(f'tl.to(["#cs1", "#tv"], {{opacity: 0, duration: 0.12}}, {B["small_rule"] - 0.15:.3f});')
    drive_in(o, "cv", B["small_rule"] - 0.05, -1100)
    o.a(f'tl.to("#sk1", {{opacity: 1, duration: 0.2}}, {B["small_sit"]:.3f});')
    bonk(o, "cv", B["small_walk"] - 0.1); o.a(f'tl.to("#sk2", {{opacity: 1, duration: 0.2}}, {B["small_walk"]:.3f});')
    o.a(f'tl.to("#sk3", {{opacity: 1, duration: 0.2}}, {B["small_walk"] + 0.4:.3f});')
    o.fin("small", b)
    # ---- her quiz: the van drives in with a question mark
    a = E[3]["start"]
    o.clip("quiz", a, CLIP, 3, lab("ql", 330, "YOUR TURN · QUICK TEST") + veh("van", "vv") +
           f'<div class="c" id="qq" style="top:690px;font:800 72px/1.1 J;color:{th["text"]};white-space:nowrap;{tsh}">I am <span style="color:#9CA3AF">____</span> the van.</div>'
           f'<div class="c" id="qo" style="top:780px;display:flex;gap:30px"><span id="qon" style="padding:10px 34px;border-radius:20px;border:5px solid {ON};color:{ON if st != "d" else "#fff"};font:800 60px/1 J">on?</span>'
           f'<span id="qin" style="padding:10px 34px;border-radius:20px;border:5px solid {IN};color:{IN if st != "d" else "#fff"};font:800 60px/1 J">in?</span></div>'
           '<div class="c cta" id="qcta" style="top:868px;background:#E1306C;color:#fff;font-size:40px;padding:18px 34px">💬 Comment karo: on ya in?</div>', z=10)
    o.a('tl.set("#vv", {opacity: 0}, 0);'); drive_in(o, "vv", B["quiz_q"] - 0.3)
    o.fade("#qq", B["quiz_q"]); o.pop("#qon", B["quiz_on"]); o.pop("#qin", B["quiz_in"]); o.pop("#qcta", B["quiz_cta"])
    o.a(f'tl.fromTo("#qcta", {{scale: 1}}, {{scale: 1.06, duration: 0.3, yoyo: true, repeat: 3}}, {B["quiz_cta"] + 0.4:.3f});')
    o.fin("quiz", CLIP)
    nudge(o, 880)


def style_c(o):
    panel(o, "c"); story(o, "c"); recap(o, "light", 300); follow_end(o, 1000)


# ---------------- style D: black top half, copied from the user's 2nd reference (dark "grammar challenge" look) ----------------
D_SHIFT = 380  # stage px her picture moves down; the overlay paints the top black and fades it into her picture (480 put the subtitles on her chin)
KY, KB, KR, KG = "#FFE14D", "#7FB2FF", "#FF4D4D", "#34D399"
K_CSS = f""".kbg{{left:0;right:0;top:0;height:1000px;background:linear-gradient(#000 0,#000 760px,rgba(0,0,0,.8) 870px,rgba(0,0,0,0) 1000px)}}
.klab{{font:800 30px/1 J;letter-spacing:4px;color:#9CA3AF;text-transform:uppercase}}
.kbig{{font:800 96px/1.15 J;color:#fff}}.kbig b{{color:{KY};font-weight:800}}.kbig i{{color:{KB};font-style:normal}}
.kpill{{padding:14px 28px;border-radius:20px;background:#1C1C1E;font:800 60px/1.2 J;color:#fff}}.kpill b{{color:{KY}}}.kpill i{{color:{KB};font-style:normal}}
.kopt{{padding:16px 50px;border-radius:24px;background:#1C1C1E;border:3px solid #3A3A3C;font:800 84px/1 J;color:#fff}}
.ring{{position:absolute;inset:-14px -18px;border:6px solid {KR};border-radius:50%;transform:rotate(-6deg)}}
.ktag{{padding:8px 18px;border-radius:14px;font:800 30px/1 J}}
.kico{{display:flex;flex-direction:column;align-items:center;gap:14px;font:800 44px/1 J;color:#D1D5DB}}
.kico .g{{font:150px/1 sans-serif;filter:grayscale(1) brightness(1.8)}}
.ksub{{padding:12px 26px;border-radius:16px;background:rgba(0,0,0,.62);font:600 44px/1.25 J;color:#fff;white-space:nowrap}}.ksub b{{color:{KY};font-weight:800}}.ksub i{{color:{KB};font-style:normal;font-weight:800}}
.kseg{{display:flex;gap:8px}}.kseg i{{display:block;width:120px;height:8px;border-radius:4px;background:#3A3A3C}}
"""
K_SUBS = [(0, 0.36, "I am ___ the train."), (0, 2.08, "Yahan correct answer kya aayega?"), (0, 3.86, "<i>In</i>… ya <b>on</b>?"),
          (0, 5.92, "Bahut log sochte hain: <i>in</i>"), (0, 9.52, "Lekin correct answer hai…"), (0, 11.34, "I am <b>on</b> the train."), (0, 13.30, "Kyunki…"),
          (1, 0.10, "Train mein hum <b>khade</b> bhi reh sakte hain"), (1, 2.24, "aur <b>walk</b> bhi kar sakte hain."), (1, 3.92, "Waise hi plane, ship, bus mein"),
          (1, 7.58, "hum khade hokar walk kar sakte hain."), (1, 10.02, "Toh jab aap <b>bade vehicles</b> mein ho,"), (1, 12.76, "tab aap <b>ON</b> use karoge."),
          (1, 15.04, "Examples:"), (1, 16.30, "I am <b>on</b> the train."), (1, 18.26, "I am <b>on</b> the plane."), (1, 20.06, "I am <b>on</b> the ship."), (1, 21.74, "I am <b>on</b> the bus."),
          (2, 0.30, "Aur jab aap car ya taxi mein ho,"), (2, 4.68, "tab aap bologe:"), (2, 5.58, "I am <i>in</i> the car."), (2, 7.26, "I am <i>in</i> the taxi."),
          (2, 9.18, "Kyunki yeh <i>chhote vehicles</i> hain,"), (2, 10.58, "yahan aap sirf <i>baith</i> sakte ho,"), (2, 12.40, "uthke chal nahi sakte."),
          (3, 0.60, "Ab…"), (3, 1.17, "I am ___ the van."), (3, 2.58, "Yahan <b>on</b> aayega ya <i>in</i>?"), (3, 4.84, "Sahi answer comment karo! 👇")]


def style_d(o):
    panel(o, "d")
    o.clip("khead", 0, CLIP, 9, '<div style="left:90px;right:90px;top:262px;display:flex;justify-content:space-between" class="klab"><span>IN vs ON · VEHICLES</span>'
           f'<span id="kpart" style="color:#fff">PART <span style="color:{KY}">1</span>/4</span></div>'
           '<div class="c kseg" style="top:300px">' + "".join(f'<i id="kg{j}"></i>' for j in range(4)) + '</div>', z=15)
    for j, e in enumerate(E):
        o.a(f'tl.to("#kg{j}", {{backgroundColor: "{KY}", duration: 0.3}}, {e["start"] + 0.05:.3f});')
        o.a(f'tl.set("#kpart", {{innerHTML: "PART <span style=\\"color:{KY}\\">{j + 1}</span>/4"}}, {e["start"] + 0.05:.3f});')
    story(o, "d"); recap(o, "dark", 300); follow_end(o, 1000)


# ---------------- style R: the user's reference reel ----------------
RO, RB, RT, RP, RINK = "#F26B1D", "#3B82F6", "#14B8A6", "#8B5CF6", "#1F2937"
R_CSS = f""".paper{{left:0;right:0;top:0;height:760px;background-color:#FBF3E8;background-image:linear-gradient(rgba(0,0,0,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(0,0,0,.06) 1px,transparent 1px);background-size:44px 44px;border-bottom:8px solid {RO}}}
.topic{{padding:12px 30px;border-radius:40px;background:{RO};color:#fff;font:800 64px/1 J;letter-spacing:1px;box-shadow:0 6px 0 #C2410C}}
.tile{{width:220px;height:250px;border-radius:26px;border:7px solid;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;font:800 30px/1 J;color:{RINK};box-shadow:0 10px 24px rgba(0,0,0,.12)}}
.tile .ic{{font:110px/1 sans-serif}}
.chip{{padding:12px 26px;border-radius:40px;background:#fff;font:800 40px/1 J;color:{RINK};box-shadow:0 8px 22px rgba(0,0,0,.25);white-space:nowrap}}
.chip .n{{display:inline-block;width:48px;height:48px;border-radius:50%;color:#fff;text-align:center;line-height:48px;margin-right:12px;font-size:30px;vertical-align:middle}}
.pt{{width:200px;height:210px;border-radius:26px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;font:800 28px/1 J;box-shadow:0 10px 24px rgba(0,0,0,.25)}}
.pt .ic{{font:110px/1 sans-serif}}
.sub{{padding:16px 30px;border-radius:24px;background:#fff;color:{RINK};font:800 58px/1.15 J;text-transform:uppercase;box-shadow:0 10px 28px rgba(0,0,0,.35);text-align:center;white-space:nowrap}}
.sub b{{color:{RO}}}.subw{{padding:14px 30px;border-radius:30px;background:{RO};color:#fff;font:800 62px/1 J;text-transform:uppercase;box-shadow:0 8px 0 #C2410C}}
"""
def style_r(o):
    panel(o, "r")
    chips = [(0, E[1]["start"], RO, "1", 'IN <span style="color:#1F2937">ya</span> ON? 🤔'),
             (E[1]["start"], E[2]["start"], RB, "2", f'<span style="color:{RB}">TRAIN</span> • <span style="color:{RT}">PLANE</span> • <span style="color:{RP}">SHIP</span> • <span style="color:#CA8A04">BUS</span>'),
             (E[2]["start"], E[3]["start"], RO, "3", f'<span style="color:{RO}">CAR</span> • <span style="color:#CA8A04">TAXI</span>'),
             (E[3]["start"], CLIP, RP, "4", 'YOUR TURN ✍️')]
    for k, (a_, b_, c, n, h) in enumerate(chips):
        o.clip(f"rch{k}", a_, b_, 9, f'<div class="c chip" id="rc{k}" style="top:255px"><span class="n" style="background:{c}">{n}</span>{h}</div>', z=15)
        o.pop(f"#rc{k}", a_ + 0.02, "y: -20"); o.fin(f"rch{k}", b_)
    story(o, "r"); recap(o, "cream", 300); follow_end(o, 1000)


STYLES = {"a": style_a, "c": style_c, "d": style_d, "r": style_r}


def overlay(style, preview):
    W = 1080 if preview else 2160
    od = HERE / f"overlay_{style}"; od.mkdir(exist_ok=True)
    for sub, src in (("fonts", HERE / "board_opts" / "fonts"), ("vendor", ROOT / "edits/nikita16/overlay/vendor")):
        if not (od / sub).exists(): shutil.copytree(src, od / sub)
    (od / "hyperframes.json").write_text(json.dumps({"name": f"nikita17-{style}"}))
    o = O(); STYLES[style](o)
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{BASE_CSS}{R_CSS if style == "r" else ""}{K_CSS if style == "d" else ""}
.blank{{color:#9CA3AF}}#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{chr(10).join(o.els)}
</div></div><script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(o.js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page)


def push_expr(d, t0):
    """y offset (px) of her picture: 0 -> d when the panel slides in (PUSH_IN), back to 0 at CLIP; smoothstep like power2.inOut."""
    u = f"((t-{t0:.3f})/{PUSH_DUR})"; v = f"((t-{CLIP:.3f})/{PUSH_DUR})"
    ss = lambda x: f"(3*{x}*{x}-2*{x}*{x}*{x})"
    return (f"if(lt(t,{t0:.3f}),0,if(lt(t,{t0 + PUSH_DUR:.3f}),{d}*{ss(u)},if(lt(t,{CLIP:.3f}),{d},"
            f"if(lt(t,{CLIP + PUSH_DUR:.3f}),{d}*(1-{ss(v)}),0))))")


def compose(style, preview):
    W, H = (1080, 1920) if preview else (2160, 3840)
    ins, parts = [], []
    for i, e in enumerate(E):
        ins += ["-ss", f"{e['a']}", "-t", f"{e['n'] / FPS + 0.3:.3f}", "-i", str(RAW / f"take_{e['take']}.mov")]
        parts.append(f"[{i}:v]fps={FPS},crop=iw/{ZOOM}:ih/{ZOOM}:(iw-iw/{ZOOM})/2:ih*{FACE_Y}-ih/{ZOOM}*{FACE_Y},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,"
                     f"trim=end_frame={e['n']},setpts=PTS-STARTPTS[v{i}]")
    k = len(SEGS)
    vid = "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},gblur=sigma={17 if preview else 34}:enable='gte(t,{CLIP:.3f})'"
    if style in SHIFT:
        d = round(SHIFT[style] * W / 1080)
        fc = (";".join(parts) + f";{vid}[her];color=c={CANVAS[style]}:s={W}x{H}:r={FPS}:d={DUR:.3f}[cv];"
              f"[cv][her]overlay=x=0:y='{push_expr(d, PUSH_AT[style])}':eval=frame,format=yuv420p[b]")
    else:
        fc = ";".join(parts) + f";{vid},format=yuv420p[b]"
    fc += f";[{k}:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]"
    out = HERE / "renders" / (f"nikita17_{style}_preview.mp4" if preview else f"nikita17_{style}_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{style}_{W}.webm"), "-i", str(HERE / "build" / "mix.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "prep": voice(); cues(); overlay(sys.argv[2], pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(sys.argv[2], pv)
    else: compose(sys.argv[2], pv)
