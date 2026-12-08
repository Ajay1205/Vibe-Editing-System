"""Manisha 14 (Afforestation vs Deforestation) style board: push-down panel in three looks (l nature / d dark / r cream),
frames: hook, afforestation, deforestation, Great Nicobar example."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
G, RD = "#16A34A", "#DC2626"
F = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.e{display:inline-block;line-height:1}"""
TH = {"l": dict(panel="background:linear-gradient(#BAE6FD 0,#E0F2FE 700px,#BBF7D0 700px,#86EFAC 1080px)", ink="#0F172A", sub="#334155", card="#fff", cardink="#0F172A", ground="#A16207"),
      "d": dict(panel="background:#000", ink="#fff", sub="#9CA3AF", card="#1C1C1E", cardink="#fff", ground="#3F2A14"),
      "r": dict(panel="background-color:#FBF3E8;background-image:linear-gradient(rgba(0,0,0,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(0,0,0,.06) 1px,transparent 1px);background-size:44px 44px;border-bottom:8px solid #16A34A", ink="#1F2937", sub="#6B7280", card="#fff", cardink="#1F2937", ground="#D6B98C")}
def frame(k, t):
    p = f'<div class="a" style="left:0;right:0;top:0;height:1080px;{t["panel"]}"></div>'
    head = f'<div class="a c" style="top:262px;font:800 30px/1 J;letter-spacing:4px;color:{t["sub"]}">2 WORDS · 1 DIFFERENCE</div>'
    ground = lambda top=760: f'<div class="a" style="left:80px;right:80px;top:{top}px;height:26px;border-radius:13px;background:{t["ground"]}"></div>'
    card = lambda top, html: f'<div class="a c" style="top:{top}px;padding:18px 30px;border-radius:24px;background:{t["card"]};color:{t["cardink"]};font:800 44px/1.25 J;box-shadow:0 12px 30px rgba(0,0,0,.18);text-align:center">{html}</div>'
    if k == "hook":
        return p + head + (f'<div class="a c" style="top:320px;font:400 120px/1 A;color:{G}">AFFORESTATION</div>'
                f'<div class="a c" style="top:450px;font:800 52px/1 J;color:{t["ink"]}">vs</div>'
                f'<div class="a c" style="top:520px;font:400 120px/1 A;color:{RD}">DEFORESTATION</div>'
                f'<div class="a c" style="top:670px;display:flex;gap:30px;align-items:flex-end"><span class="e" style="font-size:110px">🌳</span><span class="e" style="font-size:110px">🌲</span><span class="e" style="font-size:70px">⚡</span><span class="e" style="font-size:90px">🪵</span><span class="e" style="font-size:90px">🪵</span></div>'
                + ground(790) + card(860, f'Sunne mein same… <span style="color:{G}">difference</span> kya hai? 🤔'))
    if k == "af":
        trees = "".join(f'<span class="e" style="font-size:{s}px">{e}</span>' for e, s in (("🌱", 70), ("🌿", 90), ("🌳", 130), ("🌲", 150), ("🌳", 170)))
        return p + head + (f'<div class="a c" style="top:345px;font:400 110px/1 A;color:{t["ink"]}"><span style="background:{G};color:#fff;padding:4px 20px 0;border-radius:16px">AF</span>FORESTATION</div>'
                f'<div class="a c" style="top:480px;font:800 46px/1 J;color:{G}">= jungle BANANA 🌱→🌳</div>'
                f'<div class="a c" style="top:560px;display:flex;gap:26px;align-items:flex-end">{trees}</div>' + ground(760)
                + card(840, 'Jahan pehle jungle <b style="color:#DC2626">nahi</b> tha,<br>wahan <b style="color:#16A34A">naye ped lagana</b>'))
    if k == "de":
        return p + head + (f'<div class="a c" style="top:345px;font:400 110px/1 A;color:{t["ink"]}"><span style="background:{RD};color:#fff;padding:4px 20px 0;border-radius:16px">DE</span>FORESTATION</div>'
                f'<div class="a c" style="top:480px;font:800 46px/1 J;color:{RD}">= jungle KAATNA 🪓</div>'
                f'<div class="a c" style="top:560px;display:flex;gap:30px;align-items:flex-end"><span class="e" style="font-size:90px">🪵</span><span class="e" style="font-size:90px">🪵</span>'
                f'<span class="e" style="font-size:150px;transform:rotate(-70deg) translateY(40px)">🌳</span><span class="e" style="font-size:110px;transform:rotate(-20deg)">🪓</span><span class="e" style="font-size:150px">🌳</span></div>' + ground(760)
                + card(840, 'Jungle se <b style="color:#DC2626">bahut saare ped</b><br><b style="color:#DC2626">kaat dena</b>'))
    return p + head + (f'<div class="a c" style="top:320px;padding:10px 26px;border-radius:30px;background:{RD};color:#fff;font:800 40px/1 J">📍 RECENT EXAMPLE</div>'
            f'<div class="a c" style="top:400px;font:400 100px/1 A;color:{t["ink"]}">GREAT NICOBAR</div>'
            f'<div class="a c" style="top:520px;display:flex;gap:40px;align-items:center"><span class="e" style="font-size:170px">🏝️</span><span class="e" style="font-size:110px">✈️</span>'
            f'<div style="text-align:left"><div style="font:400 96px/1 A;color:{RD}">~7,00,000</div><div style="font:800 40px/1.1 J;color:{t["ink"]}">ped 🌳 kaatne ka plan</div></div></div>'
            + card(800, f'Airport banane ke liye<br><b style="color:{RD}">deforestation</b> ka recent example'))
jobs, out = [], []
for th in "ldr":
    for k in ("hook", "af", "de", "nico"):
        f = H / f"_{th}_{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="bg/{k}_{th}.jpg">{frame(k, TH[th])}</body></html>')
        o = H / f"{th}_{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(300);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=405:720[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 4) * 405}_{(i // 4) * 720}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board.jpg")], check=True)
