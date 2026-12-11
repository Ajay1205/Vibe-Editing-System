"""Nikita 18 (Me too vs Me neither) style board: three NEW looks on a push-down panel.
A comic strip, B plus-minus match, C game show. Frames: hook (wrong 'me too'), rule (negative -> me neither), positive (coffee -> me too)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
F = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}@font-face{font-family:B;src:url(fonts/bangers.woff2)}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}"""
STAR = "clip-path:polygon(50% 0,61% 30%,95% 18%,72% 45%,100% 62%,66% 66%,72% 100%,50% 76%,28% 100%,34% 66%,0 62%,28% 45%,5% 18%,39% 30%)"


def comic(kind):
    say1, say2, verdict, ok = {"hook": ("I don't like eating chocolates.", "Me too!", "WRONG!", False),
                               "rule": ("I don't like eating chocolates.", "Me neither!", "SAHI!", True),
                               "pos": ("I like to have coffee.", "Me too!", "SAHI!", True)}[kind]
    tag = "➖ NEGATIVE" if "don't" in say1 else "➕ POSITIVE"
    bub = lambda x, y, w, txt, tail: (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;padding:18px 22px;border:5px solid #111;border-radius:30px;background:#fff;font:800 40px/1.15 J;color:#111">{txt}'
                                      f'<i style="position:absolute;{tail};width:34px;height:34px;background:#fff;border-right:5px solid #111;border-bottom:5px solid #111;transform:rotate(45deg)"></i></div>')
    return ('<div class="a" style="left:0;right:0;top:0;height:960px;background-color:#FFE66D;background-image:radial-gradient(rgba(0,0,0,.18) 2px,transparent 2.5px);background-size:18px 18px;border-bottom:10px solid #111"></div>'
            '<div class="a c" style="top:262px;padding:8px 22px;background:#111;color:#FFE66D;font:400 46px/1 B;letter-spacing:2px;transform:rotate(-2deg)">ME TOO ya ME NEITHER?</div>'
            '<div class="a" style="left:70px;top:350px;width:440px;height:560px;border:8px solid #111;background:#fff"></div>'
            '<div class="a" style="left:570px;top:350px;width:440px;height:560px;border:8px solid #111;background:#fff"></div>'
            '<div class="a" style="left:200px;top:690px;font:180px/1 sans-serif">🙋‍♀️</div><div class="a" style="left:700px;top:690px;font:180px/1 sans-serif">🧑</div>'
            + bub(95, 380, 390, say1, "left:150px;bottom:-22px") + bub(600, 380, 380, say2, "left:150px;bottom:-22px")
            + f'<div class="a" style="left:90px;top:620px;padding:6px 14px;background:#111;color:#fff;font:800 28px/1 J">{tag}</div>'
            + f'<div class="a" style="left:{620}px;top:540px;width:330px;height:170px;{STAR};background:{"#22C55E" if ok else "#EF4444"};display:flex;align-items:center;justify-content:center;font:400 64px/1 B;color:#fff;transform:rotate(-8deg)">{verdict}</div>')


