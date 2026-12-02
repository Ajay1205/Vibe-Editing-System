"""Nikita 16 board v2: bold C upgraded (punch-in 1.3x, yellow box, dark pills, outlined subtitles). Row 1 = C1, row 2 = C2 (+ a level graphic)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
FONTS = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J;color:#fff}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 3px 4px rgba(0,0,0,.6),0 10px 30px rgba(0,0,0,.55)}
.bar{top:258px;display:flex;gap:10px;align-items:center;font:800 26px/1 J;letter-spacing:3px}
.bar i{display:block;width:90px;height:12px;border-radius:6px;background:rgba(255,255,255,.35)}.bar i.on{background:#FFD43B}
.big{top:300px;font:400 158px/0.95 A;letter-spacing:1px;white-space:nowrap}
.big b{font-weight:400;display:inline-block;background:#FFD43B;color:#111;padding:6px 18px 0;border-radius:12px;text-shadow:none;transform:rotate(-2deg)}
.pill{top:478px;padding:14px 28px;border-radius:18px;background:rgba(17,17,17,.82);font:800 44px/1.1 J}.pill span{color:#FFD43B}
.sub{left:50px;right:50px;top:1215px;text-align:center;text-wrap:balance;font:800 58px/1.3 J;-webkit-text-stroke:10px #111;paint-order:stroke fill}
.sub u{text-decoration:none;white-space:nowrap}
.sub b{display:inline-block;background:#FFD43B;color:#111;-webkit-text-stroke:0;padding:0 14px 4px;border-radius:12px;transform:rotate(-1.5deg);box-shadow:0 6px 18px rgba(0,0,0,.4)}.sub span{display:block;margin-top:14px;font:600 38px/1.25 J;-webkit-text-stroke:7px #111}
.cta{padding:22px 40px;border-radius:44px;font:800 46px/1 J;box-shadow:0 12px 30px rgba(0,0,0,.35)}
.vis{top:572px;transform:scale(1.45);transform-origin:50% 0}
.meter{display:flex;gap:8px;align-items:flex-end;padding:12px 20px;border-radius:16px;background:rgba(17,17,17,.82)}.meter i{display:block;width:34px;border-radius:5px}
.meter em{font:800 30px/1 J;font-style:normal;margin-left:10px;color:#FF5A4E}
.steps{display:flex;align-items:flex-end;gap:0;padding:12px 20px;border-radius:16px;background:rgba(17,17,17,.82)}.steps i{display:block;width:60px;background:#fff;border-radius:4px 4px 0 0;margin-right:4px;font:800 22px/1 J;color:#111;text-align:center;font-style:normal;padding-top:6px}
.steps i.on{background:#FFD43B}.steps em{font:800 30px/1 J;font-style:normal;color:#FFD43B;margin-left:12px;align-self:center}
.me{display:flex;align-items:center;gap:14px;padding:12px 24px;border-radius:16px;background:rgba(17,17,17,.82);font:800 32px/1 J}.me b{width:64px;height:64px;border-radius:50%;background:#FFD43B;color:#111;display:flex;align-items:center;justify-content:center;font-size:26px}
"""
def bar(n): return '<div class="a c bar sh">LEVEL ' + "".join(f'<i class="{"on" if k < n else ""}"></i>' for k in range(3)) + f' {n}/3</div>'
def meaning(n, w, mean_hi, mean_en, en, hi, vis=""):
    return (bar(n) + f'<div class="a big c sh" style="font-size:{min(158, int(1500 / (len(w) + 6.5)))}px">{w} <b>LEVEL</b></div><div class="a pill c">= <span>{mean_hi}</span> · {mean_en}</div>'
            + (f'<div class="a vis c">{vis}</div>' if vis else "") + f'<div class="a sub">{en}<span>{hi}</span></div>')
M = [(1, "STRESS", "kitna zyada", "amount", "My <b>stress level</b> is very high these days.", "In dino mera stress bahut zyada hai."),
     (2, "NEXT", "agla padaav", "next stage", "I think I am ready for the <u><b>next level</b>.</u>", "Main agle stage ke liye ready hoon."),
     (3, "PERSONAL", "apna nazariya", "own view", "On a <u><b>personal level</b>,</u> I agree with you.", "Personally main aapse agree karti hoon.")]
cols = ["#3DDC84", "#A3E635", "#FFD43B", "#FF9F43", "#FF5A4E"]
VIS = ['<div class="meter">' + "".join(f'<i style="height:{16 + k * 9}px;background:{c}"></i>' for k, c in enumerate(cols)) + '<em>HIGH 📈</em></div>',
       '<div class="steps"><i style="height:34px">1</i><i style="height:52px">2</i><i class="on" style="height:70px">3</i><em>NEXT ⬆</em></div>',
       '<div class="me"><b>ME</b>meri soch · my view 💭</div>']
def hook(vis):
    return ('<div class="a big c sh" style="top:262px;font-size:128px">1 WORD</div><div class="a big c sh" style="top:410px;font-size:118px"><b>3 MEANINGS</b> 🤯</div>'
            '<div class="a pill c" style="top:585px">Teesra wala <span>90% log</span> nahi jaante 👀</div>')
def end():
    rows = "".join(f'<div class="a c sh" style="top:{262 + i * 128}px;font:400 104px/1 A">{i + 1}. {w} <span style="color:#FFD43B">LEVEL</span></div>' for i, (_, w, *_r) in enumerate(M))
    return (rows + '<div class="a c cta" style="top:1080px;background:#FFD43B;color:#111">Apna sentence comment karo 👇</div>'
            '<div class="a c cta" style="top:1200px;background:#E1306C">👉 Follow karo · roz ek naya word</div>')
ROWS = [("C1", [("zhook", hook(False))] + [(f"zm{m[0]}", meaning(*m)) for m in M] + [("zend", end())]),
        ("C2", [("zhook", hook(True))] + [(f"zm{m[0]}", meaning(*m, VIS[i])) for i, m in enumerate(M)] + [("zend", end())])]
jobs, out = [], []
for name, frames in ROWS:
    for k, (bg, body) in enumerate(frames):
        f = H / f"_{name}_{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{FONTS}</style></head><body><img class="bg" src="bg/{bg}.jpg">{body}</body></html>')
        o = H / f"{name}_{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(300);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=540:960[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 5) * 540}_{(i // 5) * 960}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board_c.jpg")], check=True)
print(H / "board_c.jpg")
