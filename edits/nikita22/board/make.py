"""Nikita 22 "had to" (मुझे ___ पड़ा -> I had to + V1) style board. User: "give me nice designs where people can learn from".
Three teaching-first directions (Nikita 13 rule: readability first, one font + Hindi font, white cards, few accents),
rows = rule / example / quiz frame:
A Formula Map   -- colour-matched parts: मुझे=I (grey), पड़ा=had to (yellow), verb=V1 (blue) in Hindi and English.
B To-Do List    -- "Things I HAD TO do" notebook that builds with each example (screenshot-able), quiz = empty line.
C Word Bridge   -- Hindi chips and English chips on her chest with connectors showing which word becomes which.
She sits low (head top ~630, face 650-1000): text above her head (262-600) and on her chest (1040-1560)."""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
YE, BL, INK, GR = "#FFD43B", "#1F5BD8", "#111111", "#6B7280"
F = f"""@font-face{{font-family:J;font-weight:800;src:url(fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:Cv;src:url(fonts/caveat-latin-700-normal.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}}
.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 20px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.4)}}
.card{{background:#fff;border-radius:30px;box-shadow:0 18px 44px rgba(0,0,0,.3)}}
.y{{background:{YE};border-radius:12px;padding:0 10px}}.b{{color:{BL};border-bottom:6px solid {BL}}}.g{{color:{GR}}}"""
tag = lambda t: f'<div class="a" style="left:30px;top:30px;padding:8px 16px;border-radius:10px;background:rgba(0,0,0,.6);font:800 28px/1 J;color:#fff">{t}</div>'
bg = lambda n: f'<img class="bg" src="bg/{n}.jpg">'


# ---------------- A Formula Map ----------------
def a_rule():
    return (bg("rule") + tag("A") +
            f'<div class="a c" style="top:280px;padding:10px 22px;border-radius:30px;background:{BL};font:800 28px/1 J;color:#fff;letter-spacing:2px">PAST · मजबूरी / ज़रूरी काम</div>'
            f'<div class="a c sh" style="top:350px;font:800 92px/1.1 J;color:#fff">करना <span class="y" style="color:{INK};text-shadow:none">पड़ा</span> = <span class="y" style="color:{INK};text-shadow:none">had to</span></div>'
            f'<div class="a c card" style="top:1080px;width:880px;padding:30px 36px">'
            f'<div style="font:800 54px/1.3 J;color:{INK}"><span class="g">मुझे</span> + <span class="b">V</span> + <span class="y">पड़ा</span></div>'
            f'<div style="margin:6px 0;font:800 40px/1 J;color:{GR}">⬇</div>'
            f'<div style="font:800 54px/1.3 J;color:{INK}"><span class="g">I</span> + <span class="y">had to</span> + <span class="b">V1</span></div>'
            f'<div style="margin-top:16px;font:600 30px/1.3 J;color:{GR}">important काम · routine काम</div></div>')


def a_ex():
    return (bg("ex") + tag("A") +
            f'<div class="a" style="right:120px;top:270px;padding:8px 16px;border-radius:20px;background:#fff;font:800 26px/1 J;color:{INK}">1 / 4</div>'
            f'<div class="a c sh" style="top:330px;font:800 70px/1.2 J;color:#fff">मुझे स्कूल <span style="color:#9CC0FF;border-bottom:6px solid #9CC0FF">जाना</span> <span class="y" style="color:{INK};text-shadow:none">पड़ा</span></div>'
            f'<div class="a c card" style="top:1120px;padding:30px 40px">'
            f'<div style="font:800 64px/1.3 J;color:{INK}">I <span class="y">had to</span> <span class="b">go</span> to school.</div>'
            f'<div style="margin-top:12px;display:flex;gap:30px;justify-content:center;font:600 28px/1 J;color:{GR}"><span>had to = पड़ा</span><span style="color:{BL}">go = V1</span></div></div>')


