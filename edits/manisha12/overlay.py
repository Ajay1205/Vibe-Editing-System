"""Caption layer for Manisha 12 -- "Could · Would · Should" (approved board, user 2 Dec: "I love it").
Viral levers: frame-1 open loop (her end quiz "___ you help me?" + 3 option pills + "Answer end mein 👀"), a retention
line on take 10, colour-coded modals (could blue / would violet / should green) with a tab strip, "USE n/3" + title +
short Hinglish above her head, each example on a white card (modal in its colour, meaning in grey), a 3x3 CHEAT SHEET
end screen over her blurred last frame ("Screenshot / Save karo"), and the quiz with "Comment karo" before it.
Usage: M12_VERSION=a|b python3 -I overlay.py -> overlay/<v>/index.html (native 2160x3840)
"""

import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cut as C  # noqa: E402

COL = {"COULD": "#2563EB", "WOULD": "#7C3AED", "SHOULD": "#059669"}
# take, modal, n, of, title, hinglish, [(english onset, english, meaning, in viral)]
USES = [
    (2, "COULD", 1, 3, "Past ability 💪", "Jo hum pehle kar sakte the",
     [(7.89, "I {m} ride a bicycle<br>when I was 7.", "Jab main 7 saal ki thi, tab cycle chala sakti thi", True),
      (16.68, "I {m} speak a little English<br>when I was in school.", "School mein main thodi English bol leti thi", False)]),
    (3, "COULD", 2, 3, "Future possibility 🔮", "Future mein kya ho sakta hai",
     [(6.63, "We {m} miss the bus.", "Hamari bus chhoot sakti hai", True),
      (12.69, "She {m} come to my place.", "Wo mere ghar aa sakti hai", False)]),
    (4, "COULD", 3, 3, "Polite request 🙏", "Politely help maangna",
     [(6.66, "{M} you do this for me?", "Kya ye kaam aap mere liye kar sakte ho?", True),
      (12.42, "{M} you please pass me<br>that glass?", "Kya wo glass pass kar sakte ho?", False)]),
    (5, "WOULD", 1, 3, "Offer 🎁", "Kisi ko kuch offer karna",
     [(6.66, "{M} you like to watch<br>a movie with me?", "Kya mere saath movie dekhna pasand karoge?", True),
      (13.71, "{M} you like to have<br>a glass of water?", "Kya paani peena pasand karoge?", False)]),
    (6, "WOULD", 2, 3, "Past habit 🔁", "Pehle ki aadat batana",
     [(4.26, "I {m} visit my grandparents<br>every summer.", "Har summer vacation mein grandparents ke ghar jaati thi", True),
      (14.88, "We {m} play games after dinner.", "Khaane ke baad hum games khela karte the", False)]),
    (7, "WOULD", 3, 3, "Choice 💭", "Apni choice batana",
     [(3.45, "I {m} like to learn French.", "Main French seekhna chahungi", True),
      (9.39, "I {m} love to travel abroad.", "Mujhe videsh ghoomna pasand hoga", False)]),
    (8, "SHOULD", 1, 2, "Advice 💡", "Advice ya suggestion dena",
     [(6.72, "You {m} drink more water<br>every day.", "Aapko roz zyada paani peena chahiye", True),
      (14.58, "You {m} practise speaking<br>English every day.", "Roz English bolne ki practice kijiye", False)]),
    (9, "SHOULD", 2, 2, "Responsibility ✅", "Zimmedari batana",
     [(4.29, "We {m} keep our<br>surroundings clean.", "Hamein aas-paas safai rakhni chahiye", True),
      (11.49, "Children {m} respect<br>their parents.", "Bachchon ko parents ki respect karni chahiye", False)]),
]
Q = {"now": 0.99, "means": 2.43, "which": 4.65, "options": 6.78}  # take 11


def T(take, s, d=0.0):
    return round(C.T(take, s) + d, 3)


def clip(id_, s, e, track, inner):
    return (f'<div id="{id_}" class="clip" data-start="{s:.3f}" data-duration="{max(0.05, e - s):.3f}" '
            f'data-track-index="{track}"><div class="layer">{inner}</div></div>')


def opts(top=460):
    return (f'<div class="opts" style="top:{top}px">' + "".join(f'<span style="background:{COL[m]}">{m}</span>' for m in ("COULD", "SHOULD", "WOULD")) + '</div>')


