"""Manisha 16 "Much vs Many" style board -- "Broadcast" (premium). Five frames from her real takes:
1 intro: black & white CRT/VHS (static, scanlines, rolling band, REC timecode), her question with an RGB-split title.
2 MANY: colour is back; teal "Many" in Instrument Serif, friend avatars counting up 1..5, glass sentence card.
3 exception: star field above her head with a spinning "∞" counter + EXCEPTION stamp "still MANY".
4 MUCH: amber "Much", a beaker that fills (ml ticks) + salt / sugar / water / time chips, glass sentence card.
5 summary: two-column MANY (count 1 2 3) | MUCH (measure) card."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
TEAL, AMBER, IVORY = "#2DD4BF", "#F5B544", "#FAF7F0"
F = """@font-face{font-family:S;src:url(fonts/iserif.woff2)}@font-face{font-family:S;font-style:italic;src:url(fonts/iserif-i.woff2)}
@font-face{font-family:V;src:url(fonts/vt323.woff2)}@font-face{font-family:I;font-weight:500;src:url(fonts/inter500.woff2)}
@font-face{font-family:I;font-weight:600;src:url(fonts/inter600.woff2)}@font-face{font-family:I;font-weight:800;src:url(fonts/inter800.woff2)}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:I}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 4px 22px rgba(0,0,0,.45),0 1px 3px rgba(0,0,0,.5)}
.glass{background:rgba(14,14,18,.74);border:1.5px solid rgba(255,255,255,.14);border-radius:30px;box-shadow:0 24px 60px rgba(0,0,0,.35)}
.lab{font:600 26px/1 I;letter-spacing:6px;text-transform:uppercase}"""
NOISE = ('<svg class="a" style="inset:0;opacity:.28;mix-blend-mode:overlay" width="1080" height="1920"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="4"/>'
         '<feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>')


def intro():
    rgb = "text-shadow:-4px 0 rgba(255,40,60,.8),4px 0 rgba(40,220,255,.8),0 6px 24px rgba(0,0,0,.6)"
    return ('<div class="a" style="inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.28) 0 2px,transparent 2px 5px)"></div>' + NOISE +
            '<div class="a" style="left:0;right:0;top:980px;height:120px;background:linear-gradient(transparent,rgba(255,255,255,.18),transparent)"></div>'
            '<div class="a" style="left:0;right:0;top:1006px;height:5px;background:rgba(255,255,255,.35);transform:translateX(18px)"></div>'
            '<div class="a" style="inset:0;background:radial-gradient(ellipse at center,transparent 45%,rgba(0,0,0,.75) 100%)"></div>'
            '<div class="a" style="left:130px;top:262px;font:44px/1 V;color:#fff;letter-spacing:2px"><span style="color:#FF3B3B">●</span> REC</div>'
            '<div class="a" style="right:130px;top:262px;font:44px/1 V;color:#fff;letter-spacing:2px">CH 01 ▸ 00:00:02</div>'
            f'<div class="a c" style="top:380px;padding:6px 22px;border-radius:12px;background:#fff;font:italic 400 56px/1 S;color:#111">Question of the day</div>'
            f'<div class="a c" style="top:470px;font:800 88px/1.05 I;color:#fff;letter-spacing:-2px;text-shadow:0 6px 24px rgba(0,0,0,.7)">How <span style="display:inline-block;width:200px;height:84px;border-radius:14px;background:#FFE14D;transform:translateY(12px);box-shadow:0 0 30px rgba(255,225,77,.6)"></span> friends<br>do you have?</div>'
            f'<div class="a c" style="top:690px;display:flex;gap:22px;align-items:center;font:800 54px/1 I">'
            f'<span style="padding:12px 30px;border-radius:40px;background:{AMBER};color:#111">MUCH</span><span style="color:#fff;font:italic 400 52px/1 S">ya</span>'
            f'<span style="padding:12px 30px;border-radius:40px;background:{TEAL};color:#111">MANY?</span></div>')


def card(html, top=1430):
    return f'<div class="a c glass" style="top:{top}px;padding:28px 40px;font:600 52px/1.25 I;color:{IVORY}">{html}</div>'


def word(w, col, sub):
    return (f'<div class="a c sh" style="top:262px"><span class="lab" style="color:{col}">{sub}</span></div>'
            f'<div class="a c sh" style="top:300px;font:italic 400 170px/1 S;color:{col};letter-spacing:-3px">{w}</div>')


def many():
    av = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:10px"><div style="width:96px;height:96px;border-radius:50%;background:rgba(14,14,18,.7);border:3px solid {TEAL};font:58px/92px sans-serif;text-align:center">{e}</div>'
                 f'<span style="font:800 30px/1 I;color:#fff" class="sh">{i + 1}</span></div>' for i, e in enumerate(["🧑", "👩", "🧔", "👱‍♀️", "👨"]))
    return (word("Many", TEAL, "jinhe gin sakte hain · count") +
            f'<div class="a c" style="top:500px;display:flex;gap:26px">{av}</div>' +
            card(f'How <span style="color:{TEAL};font-style:italic;font-family:S;font-size:66px">many</span> friends do you have?'))


def stars():
    import random
    rnd = random.Random(7)
    st = "".join(f'<i style="position:absolute;left:{rnd.randint(130, 950)}px;top:{rnd.randint(20, 700)}px;width:{s}px;height:{s}px;border-radius:50%;background:#fff;box-shadow:0 0 {s * 3}px #fff;opacity:{rnd.uniform(.5, 1):.2f}"></i>'
                 for s in [rnd.choice([4, 5, 6, 8, 10]) for _ in range(70)])
    return ('<div class="a" style="left:0;right:0;top:0;height:820px;background:linear-gradient(rgba(6,9,32,.95) 0%,rgba(8,12,40,.85) 60%,rgba(8,12,40,0) 100%)"></div>' + st +
            f'<div class="a c sh" style="top:330px;font:italic 400 150px/1 S;color:#fff">∞ <span style="font-size:90px;color:{TEAL}">stars</span></div>'
            f'<div class="a" style="right:150px;top:560px;padding:12px 22px;border:5px solid {TEAL};border-radius:14px;color:{TEAL};font:800 34px/1.1 I;transform:rotate(-8deg);background:rgba(8,12,40,.6)">EXCEPTION<br><span style="font-size:26px">gin nahi sakte · still MANY</span></div>' +
            card(f'How <span style="color:{TEAL};font-style:italic;font-family:S;font-size:66px">many</span> stars are there in the sky?'))


def much():
    ticks = "".join(f'<div style="position:absolute;left:0;top:{30 + i * 52}px;width:{30 if i % 2 == 0 else 18}px;height:3px;background:rgba(255,255,255,.7)"></div>'
                    f'<div style="position:absolute;left:40px;top:{18 + i * 52}px;font:600 22px/1 I;color:rgba(255,255,255,.8)">{"" if i % 2 else f"{(5 - i // 2) * 100}ml"}</div>' for i in range(8))
    beaker = (f'<div class="a" style="left:180px;top:330px;width:230px;height:420px;border:6px solid rgba(255,255,255,.9);border-top:none;border-radius:0 0 40px 40px;overflow:hidden;background:rgba(14,14,18,.35)">'
              f'<div style="position:absolute;left:0;right:0;bottom:0;height:62%;background:linear-gradient({AMBER}cc,{AMBER})"></div>'
              f'<div style="position:absolute;left:0;right:0;bottom:62%;height:14px;background:rgba(255,255,255,.5);border-radius:50%"></div>{ticks}</div>')
    chips = "".join(f'<span style="padding:14px 22px;border-radius:40px;background:rgba(14,14,18,.72);border:2px solid {AMBER};color:#fff;font:600 34px/1 I">{c}</span>'
                    for c in ("🧂 salt", "💧 water", "🍬 sugar", "⏳ time"))
    return (f'<div class="a sh" style="left:470px;top:262px"><span class="lab" style="color:{AMBER}">measure karte hain</span></div>'
            f'<div class="a sh" style="left:460px;top:300px;font:italic 400 170px/1 S;color:{AMBER}">Much</div>' + beaker +
            f'<div class="a" style="left:470px;top:500px;width:470px;display:flex;flex-wrap:wrap;gap:14px">{chips}</div>' +
            card(f'How <span style="color:{AMBER};font-style:italic;font-family:S;font-size:66px">much</span> sugar do you need?'))


def summary():
    col = lambda w, c, sub, viz, ex: (f'<div style="flex:1;padding:30px 26px;text-align:center"><div style="font:italic 400 120px/1 S;color:{c}">{w}</div>'
                                      f'<div class="lab" style="color:#fff;margin-top:10px;font-size:22px">{sub}</div><div style="margin:26px 0">{viz}</div>'
                                      f'<div style="font:500 30px/1.4 I;color:rgba(255,255,255,.85)">{ex}</div></div>')
    nums = "".join(f'<span style="display:inline-block;width:58px;height:58px;margin:4px;border-radius:14px;border:3px solid {TEAL};color:#fff;font:800 32px/52px I">{i}</span>' for i in (1, 2, 3))
    meas = f'<div style="margin:0 auto;width:150px;height:70px;border:4px solid #fff;border-top:none;border-radius:0 0 18px 18px;position:relative;overflow:hidden"><div style="position:absolute;left:0;right:0;bottom:0;height:60%;background:{AMBER}"></div></div>'
    return (f'<div class="a c glass" style="top:300px;width:900px;display:flex;padding:0">' +
            col("Many", TEAL, "count · gin sakte", nums, "friends · days · stars") + '<div style="width:2px;background:rgba(255,255,255,.18)"></div>' +
            col("Much", AMBER, "measure · naap sakte", meas, "salt · water · sugar · time") + '</div>')


FR = [("intro", intro, "filter:grayscale(1) contrast(1.2) brightness(.95)"), ("many", many, ""), ("stars", stars, ""), ("much", much, ""), ("sum", summary, "")]
jobs, out = [], []
for k, fn, flt in FR:
    f = H / f"_{k}.html"
    f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="bg/{k}.jpg" style="{flt}">{fn()}</body></html>')
    o = H / f"{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(600);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", "".join(f"[{i}:v]scale=540:960[s{i}];" for i in range(5)) + "".join(f"[s{i}]" for i in range(5)) + "hstack=5", "-q:v", "3", str(H / "board.jpg")], check=True)
