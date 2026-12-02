"""Nikita 16 style-board options (A Dictionary, B Meaning Map, C Big Statement). Stills only, 1080x1920."""
import pathlib, subprocess
import json
H = pathlib.Path(__file__).resolve().parent
FONTS = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}@font-face{font-family:F;src:url(fonts/fraunces.woff2);font-weight:100 900}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J;color:#fff}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 2px 3px rgba(0,0,0,.55),0 8px 26px rgba(0,0,0,.5)}"""

# ---------- A: DICTIONARY ENTRY (cream page, serif headword, numbered senses fill in; ink + red-orange)
A_CSS = """.dict{left:150px;right:150px;top:262px;background:#FFFBF2;color:#1B1B1B;border-radius:22px;padding:26px 34px 22px;box-shadow:0 16px 40px rgba(0,0,0,.35)}
.hw{font:900 78px/1 F;letter-spacing:-1px}.hw small{font:600 28px/1 J;color:#8A8172;margin-left:14px;letter-spacing:0}
.pos{font:600 24px/1 J;color:#E4572E;margin:8px 0 14px;letter-spacing:2px}
.s{display:flex;gap:14px;align-items:baseline;padding:9px 0;border-top:2px dashed #E7DFCF;font:800 40px/1.15 J}
.s .n{flex:0 0 40px;height:40px;border-radius:50%;background:#1B1B1B;color:#FFFBF2;display:flex;align-items:center;justify-content:center;font-size:24px}
.s.off{color:#C9C0AE}.s.off .n{background:#E7DFCF;color:#fff}.s.on .n{background:#E4572E}.s small{display:block;font:600 28px/1.2 J;color:#8A8172}
.blur{filter:blur(7px)}.mk{background:linear-gradient(transparent 55%,#FFB59E 55%)}
.ex{left:90px;right:90px;top:1180px;background:#FFFBF2;color:#1B1B1B;border-left:10px solid #E4572E;border-radius:18px;padding:22px 28px;box-shadow:0 14px 36px rgba(0,0,0,.35)}
.ex .e{font:800 40px/1.25 J}.ex .e b{color:#E4572E}.ex .h{font:600 28px/1.3 J;color:#6B6355;margin-top:8px}"""
def a_dict(active, blur=False):
    S = [("stress level", "amount / degree · kitna zyada"), ("next level", "agla stage · agla padaav"), ("personal level", "apna nazariya · own view")]
    rows = ""
    for i, (p, m) in enumerate(S):
        cl = "on" if i == active else ("" if i < active else "off")
        txt = f'{p}<small>{m}</small>' if i <= active else '— — — —<small>&nbsp;</small>'
        rows += f'<div class="s {cl}"><span class="n">{i+1}</span><div class="{"mk" if i==active else ""}">{txt}</div></div>'
    return f'<div class="a dict"><div class="hw">level<small>/ˈlev.əl/</small></div><div class="pos">1 WORD · 3 MEANINGS</div>{rows}</div>'
A = [("hook", A_CSS, '<div class="a dict"><div class="hw">level<small>/ˈlev.əl/</small></div><div class="pos">1 WORD · 3 MEANINGS 🤯 · GUESS KARO 👀</div>'
       + "".join(f'<div class="s off"><span class="n">{i}</span><div>— — — —<small>&nbsp;</small></div></div>' for i in (1, 2, 3)) + '</div>'
       ),
     ("m1", A_CSS, a_dict(0) + '<div class="a ex"><div class="e">My <b>stress level</b> is very high these days.</div><div class="h">In dino mera stress bahut zyada hai.</div></div>'),
     ("m2", A_CSS, a_dict(1) + '<div class="a ex"><div class="e">I think I am ready for the <b>next level</b>.</div><div class="h">Main agle stage ke liye ready hoon.</div></div>'),
     ("end", A_CSS, a_dict(3).replace('class="s off"', 'class="s"') + '<div class="a c" style="top:1020px;padding:20px 36px;border-radius:40px;background:#FFFBF2;color:#1B1B1B;font:800 42px/1 J">Apna sentence comment karo 👇</div>'
       '<div class="a c" style="top:1130px;padding:20px 36px;border-radius:40px;background:#E1306C;font:800 42px/1 J">👉 Follow karo · roz ek naya word</div>')]

# ---------- B: MEANING MAP (LEVEL hub + 3 branches that unlock; white chips, teal accent)
B_CSS = """.hub{top:330px;padding:10px 34px 14px;border-radius:20px;background:#0F766E;font:800 76px/1 J;letter-spacing:3px;box-shadow:0 12px 30px rgba(0,0,0,.3)}
svg{position:absolute;left:0;top:0}
.br{top:560px;width:270px;padding:16px 10px;border-radius:20px;background:#fff;color:#111;text-align:center;box-shadow:0 12px 30px rgba(0,0,0,.3);font:800 36px/1.1 J}
.br small{display:block;margin-top:6px;font:600 27px/1.2 J;color:#0F766E}.br .em{font:46px/1 sans-serif;display:block;margin-bottom:6px}
.br.lock{background:rgba(255,255,255,.22);color:#fff;border:3px dashed rgba(255,255,255,.8);box-shadow:none}.br.dim{opacity:.55}
.br.on{outline:6px solid #2DD4BF}
.sub{left:80px;right:80px;top:1190px;text-align:center;font:800 40px/1.3 J}.sub b{background:#0F766E;padding:0 10px;border-radius:10px}.sub span{display:block;font:600 30px/1.3 J;color:#E6FFFA;margin-top:6px}"""
def b_map(active, sub=""):
    S = [("📊", "stress level", "kitna zyada"), ("🪜", "next level", "agla padaav"), ("🙋‍♀️", "personal level", "apna nazariya")]
    xs = [75, 405, 735]
    lines = '<svg width="1080" height="1920">' + "".join(f'<path d="M540 430 C540 500,{x+135} 490,{x+135} 560" stroke="{"#2DD4BF" if i<=active else "rgba(255,255,255,.7)"}" stroke-width="5" fill="none" stroke-dasharray="{"0" if i<=active else "10 10"}"/>' for i, x in enumerate(xs)) + '</svg>'
    br = ""
    for i, (em, p, m) in enumerate(S):
        if i <= active: br += f'<div class="a br {"on" if i==active else "dim"}" style="left:{xs[i]}px"><span class="em">{em}</span>{p}<small>= {m}</small></div>'
        else: br += f'<div class="a br lock" style="left:{xs[i]}px"><span class="em">🔒</span>{i+1}<small style="color:#fff">? ? ?</small></div>'
    return lines + '<div class="a hub c">LEVEL</div>' + br + sub
