"""Nikita 25 "POINT: 1 word, 3 meanings" (word series part 2 after LEVEL) style board. 5 takes: intro + series line,
"you have a point" = आपकी बात में दम है / सही है, "let's get straight to the point" = मुद्दे की बात, "let's meet at this point" =
जगह, comment CTA for the next word. User: "give me very nice designs". She sits low (head ~615-960, busy check shirt ->
cards at chest). Rows S1 / S2 / S3, columns = hook / meaning 1 / meaning 2 / meaning 3:
S1 Series Bold  -- the approved LEVEL look (Nikita 16 C2) for series continuity: Anton word in a tilted sky-blue box,
                   dark meaning pill, POINT n/3 bar, example sentence big in Anton with the phrase boxed + one icon.
S2 Dictionary   -- a premium dictionary entry above her head (point /pɔɪnt/ · noun), meanings 1-3 numbered, the current
                   one lit; her example sentence on a white card at chest with the phrase highlighted.
S3 Meaning tabs -- three tabs across the top (💬 सही बात · 🎯 मुद्दा · 📍 जगह) that light one by one, a big "POINT" with the
                   current meaning, example on a white card."""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
SKY, INK, YE = "#5BC0FF", "#111111", "#FFD43B"
F = f"""@font-face{{font-family:A;src:url(fonts/anton-latin-400-normal.woff2)}}
@font-face{{font-family:A;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:S;src:url(fonts/fraunces.woff2) format("woff2");font-weight:100 900}}
@font-face{{font-family:S;font-weight:100 900;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}}
.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.an{{font-family:A;color:#fff;text-transform:uppercase;-webkit-text-stroke:12px {INK};paint-order:stroke fill;letter-spacing:1px}}
.box{{display:inline-block;padding:2px 22px 6px;border-radius:14px;color:#fff;-webkit-text-stroke:0;transform:rotate(-3deg);box-shadow:0 10px 26px rgba(0,0,0,.35)}}
.dk{{display:inline-block;padding:12px 26px;border-radius:20px;background:rgba(17,17,17,.86);color:#fff;font:800 40px/1.25 J}}
.card{{background:#fff;border-radius:28px;box-shadow:0 18px 44px rgba(0,0,0,.3)}}
.hl{{background:{SKY};color:{INK};border-radius:12px;padding:0 12px}}"""
tag = lambda t: f'<div class="a" style="left:30px;top:30px;padding:8px 16px;border-radius:10px;background:rgba(0,0,0,.6);font:800 28px/1 J;color:#fff">{t}</div>'
bg = lambda n: f'<img class="bg" src="bg/{"abcd"[n]}.jpg">'
M = [("You have a <b>point</b>.", "आपकी बात में दम है · बात सही है", "💬"),
     ("Let's get straight to the <b>point</b>.", "मुद्दे की बात", "🎯"),
     ("Let's meet at this <b>point</b>.", "जगह", "📍")]


# ---------------- S1 Series Bold ----------------
def s1(n):
    if n == 0:
        return (bg(0) + tag("S1") + '<div class="a c" style="top:262px"><span class="dk" style="font-size:30px;padding:8px 18px">📚 1 WORD · 3 MEANINGS · PART 2</span></div>'
                f'<div class="a c an" style="top:330px;font-size:170px;line-height:1"><span class="box" style="background:{SKY};color:{INK}">POINT</span></div>'
                '<div class="a c an" style="top:520px;font-size:56px">Spelling same · meaning <span style="color:#FFD43B">3</span> 🤯</div>')
    en, hi, ic = M[n - 1]
    bar = "".join(f'<i style="display:inline-block;width:90px;height:12px;border-radius:6px;margin:0 6px;background:{SKY if i < n else "rgba(255,255,255,.45)"}"></i>' for i in range(3))
    return (bg(n) + tag("S1") + f'<div class="a c" style="top:262px;font:800 26px/1 J;color:#fff;letter-spacing:3px">POINT {n}/3 &nbsp;{bar}</div>'
            f'<div class="a c an" style="top:310px;font-size:118px;line-height:1"><span class="box" style="background:{SKY};color:{INK}">POINT</span> {ic}</div>'
            f'<div class="a c" style="top:470px"><span class="dk">= {hi}</span></div>'
            f'<div class="a c card" style="top:1150px;width:900px;padding:26px 30px;font:400 70px/1.15 A;text-transform:uppercase;color:{INK}">'
            f'{en.replace("<b>", f"<b style=font-weight:400;background:{SKY};padding:0_12px;border-radius:10px>".replace("_", " "))}</div>')


