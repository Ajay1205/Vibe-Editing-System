"""Caption layer for Nikita 13 -- "Thank You: 6 better ways" in the approved "Clean List" style (board_v3).
User, 29 Nov: earlier boards were "same same", the next three (game / neon / scrapbook) too colourful -- "it should be
readable... we are teaching here". So: one font (Plus Jakarta Sans), white text with a soft shadow above her head, a
plain white card at chest with black text, ONE accent (blue #1F5BD8) on the key word; the sentences STAY and build into
a list (OFFICE 1-3, FRIENDS & FAMILY 4-6), the current number turns blue. Ending: all 6 on one card + "Save karo".
Usage: python3 -I overlay.py -> overlay/index.html (native 2160x3840)
"""

import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cut as C  # noqa: E402

# (take, line start, key-word time, English with [key], meaning)
OFFICE = [(2, 5.62, 5.94, "I am [grateful] for your help.", "Aapki help ke liye main shukraguzaar hoon"),
          (2, 7.55, 7.64, "I [appreciate] your support.", "Aapke support ki main kadar karti hoon"),
          (2, 9.70, 10.16, "I am [thankful] for your assistance.", "Aapki madad ke liye main aabhaari hoon")]
CASUAL = [(3, 7.10, 7.44, "You are [too kind].", "Aap bahut ache ho"),
          (3, 8.49, 9.24, "That's so [thoughtful] of you.", "Aapne kitna dhyaan rakha"),
          (3, 11.12, 11.86, "Thanks for [always being there] for me.", "Hamesha saath dene ke liye shukriya")]
SEC = {2: ("💼 OFFICE", "Professional setting mein", 0.15), 3: ("💛 FRIENDS &amp; FAMILY", "Casual setting mein", 0.10)}


def T(take, s, d=0.0):
    return round(C.T(take, s) + d, 3)


def clip(id_, s, e, track, inner):
    return (f'<div id="{id_}" class="clip" data-start="{s:.3f}" data-duration="{max(0.05, e - s):.3f}" '
            f'data-track-index="{track}"><div class="layer">{inner}</div></div>')


def en_html(t):
    return t.replace("[", "<b>").replace("]", "</b>")


def build():
    els, js = [], []
    dur = C.duration()
    IN = '{opacity: 0, y: 24}, {opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}'
    # hook (frame 1)
    e1 = C.take_end(1)
    els.append(clip("hk", 0, e1, 1, '<div class="ttl" id="h1">Sirf <s>“Thank you”</s> mat bolo<br><span class="acc">6 better ways</span> 👇</div>'))
    js.append('tl.fromTo("#h1 .acc", {scale: 0.9}, {scale: 1, duration: 0.4, ease: "back.out(2)"}, 0.05);')
    js.append(f'tl.to("#h1", {{opacity: 0, y: -14, duration: 0.2}}, {e1 - 0.2:.3f});')
    # the two lists
    n0 = 0
    for tk, items in ((2, OFFICE), (3, CASUAL)):
        s, e = C.take_start(tk), C.take_end(tk)
        head, sub, d = SEC[tk]
        rows = "".join(f'<div class="it" id="i{n0 + k}"><span class="n" id="n{n0 + k}">{n0 + k + 1}</span><div class="en">{en_html(en)}</div>'
                       f'<div class="hi">{hi}</div></div>' for k, (_, _, _, en, hi) in enumerate(items))
        els.append(clip(f"sec{tk}", s, e, 2, f'<div class="sec" id="sh{tk}">{head}<small>{sub}</small></div><div class="list" id="L{tk}">{rows}</div>'))
        js.append(f'tl.fromTo("#sh{tk}", {IN}, {s + d:.3f});')
        js.append(f'tl.set("#L{tk}", {{opacity: 0}}, {s:.3f});')
        for k, (t_, a, kw, en, hi) in enumerate(items):
            i = n0 + k
            at = T(t_, a, -0.12)
            if k == 0:
                js.append(f'tl.fromTo("#L{tk}", {{opacity: 0, y: 40}}, {{opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.6)"}}, {at - 0.1:.3f});')
            js.append(f'tl.set("#i{i}", {{display: "none"}}, {s:.3f});tl.set("#i{i}", {{display: "block"}}, {at:.3f});')
            js.append(f'tl.fromTo("#i{i}", {IN}, {at:.3f});')
            js.append(f'tl.fromTo("#i{i} b", {{color: "#16181D"}}, {{color: "#1F5BD8", duration: 0.2}}, {T(t_, kw, -0.04):.3f});')
            js.append(f'tl.fromTo("#n{i}", {{backgroundColor: "#EEF2FF", color: "#1F5BD8"}}, {{backgroundColor: "#1F5BD8", color: "#FFFFFF", duration: 0.2}}, {at:.3f});')
            if k + 1 < len(items):
                js.append(f'tl.to("#n{i}", {{backgroundColor: "#EEF2FF", color: "#1F5BD8", duration: 0.2}}, {T(items[k + 1][0], items[k + 1][1], -0.12):.3f});')
        js.append(f'tl.to("#sec{tk} .layer > div", {{opacity: 0, y: -12, duration: 0.18}}, {e - 0.19:.3f});')
        n0 += len(items)
    # recap: all 6
    s = C.take_start(4)
    rec = ('<div class="h">💼 OFFICE</div>' + "".join(f'<p>{en_html(en)}</p>' for *_, en, _h in OFFICE) +
           '<div class="h">💛 FRIENDS &amp; FAMILY</div>' + "".join(f'<p>{en_html(en)}</p>' for *_, en, _h in CASUAL))
    els.append(clip("rc", s, dur + 0.1, 3, f'<div class="ttl small" id="rt">Instead of <s>“Thank you”</s> 🔖</div><div class="list rec" id="rl">{rec}</div>'))
    js.append(f'tl.fromTo("#rt", {IN}, {s + 0.05:.3f});tl.fromTo("#rl", {{opacity: 0, y: 40}}, {{opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.6)"}}, {s + 0.15:.3f});')
    js.append(f'tl.fromTo("#rl p", {{opacity: 0, x: -20}}, {{opacity: 1, x: 0, duration: 0.25, stagger: 0.12}}, {s + 0.3:.3f});')
    fa = C.duration() - C.TAIL
    els.append(clip("sv", fa, dur + 0.1, 4, '<div class="save" id="sv">Save karo 🔖 &amp; use karo!</div>'))
    js.append(f'tl.fromTo("#sv", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {fa:.3f});')

    out = HERE / "overlay"
    (out / "vendor").mkdir(parents=True, exist_ok=True)
    (out / "fonts").mkdir(exist_ok=True)
    shutil.copy(C.ROOT / "node_modules/gsap/dist/gsap.min.js", out / "vendor/gsap.min.js")
    for f in (HERE / "board_v3" / "fonts").glob("*.woff2"):
        shutil.copy(f, out / "fonts" / f.name)
    (out / "hyperframes.json").write_text('{"name":"nikita13-overlay"}\n')
    page = TEMPLATE.replace("%DUR%", f"{dur:.3f}").replace("%ELS%", "\n".join(els)).replace("%JS%", "\n".join(js))
    (out / "index.html").write_text(page)
    print(out / "index.html", f"{len(els)} clips, {dur:.2f}s")


