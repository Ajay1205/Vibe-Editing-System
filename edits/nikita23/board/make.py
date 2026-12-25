"""Nikita 23 "PUSH vs PULL" style board (6 takes in order: V1 quiz hook + answer, V2 retention "comment PDF" in black and
white, V3 push meaning + examples, V4 pull meaning + examples, V5 "yaad rakhiye" rule, V6 pull the chair / push the box).
Three teaching-first directions, rows = A / B / C, columns = hook / B&W retention / push rule / example:
A Direction Arrows -- a YOU dot; PUSH arrow goes away (coral), PULL arrow comes towards you (blue).
B Door Signs       -- brushed-metal door plates PUSH / PULL (what people see on real doors), Hindi meaning under them.
C Tug Meter        -- one slider: ⟵ PULL (apni taraf) ... YOU ... PUSH (door) ⟶, a knob slides to the side she names.
She sits low (head top ~740): text above her head (262-660), cards on her chest (1180-1560)."""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
PU, PL, INK, GR, YE = "#FF6B4A", "#2F6BFF", "#111111", "#6B7280", "#FFD43B"
F = f"""@font-face{{font-family:J;font-weight:800;src:url(fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:Cv;src:url(fonts/caveat-latin-700-normal.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}}
.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 20px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.4)}}
.card{{background:#fff;border-radius:30px;box-shadow:0 18px 44px rgba(0,0,0,.3)}}
.pu{{color:{PU}}}.pl{{color:{PL}}}.sh .pu,.sh .pl{{-webkit-text-stroke:10px #fff;paint-order:stroke fill;text-shadow:none}}.y{{background:{YE};color:{INK};border-radius:12px;padding:0 12px;text-shadow:none}}
.btn{{display:inline-block;padding:14px 28px;border-radius:40px;color:#fff;font:800 36px/1 J;box-shadow:0 8px 20px rgba(0,0,0,.3)}}"""
tag = lambda t: f'<div class="a" style="left:30px;top:30px;padding:8px 16px;border-radius:10px;background:rgba(0,0,0,.6);font:800 28px/1 J;color:#fff">{t}</div>'
bg = lambda n, bw=False: f'<img class="bg" src="bg/{n}.jpg"' + (' style="filter:grayscale(1) contrast(1.08)"' if bw else '') + '>'


def bw_frame(t, accent):
    """Retention beat: her picture black and white, the CTA in colour (hook to watch till the end)."""
    return (bg("bw", True) + tag(t) +
            '<div class="a c sh" style="top:290px;font:800 58px/1.2 J;color:#fff">END तक देखिए 👀</div>'
            f'<div class="a c" style="top:390px"><span class="btn" style="background:{accent};font-size:44px">Comment “PDF” 📩</span></div>'
            '<div class="a c sh" style="top:490px;font:600 36px/1.3 J;color:#fff">DM में मिलेंगे quizzes ✍️</div>'
            '<div class="a c" style="top:1440px"><span class="btn" style="background:rgba(0,0,0,.65);font-size:32px">Push & Pull · कभी doubt नहीं 💯</span></div>')


# ---------------- A Direction Arrows ----------------
def arrows(push_on=True, pull_on=True, top=1190):
    o = lambda on: 1 if on else .25
    return (f'<div class="a c card" style="top:{top}px;width:860px;padding:26px 34px">'
            f'<div style="display:flex;align-items:center;justify-content:center;gap:18px;font:800 46px/1 J">'
            f'<span class="pl" style="opacity:{o(pull_on)}">PULL</span>'
            f'<svg width="200" height="60" style="opacity:{o(pull_on)}"><path d="M190 30 H30" stroke="{PL}" stroke-width="12" stroke-linecap="round"/><path d="M48 8 L18 30 L48 52" fill="none" stroke="{PL}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            f'<span style="padding:10px 18px;border-radius:40px;background:{INK};color:#fff;font-size:34px">🧍 YOU</span>'
            f'<svg width="200" height="60" style="opacity:{o(push_on)}"><path d="M10 30 H170" stroke="{PU}" stroke-width="12" stroke-linecap="round"/><path d="M152 8 L182 30 L152 52" fill="none" stroke="{PU}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            f'<span class="pu" style="opacity:{o(push_on)}">PUSH</span></div>'
            f'<div style="margin-top:14px;display:flex;justify-content:space-between;font:600 30px/1.2 J;color:{GR}">'
            f'<span style="opacity:{o(pull_on)}">अपनी तरफ़ खींचना</span><span style="opacity:{o(push_on)}">अपने से दूर करना</span></div></div>')


