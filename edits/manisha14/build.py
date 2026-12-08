"""Manisha 14 -- "Afforestation vs Deforestation" (6 takes: hook, afforestation, deforestation, Great Nicobar example,
"yaad rakhiye" summary, outro). Two looks (user, 8 Dec, from the style board): l = nature panel (sky + grass), d = black.
Like Nikita 17 D/R (the user's reference mechanic): a panel slides down at the start and PUSHES HER PICTURE DOWN; all
animation happens on the panel (saplings grow into a jungle, an axe fells trees into stumps, island + airport + a tree
counter to ~7 lakh); subtitles of everything she says on her chest (green = afforestation, red = deforestation); panel
slides back up at the end for the recap + follow tap. No grade.

  python3 -I build.py prep <l|d> [--preview] ; python3 -I mix.py ; hyperframes render overlay_<s> ; python3 -I build.py compose <s> [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "manisha14" / "raw"
FPS, SR, TAIL = 30, 48000, 3.4
ZOOM, FACE_Y = 1.15, 0.45
SEGS = [(1, 0.25, 13.45), (2, 0.30, 8.40), (3, 0.10, 5.00), (4, 0.25, 9.65), (5, 0.70, 9.40), (6, 0.30, 8.55)]  # silence edges
G, RD, INK = "#16A34A", "#DC2626", "#0F172A"
SHIFT, PANEL_H, PUSH_AT, PUSH_DUR = 420, 1080, 0.05, 0.45
CANVAS = {"l": "0x86EFAC", "d": "0x000000", "n": "0x65A30D"}


def edl():
    out, t = [], 0.0
    for tk, a, b in SEGS:
        n = round((b - a) * FPS); out.append(dict(take=tk, a=a, n=n, start=t, end=t + n / FPS)); t += n / FPS
    return out


E = edl()
def T(seg, s): return round(E[seg]["start"] + s - E[seg]["a"], 3)
CLIP = E[-1]["end"]; DUR = CLIP + TAIL
NUDGE = (T(4, 0.81), T(4, 3.3))

SUBS = [(0, 0.30, "<g>Afforestation</g> aur <r>deforestation</r>"), (0, 2.72, "ye dono words sunne mein kaafi similar lagte hain,"),
        (0, 5.66, "par kya aapko pata hai"), (0, 6.94, "in dono words ka actual difference kya hai?"), (0, 9.78, "To chaliye, aaj hum ise"),
        (0, 11.58, "ek aasaan tareeke se samajhte hain."),
        (1, 0.39, "Jahan pehle jungle nahi tha,"), (1, 2.14, "wahan naye ped lagane ko"), (1, 3.50, "hum <g>afforestation</g> kahenge."),
        (1, 5.66, "Simple words mein kahein to"), (1, 7.02, "<g>jungle banana</g>."),
        (2, 0.21, "Aur <r>deforestation</r> ka matlab"), (2, 2.18, "kisi jungle se kaafi pedon ko"), (2, 4.26, "<r>kaat dena</r>."),
        (3, 0.36, "Aur <r>deforestation</r> ka ek recent example hai"), (3, 3.22, "Great Nicobar Project,"), (3, 4.88, "jahan airport banane ke liye"),
        (3, 6.68, "lagbhag <r>7 lakh pedon</r> ko"), (3, 8.62, "kaatne ka project hai."),
        (4, 0.81, "Ab ek simple tareeke se"), (4, 2.48, "aap ise yaad rakhiye:"), (4, 3.82, "<g>Afforestation</g> matlab <g>jungle banana</g>,"),
        (4, 6.74, "<r>Deforestation</r> matlab <r>jungle kaatna</r>."),
        (5, 0.39, "Kabhi kabhi ek chhota sa word bhi"), (5, 2.26, "bade se bada concept clear kar deta hai."), (5, 4.74, "To I hope aaj ke is video se"),
        (5, 6.86, "aapko kuch naya seekhne mila ho.")]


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
    fx += [dict(name="whoosh-short", t=0.05, lu=-17), dict(name="pop", t=T(0, 0.30), lu=-14), dict(name="pop", t=T(0, 1.35), lu=-14)]
    fx += [dict(name="pop", t=T(1, 2.14) + i * 0.18, lu=-17) for i in range(5)] + [dict(name="ping", t=T(1, 3.80), lu=-15), dict(name="chime", t=T(1, 7.02), lu=-17)]
    fx += [dict(name="impact-bass-1", t=T(2, 3.28) + i * 0.22, lu=-17) for i in range(3)]
    fx += [dict(name="pop", t=T(3, 3.44), lu=-14), dict(name="whoosh-short", t=T(3, 5.24), lu=-15), dict(name="click-soft", t=T(3, 7.36), lu=-14),
           dict(name="impact-bass-1", t=T(3, 7.90), lu=-14), dict(name="pop", t=T(4, 3.82), lu=-14), dict(name="pop", t=T(4, 6.74), lu=-14),
           dict(name="ping", t=NUDGE[0] + 0.1, lu=-16), dict(name="click", t=round(CLIP + 2.35, 3), lu=-14), dict(name="chime", t=round(CLIP + 2.45, 3), lu=-15)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


class O:
    def __init__(s): s.els, s.js = [], []
    def clip(s, i, a, b, tr, inner, z=None):
        st = f' style="z-index:{z}"' if z else ""
        s.els.append(f'<div id="{i}" class="clip"{st} data-start="{a:.3f}" data-duration="{max(.05, b - a):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    def a(s, line): s.js.append(line)
    def fin(s, cid, t): s.a(f'tl.to("#{cid} .layer > div", {{opacity: 0, duration: 0.15}}, {t - 0.15:.3f});')
    def pop(s, sel, t, frm="scale: 0.4", d=0.35): s.a(f'tl.fromTo("{sel}", {{opacity: 0, {frm}}}, {{opacity: 1, scale: 1, x: 0, y: 0, duration: {d}, ease: "back.out(2)"}}, {t:.3f});')
    def fade(s, sel, t, d=0.3): s.a(f'tl.fromTo("{sel}", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: {d}, ease: "power3.out"}}, {t:.3f});')
    def hide(s, sel): s.a(f'tl.set("{sel}", {{opacity: 0}}, 0);')


CSS = f"""@font-face{{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}}@font-face{{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}}
@font-face{{font-family:A;src:url(fonts/anton.woff2)}}
html,body{{margin:0;background:transparent}}*{{box-sizing:border-box}}#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J}}
.clip,.layer{{position:absolute;inset:0}}.layer>div{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.e{{display:inline-block;line-height:1}}.cta{{padding:22px 40px;border-radius:44px;font:800 44px/1 J;box-shadow:0 12px 30px rgba(0,0,0,.35);color:#fff}}
#nudge,#end{{z-index:30}}
"""
TH = {"l": dict(panel="background:linear-gradient(#7DD3FC 0,#E0F2FE 700px,#BBF7D0 700px,#86EFAC 1080px)", ink=INK, sub="#334155", card="#fff", cardink=INK, ground="#A16207"),
      "d": dict(panel="background:#000", ink="#fff", sub="#9CA3AF", card="#1C1C1E", cardink="#fff", ground="#3F2A14")}


def common(o, st):
    """Subtitles of everything she says, the mid-reel follow nudge, the end recap + follow tap (all looks)."""
    o.clip("hdr", 0.3, CLIP, 9, f'<div class="c" id="hd0" style="top:262px;font:800 30px/1 J;letter-spacing:4px;color:{"#334155" if st != "d" else "#9CA3AF"}">2 WORDS · 1 DIFFERENCE 🌍</div>') if st != "n" else None
    if st != "n": o.fade("#hd0", 0.45)
    # subtitles on her chest
    for k, (seg, s0, h) in enumerate(SUBS):
        a = T(seg, s0); nx = SUBS[k + 1] if k + 1 < len(SUBS) else None
        b = T(nx[0], nx[1]) if nx and nx[0] == seg else E[seg]["end"]
        h2 = h.replace("<g>", f'<b style="color:#4ADE80">').replace("</g>", "</b>").replace("<r>", f'<b style="color:#F87171">').replace("</r>", "</b>")
        o.clip(f"sb{k}", a, b, 7, f'<div class="c" id="sbx{k}" style="top:1480px;max-width:840px;padding:12px 26px;border-radius:18px;background:rgba(15,23,42,.78);color:#fff;font:700 44px/1.25 J;text-align:center;text-wrap:balance">{h2}</div>', z=12)
        o.a(f'tl.fromTo("#sbx{k}", {{opacity: 0, y: 10}}, {{opacity: 1, y: 0, duration: 0.15}}, {a:.3f});')
    # follow nudge + end recap + follow tap
    o.clip("nudge", NUDGE[0], NUDGE[1], 8, '<div class="c cta" id="nd" style="top:900px;background:#E1306C">🔔 Follow karo · roz ek English trick</div>', z=30)
    o.pop("#nd", NUDGE[0]); o.fin("nudge", NUDGE[1])
    s = CLIP
    bg, fg = ("#fff", INK) if st == "l" else ("#141416", "#fff")
    o.clip("end", s, DUR + 0.1, 9, f'<div class="c" id="rcp" style="top:300px;width:940px;padding:28px 30px 32px;border-radius:34px;background:{bg};color:{fg};box-shadow:0 18px 50px rgba(0,0,0,.45);text-align:center">'
           f'<div style="font:800 40px/1 J;letter-spacing:2px">📌 SAVE KARO</div><div style="display:flex;gap:20px;margin-top:22px">'
           f'<div style="flex:1"><div style="font:400 66px/1 A;color:{G}">AFFORESTATION</div><div style="font:84px/1.3 sans-serif">🌱→🌳</div><div style="font:800 40px/1 J;color:{G}">jungle banana</div></div>'
           f'<div style="width:4px;border-radius:2px;background:#9CA3AF55"></div>'
           f'<div style="flex:1"><div style="font:400 66px/1 A;color:{RD}">DEFORESTATION</div><div style="font:84px/1.3 sans-serif">🌳→🪵</div><div style="font:800 40px/1 J;color:{RD}">jungle kaatna</div></div></div></div>'
           '<div class="c cta" id="fb" style="top:1000px;background:#E1306C">👉 Follow karo · roz ek English trick</div><div id="hdd" style="left:700px;top:1045px;font:96px/1 sans-serif">👆</div>', z=30)
    o.a(f'tl.fromTo("#rcp", {{opacity: 0, y: 40, scale: 0.94}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)"}}, {s + 0.1:.3f});')
    o.pop("#fb", s + 0.4)
    o.a(f'tl.fromTo("#hdd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 1.6:.3f});')
    o.a(f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.25:.3f});')
    o.a(f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💚", backgroundColor: "#111827"}}, {s + 2.35:.3f});')
    o.a(f'tl.to("#hdd", {{opacity: 0, duration: 0.3}}, {s + 2.7:.3f});')



def build(o, st):
    t = TH[st]
    o.clip("pnlc", 0, DUR + 0.1, 1, f'<div id="pnl" style="left:0;right:0;top:0;height:0;overflow:hidden;{t["panel"]}"></div>')
    o.a(f'tl.to("#pnl", {{height: {PANEL_H}, duration: {PUSH_DUR}, ease: "power2.inOut"}}, {PUSH_AT:.3f});')
    o.a(f'tl.to("#pnl", {{height: 0, duration: {PUSH_DUR}, ease: "power2.inOut"}}, {CLIP:.3f});')
    card = lambda i, top, html: f'<div class="c" id="{i}" style="top:{top}px;padding:18px 32px;border-radius:24px;background:{t["card"]};color:{t["cardink"]};font:800 46px/1.25 J;box-shadow:0 12px 30px rgba(0,0,0,.18)">{html}</div>'
    ground = lambda i="gr", top=790: f'<div id="{i}" style="left:90px;right:90px;top:{top}px;height:26px;border-radius:13px;background:{t["ground"]}"></div>'
    title = lambda i, pre, rest, col: f'<div class="c" id="{i}" style="top:345px;font:400 110px/1 A;color:{t["ink"]};white-space:nowrap"><span style="background:{col};color:#fff;padding:4px 20px 0;border-radius:16px">{pre}</span>{rest}</div>'
    # 1 hook
    a, b = 0.0, E[1]["start"]
    o.clip("s0", a, b, 2, f'<div class="c" id="h1" style="top:330px;font:400 120px/1 A;color:{G}">AFFORESTATION</div>'
           f'<div class="c" id="hv" style="top:462px;font:800 52px/1 J;color:{t["ink"]}">vs</div>'
           f'<div class="c" id="h2" style="top:530px;font:400 120px/1 A;color:{RD}">DEFORESTATION</div>'
           f'<div class="c" id="hsc" style="top:680px;display:flex;gap:26px;align-items:flex-end"><span class="e" id="hf1" style="font-size:100px">🌳</span><span class="e" id="hf2" style="font-size:110px">🌲</span>'
           f'<span class="e" id="hq" style="font:400 110px/1 A;color:{t["ink"]}">?</span><span class="e" id="hs1" style="font-size:84px">🪵</span><span class="e" id="hs2" style="font-size:84px">🪵</span></div>'
           + ground("gr0", 800) + card("hc1", 860, f'Sunne mein <b>same</b>… par <span style="color:{G}">difference</span> kya hai? 🤔')
           + card("hc2", 860, 'Aasaan tareeke se samajhte hain 👇'))
    o.a('tl.set("#gr0", {opacity: 0}, 0);'); o.a(f'tl.to("#gr0", {{opacity: 1, duration: 0.2}}, {PUSH_AT + PUSH_DUR:.3f});')  # nothing before the panel is in
    o.pop("#h1", max(T(0, 0.30), PUSH_AT + PUSH_DUR), "scale: 1.6"); o.fade("#hv", T(0, 1.0)); o.pop("#h2", T(0, 1.35), "scale: 1.6")
    for i, s0 in enumerate((0.6, 0.8)): o.pop(f"#hf{i + 1}", max(T(0, s0), PUSH_AT + PUSH_DUR + 0.05))
    for i, s0 in enumerate((1.6, 1.8)): o.pop(f"#hs{i + 1}", T(0, s0))
    o.hide("#hq"); o.pop("#hq", T(0, 8.20), "scale: 2.5")
    o.a(f'tl.to("#hq", {{rotation: 12, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut"}}, {T(0, 8.6):.3f});')
    o.hide("#hc1"); o.pop("#hc1", T(0, 3.54), "y: 30")
    o.a(f'tl.to("#hc1", {{opacity: 0, duration: 0.15}}, {T(0, 9.70):.3f});'); o.hide("#hc2"); o.pop("#hc2", T(0, 9.80), "y: 30")
    o.fin("s0", b)
    # 2 afforestation: bare ground -> saplings -> trees
    a, b = E[1]["start"], E[1]["end"]
    sap = "".join(f'<div id="ap{i}" style="left:{150 + i * 170}px;top:640px;width:120px;height:150px;text-align:center"><span class="e" id="aps{i}" style="position:absolute;left:20px;bottom:0;font-size:80px">🌱</span>'
                  f'<span class="e" id="apt{i}" style="position:absolute;left:-10px;bottom:0;font-size:{140 + (i % 2) * 20}px;transform-origin:50% 100%">{"🌳" if i % 2 == 0 else "🌲"}</span></div>' for i in range(5))
    o.clip("s1", a, b, 2, title("t1", "AF", "FORESTATION", G) + f'<div class="c" id="t1s" style="top:480px;font:800 48px/1 J;color:{G}">= jungle BANANA 🌱→🌳</div>'
           f'<div class="c" id="bare" style="top:700px;font:800 40px/1 J;color:{t["sub"]}">khaali zameen ❌🌳</div>' + sap + ground("gr1", 790)
           + card("ac", 860, f'Jahan jungle <b style="color:{RD}">nahi</b> tha → <b style="color:{G}">naye ped lagana</b> 🌱'))
    o.pop("#t1", a + 0.05, "scale: 1.5"); o.hide("#t1s"); o.pop("#t1s", T(1, 7.02), "y: 20")
    o.hide("#bare"); o.fade("#bare", T(1, 0.39)); o.a(f'tl.to("#bare", {{opacity: 0, duration: 0.2}}, {T(1, 2.0):.3f});')
    for i in range(5):
        o.hide(f"#aps{i}"); o.hide(f"#apt{i}")
        o.pop(f"#aps{i}", T(1, 2.14) + i * 0.18, "scale: 0, y: 30")
        o.a(f'tl.to("#aps{i}", {{opacity: 0, scale: 0.4, duration: 0.25}}, {T(1, 3.80) + i * 0.12:.3f});')
        o.a(f'tl.fromTo("#apt{i}", {{opacity: 0, scale: 0.2}}, {{opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.6)"}}, {T(1, 3.80) + i * 0.12:.3f});')
        o.a(f'tl.to("#apt{i}", {{rotation: 4, duration: 0.6, yoyo: true, repeat: 3, ease: "sine.inOut"}}, {T(1, 5.2) + i * 0.1:.3f});')
    o.hide("#ac"); o.pop("#ac", T(1, 2.0), "y: 30")
    o.fin("s1", b)
    # 3 deforestation: trees -> axe -> fall -> stumps
    a, b = E[2]["start"], E[2]["end"]
    trees = "".join(f'<div style="left:{150 + i * 170}px;top:620px;width:140px;height:170px"><span class="e" id="dst{i}" style="position:absolute;left:30px;bottom:0;font-size:80px">🪵</span>'
                    f'<span class="e" id="dt{i}" style="position:absolute;left:-10px;bottom:0;font-size:{150 + (i % 2) * 20}px;transform-origin:50% 100%">{"🌳" if i % 2 == 0 else "🌲"}</span></div>' for i in range(5))
    o.clip("s2", a, b, 2, title("t2", "DE", "FORESTATION", RD) + f'<div class="c" id="t2s" style="top:480px;font:800 48px/1 J;color:{RD}">= jungle KAATNA 🪓</div>'
           + trees + '<div id="axe" style="left:40px;top:600px;font:120px/1 sans-serif;transform-origin:80% 80%">🪓</div>' + ground("gr2", 790)
           + card("dc", 860, f'Jungle se <b style="color:{RD}">bahut saare ped kaat dena</b> 🪓'))
    o.pop("#t2", a + 0.05, "scale: 1.5"); o.hide("#t2s"); o.pop("#t2s", T(2, 4.26), "y: 20")
    for i in range(5):
        o.hide(f"#dst{i}"); fall = T(2, 2.9) + i * 0.32
        o.a(f'tl.to("#dt{i}", {{rotation: -85, opacity: 0, duration: 0.45, ease: "power2.in"}}, {fall:.3f});')
        o.a(f'tl.to("#dst{i}", {{opacity: 1, duration: 0.15}}, {fall + 0.3:.3f});')
    o.hide("#axe")
    o.a(f'tl.to("#axe", {{opacity: 1, duration: 0.15}}, {T(2, 2.18):.3f});')
    for i in range(5):
        x = 150 + i * 170 - 40; ta = T(2, 2.6) + i * 0.32
        o.a(f'tl.to("#axe", {{x: {x}, duration: 0.2, ease: "power2.out"}}, {ta:.3f});')
        o.a(f'tl.fromTo("#axe", {{rotation: -40}}, {{rotation: 20, duration: 0.12, yoyo: true, repeat: 1}}, {ta + 0.18:.3f});')
    o.a(f'tl.to("#axe", {{opacity: 0, duration: 0.2}}, {T(2, 4.6):.3f});')
    o.hide("#dc"); o.pop("#dc", T(2, 1.4), "y: 30")
    o.fin("s2", b)
    # 4 Great Nicobar example: island with trees, plane lands, counter to ~7 lakh, trees vanish
    a, b = E[3]["start"], E[3]["end"]
    isl = "".join(f'<span class="e" id="it{i}" style="position:absolute;left:{70 + i * 60}px;top:{30 + (i % 2) * 18}px;font-size:70px">🌳</span>' for i in range(6))
    o.clip("s3", a, b, 2, f'<div class="c" id="rx" style="top:330px;padding:10px 26px;border-radius:30px;background:{RD};color:#fff;font:800 40px/1 J">📍 RECENT EXAMPLE</div>'
           f'<div class="c" id="gn" style="top:405px;font:400 100px/1 A;color:{t["ink"]};white-space:nowrap">GREAT NICOBAR PROJECT</div>'
           f'<div id="island" style="left:90px;top:540px;width:520px;height:280px"><div style="position:absolute;left:0;right:0;bottom:0;height:150px;border-radius:50%;background:#FDE68A;box-shadow:0 0 0 18px rgba(56,189,248,.45)"></div>{isl}'
           '<span class="e" id="pin" style="position:absolute;left:220px;top:-40px;font-size:80px">📍</span><span class="e" id="pl" style="position:absolute;left:300px;top:110px;font-size:110px">✈️</span></div>'
           f'<div id="cnt" style="left:620px;top:560px;width:400px;text-align:center"><div style="font:800 34px/1 J;color:{t["sub"]}">PED KAATNE KA PLAN</div>'
           f'<div id="num" style="font:400 120px/1.1 A;color:{RD}">0</div><div style="font:800 40px/1 J;color:{t["ink"]}">~ lagbhag 🌳</div></div>'
           + card("nc", 860, f'Airport banane ke liye <b style="color:{RD}">~7 lakh ped</b> kaatne ka project'))
    o.pop("#rx", T(3, 0.66), "y: -20"); o.hide("#gn"); o.pop("#gn", T(3, 3.44), "scale: 1.4")
    o.hide("#island"); o.pop("#island", T(3, 3.6)); o.hide("#pin"); o.pop("#pin", T(3, 3.9), "y: -60")
    o.a(f'tl.fromTo("#pl", {{opacity: 0, x: 700, y: -260, rotation: -20}}, {{opacity: 1, x: 0, y: 0, rotation: 0, duration: 1.0, ease: "power2.out"}}, {T(3, 5.24):.3f});')
    o.hide("#cnt"); o.fade("#cnt", T(3, 6.5))
    o.a(f'var cn = {{v: 0}}; tl.to(cn, {{v: 700000, duration: 1.4, ease: "power2.out", onUpdate: function () {{ document.getElementById("num").textContent = Math.round(cn.v).toLocaleString("en-IN"); }}}}, {T(3, 6.68):.3f});')
    o.a(f'tl.set("#num", {{textContent: "7,00,000"}}, {T(3, 8.15):.3f});')
    for i in range(6):
        o.a(f'tl.to("#it{i}", {{rotation: -80, opacity: 0, duration: 0.35, ease: "power2.in"}}, {T(3, 7.0) + i * 0.18:.3f});')
    o.hide("#nc"); o.pop("#nc", T(3, 8.4), "y: 30")
    o.fin("s3", b)
    # 5 yaad rakhiye: split
    a, b = E[4]["start"], E[4]["end"]
    col = lambda i, c, w, m, e: (f'<div id="{i}" style="flex:1;padding:24px 16px;border-radius:28px;background:{t["card"]};text-align:center;box-shadow:0 12px 30px rgba(0,0,0,.15)">'
                                 f'<div style="font:400 64px/1 A;color:{c}">{w}</div><div style="margin-top:14px;font:84px/1 sans-serif">{e}</div>'
                                 f'<div style="margin-top:14px;font:800 42px/1.2 J;color:{c}">{m}</div></div>')
    o.clip("s4", a, b, 2, f'<div class="c" id="yr" style="top:340px;padding:12px 28px;border-radius:30px;background:{t["ink"]};color:{t["card"] if st == "l" else "#000"};font:800 44px/1 J">📌 YAAD RAKHIYE</div>'
           f'<div style="left:70px;right:70px;top:460px;display:flex;gap:24px">' + col("yA", G, "AFFORESTATION", "jungle BANANA", "🌱→🌳") + col("yD", RD, "DEFORESTATION", "jungle KAATNA", "🌳→🪵") + '</div>')
    o.pop("#yr", a + 0.05, "y: -20"); o.hide("#yA"); o.hide("#yD"); o.pop("#yA", T(4, 3.82), "y: 40"); o.pop("#yD", T(4, 6.74), "y: 40")
    o.fin("s4", b)
    # 6 outro
    a, b = E[5]["start"], E[5]["end"]
    o.clip("s5", a, b, 2, f'<div class="c" id="o1" style="top:400px;font:400 104px/1.1 A;color:{t["ink"]};text-align:center">EK CHHOTA SA WORD 💡<br><span style="color:{G}">BADA CONCEPT CLEAR</span></div>'
           f'<div class="c" id="o2" style="top:680px;display:flex;gap:20px;font:800 56px/1 J"><span style="color:{G}">AF = banana</span><span style="color:{t["sub"]}">·</span><span style="color:{RD}">DE = kaatna</span></div>')
    o.pop("#o1", a + 0.1, "y: 30"); o.hide("#o2"); o.pop("#o2", T(5, 2.26), "y: 30")
    o.fin("s5", b)
    common(o, st)

# ---------------- style N: living landscape + dictionary (new look, 8 Dec) ----------------
TREES = [(60, 820), (150, 790), (240, 830), (330, 800), (420, 845), (110, 900), (210, 930), (300, 905), (395, 940), (480, 900),
         (560, 860), (640, 820), (720, 850), (810, 805), (900, 840), (980, 815), (600, 930), (690, 905), (780, 945), (870, 915), (960, 950), (520, 965)]
GRN, BRN = "#4ADE80", "#B08050"


def build_n(o):
    st = "n"
    # panel = sunrise sky + sun + three hills; everything else lives on it
    hills = (f'<div id="hA" style="position:absolute;left:-200px;width:820px;top:760px;height:520px;border-radius:50%;background:{GRN}"></div>'
             f'<div id="hC" style="position:absolute;left:520px;width:820px;top:770px;height:520px;border-radius:50%;background:{BRN}"></div>'
             f'<div id="hB" style="position:absolute;left:200px;width:700px;top:850px;height:460px;border-radius:50%;background:{GRN}"></div>')
    trees = "".join(f'<span class="e" id="st{i}" style="position:absolute;left:{x + 8}px;top:{y + 30}px;font-size:50px;opacity:0">🪵</span>'
                    f'<span class="e" id="tr{i}" style="position:absolute;left:{x}px;top:{y - 40}px;font-size:{70 + (i % 3) * 12}px;transform-origin:50% 100%;opacity:0">{"🌳" if i % 2 == 0 else "🌲"}</span>'
                    for i, (x, y) in enumerate(TREES))
    sea = ('<div id="sea" style="position:absolute;left:0;right:0;top:660px;height:420px;opacity:0;background:linear-gradient(#38BDF8,#0369A1)">'
           '<div style="position:absolute;left:330px;top:90px;width:420px;height:170px;border-radius:50%;background:#FDE68A;box-shadow:0 0 0 22px rgba(255,255,255,.35)"></div>'
           + "".join(f'<span class="e" id="it{i}" style="position:absolute;left:{380 + i * 55}px;top:{80 + (i % 2) * 22}px;font-size:66px;transform-origin:50% 100%">🌳</span>' for i in range(6))
           + '<svg style="position:absolute;left:0;top:-200px;overflow:visible" width="1080" height="400"><path id="route" d="M 1000 40 Q 760 -40 600 190" fill="none" stroke="#fff" stroke-width="7" stroke-dasharray="16 16" opacity="0"/></svg>'
           '<span class="e" id="pl" style="position:absolute;left:560px;top:-20px;font-size:100px;opacity:0">✈️</span>'
           '<div id="lt" style="position:absolute;left:60px;top:300px;padding:12px 22px;border-radius:14px;background:rgba(15,23,42,.85);color:#fff;font:800 38px/1 J;opacity:0">📍 Great Nicobar, India</div></div>')
    o.clip("pnlc", 0, DUR + 0.1, 1, '<div id="pnl" style="left:0;right:0;top:0;height:0;overflow:hidden;background:linear-gradient(#FDE68A 0,#FDBA74 260px,#BAE6FD 640px)">'
           '<div id="sun" style="position:absolute;left:800px;top:560px;width:180px;height:180px;border-radius:50%;background:#FACC15;box-shadow:0 0 80px 30px rgba(250,204,21,.55)"></div>'
           f'{hills}{trees}{sea}</div>')
    o.a(f'tl.to("#pnl", {{height: {PANEL_H}, duration: {PUSH_DUR}, ease: "power2.inOut"}}, {PUSH_AT:.3f});')
    o.a(f'tl.to("#pnl", {{height: 0, duration: {PUSH_DUR}, ease: "power2.inOut"}}, {CLIP:.3f});')
    L = [i for i, (x, y) in enumerate(TREES) if x < 520]; R = [i for i in range(len(TREES)) if i not in L]
    def trees_on(ids, t, stagger=0.06):
        for k, i in enumerate(ids):
            o.a(f'tl.fromTo("#tr{i}", {{opacity: 0, scale: 0.2, rotation: 0}}, {{opacity: 1, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2)"}}, {t + k * stagger:.3f});')
            o.a(f'tl.to("#st{i}", {{opacity: 0, duration: 0.1}}, {t + k * stagger:.3f});')
    def trees_fall(ids, t, stagger=0.1):
        for k, i in enumerate(ids):
            o.a(f'tl.to("#tr{i}", {{rotation: -80, opacity: 0, duration: 0.4, ease: "power2.in"}}, {t + k * stagger:.3f});')
            o.a(f'tl.to("#st{i}", {{opacity: 1, duration: 0.15}}, {t + k * stagger + 0.3:.3f});')
    def hills(t, a, b, c, d=0.8):
        for h, col in (("hA", a), ("hB", b), ("hC", c)):
            o.a(f'tl.to("#{h}", {{backgroundColor: "{col}", duration: {d}}}, {t:.3f});')
    # dictionary card (top of the panel)
    def dcard(i, word, ipa, say, mean, col, extra=""):
        return (f'<div class="c" id="{i}" style="top:300px;width:900px;padding:26px 34px;border-radius:30px;background:#FFFBF2;box-shadow:0 16px 40px rgba(0,0,0,.2);text-align:left;color:{INK}">'
                f'<div style="display:flex;align-items:baseline;gap:18px"><span id="{i}w" style="display:inline-block;overflow:hidden;white-space:nowrap;font:800 76px/1.1 J;color:{col}">{word}</span>'
                f'<span style="font:600 30px/1 J;color:#6B7280;font-style:italic">noun</span></div>'
                f'<div style="margin-top:8px;font:600 34px/1.2 J;color:#6B7280">{ipa} · bolo: <b style="color:{INK}">{say}</b></div>'
                f'<div id="{i}m" style="margin-top:14px;font:800 48px/1.2 J">{mean}</div>{extra}</div>')
    tw = lambda i, t, d=0.9: o.a(f'tl.fromTo("#{i}w", {{width: 0}}, {{width: "auto", duration: {d}, ease: "steps(14)"}}, {t:.3f});')
    P0 = PUSH_AT + PUSH_DUR
    # 1 hook: half jungle | half stumps, both words type in
    a, b = 0.0, E[1]["start"]
    o.clip("s0", a, b, 2, f'<div class="c" id="hk" style="top:300px;width:900px;padding:26px 34px;border-radius:30px;background:#FFFBF2;box-shadow:0 16px 40px rgba(0,0,0,.2);color:{INK}">'
           f'<div id="hk1w" style="display:inline-block;overflow:hidden;white-space:nowrap;font:800 80px/1.15 J;color:#15803D">afforestation</div><div style="font:800 40px/1 J;color:#6B7280;margin:6px 0">vs</div>'
           f'<div id="hk2w" style="display:inline-block;overflow:hidden;white-space:nowrap;font:800 80px/1.15 J;color:{RD}">deforestation</div>'
           f'<div id="hkq" style="margin-top:12px;font:800 44px/1.2 J">Sunne mein same… <span style="color:#15803D">difference</span> kya hai? 🤔</div></div>')
    o.hide("#hk"); o.pop("#hk", P0, "y: -30")
    tw("hk1", max(T(0, 0.30), P0 + 0.1)); tw("hk2", T(0, 1.35)); o.hide("#hkq"); o.fade("#hkq", T(0, 3.54))
    trees_on(L, P0 + 0.2); o.a(f'tl.set({[f"#st{i}" for i in R]}, {{opacity: 1}}, {P0 + 0.2:.3f});')
    o.fin("s0", b)
    # 2 afforestation: bare brown land -> trees sprout everywhere -> green hills
    a, b = E[1]["start"], E[1]["end"]
    o.clip("s1", a, b, 2, dcard("dA", "afforestation", "/əˌfɒrɪˈsteɪʃn/", "a-for-es-TAY-shun", f'= jungle <span style="color:#15803D">BANANA</span> 🌱→🌳',
           "#15803D", f'<div id="dAx" style="margin-top:8px;font:600 34px/1.25 J;color:#374151">jahan jungle <b style="color:{RD}">nahi</b> tha, wahan <b style="color:#15803D">naye ped lagana</b></div>')
           + '<div class="c" id="bare" style="top:960px;padding:10px 20px;border-radius:14px;background:rgba(15,23,42,.8);color:#fff;font:800 36px/1 J">khaali zameen 🏜️</div>')
    o.a(f'tl.to({[f"#tr{i}" for i in L]}, {{opacity: 0, duration: 0.2}}, {a:.3f});'); o.a(f'tl.to({[f"#st{i}" for i in R]}, {{opacity: 0, duration: 0.2}}, {a:.3f});')
    hills(a, BRN, BRN, BRN, 0.4)
    o.pop("#dA", a + 0.1, "y: -30"); tw("dA", a + 0.3); o.hide("#dAm"); o.pop("#dAm", T(1, 7.02), "y: 20"); o.hide("#dAx"); o.fade("#dAx", T(1, 2.14))
    o.hide("#bare"); o.fade("#bare", T(1, 0.39)); o.a(f'tl.to("#bare", {{opacity: 0, duration: 0.2}}, {T(1, 2.05):.3f});')
    trees_on(list(range(len(TREES))), T(1, 2.14), 0.08); hills(T(1, 3.0), GRN, GRN, GRN, 1.2)
    o.a(f'tl.to({[f"#tr{i}" for i in range(len(TREES))]}, {{rotation: 4, duration: 0.6, yoyo: true, repeat: 3, ease: "sine.inOut"}}, {T(1, 5.4):.3f});')
    o.fin("s1", b)
    # 3 deforestation: chainsaw sweeps, trees fall into stumps, hills go brown
    a, b = E[2]["start"], E[2]["end"]
    order = sorted(range(len(TREES)), key=lambda i: TREES[i][0])
    o.clip("s2", a, b, 2, dcard("dD", "deforestation", "/diːˌfɒrɪˈsteɪʃn/", "dee-for-es-TAY-shun", f'= jungle <span style="color:{RD}">KAATNA</span> 🪓',
           RD, f'<div id="dDx" style="margin-top:8px;font:600 34px/1.25 J;color:#374151">jungle se <b style="color:{RD}">bahut saare ped kaat dena</b></div>')
           + '<div id="saw" style="left:-120px;top:800px;font:110px/1 sans-serif">🪚</div>')
    o.pop("#dD", a + 0.05, "y: -30"); tw("dD", a + 0.2); o.hide("#dDm"); o.pop("#dDm", T(2, 4.26), "y: 20"); o.hide("#dDx"); o.fade("#dDx", T(2, 1.44))
    o.a(f'tl.to("#saw", {{x: 1250, duration: 2.3, ease: "none"}}, {T(2, 2.18):.3f});')
    o.a(f'tl.to("#saw", {{rotation: 8, duration: 0.08, yoyo: true, repeat: 27}}, {T(2, 2.18):.3f});')
    trees_fall(order, T(2, 2.30), 2.1 / len(order)); hills(T(2, 3.0), BRN, BRN, BRN, 1.6)
    o.fin("s2", b)
    # 4 Great Nicobar: sea + island + plane route + counter
    a, b = E[3]["start"], E[3]["end"]
    o.clip("s3", a, b, 2, f'<div class="c" id="nx" style="top:300px;width:900px;padding:22px 34px;border-radius:30px;background:#FFFBF2;box-shadow:0 16px 40px rgba(0,0,0,.2);color:{INK};text-align:center">'
           f'<div style="display:inline-block;padding:8px 20px;border-radius:24px;background:{RD};color:#fff;font:800 32px/1 J">📍 RECENT EXAMPLE · DEFORESTATION</div>'
           f'<div id="ng" style="margin-top:12px;font:400 84px/1 A">GREAT NICOBAR PROJECT</div>'
           f'<div id="nc" style="margin-top:12px;display:flex;justify-content:center;align-items:baseline;gap:16px"><span id="num" style="font:400 96px/1 A;color:{RD}">0</span>'
           f'<span style="font:800 36px/1.2 J">ped kaatne ka plan 🌳<br><span style="color:#6B7280;font-weight:600">airport banane ke liye ✈️</span></span></div></div>')
    o.pop("#nx", a + 0.05, "y: -30"); o.hide("#ng"); o.pop("#ng", T(3, 3.44), "scale: 1.3"); o.hide("#nc"); o.fade("#nc", T(3, 5.0))
    o.a(f'tl.to("#sea", {{opacity: 1, duration: 0.5}}, {a + 0.1:.3f});')
    o.a(f'tl.to("#route", {{opacity: 1, duration: 0.3}}, {T(3, 5.0):.3f});')
    o.a(f'tl.fromTo("#pl", {{opacity: 0, x: 420, y: -40, rotation: -25}}, {{opacity: 1, x: 0, y: 190, rotation: 10, duration: 1.1, ease: "power2.inOut"}}, {T(3, 5.24):.3f});')
    o.a(f'tl.to("#lt", {{opacity: 1, duration: 0.3}}, {T(3, 3.6):.3f});')
    o.a(f'var cn = {{v: 0}}; tl.to(cn, {{v: 700000, duration: 1.4, ease: "power2.out", onUpdate: function () {{ document.getElementById("num").textContent = Math.round(cn.v).toLocaleString("en-IN"); }}}}, {T(3, 6.68):.3f});')
    o.a(f'tl.set("#num", {{textContent: "~7,00,000"}}, {T(3, 8.15):.3f});')
    for i in range(6): o.a(f'tl.to("#it{i}", {{rotation: -80, opacity: 0, duration: 0.35, ease: "power2.in"}}, {T(3, 7.0) + i * 0.18:.3f});')
    o.a(f'tl.to("#sea", {{opacity: 0, duration: 0.4}}, {b - 0.2:.3f});')
    o.fin("s3", b)
    # 5 yaad rakhiye: half jungle (green) | half stumps (brown), both cards
    a, b = E[4]["start"], E[4]["end"]
    sm = lambda i, w, m, e, c: (f'<div id="{i}" style="flex:1;padding:20px 18px;border-radius:26px;background:#FFFBF2;box-shadow:0 12px 30px rgba(0,0,0,.18);text-align:center">'
                                f'<div style="font:800 46px/1.1 J;color:{c}">{w}</div><div style="font:70px/1.3 sans-serif">{e}</div><div style="font:800 40px/1 J;color:{c}">{m}</div></div>')
    o.clip("s4", a, b, 2, f'<div class="c" id="yr" style="top:290px;padding:10px 26px;border-radius:30px;background:{INK};color:#fff;font:800 40px/1 J">📌 YAAD RAKHIYE</div>'
           '<div style="left:60px;right:60px;top:370px;display:flex;gap:24px">' + sm("yA", "afforestation", "jungle BANANA", "🌱→🌳", "#15803D") + sm("yD", "deforestation", "jungle KAATNA", "🌳→🪵", RD) + '</div>')
    o.pop("#yr", a + 0.05, "y: -20"); o.hide("#yA"); o.hide("#yD"); o.pop("#yA", T(4, 3.82), "y: 40"); o.pop("#yD", T(4, 6.74), "y: 40")
    trees_on(L, T(4, 3.82), 0.05); hills(T(4, 3.82), GRN, GRN, BRN, 0.6)
    o.fin("s4", b)
    # 6 outro: the jungle comes back, sun rises
    a, b = E[5]["start"], E[5]["end"]
    o.clip("s5", a, b, 2, f'<div class="c" id="ot" style="top:320px;width:900px;padding:26px 34px;border-radius:30px;background:#FFFBF2;box-shadow:0 16px 40px rgba(0,0,0,.2);color:{INK};text-align:center">'
           f'<div style="font:800 60px/1.15 J">Ek chhota sa word 💡<br><span style="color:#15803D">bada concept clear!</span></div>'
           f'<div id="ot2" style="margin-top:14px;font:800 42px/1 J"><span style="color:#15803D">AF = banana</span> · <span style="color:{RD}">DE = kaatna</span></div></div>')
    o.pop("#ot", a + 0.1, "y: -30"); o.hide("#ot2"); o.fade("#ot2", T(5, 2.26))
    trees_on(R, a + 0.3, 0.05); hills(a + 0.3, GRN, GRN, GRN, 0.8)
    o.a(f'tl.to("#sun", {{y: -200, duration: 2.5, ease: "power2.out"}}, {a + 0.3:.3f});')
    o.fin("s5", b)
    common(o, "n")


def overlay(st, preview):
    W = 1080 if preview else 2160
    od = HERE / f"overlay_{st}"; od.mkdir(exist_ok=True)
    for sub, src in (("fonts", HERE / "board_opts" / "fonts"), ("vendor", ROOT / "edits/nikita16/overlay/vendor")):
        if not (od / sub).exists(): shutil.copytree(src, od / sub)
    (od / "hyperframes.json").write_text(json.dumps({"name": f"manisha14-{st}"}))
    o = O(); (build_n(o) if st == "n" else build(o, st))
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{chr(10).join(o.els)}
</div></div><script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(o.js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page)


def push_expr(d):
    u = f"((t-{PUSH_AT:.3f})/{PUSH_DUR})"; v = f"((t-{CLIP:.3f})/{PUSH_DUR})"
    ss = lambda x: f"(3*{x}*{x}-2*{x}*{x}*{x})"
    return (f"if(lt(t,{PUSH_AT:.3f}),0,if(lt(t,{PUSH_AT + PUSH_DUR:.3f}),{d}*{ss(u)},if(lt(t,{CLIP:.3f}),{d},"
            f"if(lt(t,{CLIP + PUSH_DUR:.3f}),{d}*(1-{ss(v)}),0))))")


def compose(st, preview):
    W, H = (1080, 1920) if preview else (2160, 3840)
    ins, parts = [], []
    for i, e in enumerate(E):
        ins += ["-ss", f"{e['a']}", "-t", f"{e['n'] / FPS + 0.3:.3f}", "-i", str(RAW / f"take_{e['take']}.mov")]
        parts.append(f"[{i}:v]fps={FPS},crop=iw/{ZOOM}:ih/{ZOOM}:(iw-iw/{ZOOM})/2:ih*{FACE_Y}-ih/{ZOOM}*{FACE_Y},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,"
                     f"trim=end_frame={e['n']},setpts=PTS-STARTPTS[v{i}]")
    k = len(SEGS); d = round(SHIFT * W / 1080)
    fc = (";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},"
          f"gblur=sigma={17 if preview else 34}:enable='gte(t,{CLIP:.3f})'[her];color=c={CANVAS[st]}:s={W}x{H}:r={FPS}:d={DUR:.3f}[cv];"
          f"[cv][her]overlay=x=0:y='{push_expr(d)}':eval=frame,format=yuv420p[b];[{k}:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / (f"manisha14_{st}_preview.mp4" if preview else f"manisha14_{st}_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / f"overlay_{st}_{W}.webm"), "-i", str(HERE / "build" / "mix.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "prep": voice(); cues(); overlay(sys.argv[2], pv); print("clip", CLIP, "dur", DUR)
    elif c == "overlay": overlay(sys.argv[2], pv)
    else: compose(sys.argv[2], pv)
