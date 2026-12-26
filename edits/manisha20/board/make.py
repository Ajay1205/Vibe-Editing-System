"""Manisha 20 "5 daily phrases" style board (3 takes: intro + You got this / That makes sense, What a shame / What's the catch,
So far so good + follow line). User: two videos (one edited freely with her intro, one starting at 0:03 straight on the first
phrase) + "very nice design". Three directions, rows = G / H / I, columns = hook / phrase 1 / phrase 3 / end:
G Tear-off Calendar -- a cream desk-calendar page per phrase ("PHRASE 01/05"), serif English, Hindi meaning in red ink,
   "use it when..." line; pages tear away between phrases.
H Sticker Pop       -- Anton phrase on a tilted berry box + big emoji sticker + Hindi pill + a "😐 → 😎 kab bolein" situation chip.
I Highlighter Notes -- a ruled notebook page above her head, phrase handwritten in ink, a yellow highlighter swipe,
   meaning on a pink sticky note; a 5-dot progress row.
She sits low (head top ~860, chin ~1300): everything above her head (262-820) plus small chips at 1380-1560."""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
BE, CR, GO, INK, RE = "#C2185B", "#FFF8EE", "#FFC94A", "#1E1B2E", "#D7263D"
F = f"""@font-face{{font-family:A;src:url(fonts/anton-latin-400-normal.woff2)}}
@font-face{{font-family:S;src:url(fonts/fraunces.woff2) format("woff2");font-weight:100 900}}
@font-face{{font-family:Cv;src:url(fonts/caveat-latin-700-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:S;font-weight:100 900;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:Cv;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}}
.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 20px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.4)}}
.btn{{display:inline-block;padding:14px 28px;border-radius:40px;color:#fff;font:800 34px/1 J;box-shadow:0 8px 20px rgba(0,0,0,.3)}}"""
tag = lambda t: f'<div class="a" style="left:30px;top:30px;padding:8px 16px;border-radius:10px;background:rgba(0,0,0,.6);font:800 28px/1 J;color:#fff">{t}</div>'
bg = lambda n: f'<img class="bg" src="bg/{n}.jpg">'
P = [("You got this!", "तुम कर लोगे 💪", "जब कोई nervous हो"), ("That makes sense", "बात तो सही है 👍", "जब बात समझ आ जाए"),
     ("What a shame", "बड़ी शर्म की बात है 😔", "जब कुछ बुरा हो जाए"), ("What's the catch?", "मामला क्या है? 🤨", "जब offer too good लगे"),
     ("So far so good", "अब तक सब सही चल रहा है ✅", "जब कोई पूछे: कैसा चल रहा है?")]
FOLLOW = '<div class="a c" style="top:1440px"><span class="btn" style="background:#E1306C">👉 Follow karo · roz ek English trick</span></div>'


# ---------------- G Tear-off Calendar ----------------
def cal(k, top=262):
    en, hi, use = P[k]
    return (f'<div class="a c" style="top:{top}px;width:760px;border-radius:26px;background:{CR};box-shadow:0 22px 50px rgba(0,0,0,.35);overflow:hidden">'
            f'<div style="height:88px;background:{BE};display:flex;align-items:center;justify-content:space-between;padding:0 34px;color:#fff">'
            f'<span style="font:800 26px/1 J;letter-spacing:3px">DAILY PHRASE</span><span style="font:400 40px/1 A">{k + 1:02d}<span style="opacity:.6;font-size:26px"> / 05</span></span></div>'
            '<div style="position:absolute;left:0;right:0;top:80px;display:flex;justify-content:space-around">' + '<i style="width:22px;height:22px;border-radius:11px;background:#5a1030"></i>' * 6 + '</div>'
            f'<div style="padding:30px 36px 30px;text-align:center"><div style="font:800 76px/1.08 S;color:{INK};letter-spacing:-1px">{en}</div>'
            f'<div style="margin-top:16px;font:800 44px/1.2 J;color:{RE}">{hi}</div>'
            f'<div style="margin-top:18px;display:inline-block;padding:8px 18px;border-radius:20px;background:#F3E6D6;font:600 28px/1.2 J;color:#6B5B4B">🗣️ {use}</div></div></div>')


def g_hook():
    return (bg("hook") + tag("G") + f'<div class="a c" style="top:262px;width:760px;border-radius:26px;background:{CR};box-shadow:0 22px 50px rgba(0,0,0,.35);overflow:hidden">'
            f'<div style="height:88px;background:{BE};display:flex;align-items:center;justify-content:center;color:#fff;font:800 26px/1 J;letter-spacing:3px">EVERYDAY ENGLISH</div>'
            f'<div style="padding:28px;text-align:center"><div style="font:900 120px/1 S;color:{BE}">5</div><div style="font:800 62px/1.1 S;color:{INK}">phrases</div>'
            f'<div style="margin-top:12px;font:800 38px/1.3 J;color:{RE}">जो आप हर दिन use कर सकते हो</div></div></div>')


def g_end():
    return (bg("end") + tag("G") + cal(4) + FOLLOW)