B = [("hook", B_CSS, b_map(-1) + '<div class="a c sh" style="top:262px;font:800 44px/1 J">1 word · 3 meanings 🤯</div>'),
     ("m1", B_CSS, b_map(0, '<div class="a sub sh">My <b>stress level</b> is very high these days.<span>In dino mera stress bahut zyada hai.</span></div>')),
     ("m2", B_CSS, b_map(1, '<div class="a sub sh">I think I am ready for the <b>next level</b>.<span>Main agle stage ke liye ready hoon.</span></div>')),
     ("end", B_CSS, b_map(2).replace("br dim", "br").replace("br on", "br") + '<div class="a c" style="top:1020px;padding:20px 36px;border-radius:40px;background:#fff;color:#0F766E;font:800 42px/1 J">Apna sentence comment karo 👇</div>'
       '<div class="a c" style="top:1130px;padding:20px 36px;border-radius:40px;background:#E1306C;font:800 42px/1 J">👉 Follow karo · roz ek naya word</div>')]

# ---------- C: BIG STATEMENT (huge Anton phrase above her head, meaning underneath, subtitles at chest; coral accent)
C_CSS = """.cnt{top:262px;font:800 28px/1 J;letter-spacing:4px;padding:8px 18px;border-radius:20px;background:rgba(0,0,0,.45)}.cnt b{color:#FF8A65}
.bigw{top:315px;font:400 150px/0.95 A;letter-spacing:1px;text-transform:uppercase}.bigw b{font-weight:400;color:#FF8A65}
.mean{top:480px;font:800 46px/1.1 J;padding:12px 26px;border-radius:16px;background:#fff;color:#1B1B1B}.mean span{color:#E4572E}
.st{left:80px;right:80px;top:1200px;text-align:center;font:800 44px/1.25 J;text-transform:none}.st b{color:#FF8A65}.st span{display:block;margin-top:8px;font:600 30px/1.3 J;color:#FFE9E1}"""
def c_big(n, w1, mean, en, hi):
    return (f'<div class="a cnt c">MEANING <b>{n}</b> / 3</div><div class="a bigw c sh">{w1} <b>LEVEL</b></div>'
            f'<div class="a mean c">= <span>{mean.split("·")[0].strip()}</span> · {mean.split("·")[1].strip()}</div>'
            f'<div class="a st sh">{en}<span>{hi}</span></div>')
C = [("hook", C_CSS, '<div class="a bigw c sh" style="top:280px">1 WORD</div><div class="a bigw c sh" style="top:425px"><b>3 MEANINGS</b> 🤯</div>'
       '<div class="a mean c" style="top:600px">Teesra wala 90% log nahi jaante 👀</div>'),
     ("m1", C_CSS, c_big(1, "STRESS", "kitna zyada · amount", 'My <b>stress level</b> is very high these days.', "In dino mera stress bahut zyada hai.")),
     ("m2", C_CSS, c_big(2, "NEXT", "agla padaav · next stage", 'I think I am ready for the <b>next level</b>.', "Main agle stage ke liye ready hoon.")),
     ("end", C_CSS, '<div class="a bigw c sh" style="top:290px;font-size:110px">STRESS · NEXT ·</div><div class="a bigw c sh" style="top:400px;font-size:110px">PERSONAL <b>LEVEL</b></div>'
       '<div class="a c" style="top:1020px;padding:20px 36px;border-radius:40px;background:#fff;color:#1B1B1B;font:800 42px/1 J">Apna sentence comment karo 👇</div>'
       '<div class="a c" style="top:1130px;padding:20px 36px;border-radius:40px;background:#E1306C;font:800 42px/1 J">👉 Follow karo · roz ek naya word</div>')]

out = []
jobs = []
for name, opt in (("A", A), ("B", B), ("C", C)):
    for bg, css, body in opt:
        f = H / f"_{name}_{bg}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{FONTS}{css}</style></head><body><img class="bg" src="bg/{bg}.jpg">{body}</body></html>')
        o = H / f"{name}_{bg}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(300);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
# board: 3 rows (A,B,C) x 4 frames, each 540x960, with a label strip
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=540:960[s{i}];" for i in range(len(out)))
fc += "".join(f"[s{i}]" for i in range(len(out))) + f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i%4)*540}_{(i//4)*960}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board.jpg")], check=True)
print(H / "board.jpg")