def a_hook():
    return (bg("hook") + tag("A") + '<div class="a c" style="top:270px"><span class="btn" style="background:#E1306C;font-size:30px">🧠 QUIZ</span></div>'
            '<div class="a c sh" style="top:340px;font:800 58px/1.25 J;color:#fff">दरवाज़े को अपनी तरफ़ खींचना 🚪</div>'
            f'<div class="a c" style="top:440px;display:flex;gap:24px"><span class="btn" style="background:{PU};font-size:46px">PUSH?</span><span class="btn" style="background:{PL};font-size:46px">PULL?</span></div>'
            + arrows(False, False))


def a_push():
    return (bg("push") + tag("A") + f'<div class="a c sh" style="top:290px;font:800 110px/1 J;color:#fff"><span class="pu">PUSH</span> 👐</div>'
            '<div class="a c sh" style="top:420px;font:800 44px/1.3 J;color:#fff">force लगाकर अपने से <span class="y">दूर</span> करना</div>'
            '<div class="a c" style="top:510px;display:flex;gap:14px;font:800 32px/1 J"><span class="btn" style="background:#fff;color:#111;font-size:32px">🚪 door खोलना</span><span class="btn" style="background:#fff;color:#111;font-size:32px">🛒 trolley आगे</span></div>'
            + arrows(True, False))


def a_ex():
    return (bg("ex") + tag("A") + '<div class="a c sh" style="top:300px;font:800 72px/1.2 J;color:#fff"><span class="pl">Pull</span> the chair 🪑</div>'
            '<div class="a c sh" style="top:400px;font:800 44px/1.3 J;color:#fff">= chair को अपनी <span class="y">तरफ़</span> लाना</div>'
            + arrows(False, True))


# ---------------- B Door Signs ----------------
def plate(word, col, hi, sub=None, w=440):
    return (f'<div style="width:{w}px;padding:24px 20px 20px;border-radius:22px;background:linear-gradient(160deg,#F7F8FA,#C9CED6 55%,#EEF0F3);'
            f'border:3px solid #9AA1AC;box-shadow:0 14px 34px rgba(0,0,0,.35),inset 0 2px 0 #fff;text-align:center">'
            f'<div style="font:800 84px/1 J;letter-spacing:6px;color:{col}">{word}</div>'
            f'<div style="margin-top:10px;font:800 34px/1.2 J;color:{INK}">{hi}</div>'
            + (f'<div style="margin-top:6px;font:600 26px/1.2 J;color:{GR}">{sub}</div>' if sub else '') + '</div>')


def b_hook():
    return (bg("hook") + tag("B") + '<div class="a c sh" style="top:280px;font:800 54px/1.25 J;color:#fff">दरवाज़े को अपनी तरफ़ खींचना 🚪<br>कौनसा sign? 🤔</div>'
            f'<div class="a c" style="top:1200px;display:flex;gap:30px">{plate("PUSH", PU, "?", w=380)}{plate("PULL", PL, "?", w=380)}</div>')


def b_push():
    return (bg("push") + tag("B") + '<div class="a c sh" style="top:300px;font:800 48px/1.3 J;color:#fff">force लगाकर चीज़ को<br>अपने से <span class="y">दूर</span> करना 👐</div>'
            f'<div class="a c" style="top:1200px">{plate("PUSH", PU, "अपने से दूर", "🚪 door खोलना · 🛒 trolley आगे", w=620)}</div>')


