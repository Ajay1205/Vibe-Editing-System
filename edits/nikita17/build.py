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


# ---------------- style C: picture it ----------------
def train_svg(wid="tr"):
    win = "".join(f'<i style="position:absolute;top:26px;left:{40 + j * 150}px;width:110px;height:70px;border-radius:14px;background:#DBEAFE"></i>' for j in range(6))
    wheels = "".join(f'<i class="wh" style="position:absolute;top:240px;left:{90 + j * 230}px;width:54px;height:54px;border-radius:50%;background:#111827;border:8px solid #9CA3AF"></i>' for j in range(4))
    return (f'<div class="c" id="{wid}" style="top:270px;width:960px;height:330px">'
            f'<div style="position:absolute;left:0;right:0;top:40px;height:220px;border-radius:44px 44px 18px 18px;background:{ONC};box-shadow:0 16px 40px rgba(0,0,0,.35)">{win}'
            '<div style="position:absolute;left:24px;right:24px;bottom:34px;height:8px;border-radius:4px;background:#fff"></div></div>'
            f'<div id="{wid}p1" style="position:absolute;left:150px;top:120px;font:130px/1 sans-serif">🧍</div><div id="{wid}p2" style="position:absolute;left:420px;top:120px;font:130px/1 sans-serif">🚶</div>'
            f'<div id="{wid}on" style="position:absolute;right:50px;top:110px;padding:10px 26px;border-radius:18px;background:#fff;color:{ONC};font:400 90px/1 A">ON</div>{wheels}</div>')


def car_svg(wid="car"):
    return (f'<div class="c" id="{wid}" style="top:280px;width:700px;height:320px">'
            f'<div style="position:absolute;left:150px;right:150px;top:30px;height:120px;border-radius:70px 70px 0 0;background:{INC}"></div>'
            '<div style="position:absolute;left:190px;top:52px;width:150px;height:90px;border-radius:40px 10px 0 0;background:#FFEDD5"></div>'
            '<div style="position:absolute;left:360px;top:52px;width:150px;height:90px;border-radius:10px 40px 0 0;background:#FFEDD5"></div>'
            f'<div id="{wid}p" style="position:absolute;left:220px;top:52px;font:100px/1 sans-serif">🧑</div>'
            f'<div style="position:absolute;left:40px;right:40px;top:140px;height:110px;border-radius:30px;background:{INC};box-shadow:0 16px 40px rgba(0,0,0,.35)"></div>'
            f'<div id="{wid}in" style="position:absolute;right:80px;top:150px;padding:8px 24px;border-radius:16px;background:#fff;color:{INC};font:400 84px/1 A">IN</div>'
            '<i style="position:absolute;left:110px;top:220px;width:80px;height:80px;border-radius:50%;background:#111827;border:12px solid #9CA3AF"></i>'
            '<i style="position:absolute;right:110px;top:220px;width:80px;height:80px;border-radius:50%;background:#111827;border:12px solid #9CA3AF"></i></div>')