def match(kind):
    s1, s2, sign, ok = {"hook": ("I don't like eating chocolates.", "Me too", "−", False), "rule": ("I don't like eating chocolates.", "Me neither", "−", True),
                         "pos": ("I like to have coffee.", "Me too", "+", True)}[kind]
    col = "#E11D48" if sign == "−" else "#0D9488"
    rs = sign if ok else ("+" if sign == "−" else "−"); rcol = col if ok else ("#0D9488" if sign == "−" else "#E11D48")
    badge = lambda ch, c: f'<span style="display:inline-flex;align-items:center;justify-content:center;width:110px;height:110px;border-radius:50%;background:{c};color:#fff;font:800 90px/1 J">{ch}</span>'
    return ('<div class="a" style="left:0;right:0;top:0;height:960px;background:#E0F2F1"></div>'
            '<div class="a c" style="top:262px;font:800 34px/1 J;letter-spacing:4px;color:#0F766E">MATCH THE SIGN 🧲</div>'
            f'<div class="a" style="left:70px;top:330px;right:70px;display:flex;gap:24px;align-items:center;padding:24px;border-radius:30px;background:#fff;box-shadow:0 12px 30px rgba(0,0,0,.12)">{badge(sign, col)}'
            f'<div><div style="font:800 26px/1 J;color:#6B7280;letter-spacing:3px">YOU</div><div style="font:800 50px/1.15 J;color:#0F172A">{s1}</div></div></div>'
            f'<div class="a" style="left:70px;top:560px;right:70px;display:flex;gap:24px;align-items:center;padding:24px;border-radius:30px;background:#fff;box-shadow:0 12px 30px rgba(0,0,0,.12);border:6px solid {"#22C55E" if ok else "#EF4444"}">{badge(rs, rcol)}'
            f'<div><div style="font:800 26px/1 J;color:#6B7280;letter-spacing:3px">FRIEND</div><div style="font:800 60px/1.1 J;color:#0F172A">{s2} {"✅" if ok else "❌"}</div></div></div>'
            f'<div class="a c" style="top:800px;padding:14px 30px;border-radius:40px;background:#0F172A;color:#fff;font:800 46px/1 J">{"NEGATIVE" if sign == "−" else "POSITIVE"} <span style="color:{col}">{sign}</span> → <span style="color:{col}">{sign}</span> {"ME NEITHER" if sign == "−" else "ME TOO"}</div>')


def show(kind):
    s1, wrong = {"hook": ("I don't like eating chocolates.", "too"), "rule": ("I don't like eating chocolates.", None), "pos": ("I like to have coffee.", None)}[kind]
    right = "neither" if "don't" in s1 else "too"
    buzz = lambda lab, c, state: (f'<div style="text-align:center"><div style="width:220px;height:110px;border-radius:50%;margin:0 auto;background:radial-gradient(circle at 50% 30%,{c},#000 140%);'
                                  f'box-shadow:0 14px 0 #111,0 0 {60 if state else 0}px {c};opacity:{1 if state else .45}"></div>'
                                  f'<div style="margin-top:22px;padding:12px 22px;border-radius:16px;background:{"#fff" if state else "#1F2937"};color:{"#111" if state else "#9CA3AF"};font:800 46px/1 J">ME {lab.upper()}</div></div>')
    on_t = (wrong == "too") or (right == "too" and not wrong); on_n = right == "neither" and not wrong
    return ('<div class="a" style="left:0;right:0;top:0;height:960px;background:radial-gradient(ellipse at 30% -10%,rgba(255,255,255,.22),transparent 45%),radial-gradient(ellipse at 70% -10%,rgba(255,255,255,.18),transparent 45%),#0B0B1A"></div>'
            '<div class="a" style="left:90px;right:90px;top:262px;display:flex;justify-content:space-between;font:800 30px/1 J;letter-spacing:3px;color:#FACC15"><span>ROUND 1 / 3</span><span>SCORE ⭐ 1</span></div>'
            f'<div class="a c" style="top:330px;padding:18px 30px;border-radius:24px;border:4px solid #FACC15;color:#fff;font:800 52px/1.2 J;background:rgba(250,204,21,.08)">"{s1}"</div>'
            '<div class="a" style="left:120px;right:120px;top:520px;display:flex;justify-content:space-between">' + buzz("too", "#EF4444" if wrong else "#22C55E", on_t) + buzz("neither", "#22C55E", on_n) + '</div>'
            + (f'<div class="a" style="left:160px;top:470px;font:400 300px/1 A;color:#EF4444">✕</div>' if wrong else '')
            + f'<div class="a c" style="top:850px;font:800 40px/1 J;color:{"#F87171" if wrong else "#4ADE80"}">{"✕ Galat! Negative statement hai" if wrong else ("✓ Sahi! " + ("➖ → Me neither" if right == "neither" else "➕ → Me too"))}</div>')


jobs, out = [], []
for name, fn, th in (("A", comic, "a"), ("B", match, "b"), ("C", show, "c")):
    for k in ("hook", "rule", "pos"):
        f = H / f"_{name}_{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="bg/{k}_{th}.jpg">{fn(k)}</body></html>')
        o = H / f"{name}_{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(400);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=480:853[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 3) * 480}_{(i // 3) * 853}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board.jpg")], check=True)