def b_ex():
    return (bg("ex") + tag("B") + '<div class="a c sh" style="top:300px;font:800 72px/1.2 J;color:#fff"><span class="pl">Pull</span> the chair 🪑</div>'
            f'<div class="a c" style="top:1200px;display:flex;gap:30px">{plate("PUSH", "#B8BEC8", "अपने से दूर", w=380)}{plate("PULL", PL, "अपनी तरफ़ ✓", w=380)}</div>')


# ---------------- C Tug Meter ----------------
def meter(pos, label=""):
    """pos -1 = full PULL, 0 = centre, 1 = full PUSH."""
    x = 430 + pos * 330
    return (f'<div class="a c card" style="top:1210px;width:900px;padding:26px 30px 22px">'
            f'<div style="display:flex;justify-content:space-between;font:800 40px/1 J"><span class="pl">⟵ PULL</span><span class="pu">PUSH ⟶</span></div>'
            f'<div style="position:relative;height:60px;margin-top:16px"><div style="position:absolute;left:0;right:0;top:24px;height:12px;border-radius:6px;'
            f'background:linear-gradient(90deg,{PL},#E5E7EB 50%,{PU})"></div><div style="position:absolute;left:{x - 30:.0f}px;top:0;width:60px;height:60px;border-radius:30px;'
            f'background:{INK};color:#fff;font:800 22px/60px J;text-align:center">YOU</div></div>'
            f'<div style="display:flex;justify-content:space-between;margin-top:10px;font:600 28px/1.2 J;color:{GR}"><span>अपनी तरफ़ खींचना</span><span>अपने से दूर करना</span></div>'
            + (f'<div style="margin-top:12px;font:800 34px/1.2 J;color:{INK}">{label}</div>' if label else '') + '</div>')


def c_hook():
    return (bg("hook") + tag("C") + '<div class="a c sh" style="top:280px;font:800 56px/1.25 J;color:#fff">दरवाज़े को अपनी तरफ़ खींचना 🚪</div>'
            f'<div class="a c sh" style="top:370px;font:800 84px/1 J;color:#fff"><span class="pu">PUSH</span> या <span class="pl">PULL</span>?</div>' + meter(0, "किस तरफ़? 🤔"))


def c_push():
    return (bg("push") + tag("C") + f'<div class="a c sh" style="top:290px;font:800 104px/1 J"><span class="pu">PUSH</span> 👐</div>'
            '<div class="a c sh" style="top:410px;font:800 44px/1.3 J;color:#fff">force लगाकर अपने से <span class="y">दूर</span> करना</div>' + meter(1, "🚪 door खोलना · 🛒 trolley आगे"))


def c_ex():
    return (bg("ex") + tag("C") + '<div class="a c sh" style="top:300px;font:800 72px/1.2 J;color:#fff"><span class="pl">Pull</span> the chair 🪑</div>' + meter(-1, "chair को अपनी तरफ़ लाना ✓"))


FR = [("ah", a_hook()), ("ab", bw_frame("A", PU)), ("ap", a_push()), ("ae", a_ex()),
      ("bh", b_hook()), ("bb", bw_frame("B", "#E1306C")), ("bp", b_push()), ("be", b_ex()),
      ("ch", c_hook()), ("cb", bw_frame("C", PL)), ("cp", c_push()), ("ce", c_ex())]
for n, body in FR:
    (H / f"_{n}.html").write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{F}</style></head><body>{body}</body></html>")
names = [n for n, _ in FR]
(H / "_shot.js").write_text("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const n of %s){await p.goto('file://%s/_'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:'%s/'+n+'.png'});}
await b.close();})();""" % (names, H, H))
subprocess.run(["node", str(H / "_shot.js")], check=True)
ins = sum([["-i", str(H / f"{n}.png")] for n in names], [])
lay = "|".join(f"{(i % 4) * 540}_{(i // 4) * 960}" for i in range(12))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", "".join(f"[{i}]scale=540:960[s{i}];" for i in range(12)) + "".join(f"[s{i}]" for i in range(12)) + f"xstack=inputs=12:layout={lay}[o]",
                "-map", "[o]", "-q:v", "2", str(H / "board.jpg")], check=True)
print("ok")