# ---------------- S2 Dictionary ----------------
def s2(n):
    rows = ""
    for i, (en, hi, ic) in enumerate(M):
        on = (i == n - 1)
        rows += (f'<div style="display:flex;gap:16px;align-items:baseline;padding:8px 14px;border-radius:12px;{"background:#EAF6FF;" if on else ""}'
                 f'opacity:{1 if (n == 0 or on or i < n - 1) else .35}"><b style="font:700 34px/1 S;color:{SKY if on else "#6B7280"}">{i + 1}.</b>'
                 f'<span style="font:800 34px/1.3 J;color:{INK}">{hi} {ic}</span></div>')
    card = (f'<div class="a c card" style="top:262px;width:880px;padding:26px 34px;text-align:left;background:#FFFDF8">'
            f'<div style="display:flex;align-items:baseline;gap:18px"><span style="font:800 88px/1 S;color:{INK}">point</span>'
            f'<span style="font:400 40px/1 S;color:#6B7280;font-style:italic">/pɔɪnt/</span><span style="margin-left:auto;padding:6px 14px;border-radius:16px;background:{SKY};font:800 24px/1 J">noun</span></div>'
            f'<div style="height:2px;background:#E5E7EB;margin:16px 0 10px"></div>{rows}</div>')
    if n == 0:
        return bg(0) + tag("S2") + card
    en = M[n - 1][0].replace("<b>", f'<b class="hl" style="font-weight:800">')
    return bg(n) + tag("S2") + card + f'<div class="a c card" style="top:1180px;width:900px;padding:28px 34px;font:800 58px/1.25 J;color:{INK}">{en}</div>'


# ---------------- S3 Meaning tabs ----------------
def s3(n):
    tabs = ""
    for i, (en, hi, ic) in enumerate(M):
        on = i == n - 1
        lbl = ["सही बात", "मुद्दा", "जगह"][i]
        tabs += (f'<div style="width:270px;padding:14px 0;border-radius:22px;text-align:center;font:800 34px/1 J;'
                 f'background:{SKY if on else "rgba(255,255,255,.92)"};color:{INK};opacity:{1 if (on or n == 0) else .55};box-shadow:0 8px 20px rgba(0,0,0,.25)">{ic} {lbl}</div>')
    top = f'<div class="a c" style="top:262px;display:flex;gap:18px">{tabs}</div>'
    if n == 0:
        return (bg(0) + tag("S3") + top + f'<div class="a c an" style="top:360px;font-size:150px;line-height:1">POINT</div>'
                '<div class="a c" style="top:540px"><span class="dk">1 word · 3 meanings 🤯</span></div>')
    en, hi, ic = M[n - 1]
    return (bg(n) + tag("S3") + top + f'<div class="a c an" style="top:360px;font-size:110px;line-height:1">POINT = <span style="color:{SKY}">{["सही बात", "मुद्दा", "जगह"][n - 1]}</span></div>'
            f'<div class="a c" style="top:500px"><span class="dk" style="font-size:34px">{hi}</span></div>'
            f'<div class="a c card" style="top:1180px;width:900px;padding:28px 34px;font:800 58px/1.25 J;color:{INK}">{en.replace("<b>", "<b class=hl>")}</div>')


FR = [(f"{k}{n}", fn(n)) for k, fn in (("s1", s1), ("s2", s2), ("s3", s3)) for n in range(4)]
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