def style_c(o):
    t1 = E[1]["start"]
    o.clip("hook", 0, t1, 3, f'<div class="c sh st" style="top:262px;font:400 110px/1 A">TRAIN <span class="box inb" id="oin">IN</span> YA <span class="box onb" id="oon">ON</span>? 🤔</div>'
           '<div class="c sh" id="trick" style="top:410px;font:800 46px/1.2 J">Ek trick se kabhi galti nahi hogi 👇</div>'
           '<div class="card" id="hc" style="top:1220px"><div style="font:800 60px/1.2 J">I am <span id="blank" style="color:#9CA3AF">____</span><span id="fill" class="hl onb" style="display:none">on</span> the train. 🚆</div>'
           '<div id="most" style="margin-top:10px;font:600 36px/1.2 J;color:#6B7280">90% log yahan IN bolte hain 😬</div></div>')
    o.a(f'tl.fromTo("#oin", {{scale: 1}}, {{scale: 1.2, duration: 0.15, yoyo: true, repeat: 1}}, {B["q_opts_in"]:.3f});')
    o.a(f'tl.fromTo("#oon", {{scale: 1}}, {{scale: 1.2, duration: 0.15, yoyo: true, repeat: 1}}, {B["q_opts_on"]:.3f});')
    o.a('tl.set("#most", {opacity: 0}, 0);'); o.fade("#most", B["q_most"])
    o.a(f'tl.set("#blank", {{display: "none"}}, {B["q_reveal"]:.3f});'); o.a(f'tl.set("#fill", {{display: "inline-block"}}, {B["q_reveal"]:.3f});')
    o.a(f'tl.fromTo("#fill", {{scale: 0.4}}, {{scale: 1, duration: 0.3, ease: "back.out(3)"}}, {B["q_reveal"]:.3f});')
    o.a(f'tl.to("#most", {{opacity: 0, duration: 0.2}}, {B["q_reveal"] - 0.4:.3f});')
    o.a(f'tl.to("#oin", {{opacity: 0.3, duration: 0.25}}, {B["q_reveal"]:.3f});')
    o.fin("hook", t1)
    a, b = E[1]["start"], E[1]["end"]
    rows = "".join(f'<div id="bx{i}" style="font:800 52px/1.45 J">I am <span class="hl onb">on</span> the {n}. {e}</div>' for i, (e, n) in enumerate(BIGV))
    vs = "".join(f'<span class="em" id="bv{i}" style="font-size:70px">{e}</span>' for i, (e, n) in enumerate(BIGV))
    o.clip("big", a, b, 2, train_svg() + f'<div class="c sh" style="top:615px;display:flex;gap:18px">{vs}</div>'
           '<div class="card" id="bw" style="top:1220px"><div style="font:800 52px/1.25 J">Train mein <span id="bk">khade bhi ✅</span> <span id="bwk">chal bhi sakte ✅</span></div>'
           f'<div id="bwhy" style="margin-top:10px;font:800 40px/1.2 J;color:{ONC}">Bada vehicle = ON</div></div>'
           f'<div class="card" id="bex" style="top:1130px;padding:20px 28px">{rows}</div>')
    o.pop("#tr", a, "x: 1100", 0.6)
    o.a(f'tl.fromTo("#trp2", {{x: -60}}, {{x: 260, duration: 3.0, ease: "none"}}, {B["big_walk"] - 0.2:.3f});')
    o.a(f'tl.fromTo("#tr .wh", {{rotation: 0}}, {{rotation: 360, duration: 0.6, ease: "none"}}, {a:.3f});')
    o.a(f'tl.fromTo("#trp1", {{y: 0}}, {{y: -18, duration: 0.15, yoyo: true, repeat: 1}}, {B["big_khade"]:.3f});')
    o.pop("#bv0", a + 0.3)
    for i, k in ((1, "big_plane"), (2, "big_ship"), (3, "big_bus")): o.pop(f"#bv{i}", B[k])
    o.a('tl.set("#bk", {opacity: 0}, 0);'); o.a('tl.set("#bwk", {opacity: 0}, 0);')
    o.pop("#bw", B["big_khade"] - 0.3, "y: 40"); o.pop("#bk", B["big_khade"]); o.pop("#bwk", B["big_walk"])
    o.a('tl.set("#bwhy", {opacity: 0}, 0);'); o.fade("#bwhy", B["big_rule"])
    o.a(f'tl.fromTo("#tron", {{scale: 1}}, {{scale: 1.35, duration: 0.18, yoyo: true, repeat: 1}}, {B["big_ON"]:.3f});')
    o.a(f'tl.to("#bw", {{opacity: 0, duration: 0.2}}, {B["ex"][0][0] - 0.3:.3f});')
    o.a('tl.set("#bex", {opacity: 0}, 0);'); o.a(f'tl.to("#bex", {{opacity: 1, duration: 0.2}}, {B["ex"][0][0] - 0.1:.3f});')
    for i, (s0, s1) in enumerate(B["ex"]):
        o.a(f'tl.set("#bx{i}", {{opacity: 0}}, 0);'); o.fade(f"#bx{i}", s0 - 0.05)
        o.a(f'tl.fromTo("#bx{i} .hl", {{scale: 1}}, {{scale: 1.2, duration: 0.15, yoyo: true, repeat: 1}}, {s1:.3f});')
    o.fin("big", b)
    a, b = E[2]["start"], E[2]["end"]
    rows = "".join(f'<div id="sx{i}" style="font:800 56px/1.45 J">I am <span class="hl inb">in</span> the {n}. {e}</div>' for i, (e, n) in enumerate(SMALLV))
    o.clip("small", a, b, 2, car_svg() + f'<div class="c sh" style="top:615px;display:flex;gap:18px"><span class="em" id="sv0" style="font-size:70px">🚗</span><span class="em" id="sv1" style="font-size:70px">🚕</span></div>'
           f'<div class="card" id="sex" style="top:1180px">{rows}</div>'
           '<div class="card" id="sw" style="top:1220px"><div style="font:800 52px/1.25 J">Car mein <span id="ss">sirf baith sakte ✅</span><br><span id="swk">chal nahi sakte ❌</span></div>'
           f'<div style="margin-top:10px;font:800 40px/1.2 J;color:{INC}">Chhota vehicle = IN</div></div>')
    o.pop("#car", a, "x: -1100", 0.6); o.pop("#sv0", B["small_car"]); o.pop("#sv1", B["small_taxi"])
    o.a(f'tl.fromTo("#carp", {{y: 0}}, {{y: -10, duration: 0.2, yoyo: true, repeat: 3}}, {B["small_sit"]:.3f});')
    o.a('tl.set("#sex", {opacity: 0}, 0);'); o.a(f'tl.to("#sex", {{opacity: 1, duration: 0.2}}, {B["sm_ex"][0][0] - 0.1:.3f});')
    for i, (s0, s1) in enumerate(B["sm_ex"]):
        o.a(f'tl.set("#sx{i}", {{opacity: 0}}, 0);'); o.fade(f"#sx{i}", s0 - 0.05)
        o.a(f'tl.fromTo("#sx{i} .hl", {{scale: 1}}, {{scale: 1.2, duration: 0.15, yoyo: true, repeat: 1}}, {s1:.3f});')
    o.a(f'tl.to("#sex", {{opacity: 0, duration: 0.2}}, {B["small_sit"] - 0.35:.3f});')
    o.a('tl.set("#sw", {opacity: 0}, 0);'); o.pop("#sw", B["small_sit"] - 0.15, "y: 40"); o.a('tl.set("#swk", {opacity: 0}, 0);'); o.pop("#swk", B["small_walk"])
    o.fin("small", b)
    quiz_generic(o)
    nudge(o, 1080); recap(o); follow_end(o, 1360)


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
    o.clip("kbgc", 0, DUR + 0.1, 1, '<div class="kbg"></div>')
    # series header + 4 progress segments (one per section)
    o.clip("khead", 0, CLIP, 9, '<div style="left:90px;right:90px;top:262px;display:flex;justify-content:space-between" class="klab"><span>IN vs ON · VEHICLES</span>'
           f'<span id="kpart" style="color:#fff">PART <span style="color:{KY}">1</span>/4</span></div>'
           '<div class="c kseg" style="top:305px">' + "".join(f'<i id="kg{j}"></i>' for j in range(4)) + '</div>', z=15)
    for j, e in enumerate(E):
        o.a(f'tl.to("#kg{j}", {{backgroundColor: "{KY}", duration: 0.3}}, {e["start"] + 0.05:.3f});')
        o.a(f'tl.set("#kpart", {{innerHTML: "PART <span style=\\"color:{KY}\\">{j + 1}</span>/4"}}, {e["start"] + 0.05:.3f});')
    # subtitles at the bottom (over her chest, never her face)
    for k, (seg, t, h) in enumerate(K_SUBS):
        a = T(seg, t); nxt = [T(sg, tt) for sg, tt, _ in K_SUBS[k + 1:k + 2]]
        b = min(nxt[0] if nxt else CLIP, a + 3.2) if not (nxt and nxt[0] < a) else a + 2.0
        if seg + 1 < len(E) and b > E[seg + 1]["start"]: b = E[seg + 1]["start"]
        o.clip(f"ks{k}", a, b, 7, f'<div class="c ksub" id="ksb{k}" style="top:1500px">{h}</div>', z=12)
        o.a(f'tl.fromTo("#ksb{k}", {{opacity: 0, y: 10}}, {{opacity: 1, y: 0, duration: 0.15}}, {a:.3f});')
    t1 = E[1]["start"]
    o.clip("hook", 0, t1, 3, '<div class="c klab" style="top:380px">QUIZ · 90% log galti karte hain</div>'
           '<div class="c kbig" style="top:440px">I am <span id="blank" style="color:#6B7280">____</span><b id="fill" style="display:none">on</b> the train.</div>'
           '<div class="c" style="top:600px;display:flex;gap:44px"><div class="kopt" id="oin" style="position:relative">in<svg id="rg" style="position:absolute;left:-30px;top:-26px;overflow:visible" width="200" height="170"><ellipse cx="100" cy="85" rx="96" ry="72" fill="none" stroke="#FF4D4D" stroke-width="7" stroke-dasharray="560" stroke-dashoffset="560" transform="rotate(-8 100 85)"/></svg></div><div class="kopt" id="oon">on</div></div>'
           f'<div class="c" id="gal" style="top:750px;font:800 40px/1 J;color:{KR}">✕ Galat</div>'
           f'<div class="c ktag" id="sahi" style="top:750px;font-size:36px;background:{KG};color:#052e16">✓ Sahi</div>')
    o.pop("#oin", B["q_opts_in"]); o.pop("#oon", B["q_opts_on"])
    o.a('tl.set(["#rg", "#gal", "#sahi"], {opacity: 0}, 0);')
    o.a(f'tl.set("#rg", {{opacity: 1}}, {B["q_most_in"] - 0.01:.3f});'); o.a(f'tl.to("#rg ellipse", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.45, ease: "power2.out"}}, {B["q_most_in"]:.3f});'); o.fade("#gal", B["q_but"])
    o.a(f'tl.to("#gal", {{opacity: 0, duration: 0.15}}, {B["q_reveal"] - 0.2:.3f});')
    o.a(f'tl.set("#blank", {{display: "none"}}, {B["q_reveal"]:.3f});'); o.a(f'tl.set("#fill", {{display: "inline"}}, {B["q_reveal"]:.3f});')
    o.a(f'tl.to("#oin", {{opacity: 0.3, duration: 0.25}}, {B["q_reveal"]:.3f});')
    o.a(f'tl.to("#oon", {{backgroundColor: "{KY}", color: "#111", borderColor: "{KY}", scale: 1.12, duration: 0.25, ease: "back.out(3)"}}, {B["q_reveal"]:.3f});')
    o.pop("#sahi", B["q_reveal"] + 0.1)
    o.fin("hook", t1)
    # big vehicles
    a, b = E[1]["start"], E[1]["end"]
    names = "".join(f'<span id="bn{i}" style="color:#6B7280">{e} {n}</span>' + ('  ' if i < 3 else '') for i, (e, n) in enumerate(BIGV))
    rows = "".join(f'<div class="kpill" id="bx{i}" style="margin:0 auto 14px;width:fit-content">{e} I am <b>on</b> the {n}.</div>' for i, (e, n) in enumerate(BIGV))
    o.clip("big", a, b, 2, '<div class="c klab" style="top:380px">BADE VEHICLES</div>'
           f'<div class="c" style="top:432px;font:800 58px/1 J;white-space:nowrap">{names}</div>'
           '<div class="c" id="bico" style="top:530px;display:flex;gap:140px"><div class="kico" id="bk"><span class="g">🧍</span>khade ✓</div><div class="kico" id="bwk"><span class="g">🚶</span>walk ✓</div></div>'
           f'<div class="c kpill" id="brule" style="top:770px">khade + walk = <b>ON</b></div>'
           f'<div class="c klab" id="bexl" style="top:380px">EXAMPLES</div><div id="bex" style="left:60px;right:60px;top:430px">{rows}</div>')
    o.pop("#bn0", a + 0.1); o.a(f'tl.to("#bn0", {{color: "#ffffff", duration: 0.2}}, {a + 0.1:.3f});')
    for i, k in ((1, "big_plane"), (2, "big_ship"), (3, "big_bus")): o.a(f'tl.to("#bn{i}", {{color: "#ffffff", duration: 0.2}}, {B[k]:.3f});')
    o.a('tl.set(["#bk", "#bwk", "#brule", "#bexl"], {opacity: 0}, 0);'); o.pop("#bk", B["big_khade"]); o.pop("#bwk", B["big_walk"]); o.pop("#brule", B["big_rule"])
    o.a(f'tl.fromTo("#brule b", {{scale: 1}}, {{scale: 1.3, duration: 0.18, yoyo: true, repeat: 1}}, {B["big_ON"]:.3f});')
    o.a(f'tl.to(["#bico", "#brule", "#big .layer > div:nth-child(2)", "#big .layer > div:nth-child(1)"], {{opacity: 0, duration: 0.2}}, {B["ex"][0][0] - 0.3:.3f});')
    o.a(f'tl.to("#bexl", {{opacity: 1, duration: 0.2}}, {B["ex"][0][0] - 0.1:.3f});')
    for i, (s0, s1) in enumerate(B["ex"]):
        o.a(f'tl.set("#bx{i}", {{opacity: 0}}, 0);'); o.fade(f"#bx{i}", s0 - 0.05)
    o.fin("big", b)
    # small vehicles
    a, b = E[2]["start"], E[2]["end"]
    rows = "".join(f'<div class="kpill" id="sx{i}" style="margin:0 auto 14px;width:fit-content">{e} I am <i>in</i> the {n}.</div>' for i, (e, n) in enumerate(SMALLV))
    o.clip("small", a, b, 2, '<div class="c klab" id="stl" style="top:380px">CHHOTE VEHICLES</div>'
           f'<div class="c" style="top:432px;font:800 70px/1 J"><span id="sn0" style="color:#6B7280">🚗 car</span> &nbsp; <span id="sn1" style="color:#6B7280">🚕 taxi</span></div>'
           f'<div id="sex" style="left:60px;right:60px;top:540px">{rows}</div>'
           '<div class="c" id="sico" style="top:530px;display:flex;gap:140px"><div class="kico" id="ss"><span class="g">💺</span>sirf baitho ✓</div>'
           f'<div class="kico" id="swk" style="position:relative"><span class="g">🚶</span>walk <span style="color:{KR}">✕</span></div></div>'
           '<div class="c kpill" id="srule" style="top:770px">sirf baith sakte = <i>IN</i></div>')
    o.a(f'tl.to("#sn0", {{color: "#ffffff", duration: 0.2}}, {B["small_car"]:.3f});'); o.a(f'tl.to("#sn1", {{color: "#ffffff", duration: 0.2}}, {B["small_taxi"]:.3f});')
    for i, (s0, s1) in enumerate(B["sm_ex"]):
        o.a(f'tl.set("#sx{i}", {{opacity: 0}}, 0);'); o.fade(f"#sx{i}", s0 - 0.05)
    o.a(f'tl.to("#sex", {{opacity: 0, duration: 0.2}}, {B["small_rule"] - 0.2:.3f});')
    o.a('tl.set(["#ss", "#swk", "#srule"], {opacity: 0}, 0);'); o.pop("#ss", B["small_sit"]); o.pop("#swk", B["small_walk"]); o.pop("#srule", B["small_rule"])
    o.fin("small", b)
    # quick test (her van quiz)
    a = E[3]["start"]
    o.clip("quiz", a, DUR + 0.1, 3, '<div class="c klab" id="qc" style="top:380px">QUICK TEST · YOUR TURN</div>'
           '<div class="c kbig" id="qq" style="top:440px">I am <span style="color:#6B7280">____</span> the van. 🚐</div>'
           '<div class="c" style="top:600px;display:flex;gap:44px"><div class="kopt" id="qon">on</div><div class="kopt" id="qin">in</div></div>'
           f'<div class="c" id="qcta" style="top:750px;padding:18px 34px;border-radius:22px;border:3px dashed {KY};font:800 46px/1.2 J;text-align:center">'
           f'Comment karo: <span style="color:{KY}">on</span> ya <span style="color:{KB}">in</span>? 👇</div>', z=10)
    o.fade("#qc", a); o.fade("#qq", B["quiz_q"] - 0.1); o.pop("#qon", B["quiz_on"]); o.pop("#qin", B["quiz_in"]); o.pop("#qcta", B["quiz_cta"])
    o.a(f'tl.to("#quiz .layer > div", {{opacity: 0, duration: 0.2}}, {CLIP:.3f});')
    nudge(o, 830); recap(o, "dark", 300); follow_end(o, 1000)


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
    t1 = E[1]["start"]
    tiles = [("🚆", "TRAIN", RB), ("✈️", "PLANE", RT), ("🚗", "CAR", RO), ("💬", "GUESS", RP)]
    tl_html = "".join(f'<div class="tile" id="it{i}" style="border-color:{c}"><span class="ic">{e}</span>{n}</div>' for i, (e, n, c) in enumerate(tiles))
    o.clip("hook", 0, t1, 3, '<div class="paper" id="pp"></div>'
           f'<div class="c" style="top:270px;display:flex;align-items:center;gap:20px"><span class="topic" id="tp">IN vs ON</span><span id="tp2" style="font:800 44px/1 J;color:{RINK}">= VEHICLES! 🚦</span></div>'
           f'<div class="c" style="top:400px;display:flex;gap:22px">{tl_html}</div>'
           f'<div class="c sub" id="hs" style="top:1180px">I AM <b>___</b> THE TRAIN?</div>'
           f'<div class="c sub" id="hs2" style="top:1180px">90% SAY <b>"IN"</b> 😬</div>'
           f'<div class="c subw" id="hw" style="top:1180px">ON ✅</div>'
           f'<div class="c sub" id="hs3" style="top:1180px">I AM <b>ON</b> THE TRAIN.</div>')
    o.a(f'tl.fromTo("#tp", {{scale: 0.3, opacity: 0}}, {{scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2.5)"}}, 0.0);')
    o.a('tl.fromTo("#tp2", {opacity: 0, x: -20}, {opacity: 1, x: 0, duration: 0.3}, 0.3);')
    for i in range(4): o.a(f'tl.fromTo("#it{i}", {{rotationY: 90, opacity: 0}}, {{rotationY: 0, opacity: 1, duration: 0.35, ease: "power2.out"}}, {0.25 + i * 0.12:.3f});')
    for sel, a_, b_ in (("#hs", 0.0, B["q_most"] - 0.1), ("#hs2", B["q_most"], B["q_reveal"] - 0.7), ("#hw", B["q_reveal"] - 0.6, B["q_reveal"] - 0.05), ("#hs3", B["q_reveal"], t1)):
        o.a(f'tl.set("{sel}", {{opacity: 0}}, 0);'); o.pop(sel, a_, "scale: 0.6", 0.25)
        if b_ < t1: o.a(f'tl.to("{sel}", {{opacity: 0, duration: 0.12}}, {b_:.3f});')
    o.fin("hook", t1)
    # section 1: big vehicles
    a, b = E[1]["start"], E[1]["end"]
    pts = [("🚆", "TRAIN", "#DBEAFE"), ("✈️", "PLANE", "#CCFBF1"), ("🚢", "SHIP", "#E0E7FF"), ("🚌", "BUS", "#FEF3C7")]
    ph = "".join(f'<div class="pt" id="bp{i}" style="background:{c};color:{RINK}"><span class="ic">{e}</span>{n}</div>' for i, (e, n, c) in enumerate(pts))
    subs = [("bs0", B["big_khade"] - 0.2, B["big_walk"] - 0.1, 'KHADE <b>HO SAKTE</b> 🧍'), ("bs1", B["big_walk"], B["big_rule"] - 0.1, '<b>WALK</b> BHI KAR SAKTE 🚶'),
            ("bs2", B["big_rule"], B["ex"][0][0] - 0.1, 'BADE VEHICLES = <b>ON</b>')]
    subs += [(f"bs{3 + i}", s0, (B["ex"][i + 1][0] - 0.05 if i < 3 else b), f'I AM <b>ON</b> THE {n.upper()}.') for i, ((s0, s1), (e, n)) in enumerate(zip(B["ex"], BIGV))]
    o.clip("big", a, b, 2, f'<div class="c chip" id="bc" style="top:265px"><span class="n" style="background:{RB}">1</span><span style="color:{RO}">TRAIN</span> • <span style="color:{RB}">PLANE</span> • <span style="color:{RT}">SHIP</span> • <span style="color:{RP}">BUS</span></div>'
           f'<div class="c" style="top:355px;display:flex;gap:18px">{ph}</div>'
           + "".join(f'<div class="c sub" id="{i}" style="top:1180px">{h}</div>' for i, s0, s1, h in subs))
    o.pop("#bc", a, "y: -20")
    for i, k in enumerate([None, "big_plane", "big_ship", "big_bus"]):
        t = a + 0.2 if k is None else B[k]
        o.pop(f"#bp{i}", t)
    # current tile lit during examples
    for i, (s0, s1) in enumerate(B["ex"]):
        o.a(f'tl.to("#big .pt", {{opacity: 0.4, scale: 0.92, duration: 0.15}}, {s0 - 0.05:.3f});')
        o.a(f'tl.to("#bp{i}", {{opacity: 1, scale: 1.1, y: -10, duration: 0.25, ease: "back.out(3)"}}, {s0:.3f});')
    for i, s0, s1, h in subs:
        o.a(f'tl.set("#{i}", {{opacity: 0}}, 0);'); o.pop(f"#{i}", s0, "scale: 0.6", 0.25)
        if s1 < b: o.a(f'tl.to("#{i}", {{opacity: 0, duration: 0.1}}, {s1:.3f});')
    o.fin("big", b)
    # section 2: small vehicles
    a, b = E[2]["start"], E[2]["end"]
    pts = [("🚗", "CAR", "#FFEDD5"), ("🚕", "TAXI", "#FEF9C3")]
    ph = "".join(f'<div class="pt" id="sp{i}" style="background:{c};color:{RINK}"><span class="ic">{e}</span>{n}</div>' for i, (e, n, c) in enumerate(pts))
    subs = [(f"ss{i}", s0, (B["sm_ex"][1][0] - 0.05 if i == 0 else B["small_rule"] - 0.1), f'I AM <b>IN</b> THE {n.upper()}.') for i, ((s0, s1), (e, n)) in enumerate(zip(B["sm_ex"], SMALLV))]
    subs += [("ss2", B["small_rule"], B["small_sit"] - 0.1, 'CHHOTE VEHICLES = <b>IN</b>'), ("ss3", B["small_sit"], B["small_walk"] - 0.1, 'SIRF <b>BAITH</b> SAKTE 🪑'),
             ("ss4", B["small_walk"], b, 'WALK <b>NAHI</b> KAR SAKTE ❌')]
    o.clip("small", a, b, 2, f'<div class="c chip" id="sc" style="top:265px"><span class="n" style="background:{RO}">2</span><span style="color:{RO}">CAR</span> • <span style="color:#CA8A04">TAXI</span> = <span style="color:{RO}">IN</span></div>'
           f'<div class="c" style="top:355px;display:flex;gap:18px">{ph}</div>'
           + "".join(f'<div class="c sub" id="{i}" style="top:1180px">{h}</div>' for i, s0, s1, h in subs))
    o.pop("#sc", a, "y: -20"); o.pop("#sp0", B["small_car"]); o.pop("#sp1", B["small_taxi"])
    for i, (s0, s1) in enumerate(B["sm_ex"]):
        o.a(f'tl.to("#small .pt", {{opacity: 0.4, scale: 0.92, duration: 0.15}}, {s0 - 0.05:.3f});')
        o.a(f'tl.to("#sp{i}", {{opacity: 1, scale: 1.08, duration: 0.2, ease: "back.out(2)"}}, {s0:.3f});')
    for i, s0, s1, h in subs:
        o.a(f'tl.set("#{i}", {{opacity: 0}}, 0);'); o.pop(f"#{i}", s0, "scale: 0.6", 0.25)
        if s1 < b: o.a(f'tl.to("#{i}", {{opacity: 0, duration: 0.1}}, {s1:.3f});')
    o.fin("small", b)
    # your turn
    a = E[3]["start"]
    o.clip("quiz", a, DUR + 0.1, 3, '<div class="paper" style="height:1060px"></div>'
           f'<div class="c" style="top:280px;padding:10px 24px;border-radius:30px;background:{RINK};color:#fff;font:800 36px/1 J" id="qc">YOUR TURN</div>'
           '<div class="c" id="qv" style="top:350px;font:200px/1 sans-serif">🚐</div>'
           f'<div class="c" id="qcard" style="top:600px;width:880px;padding:34px 40px;border-radius:30px;background:#fff;box-shadow:0 14px 36px rgba(0,0,0,.15);text-align:left;font:800 80px/1.15 J;color:{RINK}">'
           f'I AM <span style="display:inline-block;width:200px;border-bottom:8px solid {RO}"></span><br><span style="color:{RO}">THE VAN.</span></div>'
           f'<div class="c" id="qo" style="top:880px;display:flex;gap:24px"><span class="subw" style="background:{RB};box-shadow:0 8px 0 #1D4ED8">ON?</span><span class="subw">IN?</span></div>'
           f'<div class="c" id="qcta" style="top:1240px;padding:22px 40px;border-radius:44px;background:{RO};color:#fff;font:800 46px/1 J;box-shadow:0 8px 0 #C2410C">💬 COMMENT YOUR ANSWER</div>', z=10)
    o.pop("#qc", a); o.a(f'tl.fromTo("#qv", {{x: 900}}, {{x: 0, duration: 0.6, ease: "power3.out"}}, {B["quiz_q"] - 0.2:.3f});')
    o.pop("#qcard", B["quiz_q"], "y: 40"); o.pop("#qo", B["quiz_on"]); o.pop("#qcta", B["quiz_cta"])
    o.a(f'tl.to("#qcta", {{y: -110, duration: 0.3}}, {CLIP:.3f});')
    o.a(f'tl.to("#quiz .layer > div", {{opacity: 0, duration: 0.2}}, {CLIP:.3f});')
    nudge(o, 1080); recap(o, "cream", 300); follow_end(o, 1360)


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


def compose(style, preview):
    W, H = (1080, 1920) if preview else (2160, 3840)
    ins, parts = [], []
    d = round(D_SHIFT * W / 1080) if style == "d" else 0
    for i, e in enumerate(E):
        ins += ["-ss", f"{e['a']}", "-t", f"{e['n'] / FPS + 0.3:.3f}", "-i", str(RAW / f"take_{e['take']}.mov")]
        f = (f"[{i}:v]fps={FPS},crop=iw/{ZOOM}:ih/{ZOOM}:(iw-iw/{ZOOM})/2:ih*{FACE_Y}-ih/{ZOOM}*{FACE_Y},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,"
             f"trim=end_frame={e['n']},setpts=PTS-STARTPTS")
        if d: f += f",crop={W}:{H - d}:0:0,pad={W}:{H}:0:{d}:black"
        parts.append(f + f"[v{i}]")
    k = len(SEGS)
    fc = (";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},"
          f"gblur=sigma={17 if preview else 34}:enable='gte(t,{CLIP:.3f})',format=yuv420p[b];[{k}:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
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
