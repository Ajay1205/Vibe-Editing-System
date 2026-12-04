"""Manisha 13 style-board options: A Polaroid (photo above her head), B Cutaway (full-screen photo), C Split (photo band on top)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
BER, CRE, INK = "#B3123F", "#FFF6E9", "#1A1014"
F = f"""@font-face{{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}}@font-face{{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}}
@font-face{{font-family:A;src:url(fonts/anton.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J;color:#fff;background:#000}}
.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 3px 4px rgba(0,0,0,.55),0 10px 30px rgba(0,0,0,.5)}}
.chip{{padding:10px 22px;border-radius:24px;background:{INK};font:800 28px/1 J;letter-spacing:3px}}.chip b{{color:#FF8FA9}}
.card{{left:70px;right:70px;padding:26px 30px;border-radius:30px;background:{CRE};color:{INK};text-align:center;box-shadow:0 16px 40px rgba(0,0,0,.35)}}
.en{{font:800 54px/1.2 J;text-wrap:balance}}.en b{{display:inline-block;background:{BER};color:#fff;padding:0 14px 4px;border-radius:12px;transform:rotate(-1.5deg)}}
.hi{{margin-top:12px;font:600 34px/1.25 J;color:#7A5A63}}
.dots{{display:flex;gap:10px}}.dots i{{width:16px;height:16px;border-radius:50%;background:rgba(255,255,255,.45)}}.dots i.on{{background:#FF8FA9}}
"""
S = [("img/1.jpg", "The glass is <b>filled to the brim</b>.", "Gilaas muh tak bhara hua hai 🥛"),
     ("img/4.jpg", "The hotel is <b>completely booked</b>.", "Hotel mein ek bhi room khaali nahi 🏨")]
def dots(n): return '<div class="dots">' + "".join(f'<i class="{"on" if k < n else ""}"></i>' for k in range(6)) + '</div>'
HOOK = ('<div class="a c sh" style="top:262px;font:400 124px/1 A;-webkit-text-stroke:10px #1A1014;paint-order:stroke fill">“FULL” KO</div>'
        f'<div class="a c sh" style="top:392px;font:400 124px/1 A;-webkit-text-stroke:10px #1A1014;paint-order:stroke fill"><span style="background:{BER};padding:0 20px;border-radius:14px;-webkit-text-stroke:0">6 TARAH</span> BOLO 🔥</div>'
        '<div class="a c chip" style="top:540px;font-size:32px">Sirf “full” bolna band karo 👀</div>')
def A(i, bgf):
    img, en, hi = S[i]; n = 1 if i == 0 else 4
    return (bgf, f'<div class="a c chip" style="top:262px">"FULL" · <b>{n}</b>/6</div>'
            f'<div class="a" style="left:270px;top:305px;width:540px;padding:14px 14px 18px;background:#fff;border-radius:10px;transform:rotate(-3deg);box-shadow:0 18px 40px rgba(0,0,0,.4)">'
            f'<img src="{img}" style="width:512px;height:300px;object-fit:cover;display:block;border-radius:4px"></div>'
            f'<div class="a card" style="top:1330px"><div class="en">{en}</div><div class="hi">{hi}</div></div>')
def B(i, bgf):
    img, en, hi = S[i]; n = 1 if i == 0 else 4
    return (img, '<div class="a" style="inset:0;background:linear-gradient(rgba(0,0,0,.35),rgba(0,0,0,0) 30%,rgba(0,0,0,0) 55%,rgba(0,0,0,.75))"></div>'
            f'<div class="a c chip" style="top:262px">"FULL" · <b>{n}</b>/6</div>'
            f'<div class="a c sh" style="left:70px;right:70px;width:auto;top:1250px;font:800 66px/1.2 J;text-wrap:balance">{en.replace("<b>", f"<b style=\'background:{BER};padding:0 14px 4px;border-radius:12px\'>")}</div>'
            f'<div class="a c sh" style="top:1470px;font:600 40px/1.2 J">{hi}</div>')
def C(i, bgf):
    img, en, hi = S[i]; n = 1 if i == 0 else 4
    return (bgf, f'<div class="a" style="left:0;right:0;top:0;height:610px;overflow:hidden;border-bottom:8px solid {CRE};box-shadow:0 14px 40px rgba(0,0,0,.4)">'
            f'<img src="{img}" style="width:100%;height:100%;object-fit:cover;display:block"></div>'
            f'<div class="a c chip" style="top:262px;box-shadow:0 6px 20px rgba(0,0,0,.4)">"FULL" · <b>{n}</b>/6</div>'
            f'<div class="a c" style="top:540px">{dots(n)}</div>'
            f'<div class="a card" style="top:1330px"><div class="en">{en}</div><div class="hi">{hi}</div></div>')
rows = [("A", A), ("B", B), ("C", C)]
jobs, out = [], []
for name, fn in rows:
    frames = [("bg/f0.3.jpg", HOOK)] + [fn(0, "bg/f1.6.jpg"), fn(1, "bg/f11.2.jpg")]
    for k, (bgf, body) in enumerate(frames):
        f = H / f"_{name}{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="{bgf}">{body}</body></html>')
        o = H / f"{name}{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(300);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=540:960[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 3) * 540}_{(i // 3) * 960}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board.jpg")], check=True)
