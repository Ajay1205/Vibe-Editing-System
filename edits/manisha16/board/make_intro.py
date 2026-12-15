"""Manisha 16: new opening options (user: "the black and white edit hasn't worked at all, give me another style").
Three openings, each shown at the question (take 1) and at the reveal (take 2 start), full colour:
A Instagram poll sticker (tap, bars fill, MANY wins), B quiz countdown (ring 3-2-1, A/B buttons, MANY lights green),
C spotlight + big type (stage vignette, giant question, MANY slams into the blank, lights come up)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
TEAL, AMBER = "#2DD4BF", "#F5B544"
F = """@font-face{font-family:S;src:url(fonts/iserif.woff2)}@font-face{font-family:S;font-style:italic;src:url(fonts/iserif-i.woff2)}
@font-face{font-family:I;font-weight:500;src:url(fonts/inter500.woff2)}@font-face{font-family:I;font-weight:600;src:url(fonts/inter600.woff2)}
@font-face{font-family:I;font-weight:800;src:url(fonts/inter800.woff2)}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:I}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 4px 22px rgba(0,0,0,.5),0 1px 3px rgba(0,0,0,.5)}"""
BLANK = '<span style="display:inline-block;width:170px;height:70px;border-radius:12px;background:#FFE14D;transform:translateY(10px)"></span>'


def poll(rev):
    bar = lambda w, col, pct, win: (f'<div style="position:relative;height:96px;border-radius:24px;background:#EFEFF2;overflow:hidden;margin-top:18px">'
                                    + (f'<div style="position:absolute;inset:0;width:{pct}%;background:{col}"></div>' if rev else "") +
                                    f'<div style="position:absolute;left:30px;top:0;line-height:96px;font:800 44px/96px I;color:#111">{w}{" ✓" if rev and win else ""}</div>'
                                    + (f'<div style="position:absolute;right:30px;top:0;font:800 40px/96px I;color:#111">{pct}%</div>' if rev else "") + '</div>')
    return (f'<div class="a c" style="top:320px;width:820px;padding:36px 36px 40px;border-radius:40px;background:#fff;box-shadow:0 24px 60px rgba(0,0,0,.3);text-align:left">'
            f'<div style="font:800 52px/1.2 I;color:#111;text-align:center">How {BLANK} friends<br>do you have?</div>'
            + bar("MUCH", "#FFD9A8", 18, False) + bar("MANY", TEAL, 82, True) + '</div>'
            + ('' if rev else '<div class="a" style="left:700px;top:700px;font:110px/1 sans-serif">👆</div>')
            + (f'<div class="a c" style="top:262px;padding:8px 20px;border-radius:30px;background:rgba(14,14,18,.8);color:#fff;font:600 28px/1 I">Aap kya bologe? 🤔 Tap karo</div>' if not rev else ""))


def quiz(rev):
    btn = lambda l, w, col, st: (f'<div style="flex:1;display:flex;align-items:center;gap:18px;padding:22px 26px;border-radius:26px;'
                                 f'background:{"#16A34A" if st == "win" else ("rgba(255,255,255,.08)" if st == "lose" else "rgba(255,255,255,.12)")};border:3px solid {"#16A34A" if st == "win" else col};opacity:{0.45 if st == "lose" else 1}">'
                                 f'<span style="width:60px;height:60px;border-radius:50%;background:{col};color:#111;font:800 34px/60px I;text-align:center">{l}</span>'
                                 f'<span style="font:800 48px/1 I;color:#fff">{w}{" ✓" if st == "win" else ""}</span></div>')
    ring = ('<svg class="a" style="left:470px;top:262px" width="140" height="140"><circle cx="70" cy="70" r="60" fill="rgba(14,14,18,.85)" stroke="rgba(255,255,255,.2)" stroke-width="10"/>'
            f'<circle cx="70" cy="70" r="60" fill="none" stroke="{AMBER}" stroke-width="10" stroke-dasharray="377" stroke-dashoffset="125" transform="rotate(-90 70 70)"/>'
            '<text x="70" y="88" text-anchor="middle" font-family="I" font-weight="800" font-size="56" fill="#fff">2</text></svg>') if not rev else \
           '<div class="a c" style="top:280px;padding:14px 30px;border-radius:40px;background:#16A34A;color:#fff;font:800 44px/1 I">✓ Sahi jawab</div>'
    conf = "".join(f'<i class="a" style="left:{x}px;top:{y}px;width:16px;height:26px;background:{c};transform:rotate({r}deg);border-radius:3px"></i>'
                   for x, y, c, r in ((180, 420, TEAL, 20), (300, 380, AMBER, -30), (760, 400, "#F472B6", 40), (880, 450, TEAL, -10), (620, 360, AMBER, 60), (430, 330, "#F472B6", -50))) if rev else ""
    return (ring + conf +
            f'<div class="a c" style="top:440px;width:900px;padding:30px;border-radius:32px;background:rgba(14,14,18,.82);border:1.5px solid rgba(255,255,255,.14)">'
            f'<div style="font:600 26px/1 I;letter-spacing:5px;color:{AMBER};text-align:center">QUIZ · 1 QUESTION</div>'
            f'<div style="margin:18px 0 24px;font:800 54px/1.2 I;color:#fff;text-align:center">How {("<span style=color:" + TEAL + ">many</span>") if rev else BLANK} friends do you have?</div>'
            f'<div style="display:flex;gap:18px">{btn("A", "MUCH", AMBER, "lose" if rev else "")}{btn("B", "MANY", TEAL, "win" if rev else "")}</div></div>')


def spot(rev):
    vig = f'<div class="a" style="inset:0;background:radial-gradient(ellipse 55% 42% at 50% 56%,transparent 0%,rgba(0,0,0,{0.25 if rev else 0.78}) 100%)"></div>'
    word = (f'<span style="display:inline-block;padding:0 18px;background:{TEAL};color:#111;transform:rotate(-3deg)">MANY</span>' if rev
            else '<span style="display:inline-block;width:300px;height:118px;background:#FFE14D;transform:translateY(16px)"></span>')
    return (vig + f'<div class="a c sh" style="top:270px;font:800 118px/1.02 I;color:#fff;letter-spacing:-3px;text-transform:uppercase">How {word}<br>friends do<br>you have?</div>'
            + (f'<div class="a c" style="top:690px;display:flex;gap:20px;font:800 44px/1 I"><span style="padding:10px 26px;border-radius:40px;border:4px solid {AMBER};color:{AMBER}">MUCH?</span>'
               f'<span style="padding:10px 26px;border-radius:40px;border:4px solid {TEAL};color:{TEAL}">MANY?</span></div>' if not rev else
               f'<div class="a c sh" style="top:700px;font:italic 400 60px/1 S;color:#fff">kyunki friends <span style="color:{TEAL}">gin sakte</span> hain</div>'))


jobs, out = [], []
for name, fn in (("A", poll), ("B", quiz), ("C", spot)):
    for k, bg, rev in (("q", "q2", False), ("r", "reveal", True)):
        f = H / f"_I{name}_{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="bg/{bg}.jpg">{fn(rev)}</body></html>')
        o = H / f"I{name}_{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(600);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", "".join(f"[{i}:v]scale=480:853[s{i}];" for i in range(6)) + "".join(f"[s{i}]" for i in range(6)) + "hstack=6", "-q:v", "3", str(H / "board_intro.jpg")], check=True)