TEMPLATE = """<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script>
<style>
@font-face { font-family: J; src: url(fonts/pjs800.woff2); font-weight: 800; }
@font-face { font-family: J; src: url(fonts/pjs600.woff2); font-weight: 600; }
:root { --acc: #8FD3FF; --sh: 0 2px 3px rgba(0,0,0,.55), 0 6px 22px rgba(0,0,0,.55); }
html, body { margin: 0; background: transparent; }
#root { position: relative; width: 2160px; height: 3840px; overflow: hidden; }
#stage { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform: scale(2); transform-origin: 0 0; font-family: J; color: #fff; }
.clip { position: absolute; inset: 0; } .layer { position: absolute; inset: 0; }
.layer > div { position: absolute; }
.ttl { left: 0; top: 300px; width: 1080px; text-align: center; font: 800 76px/1.1 J; text-shadow: var(--sh); }
.ttl.small { font-size: 60px; }
.ttl s { text-decoration-thickness: 7px; opacity: .85; }
.acc { color: var(--acc); display: inline-block; }
.sec { left: 0; top: 290px; width: 1080px; text-align: center; font: 800 52px/1 J; letter-spacing: 4px; text-shadow: var(--sh); }
.sec small { display: block; margin-top: 16px; font: 600 38px/1 J; letter-spacing: 0; opacity: .92; }
.list { left: 80px; top: 1060px; width: 920px; box-sizing: border-box; padding: 26px 34px 6px; border-radius: 28px; background: #fff;
  box-shadow: 0 18px 44px rgba(0,0,0,.3); color: #16181D; }
.it { margin-bottom: 22px; padding-left: 70px; position: relative; }
.it .en { font: 800 48px/1.15 J; } .it .en b { font-weight: 800; }
.it .hi { margin-top: 4px; font: 600 32px/1.2 J; color: #6B7280; }
.it .n { position: absolute; left: 0; top: 2px; width: 50px; height: 50px; border-radius: 50%; background: #EEF2FF; color: #1F5BD8; font: 800 28px/50px J; text-align: center; }
.it + .it { border-top: 2px solid #EEF0F4; padding-top: 18px; }
.it + .it .n { top: 20px; }
.rec { top: 1000px; padding: 24px 34px 18px; }
.rec .h { font: 800 26px/1 J; letter-spacing: 3px; color: #1F5BD8; margin: 6px 0 10px; }
.rec p { margin: 0 0 10px; font: 800 36px/1.2 J; } .rec p b { color: #1F5BD8; }
.save { left: 0; right: 0; margin: 0 auto; width: fit-content; top: 1560px; padding: 14px 30px; border-radius: 40px; background: #1F5BD8; color: #fff;
  font: 800 40px/1 J; box-shadow: 0 10px 26px rgba(0,0,0,.3); }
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
