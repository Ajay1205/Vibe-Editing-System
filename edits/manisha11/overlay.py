"""Caption layer for Manisha 11 -- "Basic vs Better" (approved direction B from board_opts, user 2 Dec).
One pair at a time, BIG, on the wall above her head: small grey "😐 BASIC" + struck basic phrase, then a huge white
"😎 BETTER" phrase (yellow pill label) as she says it. Six dots at the top fill per pair. Hook (frame 1): "Simple English
ko BETTER banao ✨". Quiz: "Be careful" struck + "😎 BETTER ❓" + "Comment karo 👇" (answer never shown).
Usage: python3 -I overlay.py -> overlay/index.html (native 2160x3840)
"""

import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cut as C  # noqa: E402

# (basic, basic onset, better, better onset) in take 2 seconds (energy onsets)
PAIRS = [("You first", 6.81, "After you", 8.04), ("Don't worry", 9.15, "No worries", 10.20),
         ("I think", 11.49, "I suppose", 12.42), ("I am busy", 13.68, "I'm tied up", 14.82),
         ("Wait a moment", 16.11, "Just a moment", 17.22), ("I understand", 18.54, "I get it", 19.68)]
Q = {"careful": 0.30, "instead": 1.60, "comment": 4.34}  # take 3


def T(take, s, d=0.0):
    return round(C.T(take, s) + d, 3)


def clip(id_, s, e, track, inner):
    return (f'<div id="{id_}" class="clip" data-start="{s:.3f}" data-duration="{max(0.05, e - s):.3f}" '
            f'data-track-index="{track}"><div class="layer">{inner}</div></div>')


def build():
    els, js = [], []
    dur = C.duration()
    IN = '{opacity: 0, y: 26, filter: "blur(8px)"}, {opacity: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "power3.out"}'
    # hook (frame 1) over the start take
    e1 = C.take_end(1)
    els.append(clip("hk", 0, e1, 1, '<div class="hk" id="h1">Simple English ko<br><span class="yb">BETTER</span> banao ✨<div class="hs" id="h2">6 easy upgrades 👇</div></div>'))
    js.append('tl.fromTo("#h1 .yb", {scale: 0.85}, {scale: 1, duration: 0.45, ease: "back.out(2.4)"}, 0.05);')
    js.append(f'tl.fromTo("#h2", {IN}, {T(1, 4.6):.3f});')
    js.append(f'tl.to("#h1", {{opacity: 0, y: -16, duration: 0.2}}, {e1 - 0.2:.3f});')
    # dots across the six pairs
    s2, e2 = C.take_start(2), C.take_end(2)
    els.append(clip("dots", s2, e2, 2, '<div class="dots">' + "".join(f'<i id="d{k}"></i>' for k in range(6)) + '</div>'))
    js.append(f'tl.fromTo("#dots .dots", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {s2:.3f});')
    # "for example" line before the first pair
    els.append(clip("fe", s2, T(2, PAIRS[0][1], -0.1), 3, '<div class="fe" id="fe">For example 👇</div>'))
    js.append(f'tl.fromTo("#fe", {IN}, {s2 + 0.05:.3f});')
    for k, (b, bt, g, gt) in enumerate(PAIRS):
        a = T(2, bt, -0.1)
        e = T(2, PAIRS[k + 1][1], -0.1) if k + 1 < len(PAIRS) else e2
        els.append(clip(f"p{k}", a, e, 4, f'<div class="pair"><span class="pill g" id="pg{k}">😐 BASIC</span><div class="t1"><span class="sk" id="b{k}">{b}<i id="k{k}"></i></span></div>'
                                          f'<div style="margin-top:38px"><span class="pill y" id="py{k}">😎 BETTER</span></div><div class="t2" id="g{k}">{g}</div></div>'))
        js.append(f'tl.fromTo("#pg{k}, #b{k}", {IN}, {a:.3f});')
        js.append(f'tl.fromTo("#k{k}", {{scaleX: 0}}, {{scaleX: 1, duration: 0.25, ease: "power2.out"}}, {T(2, gt, -0.15):.3f});')
        js.append(f'tl.fromTo("#b{k}", {{opacity: 1}}, {{opacity: 0.7, duration: 0.25}}, {T(2, gt, -0.15):.3f});')
        js.append(f'tl.fromTo("#py{k}", {{opacity: 0, scale: 0.5}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.6)"}}, {T(2, gt, -0.12):.3f});')
        js.append(f'tl.fromTo("#g{k}", {{opacity: 0, scale: 1.25, filter: "blur(10px)"}}, {{opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.35, ease: "power3.out"}}, {T(2, gt, -0.06):.3f});')
        js.append(f'tl.to("#d{k}", {{backgroundColor: "#FFD43B", width: 64, duration: 0.25}}, {T(2, gt):.3f});')
        js.append(f'tl.to("#p{k} .pair", {{opacity: 0, y: -14, duration: 0.15}}, {e - 0.15:.3f});')
        # the finished pair stays readable as a small line under the dots while she says the next one
        de = T(2, PAIRS[k + 2][1], -0.1) if k + 2 < len(PAIRS) else (e2 if k + 1 < len(PAIRS) else e)
        if k + 1 < len(PAIRS):
            els.append(clip(f"dn{k}", e - 0.05, de, 6, f'<div class="done" id="dn{k}l">✓ <s>{b}</s> → <b>{g}</b></div>'))
            js.append(f'tl.fromTo("#dn{k}l", {{opacity: 0, y: 40, scale: 1.3}}, {{opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "power3.out"}}, {e - 0.05:.3f});')
            js.append(f'tl.to("#dn{k}l", {{opacity: 0, duration: 0.15}}, {de - 0.15:.3f});')
    # quiz
    s3 = C.take_start(3)
    els.append(clip("qz", s3, dur + 0.1, 5, '''<div class="pair"><div class="yt" id="qt">YOUR TURN ✍️</div>
      <span class="pill g" id="qg">😐 BASIC</span><div class="t1 st" id="qb" style="text-decoration-color:rgba(255,255,255,.9)">Be careful</div>
      <div style="margin-top:38px"><span class="pill y" id="qy">😎 BETTER</span></div><div class="t2" id="qa">❓❓❓</div></div>
      <div class="cta" id="qc">Comment karo 👇</div>'''))
    js.append(f'tl.fromTo("#qt", {IN}, {s3 + 0.05:.3f});')
    js.append(f'tl.fromTo("#qg, #qb", {IN}, {T(3, Q["careful"], -0.1):.3f});')
    js.append(f'tl.fromTo("#qy, #qa", {IN}, {T(3, Q["instead"], -0.1):.3f});')
    js.append(f'tl.to("#qa", {{scale: 1.08, duration: 0.4, yoyo: true, repeat: 7, ease: "sine.inOut"}}, {T(3, Q["instead"], 0.4):.3f});')
    js.append(f'tl.fromTo("#qc", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {T(3, Q["comment"], -0.1):.3f});')

    out = HERE / "overlay"
    (out / "vendor").mkdir(parents=True, exist_ok=True)
    (out / "fonts").mkdir(exist_ok=True)
    shutil.copy(C.ROOT / "node_modules/gsap/dist/gsap.min.js", out / "vendor/gsap.min.js")
    for f in (HERE / "board" / "fonts").glob("*.woff2"):
        shutil.copy(f, out / "fonts" / f.name)
    (out / "hyperframes.json").write_text('{"name":"manisha11-overlay"}\n')
    page = TEMPLATE.replace("%DUR%", f"{dur:.3f}").replace("%ELS%", "\n".join(els)).replace("%JS%", "\n".join(js))
    (out / "index.html").write_text(page)
    print(out / "index.html", f"{len(els)} clips, {dur:.2f}s")


