"""Nikita 20 board v3 (user: "the left should be wrong, then an arrow, then on the right the right answer -- similar to
the positive feelings words"): Nikita 7/10 list rows over her. Wrong sentence on a white pill (red strike) -> big white
Fraunces Black answer with a plum outline; every wrong line on screen from frame 1, every answer blurred
("Guess the right English! 👀"); each answer pops out of the blur as she says it, ✅ at the row end, counter 0 -> 7.
Last row = her quiz (Return back the book. -> ? ? ? + Comment karo). Frames: hook (0), middle (4), end (7 + quiz)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
P = [("I didn't went", "I didn't go"), ("She don't know", "She doesn't know"), ("I am having two brothers", "I have two brothers"),
     ("He is more taller", "He is taller"), ("Discuss about it", "Discuss it"), ("Return back", "Return"),
     ("One of my friend", "One of my friends")]
CSS = """@font-face{font-family:Serif;src:url(fonts/fraunces.woff2) format("woff2");font-weight:100 900}
@font-face{font-family:Outfit;src:url(fonts/outfit.woff2) format("woff2");font-weight:100 900}
:root{--plum:#2A1533;--coral:#FF5A5F;--red:#E11D2E;--green:#22C55E}
*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;position:relative}
.bg{position:absolute;inset:0;width:100%;height:100%}.p>*{position:absolute}
.ttl{left:0;top:262px;width:1080px;text-align:center;font:900 58px/1 Serif;color:#fff;letter-spacing:-1px;-webkit-text-stroke:10px var(--plum);paint-order:stroke fill;text-shadow:0 6px 16px rgba(42,21,51,.35)}
.ttl .w{color:#FFB4B8}.ttl .r{color:#B8F5C9}
.cnt{right:120px;top:342px;padding:6px 16px;border-radius:26px;background:var(--green);color:#fff;font:800 26px/1 Outfit;letter-spacing:2px}
.list{left:0;top:400px;width:1080px}
.row{position:relative;height:118px;display:flex;align-items:center;white-space:nowrap}
.wr{width:470px;flex:none;text-align:right;padding-right:18px}
.wr>span{position:relative;display:inline-block;padding:6px 16px 6px;border-radius:14px;background:#fff;color:var(--plum);font:800 30px/1.2 Outfit;box-shadow:0 6px 16px rgba(42,21,51,.28)}
.wr>span::after{display:none;content:"";position:absolute;left:10px;right:10px;top:50%;height:4px;margin-top:-2px;border-radius:2px;background:var(--red);transform:scaleX(var(--s,0));transform-origin:0 50%}
.wr>span .x{color:var(--red);margin-left:8px}
.ar{width:46px;flex:none;font:900 42px/1 Outfit;color:#fff;-webkit-text-stroke:8px var(--plum);paint-order:stroke fill}
.en{padding-left:8px;font:800 54px/1 Serif;color:#fff;letter-spacing:0;-webkit-text-stroke:8px var(--plum);paint-order:stroke fill;text-shadow:0 6px 16px rgba(42,21,51,.35)}
.en.hid{filter:blur(11px);opacity:.55}
.row.on .wr>span{background:var(--coral);color:#fff}.row.on .wr>span .x{color:#fff}.row.on .en{color:#FFE14D}
.ok{font-size:44px;margin-left:10px}
.q .wr>span{background:#FFE14D}.q .en{color:var(--coral)!important;letter-spacing:8px}
.gs{left:0;top:1388px;width:1080px;text-align:center;font:800 40px/1 Outfit;color:#fff;-webkit-text-stroke:8px var(--plum);paint-order:stroke fill}
.cmt{left:0;top:1508px;width:1080px;text-align:center}
.cmt span{padding:12px 26px;border-radius:34px;background:var(--coral);color:#fff;font:800 36px/1 Outfit;box-shadow:0 8px 20px rgba(255,90,95,.4)}
"""
FIT = """<script>for(const r of document.querySelectorAll('.row')){const e=r.querySelector('.en');let f=54;
const k=r.querySelector('.ok');while(((k||e).getBoundingClientRect().right)>1040&&f>30){f-=1;e.style.fontSize=f+'px'}}</script>"""


def page(bg, n, quiz):
    rows = []
    for i, (w, r) in enumerate(P):
        done = i < n; on = i == n - 1
        rows.append(f'<div class="row{" on" if on else ""}"><span class="wr"><span style="--s:{1 if done else 0}">{w}<b class="x">✗</b></span></span>'
                    f'<span class="ar">→</span><span class="en{"" if done else " hid"}">{r}</span>{"<span class=ok>✅</span>" if done else ""}</div>')
    if quiz:
        rows.append('<div class="row q"><span class="wr"><span>Return back the book 🧠</span></span><span class="ar">→</span><span class="en">? ? ?</span></div>')
    extra = '<div class="cmt"><span>Sahi answer comment karo 👇</span></div>' if quiz else ('<div class="gs">Guess the right English! 👀</div>' if n == 0 else "")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><img class="bg" src="bg/{bg}.jpg"><div class="p">'
            f'<div class="ttl"><span class="w">Wrong</span> → <span class="r">Right</span> English</div><div class="cnt">0{n} / 07</div>'
            f'<div class="list">{"".join(rows)}</div>{extra}</div>{FIT}</body></html>')


jobs, out = [], []
for k, bg, n, q in (("hook", "wrong", 0, False), ("mid", "right", 4, False), ("end", "quiz", 7, True)):
    f = H / f"_R_{k}.html"; f.write_text(page(bg, n, q))
    o = H / f"R_{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(600);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", "".join(f"[{i}:v]scale=720:1280[s{i}];" for i in range(3)) + "[s0][s1][s2]hstack=3", "-q:v", "3", str(H / "board_rows.jpg")], check=True)