def build():
    v = C.VERSION
    els, js = [], []
    dur = C.duration()
    IN = '{opacity: 0, y: 24, filter: "blur(8px)"}, {opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "power3.out"}'
    POP = '{opacity: 0, scale: 0.5}, {opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}'
    # ---- hook (frame 1) over take 1
    e1 = C.take_end(1)
    els.append(clip("hk", 0, e1, 1, f'<div class="hq" id="hq"><span class="bl"></span>you help me?</div>{opts()}'
                                     '<div class="hs" id="hs">90% log yahan <em>galti</em> karte hain 😬<br>Answer end mein 👀</div>'))
    js.append('tl.fromTo("#hk .opts span", {scale: 0.85}, {scale: 1, duration: 0.4, ease: "back.out(2.6)", stagger: 0.06}, 0.05);')
    js.append(f'tl.to("#hk .layer > div", {{opacity: 0, y: -14, duration: 0.2}}, {e1 - 0.2:.3f});')
    # ---- retention line over take 10
    s, e = C.take_start(10), C.take_end(10)
    els.append(clip("rt", s, e, 1, '<div class="ttl" id="r1">COULD · WOULD · SHOULD</div><div class="hs" id="r2" style="top:430px">End mein ek <em>QUIZ</em> hai…<br>last tak dekhna 👀</div>'))
    js.append(f'tl.fromTo("#r1", {POP}, {s + 0.05:.3f});tl.fromTo("#r2", {IN}, {s + 0.5:.3f});')
    js.append(f'tl.to("#rt .layer > div", {{opacity: 0, duration: 0.2}}, {e - 0.2:.3f});')
    # ---- tabs across the lesson
    ls, le = C.take_start(2), C.take_end(9)
    els.append(clip("tabs", ls, le, 2, '<div class="tabs">' + "".join(f'<span id="tb{m}">{m}</span>' for m in COL) + '</div>'))
    js.append(f'tl.fromTo("#tabs .tabs", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: 0.3}}, {ls:.3f});')
    for m, c in COL.items():
        first = min(C.take_start(u[0]) for u in USES if u[1] == m)
        last = max(C.take_end(u[0]) for u in USES if u[1] == m)
        js.append(f'tl.to("#tb{m}", {{backgroundColor: "{c}", color: "#FFFFFF", scale: 1.06, duration: 0.25}}, {first:.3f});')
        if last < le - 0.1:
            js.append(f'tl.to("#tb{m}", {{backgroundColor: "rgba(0,0,0,.4)", color: "rgba(255,255,255,.75)", scale: 1, duration: 0.25}}, {last:.3f});')
    # ---- uses and examples
    for u, (tk, m, n, of, title, hin, exs) in enumerate(USES):
        s, e = C.take_start(tk), C.take_end(tk)
        c = COL[m]
        els.append(clip(f"u{u}", s, e, 3, f'<div class="use" id="us{u}"><span class="n" style="color:{c}">{m} · USE {n} / {of}</span>'
                                         f'<div class="t">{title}</div><div class="h">{hin}</div></div>'))
        js.append(f'tl.fromTo("#us{u} .n", {POP}, {s + 0.05:.3f});tl.fromTo("#us{u} .t, #us{u} .h", {IN}, {s + 0.25:.3f});')
        js.append(f'tl.to("#us{u}", {{opacity: 0, duration: 0.18}}, {e - 0.18:.3f});')
        exl = [x for x in exs if v == "a" or x[3]]
        for k, (on, en, hi, _) in enumerate(exl):
            a = T(tk, on, -0.1)
            b = T(tk, exl[k + 1][0], -0.15) if k + 1 < len(exl) else e
            html = en.replace("{m}", f'<b style="color:{c}">{m.lower()}</b>').replace("{M}", f'<b style="color:{c}">{m.capitalize()}</b>')
            sz = ""
            els.append(clip(f"x{u}{k}", a, b, 4, f'<div class="card" id="c{u}{k}"><div class="en"{sz}>{html}</div><div class="hi">{hi}</div></div>'))
            js.append(f'tl.fromTo("#c{u}{k}", {{opacity: 0, y: 40, scale: 0.95}}, {{opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(1.7)"}}, {a:.3f});')
            js.append(f'tl.fromTo("#c{u}{k} b", {{scale: 1}}, {{scale: 1.15, duration: 0.18, yoyo: true, repeat: 1}}, {a + 0.4:.3f});')
            js.append(f'tl.to("#c{u}{k}", {{opacity: 0, y: -10, duration: 0.18}}, {b - 0.18:.3f});')
    # ---- quiz (take 11)
    s, e = C.take_start(11), C.take_end(11)
    els.append(clip("qz", s, e, 5, f'<div class="ttl" id="q0" style="top:270px;font-size:54px">YOUR TURN ✍️</div>'
                                    f'<div class="hq" id="q1" style="top:350px"><span class="bl"></span>you help me?</div>{opts(500)}'
                                    '<div class="hs" id="q2" style="top:630px">Kisi se help maang rahe ho 🙋</div>'
                                    '<div class="cta" id="q3">Comment karo 👇</div>'))
    js.append(f'tl.fromTo("#q0", {POP}, {s + 0.05:.3f});tl.fromTo("#q1", {IN}, {T(11, Q["now"], -0.1):.3f});')
    js.append(f'tl.fromTo("#q2", {IN}, {T(11, Q["means"], -0.1):.3f});')
    js.append(f'tl.fromTo("#qz .opts span", {{opacity: 0, y: 30, scale: 0.6}}, {{opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2.6)", stagger: 0.25}}, {T(11, Q["options"], -0.1):.3f});')
    js.append(f'tl.fromTo("#q3", {POP}, {T(11, Q["which"], 0.2):.3f});')
    js.append(f'tl.to("#q3", {{scale: 1.07, duration: 0.35, yoyo: true, repeat: 5, ease: "sine.inOut"}}, {T(11, Q["which"], 0.8):.3f});')
    # ---- end screen: cheat sheet over her blurred last frame
    s = C.edl()[-1]["end"]
    SHORT = ["could ride at 7", "could miss the bus", "could you pass…?", "would you like…?", "would visit every summer",
             "would like to learn", "should drink water", "should keep it clean"]
    cols = ""
    for m, c in COL.items():
        cells = "".join(f'<p>{t[:-2].strip()}<small>{SHORT[i]}</small></p>' for i, (tk, mm, n, of, t, h, exs) in enumerate(USES) if mm == m)
        cols += f'<div class="col"><h4 style="background:{c}">{m}</h4>{cells}</div>'
    els.append(clip("cs", s, dur + 0.1, 6, f'<div class="grid" id="gd"><h3>COULD · WOULD · SHOULD 🔖</h3><div class="gr">{cols}</div></div>'
                                            '<div class="save" id="sv">Screenshot / Save karo 🔖</div><div class="cmt" id="cm">Quiz ka answer comment karo 👇</div>'))
    js.append(f'tl.fromTo("#gd", {{opacity: 0, y: 40, scale: 0.94}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)"}}, {s:.3f});')
    js.append(f'tl.fromTo("#gd p", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.2, stagger: 0.07}}, {s + 0.3:.3f});')
    js.append(f'tl.fromTo("#sv", {POP}, {s + 1.0:.3f});tl.fromTo("#cm", {IN}, {s + 1.4:.3f});')
    # follow CTA (user, 2 Dec: "add Follow Karo -- I need followers"): button + hand tap -> "Following ✓"
    els.append(clip("fl", s + 1.8, dur + 0.1, 7, '<div class="fol" id="fb">👉 Follow karo · roz ek English trick</div><div class="hand" id="hd">👆</div>'))
    js.append(f'tl.fromTo("#fb", {POP}, {s + 1.8:.3f});')
    js.append(f'tl.fromTo("#hd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 2.4:.3f});')
    js.append(f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.95:.3f});')
    js.append(f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💛", backgroundColor: "#111827", color: "#FFFFFF"}}, {s + 3.05:.3f});')
    js.append(f'tl.to("#hd", {{opacity: 0, duration: 0.3}}, {s + 3.4:.3f});')
    # a quick, small mid-reel follow nudge as SHOULD starts
    ns = C.take_start(8) + 0.3
    els.append(clip("nd", ns, ns + 2.6, 7, '<div class="nudge" id="nu">🔔 Follow karo for daily English</div>'))
    js.append(f'tl.fromTo("#nu", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)"}}, {ns:.3f});')
    js.append(f'tl.to("#nu", {{opacity: 0, y: 20, duration: 0.25}}, {ns + 2.3:.3f});')

    out = HERE / "overlay" / v
    (out / "vendor").mkdir(parents=True, exist_ok=True)
    (out / "fonts").mkdir(exist_ok=True)
    shutil.copy(C.ROOT / "node_modules/gsap/dist/gsap.min.js", out / "vendor/gsap.min.js")
    for f in (HERE / "board" / "fonts").glob("*.woff2"):
        shutil.copy(f, out / "fonts" / f.name)
    (out / "hyperframes.json").write_text('{"name":"manisha12-overlay-%s"}\n' % v)
    page = TEMPLATE.replace("%DUR%", f"{dur:.3f}").replace("%ELS%", "\n".join(els)).replace("%JS%", "\n".join(js))
    (out / "index.html").write_text(page)
    print(out / "index.html", f"{len(els)} clips, {dur:.2f}s")


TEMPLATE = """<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script>
<style>
@font-face { font-family: J; src: url(fonts/pjs800.woff2); font-weight: 800; }
@font-face { font-family: J; src: url(fonts/pjs600.woff2); font-weight: 600; }
@font-face { font-family: Anton; src: url(fonts/anton.woff2); }
:root { --sh: 0 2px 3px rgba(0,0,0,.55), 0 8px 26px rgba(0,0,0,.5); }
html, body { margin: 0; background: transparent; }
#root { position: relative; width: 2160px; height: 3840px; overflow: hidden; }
#stage { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform: scale(2); transform-origin: 0 0; font-family: J; color: #fff; }
.clip { position: absolute; inset: 0; } .layer { position: absolute; inset: 0; }
.layer > div { position: absolute; }
.hq { left: 0; top: 300px; width: 1080px; text-align: center; font: 400 120px/1 Anton; text-transform: uppercase; text-shadow: var(--sh); }
.hq .bl { display: inline-block; width: 220px; border-bottom: 12px solid #FFD43B; margin-right: 18px; }
.opts { left: 0; top: 460px; width: 1080px; display: flex; justify-content: center; gap: 18px; }
.opts span { display: inline-block; padding: 16px 30px; border-radius: 40px; font: 800 44px/1 J; box-shadow: 0 10px 24px rgba(0,0,0,.3); }
.hs { left: 0; top: 580px; width: 1080px; text-align: center; font: 800 46px/1.25 J; text-shadow: var(--sh); }
.hs em { font-style: normal; color: #FFD43B; }
.ttl { left: 0; top: 320px; width: 1080px; text-align: center; font: 400 92px/1 Anton; letter-spacing: 1px; text-shadow: var(--sh); }
.tabs { left: 140px; top: 268px; width: 800px; display: flex; gap: 12px; }
.tabs span { flex: 1; text-align: center; padding: 12px 0; border-radius: 30px; background: rgba(0,0,0,.4); font: 800 32px/1 J; letter-spacing: 2px; color: rgba(255,255,255,.75); }
.use { left: 0; top: 355px; width: 1080px; text-align: center; }
.use .n { display: inline-block; padding: 10px 22px; border-radius: 30px; background: #fff; font: 800 30px/1 J; letter-spacing: 2px; }
.use .t { margin-top: 16px; font: 800 72px/1.1 J; text-shadow: var(--sh); }
.use .h { margin-top: 10px; font: 600 42px/1.2 J; text-shadow: var(--sh); }
.card { left: 70px; top: 1190px; width: 940px; box-sizing: border-box; padding: 26px 30px; border-radius: 28px; background: #fff; color: #16181D; text-align: center; box-shadow: 0 18px 44px rgba(0,0,0,.3); }
.card .en { font: 800 54px/1.18 J; } .card .en b { display: inline-block; font-weight: 800; }
.card .hi { margin-top: 10px; font: 600 36px/1.25 J; color: #6B7280; }
.cta { left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1440px; padding: 18px 36px; border-radius: 44px; background: #FFD43B; color: #111; font: 800 52px/1 J; box-shadow: 0 12px 28px rgba(0,0,0,.3); }
.grid { left: 50px; top: 270px; width: 980px; box-sizing: border-box; padding: 24px; border-radius: 28px; background: #fff; color: #16181D; box-shadow: 0 18px 44px rgba(0,0,0,.35); }
.grid h3 { margin: 0 0 16px; text-align: center; font: 400 60px/1 Anton; letter-spacing: 1px; }
.gr { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }
.col h4 { margin: 0 0 12px; padding: 14px 0; border-radius: 14px; text-align: center; color: #fff; font: 800 38px/1 J; letter-spacing: 2px; }
.col p { margin: 0 0 12px; padding: 16px 10px; border-radius: 14px; background: #F3F4F6; font: 800 32px/1.15 J; text-align: center; }
.col p small { display: block; margin-top: 8px; font: 700 27px/1.2 J; color: #4B5563; }
.save { left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1100px; padding: 18px 36px; border-radius: 44px; background: #FFD43B; color: #111; font: 800 50px/1 J; }
.fol { left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1330px; padding: 20px 36px; border-radius: 44px; background: #E1306C; color: #fff;
  font: 800 44px/1 J; box-shadow: 0 12px 28px rgba(0,0,0,.35); }
.hand { left: 700px; top: 1370px; font: 96px/1 sans-serif; }
.nudge { left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1520px; padding: 12px 26px; border-radius: 30px; background: rgba(17,24,39,.85); color: #fff; font: 800 34px/1 J; }
.cmt { left: 0; top: 1215px; width: 1080px; text-align: center; font: 800 46px/1 J; text-shadow: var(--sh); }
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="%DUR%" data-width="2160" data-height="3840" data-fps="30"><div id="stage">
%ELS%
</div></div>
<script>
  const tl = gsap.timeline({ paused: true });
  %JS%
  window.__timelines["main"] = tl;
</script></body></html>
"""

if __name__ == "__main__":
    build()