def a_quiz():
    return (bg("quiz") + tag("A") +
            f'<div class="a c" style="top:280px;padding:10px 22px;border-radius:30px;background:{YE};font:800 30px/1 J;color:{INK}">🧠 YOUR TURN</div>'
            f'<div class="a c sh" style="top:350px;font:800 66px/1.2 J;color:#fff">मुझे मीटिंग <span style="color:#9CC0FF">कैंसल करनी</span> <span class="y" style="color:{INK};text-shadow:none">पड़ी</span> 🤔</div>'
            f'<div class="a c card" style="top:1120px;padding:30px 40px">'
            f'<div style="font:800 62px/1.3 J;color:{INK}">I <span style="border-bottom:6px dashed {INK};padding:0 60px"> </span> <span style="border-bottom:6px dashed {BL};padding:0 60px"> </span> the meeting.</div>'
            f'<div style="margin-top:18px;display:inline-block;padding:12px 26px;border-radius:30px;background:#E1306C;font:800 34px/1 J;color:#fff">Comment karo 👇</div></div>')


# ---------------- B To-Do List ----------------
def todo(items, cur=None, quiz=False):
    rows = ""
    for k, t in enumerate(items):
        on = k == cur
        rows += (f'<div style="display:flex;align-items:center;gap:18px;padding:10px 0;border-bottom:2px solid #E5E7EB">'
                 f'<span style="width:44px;height:44px;border-radius:12px;flex:none;display:flex;align-items:center;justify-content:center;'
                 f'background:{"#22C55E" if not on else BL};color:#fff;font:800 28px/1 J">{"✓" if not on else k + 1}</span>'
                 f'<span style="font:800 40px/1.2 J;color:{INK}">{t}</span></div>')
    if quiz:
        rows += (f'<div style="display:flex;align-items:center;gap:18px;padding:12px 0"><span style="width:44px;height:44px;border-radius:12px;background:{YE};'
                 f'display:flex;align-items:center;justify-content:center;font:800 28px/1 J">?</span><span style="font:800 40px/1.2 J;color:{INK}">I ______ the meeting 🤔</span></div>')
    return (f'<div class="a c card" style="top:1020px;width:860px;padding:24px 34px;text-align:left">'
            f'<div style="font:700 50px/1 Cv;color:{BL}">Things I <b style="font-family:J;font-weight:800;font-size:40px;background:{YE};color:{INK};padding:0 10px;border-radius:10px">HAD TO</b> do 📝</div>'
            f'{rows}</div>')


ITEMS = ['I <span class="y">had to</span> go to school 🏫', 'I <span class="y">had to</span> cook food 🍳', 'I <span class="y">had to</span> wake up early ⏰',
         'I <span class="y">had to</span> do the homework 📚']


def b_rule():
    return (bg("rule") + tag("B") +
            f'<div class="a c sh" style="top:280px;font:800 110px/1 J;color:#fff">HAD TO 📌</div>'
            f'<div class="a c sh" style="top:420px;font:800 46px/1.3 J;color:#fff">= करना <span class="y" style="color:{INK};text-shadow:none">पड़ा</span> (past)</div>'
            + todo([]) .replace('</div></div>', '<div style="padding:16px 0;font:600 32px/1.3 J;color:#6B7280">जो काम ज़रूरी था या routine में था…</div></div></div>', 1))


def b_ex():
    return (bg("ex") + tag("B") + f'<div class="a c sh" style="top:300px;font:800 66px/1.2 J;color:#fff">मुझे स्कूल जाना <span class="y" style="color:{INK};text-shadow:none">पड़ा</span></div>'
            + todo(ITEMS[:1], cur=0))


def b_quiz():
    return (bg("quiz") + tag("B") + f'<div class="a c sh" style="top:300px;font:800 60px/1.2 J;color:#fff">मुझे मीटिंग कैंसल करनी <span class="y" style="color:{INK};text-shadow:none">पड़ी</span></div>'
            f'<div class="a c" style="top:400px;padding:12px 26px;border-radius:30px;background:#E1306C;font:800 34px/1 J;color:#fff">Answer comment karo 👇</div>'
            + todo(ITEMS, quiz=True))