# ---------------- H Sticker Pop ----------------
def pop(k, emo):
    en, hi, use = P[k]
    return (f'<div class="a" style="right:110px;top:250px;font-size:120px;transform:rotate(12deg);filter:drop-shadow(0 8px 14px rgba(0,0,0,.35))">{emo}</div>'
            f'<div class="a" style="left:120px;top:286px;padding:8px 16px;border-radius:20px;background:#fff;font:800 26px/1 J;color:{BE}">PHRASE {k + 1}/5</div>'
            f'<div class="a c" style="top:390px;font:400 112px/1.02 A;text-transform:uppercase;color:#fff;-webkit-text-stroke:12px {INK};paint-order:stroke fill">'
            f'<span style="display:inline-block;padding:4px 26px 10px;border-radius:16px;background:{BE};-webkit-text-stroke:0;transform:rotate(-3deg);box-shadow:0 12px 28px rgba(0,0,0,.35)">{en}</span></div>'
            f'<div class="a c" style="top:560px"><span style="display:inline-block;padding:12px 28px;border-radius:22px;background:rgba(30,27,46,.88);color:#fff;font:800 44px/1.25 J">{hi}</span></div>'
            f'<div class="a c" style="top:668px"><span style="display:inline-block;padding:8px 20px;border-radius:20px;background:{GO};color:{INK};font:800 30px/1.2 J">कब बोलें? {use}</span></div>')


def h_hook():
    return (bg("hook") + tag("H") + f'<div class="a c" style="top:300px;font:400 130px/1 A;text-transform:uppercase;color:#fff;-webkit-text-stroke:12px {INK};paint-order:stroke fill">'
            f'<span style="display:inline-block;padding:4px 26px 10px;border-radius:16px;background:{BE};-webkit-text-stroke:0;transform:rotate(-3deg)">5 PHRASES</span></div>'
            f'<div class="a c sh" style="top:470px;font:800 50px/1.25 J;color:#fff">जो आप <span style="background:{GO};color:{INK};border-radius:12px;padding:0 12px;text-shadow:none">हर दिन</span> use कर सकते हो</div>'
            '<div class="a c" style="top:580px;font-size:84px">💪 👍 😔 🤨 ✅</div>')


def h_end():
    return bg("end") + tag("H") + pop(4, "✅") + FOLLOW


# ---------------- I Highlighter Notes ----------------
def note(k, done):
    en, hi, use = P[k]
    dots = "".join(f'<i style="display:inline-block;width:22px;height:22px;border-radius:11px;margin:0 6px;background:{BE if i <= k else "#E8D9C6"}"></i>' for i in range(5))
    return (f'<div class="a c" style="top:262px;width:820px;height:420px;border-radius:18px;background:repeating-linear-gradient(#FFFDF8 0 58px,#C9DCEB 58px 60px);'
            f'box-shadow:0 22px 50px rgba(0,0,0,.35);border-left:10px solid #E9A6B8;padding:30px 40px;text-align:left">'
            f'<div style="font:800 26px/1 J;color:#8C7B6B;letter-spacing:2px">PHRASE {k + 1} · {dots}</div>'
            f'<div style="position:relative;margin-top:34px;display:inline-block"><span style="position:absolute;left:-10px;right:-14px;top:38px;height:46px;background:{GO};opacity:.75;border-radius:8px;transform:rotate(-1.5deg)"></span>'
            f'<span style="position:relative;font:700 96px/1 Cv;color:{INK}">{en}</span></div>'
            f'<div style="margin-top:26px;font:600 34px/1.3 J;color:#6B5B4B">🗣️ {use}</div></div>'
            f'<div class="a" style="right:110px;top:560px;width:330px;padding:22px 20px;background:#FF8FB1;transform:rotate(4deg);box-shadow:0 14px 26px rgba(0,0,0,.3);'
            f'font:800 36px/1.25 J;color:{INK};text-align:center">{hi}</div>')


def i_hook():
    return (bg("hook") + tag("I") + f'<div class="a c" style="top:262px;width:820px;height:420px;border-radius:18px;background:repeating-linear-gradient(#FFFDF8 0 58px,#C9DCEB 58px 60px);'
            f'box-shadow:0 22px 50px rgba(0,0,0,.35);border-left:10px solid #E9A6B8;padding:40px;text-align:center">'
            f'<div style="font:700 110px/1 Cv;color:{BE}">5 phrases</div><div style="position:relative;display:inline-block;margin-top:24px">'
            f'<span style="position:absolute;left:-8px;right:-8px;top:22px;height:36px;background:{GO};opacity:.75;border-radius:8px"></span>'
            f'<span style="position:relative;font:800 44px/1.2 J;color:{INK}">जो आप हर दिन use कर सकते हो</span></div>'
            '<div style="margin-top:30px;font-size:64px">✍️</div></div>')


def i_end():
    return bg("end") + tag("I") + note(4, True) + FOLLOW


FR = [("gh", g_hook()), ("g1", bg("p1") + tag("G") + cal(0)), ("g3", bg("p3") + tag("G") + cal(2)), ("ge", g_end()),
      ("hh", h_hook()), ("h1", bg("p1") + tag("H") + pop(0, "💪")), ("h3", bg("p3") + tag("H") + pop(2, "😔")), ("he", h_end()),
      ("ih", i_hook()), ("i1", bg("p1") + tag("I") + note(0, False)), ("i3", bg("p3") + tag("I") + note(2, False)), ("ie", i_end())]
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