TEMPLATE = """<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script>
<style>
@font-face { font-family: J; src: url(fonts/pjs800.woff2); font-weight: 800; }
@font-face { font-family: J; src: url(fonts/pjs600.woff2); font-weight: 600; }
:root { --sh: 0 2px 3px rgba(0,0,0,.55), 0 8px 26px rgba(0,0,0,.5); }
html, body { margin: 0; background: transparent; }
#root { position: relative; width: 2160px; height: 3840px; overflow: hidden; }
#stage { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform: scale(2); transform-origin: 0 0; font-family: J; color: #fff; }
.clip { position: absolute; inset: 0; } .layer { position: absolute; inset: 0; }
.layer > div { position: absolute; }
.hk { left: 0; top: 310px; width: 1080px; text-align: center; font: 800 86px/1.12 J; text-shadow: var(--sh); }
.yb { display: inline-block; padding: 2px 20px 8px; border-radius: 18px; background: #FFD43B; color: #111; text-shadow: none; }
.hs { margin-top: 22px; font: 800 48px/1 J; }
.dots { left: 0; top: 268px; width: 1080px; display: flex; justify-content: center; gap: 12px; }
.dots i { width: 44px; height: 12px; border-radius: 6px; background: rgba(255,255,255,.4); }
.fe { left: 0; top: 430px; width: 1080px; text-align: center; font: 800 70px/1 J; text-shadow: var(--sh); }
.done { left: 0; top: 305px; width: 1080px; text-align: center; font: 800 40px/1 J; text-shadow: var(--sh); }
.done s { opacity: .7; font-weight: 600; } .done b { color: #FFD43B; }
.pair { left: 0; top: 385px; width: 1080px; text-align: center; }
.pill { display: inline-block; padding: 10px 22px; border-radius: 30px; font: 800 30px/1 J; letter-spacing: 3px; }
.pill.g { background: rgba(0,0,0,.45); color: #E5E7EB; } .pill.y { background: #FFD43B; color: #111; }
.t1 { margin-top: 14px; font: 600 66px/1.1 J; color: #F3F4F6; text-shadow: var(--sh); }
.sk { position: relative; display: inline-block; } .sk i { position: absolute; left: -6px; right: -6px; top: 52%; height: 5px; border-radius: 3px; background: rgba(255,255,255,.95); transform-origin: 0 50%; transform: scaleX(0); box-shadow: 0 1px 3px rgba(0,0,0,.4); }
.t1.st { text-decoration: line-through; text-decoration-thickness: 5px; opacity: .75; }
.t2 { margin-top: 18px; font: 800 118px/1.05 J; color: #fff; text-shadow: var(--sh); }
.yt { margin-bottom: 26px; font: 800 52px/1 J; text-shadow: var(--sh); }
.cta { left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1480px; padding: 16px 32px; border-radius: 40px; background: #FFD43B; color: #111; font: 800 46px/1 J; }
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