# ---------------- C Word Bridge ----------------
def bridge(hi, en, links, qmark=False):
    """hi/en: list of (text, colour); links: pairs (hi index, en index)."""
    chip = lambda t, c, i, row: (f'<span id="{row}{i}" style="display:inline-block;margin:0 8px;padding:10px 20px;border-radius:18px;'
                                 f'background:{c};color:{INK if c in ("#fff", YE) else "#fff"};font:800 46px/1.15 J;box-shadow:0 8px 20px rgba(0,0,0,.25)">{t}</span>')
    top = "".join(chip(t, c, i, "h") for i, (t, c) in enumerate(hi))
    bot = "".join(chip(t, c, i, "e") for i, (t, c) in enumerate(en))
    return (f'<div class="a c" style="top:1060px">{top}</div><svg class="a" style="left:0;top:1130px" width="1080" height="190" id="sv"></svg>'
            f'<div class="a c" style="top:1310px">{bot}</div>'
            "<script>window.addEventListener('load',()=>{const L=" + str([list(x) for x in links]) + ";const s=document.getElementById('sv');"
            "for(const [h,e] of L){const a=document.getElementById('h'+h).getBoundingClientRect(),b=document.getElementById('e'+e).getBoundingClientRect();"
            "const x1=a.left+a.width/2,x2=b.left+b.width/2;const col=getComputedStyle(document.getElementById('e'+e)).backgroundColor;"
            "for(const [c,w] of [['#fff',13],[col,7]]){const p=document.createElementNS('http://www.w3.org/2000/svg','path');"
            "p.setAttribute('d',`M${x1} 10 C ${x1} 95, ${x2} 95, ${x2} 180`);p.setAttribute('stroke',c);p.setAttribute('stroke-width',w);"
            "p.setAttribute('fill','none');p.setAttribute('stroke-linecap','round');s.appendChild(p);}}});</script>")


def c_rule():
    return (bg("rule") + tag("C") + f'<div class="a c sh" style="top:290px;font:800 54px/1.2 J;color:#fff">Hindi → English 🔁</div>'
            f'<div class="a c sh" style="top:380px;font:800 40px/1.3 J;color:#fff">जब काम <span class="y" style="color:{INK};text-shadow:none">ज़रूरी</span> था या <span class="y" style="color:{INK};text-shadow:none">routine</span> में था</div>'
            + bridge([("मुझे", "#fff"), ("___ना", BL), ("पड़ा", YE)], [("I", "#fff"), ("had to", YE), ("V1", BL)], [(0, 0), (2, 1), (1, 2)]))


def c_ex():
    return (bg("ex") + tag("C") + f'<div class="a" style="right:120px;top:280px;padding:8px 16px;border-radius:20px;background:#fff;font:800 26px/1 J;color:{INK}">1 / 4</div>'
            f'<div class="a c sh" style="top:330px;font:800 60px/1.2 J;color:#fff">I had to go to school. 🏫</div>'
            + bridge([("मुझे", "#fff"), ("स्कूल", "#fff"), ("जाना", BL), ("पड़ा", YE)], [("I", "#fff"), ("had to", YE), ("go", BL), ("to school", "#fff")], [(0, 0), (3, 1), (2, 2), (1, 3)]))


def c_quiz():
    return (bg("quiz") + tag("C") + f'<div class="a c" style="top:290px;padding:12px 26px;border-radius:30px;background:#E1306C;font:800 34px/1 J;color:#fff">🧠 Answer comment karo 👇</div>'
            + bridge([("मुझे", "#fff"), ("मीटिंग", "#fff"), ("कैंसल करनी", BL), ("पड़ी", YE)], [("I", "#fff"), ("? ? ?", YE), ("? ? ?", BL), ("the meeting", "#fff")], [(0, 0), (3, 1), (2, 2), (1, 3)]))


FR = [("ar", a_rule()), ("br", b_rule()), ("cr", c_rule()), ("ae", a_ex()), ("be", b_ex()), ("ce", c_ex()), ("aq", a_quiz()), ("bq", b_quiz()), ("cq", c_quiz())]
for n, body in FR:
    (H / f"_{n}.html").write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{F}</style></head><body>{body}</body></html>")
names = [n for n, _ in FR]
(H / "_shot.js").write_text("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const n of %s){await p.goto('file://%s/_'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:'%s/'+n+'.png'});}
await b.close();})();""" % (names, H, H))
subprocess.run(["node", str(H / "_shot.js")], check=True)
ins = sum([["-i", str(H / f"{n}.png")] for n in names], [])
lay = "|".join(f"{(i % 3) * 540}_{(i // 3) * 960}" for i in range(9))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", "".join(f"[{i}]scale=540:960[s{i}];" for i in range(9)) + "".join(f"[s{i}]" for i in range(9)) + f"xstack=inputs=9:layout={lay}[o]",
                "-map", "[o]", "-q:v", "2", str(H / "board.jpg")], check=True)
print("ok")
