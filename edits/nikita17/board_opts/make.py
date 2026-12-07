"""Nikita 17 (IN vs ON with vehicles) style-board options: A Colour-coded Rule, B Quiz Show, C Picture It.
Frames: hook (take 1), big vehicles = ON (take 2), small vehicles = IN (take 3). Punch-in 1.2x."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
ONC, INC, INK = "#2563EB", "#F97316", "#111827"
F = f"""@font-face{{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}}@font-face{{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}}
@font-face{{font-family:A;src:url(fonts/anton.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J;color:#fff}}
.bg{{position:absolute;inset:0;width:100%;height:100%}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 3px 4px rgba(0,0,0,.55),0 10px 30px rgba(0,0,0,.5)}}.st{{-webkit-text-stroke:9px {INK};paint-order:stroke fill}}
.on{{background:{ONC}}}.in{{background:{INC}}}
.box{{display:inline-block;line-height:1;padding:8px 18px 2px;border-radius:14px;-webkit-text-stroke:0;color:#fff}}
.card{{left:70px;right:70px;padding:24px 28px;border-radius:28px;background:#fff;color:{INK};text-align:center;box-shadow:0 16px 40px rgba(0,0,0,.35)}}
.pill{{display:inline-block;padding:12px 26px;border-radius:18px;font:800 40px/1 J}}
.em{{font:84px/1 sans-serif}}
"""
def frames(style):
    if style == "A":  # colour-coded rule: ON blue, IN orange; Anton titles above her head, white card at chest
        hook = ('<div class="a c sh st" style="top:262px;font:400 100px/1 A">I AM ___ THE TRAIN 🚆</div>'
                '<div class="a c" style="top:420px;display:flex;gap:24px"><span class="pill in" style="font-size:56px">IN?</span><span class="pill on" style="font-size:56px">ON?</span></div>'
                '<div class="a c sh" style="top:1240px;padding:14px 26px;border-radius:20px;background:rgba(17,24,39,.85);font:800 44px/1.2 J">90% log yahan galti karte hain 😬</div>')
        big = ('<div class="a c sh st" style="top:262px;font:400 100px/1 A">BADE VEHICLES = <span class="box on">ON</span></div>'
               '<div class="a c" style="top:410px;display:flex;gap:26px" ><span class="em">🚆</span><span class="em">✈️</span><span class="em">🚢</span><span class="em">🚌</span></div>'
               '<div class="a card" style="top:1180px"><div style="display:flex;justify-content:center;gap:28px;font:800 40px/1.3 J;white-space:nowrap"><span>🧍 Khade ho sakte ✅</span><span>🚶 Chal sakte ✅</span></div>'
               f'<div style="margin-top:14px;font:800 56px/1.2 J">I am <span class="box on" style="font:800 56px/1 J;padding:4px 14px 8px">on</span> the train.</div></div>')
        small = ('<div class="a c sh st" style="top:262px;font:400 96px/1 A">CHHOTE VEHICLES = <span class="box in">IN</span></div>'
                 '<div class="a c" style="top:410px;display:flex;gap:26px"><span class="em">🚗</span><span class="em">🚕</span></div>'
                 '<div class="a card" style="top:1180px"><div style="display:flex;justify-content:center;gap:28px;font:800 40px/1.3 J;white-space:nowrap"><span>🪑 Sirf baith sakte ✅</span><span>🚶 Chal nahi sakte ❌</span></div>'
                 f'<div style="margin-top:14px;font:800 56px/1.2 J">I am <span class="box in" style="font:800 56px/1 J;padding:4px 14px 8px">in</span> the car.</div></div>')
    elif style == "B":  # quiz show: dark game panels, numbered tiles, stamps, rule cards
        P = 'left:50px;right:50px;border-radius:34px;background:rgba(11,14,24,.9);box-shadow:0 20px 50px rgba(0,0,0,.45);padding:26px 30px;text-align:center'
        hook = ('<div class="a c" style="top:262px;padding:10px 22px;border-radius:24px;background:#FFD43B;color:#111;font:800 32px/1 J">🧠 QUIZ · 90% log galat bolte hain</div>'
                f'<div class="a" style="top:1100px;{P}"><div style="font:800 56px/1.2 J">I am <span style="display:inline-block;min-width:130px;border-bottom:7px dashed #FFD43B;color:#FFD43B">?</span> the train 🚆</div>'
                '<div style="display:flex;gap:24px;justify-content:center;margin-top:24px"><div style="padding:16px 40px;border-radius:22px;background:#fff;color:#111;font:400 70px/1 A">1 · IN</div><div style="padding:16px 40px;border-radius:22px;background:#fff;color:#111;font:400 70px/1 A">2 · ON</div></div>'
                '<div style="margin-top:18px;font:800 34px/1 J;color:#FFD43B">⏱️ Socho… answer abhi aayega</div></div>')
        big = ('<div class="a c" style="top:262px;padding:10px 22px;border-radius:24px;background:#22C55E;color:#06290F;font:800 32px/1 J">✅ RULE #1 · BADE VEHICLES</div>'
               '<div class="a c sh st" style="top:330px;white-space:nowrap"><span style="font:84px/1 sans-serif">🚆✈️🚢🚌</span> <span style="font:400 150px/1 A;vertical-align:middle">= <span style="color:#22C55E">ON</span></span></div>'
               f'<div class="a" style="top:1120px;{P}"><div style="display:flex;justify-content:space-around;font:800 46px/1.2 J"><div>🧍 Khade ✅</div><div>🚶 Walk ✅</div></div>'
               '<div style="margin-top:18px;font:800 58px/1.2 J">I am <span style="color:#22C55E">ON</span> the train.</div></div>')
        small = ('<div class="a c" style="top:262px;padding:10px 22px;border-radius:24px;background:#FFD43B;color:#111;font:800 32px/1 J">✅ RULE #2 · CHHOTE VEHICLES</div>'
                 '<div class="a c sh st" style="top:330px;white-space:nowrap"><span style="font:96px/1 sans-serif">🚗🚕</span> <span style="font:400 150px/1 A;vertical-align:middle">= <span style="color:#FFD43B">IN</span></span></div>'
                 f'<div class="a" style="top:1120px;{P}"><div style="display:flex;justify-content:space-around;font:800 46px/1.2 J"><div>🪑 Sirf baitho ✅</div><div>🚶 Walk ❌</div></div>'
                 '<div style="margin-top:18px;font:800 58px/1.2 J">I am <span style="color:#FFD43B">IN</span> the car.</div></div>')
    else:  # C picture it: a simple drawn scene explains the rule (person stands/walks ON a long floor vs sits IN a small box)
        def scene(kind):
            if kind == "on":  # long train carriage: people STAND and WALK on its floor
                win = "".join(f'<i style="position:absolute;top:26px;left:{40 + j * 150}px;width:110px;height:70px;border-radius:14px;background:#DBEAFE"></i>' for j in range(6))
                return ('<div class="a c" style="top:270px;width:960px;height:330px">'
                        f'<div style="position:absolute;left:0;right:0;top:40px;height:220px;border-radius:44px 44px 18px 18px;background:#2563EB;box-shadow:0 16px 40px rgba(0,0,0,.35)">{win}'
                        '<div style="position:absolute;left:24px;right:24px;bottom:34px;height:8px;border-radius:4px;background:#fff"></div></div>'
                        '<div style="position:absolute;left:150px;top:120px;font:130px/1 sans-serif">🧍</div><div style="position:absolute;left:470px;top:120px;font:130px/1 sans-serif">🚶</div>'
                        '<div style="position:absolute;right:50px;top:110px;padding:10px 26px;border-radius:18px;background:#fff;color:#2563EB;font:400 90px/1 A">ON</div>'
                        + "".join(f'<i style="position:absolute;top:240px;left:{90 + j * 230}px;width:54px;height:54px;border-radius:50%;background:#111827;border:8px solid #9CA3AF"></i>' for j in range(4))
                        + '</div>')
            return ('<div class="a c" style="top:280px;width:700px;height:320px">'  # small car: you can only SIT in it
                    '<div style="position:absolute;left:150px;right:150px;top:30px;height:120px;border-radius:70px 70px 0 0;background:#F97316"></div>'
                    '<div style="position:absolute;left:190px;top:52px;width:150px;height:90px;border-radius:40px 10px 0 0;background:#FFEDD5"></div>'
                    '<div style="position:absolute;left:360px;top:52px;width:150px;height:90px;border-radius:10px 40px 0 0;background:#FFEDD5"></div>'
                    '<div style="position:absolute;left:220px;top:52px;font:100px/1 sans-serif">🧑</div>'
                    '<div style="position:absolute;left:40px;right:40px;top:140px;height:110px;border-radius:30px;background:#F97316;box-shadow:0 16px 40px rgba(0,0,0,.35)"></div>'
                    '<div style="position:absolute;right:80px;top:150px;padding:8px 24px;border-radius:16px;background:#fff;color:#F97316;font:400 84px/1 A">IN</div>'
                    '<i style="position:absolute;left:110px;top:220px;width:80px;height:80px;border-radius:50%;background:#111827;border:12px solid #9CA3AF"></i>'
                    '<i style="position:absolute;right:110px;top:220px;width:80px;height:80px;border-radius:50%;background:#111827;border:12px solid #9CA3AF"></i></div>')
        hook = ('<div class="a c sh st" style="top:262px;font:400 110px/1 A">TRAIN <span class="box in">IN</span> YA <span class="box on">ON</span>? 🤔</div>'
                '<div class="a c sh" style="top:410px;font:800 46px/1.2 J">Ek trick se kabhi galti nahi hogi 👇</div>'
                '<div class="a card" style="top:1200px"><div style="font:800 56px/1.2 J">I am <span style="color:#9CA3AF">____</span> the train. 🚆</div></div>')
        big = scene("on") + f'<div class="a card" style="top:1200px"><div style="font:800 56px/1.2 J">I am <span class="box on" style="font:800 56px/1 J;padding:4px 14px 8px">on</span> the train.</div><div style="margin-top:10px;font:600 34px/1.2 J;color:#6B7280">Train mein khade bhi, chal bhi sakte ✅</div></div>'
        small = scene("in") + f'<div class="a card" style="top:1200px"><div style="font:800 56px/1.2 J">I am <span class="box in" style="font:800 56px/1 J;padding:4px 14px 8px">in</span> the car.</div><div style="margin-top:10px;font:600 34px/1.2 J;color:#6B7280">Car mein sirf baith sakte, chal nahi ❌</div></div>'
    return [("bg/hook.jpg", hook), ("bg/big.jpg", big), ("bg/small.jpg", small)]
jobs, out = [], []
for st in "ABC":
    for k, (bgf, body) in enumerate(frames(st)):
        f = H / f"_{st}{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="{bgf}">{body}</body></html>')
        o = H / f"{st}{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(300);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=540:960[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 3) * 540}_{(i // 3) * 960}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board.jpg")], check=True)
