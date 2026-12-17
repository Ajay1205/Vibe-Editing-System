"""Nikita 21 style board: one quiz question above her head, four sentence options (2x2) below her chin, B = the correct one
(never revealed). Nikita teaching rule: one font (Plus Jakarta Sans), white text + soft shadow, white cards, one accent.
Frames: hook (frame 1), she says "B" (option lights up), end (comment + follow tap). -> board.jpg"""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
BL = "#1F5BD8"
F = f"""@font-face{{font-family:J;font-weight:800;src:url(fonts/pjs800.woff2)}}@font-face{{font-family:J;font-weight:600;src:url(fonts/pjs600.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}}
.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 22px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.45)}}
.opt{{display:flex;align-items:center;gap:20px;width:700px;padding:14px 22px;border-radius:26px;background:#fff;box-shadow:0 12px 28px rgba(0,0,0,.28)}}
.opt b{{flex:none;width:64px;height:64px;border-radius:50%;background:{BL};color:#fff;display:flex;align-items:center;justify-content:center;font:800 30px/1 J}}
.opt span{{font:800 44px/1.1 J;color:#111;text-align:left}}
.opt.on{{background:{BL}}}.opt.on b{{background:#fff;color:{BL}}}.opt.on span{{color:#fff}}"""
OPTS = [("A", "Do you had food?"), ("B", "Did you have food?"), ("C", "Did you ate food?"), ("D", "Did you had food?")]


def frame(bg, on=None, end=False):
    if end:
        q = ('<div class="a c sh" style="top:290px;font:800 60px/1.1 J;color:#fff">“Kya aapne khana khaya?” 🍛</div>')
    else:
      q = (f'<div class="a c" style="top:268px;padding:10px 22px;border-radius:30px;background:{BL};font:800 26px/1 J;color:#fff;letter-spacing:2px">🧠 QUIZ · SIRF 1 SAHI</div>'
         '<div class="a c sh" style="top:336px;font:800 72px/1.1 J;color:#fff">“Kya aapne<br>khana khaya?” 🍛</div>'
         '<div class="a c sh" style="top:520px;font:600 40px/1 J;color:#fff">English mein kaise bolenge?</div>')
    opts = '<div class="a c" style="top:1160px;display:flex;flex-direction:column;gap:14px">' + "".join(
        f'<div class="opt{" on" if L == on else ""}"><b>{L}</b><span>{t}</span></div>' for L, t in OPTS) + '</div>'
    extra = ""
    if end:
        extra = ('<div class="a c" style="top:590px;padding:16px 30px;border-radius:40px;background:#fff;font:800 36px/1 J;color:#111;box-shadow:0 10px 24px rgba(0,0,0,.3)">'
                 f'Comment karo: <span style="color:{BL}">A, B, C ya D?</span> 👇</div>'
                 '<div class="a c" style="top:440px;padding:16px 30px;border-radius:40px;background:#E1306C;font:800 34px/1 J;color:#fff;box-shadow:0 10px 24px rgba(0,0,0,.3)">👉 Follow karo · roz ek English trick</div>'
                 '<div class="a" style="left:760px;top:480px;font:80px/1 sans-serif">👆</div>')
    return f'<img class="bg" src="bg/{bg}.jpg">' + q + opts + extra


FR = [("b1", frame("f0.8")), ("b2", frame("f12.6", "B")), ("b3", frame("f14.4", end=True))]
for n, body in FR:
    (H / f"_{n}.html").write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{F}</style></head><body>{body}</body></html>")
names = [n for n, _ in FR]
(H / "_shot.js").write_text("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const n of %s){await p.goto('file://%s/_'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:'%s/'+n+'.png'});}
await b.close();})();""" % (names, H, H))
subprocess.run(["node", str(H / "_shot.js")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *sum([["-i", str(H / f"{n}.png")] for n in names], []), "-filter_complex",
                "".join(f"[{i}]scale=540:960[s{i}];" for i in range(3)) + "[s0][s1][s2]hstack=3[o]", "-map", "[o]", "-q:v", "2", str(H / "board.jpg")], check=True)
print("ok")
