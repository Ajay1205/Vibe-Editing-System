"""Nikita 20 (wrong English -> correct English, 7 pairs + quiz) style board: three NEW design languages, full frame.
A red pen proofread (typewriter strip + teacher's red-pen marks), B autocorrect (squiggle + suggestion popup + Accept),
C diff view (− red line / + green line, changed words highlighted). Frames: wrong (take 1), corrected (take 2), quiz (take 4)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
F = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:K;src:url(fonts/caveat700.woff2)}
@font-face{font-family:T;src:url(fonts/courier700.woff2)}@font-face{font-family:I;src:url(fonts/inter500.woff2);font-weight:500}
@font-face{font-family:I;src:url(fonts/inter800.woff2);font-weight:800}@font-face{font-family:M;src:url(fonts/jbm500.woff2);font-weight:500}
@font-face{font-family:M;src:url(fonts/jbm700.woff2);font-weight:700}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:I}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 4px 18px rgba(0,0,0,.55),0 2px 4px rgba(0,0,0,.6)}"""
RED, GRN = "#E11D2E", "#16A34A"


def pen(k):
    paper = "background:#FBF7EE;box-shadow:0 14px 30px rgba(0,0,0,.28);background-image:repeating-linear-gradient(transparent 0 58px,rgba(59,130,246,.18) 58px 60px)"
    stamp = lambda n: f'<div class="a" style="right:130px;top:262px;padding:6px 14px;border:4px solid {RED};color:{RED};font:700 30px/1 T;transform:rotate(6deg);opacity:.9">ERROR {n}/7</div>'
    if k == "wrong":
        return (stamp("01") +
                f'<div class="a" style="left:120px;right:120px;top:340px;padding:70px 40px 30px;{paper};transform:rotate(-1.2deg)">'
                f'<div style="font:700 70px/1 T;color:#1F2937;position:relative">I didn\'t <span style="position:relative">went'
                f'<i style="position:absolute;left:-6px;right:-6px;top:30px;height:7px;background:{RED};border-radius:4px;transform:rotate(-4deg)"></i>'
                f'<b style="position:absolute;left:30px;top:-62px;font:700 66px/1 K;color:{RED}">go</b>'
                f'<b style="position:absolute;left:22px;top:50px;font:700 54px/1 K;color:{RED}">^</b></span>.</div></div>'
                f'<div class="a sh" style="left:150px;top:600px;font:700 50px/1 K;color:#fff">didn\'t + V1 ✓</div>')
    if k == "right":
        return (stamp("04") +
                f'<div class="a" style="left:120px;right:120px;top:340px;padding:70px 40px 30px;{paper};transform:rotate(-1.2deg)">'
                f'<div style="font:700 70px/1 T;color:#1F2937">He is <span style="position:relative;color:#9CA3AF">more'
                f'<svg style="position:absolute;left:-10px;top:-10px;overflow:visible" width="200" height="90"><path d="M0 45 L170 40 C200 38 200 75 175 70 C160 66 170 40 185 30" stroke="{RED}" stroke-width="7" fill="none" stroke-linecap="round"/></svg>'
                f'</span> taller.</div></div>'
                f'<div class="a c" style="top:1180px;padding:24px 36px;{paper.split(";")[0]};box-shadow:0 14px 30px rgba(0,0,0,.3);transform:rotate(.8deg)">'
                f'<div style="font:700 30px/1 K;color:{GRN};margin-bottom:6px">correct ✓</div><div style="font:700 66px/1 T;color:#111">He is taller.</div>'
                f'<div style="margin-top:10px;font:700 40px/1 K;color:{RED}">"taller" mein "more" pehle se hai</div></div>')
    return (f'<div class="a" style="right:130px;top:262px;padding:6px 14px;border:4px solid {RED};color:{RED};font:700 30px/1 T;transform:rotate(6deg)">YOUR TURN</div>'
            f'<div class="a" style="left:120px;right:120px;top:340px;padding:60px 40px 30px;{paper};transform:rotate(-1.2deg)">'
            f'<div style="font:700 56px/1 T;color:#1F2937;white-space:nowrap">Return back the book.</div>'
            f'<div style="position:absolute;right:40px;top:-30px;width:90px;height:90px;border:6px solid {RED};border-radius:50%;font:700 70px/80px K;color:{RED};text-align:center">?</div></div>'
            f'<div class="a c sh" style="top:1200px;font:700 66px/1.1 K;color:#fff">Kya galat hai? Sahi karke<br>comment karo 👇</div>')


def auto(k):
    pop = lambda word, sug, why: (f'<div class="a" style="left:300px;top:470px;width:560px;padding:20px 24px;border-radius:22px;background:#fff;box-shadow:0 20px 50px rgba(0,0,0,.35)">'
                                  f'<div style="font:500 24px/1 I;color:#6B7280;letter-spacing:1px">GRAMMAR · Did you mean</div>'
                                  f'<div style="margin-top:14px;display:flex;align-items:center;gap:16px"><span style="font:500 40px/1 I;color:#9CA3AF;text-decoration:line-through">{word}</span>'
                                  f'<span style="font:800 40px/1 I;color:#111">→</span><span style="padding:8px 18px;border-radius:12px;background:#2563EB;color:#fff;font:800 44px/1 I">{sug}</span>'
                                  f'<span style="margin-left:auto;padding:12px 20px;border-radius:12px;background:#111;color:#fff;font:800 28px/1 I">Accept</span></div>'
                                  f'<div style="margin-top:14px;font:500 28px/1.2 I;color:#374151">{why}</div></div>'
                                  f'<div class="a" style="left:800px;top:560px;font:70px/1 sans-serif">👆</div>')
    sq = f"text-decoration:underline wavy {RED};text-decoration-thickness:5px;text-underline-offset:12px"
    score = lambda n: f'<div class="a" style="left:120px;top:262px;padding:8px 16px;border-radius:30px;background:rgba(17,17,17,.75);color:#fff;font:800 26px/1 I">✍️ Fixed {n}/7</div>'
    if k == "wrong":
        return (score(0) + f'<div class="a c sh" style="top:340px;font:800 84px/1.1 I;color:#fff">I didn\'t <span style="{sq}">went</span>.</div>'
                + pop("went", "go", "didn't ke baad verb ki first form"))
    if k == "right":
        return (score(4) + f'<div class="a c sh" style="top:340px;font:800 84px/1.1 I;color:#fff">He is taller. <span style="display:inline-block;width:70px;height:70px;border-radius:50%;background:{GRN};font:800 48px/70px I;text-shadow:none">✓</span></div>'
                + f'<div class="a c" style="top:470px;padding:12px 22px;border-radius:30px;background:rgba(17,17,17,.75);color:#fff;font:500 30px/1 I"><s style="color:#F87171">more</s> removed · "taller" = already more</div>')
    return (f'<div class="a" style="left:120px;top:262px;padding:8px 16px;border-radius:30px;background:{RED};color:#fff;font:800 26px/1 I">🧠 YOUR TURN</div>'
            f'<div class="a c sh" style="top:340px;font:800 80px/1.1 I;color:#fff;text-decoration:underline dashed {RED};text-decoration-thickness:5px;text-underline-offset:14px">Return back the book.</div>'
            f'<div class="a c" style="top:480px;width:620px;padding:20px 24px;border-radius:22px;background:#fff;box-shadow:0 20px 50px rgba(0,0,0,.35);text-align:left">'
            f'<div style="font:500 24px/1 I;color:#6B7280;letter-spacing:1px">GRAMMAR · Did you mean</div>'
            f'<div style="margin-top:14px;padding:10px 18px;border:4px dashed #2563EB;border-radius:12px;font:800 44px/1 I;color:#2563EB;text-align:center">? ? ?</div>'
            f'<div style="margin-top:14px;font:800 30px/1 I;color:#E1306C">Comment mein fix karo 👇</div></div>')


def diff(k):
    ln = lambda n, sign, html, bg, fg: (f'<div style="display:flex;align-items:center;background:{bg};padding:14px 18px;font:700 60px/1.15 M;color:{fg}">'
                                        f'<span style="width:50px;font:500 28px/1 M;opacity:.6">{n}</span><span style="width:56px">{sign}</span><span>{html}</span></div>')
    hdr = lambda t: f'<div class="a sh" style="left:120px;top:262px;font:700 28px/1 M;color:#fff;letter-spacing:2px">{t}</div>'
    box = lambda inner: f'<div class="a" style="left:120px;right:120px;top:310px;border-radius:18px;overflow:hidden;box-shadow:0 16px 40px rgba(0,0,0,.35)">{inner}</div>'
    hl = lambda w, c: f'<span style="background:{c};border-radius:8px;padding:0 6px">{w}</span>'
    if k == "wrong":
        return (hdr("mistake_01.txt") + box(ln(1, "−", "I didn't " + hl("went", "#FCA5A5") + ".", "#FEE2E2", "#991B1B") + ln(2, "+", "I didn't " + hl("go", "#86EFAC") + ".", "#DCFCE7", "#166534"))
                + f'<div class="a c" style="top:1200px;padding:16px 26px;border-radius:14px;background:#0F172A;color:#E2E8F0;font:500 36px/1.3 M"><span style="color:#94A3B8">// </span>didn\'t + <span style="color:#86EFAC">V1</span> (go, not went)</div>')
    if k == "right":
        return (hdr("mistake_04.txt") + box(ln(1, "−", "He is " + hl("more", "#FCA5A5") + " taller.", "#FEE2E2", "#991B1B") + ln(2, "+", "He is taller.", "#DCFCE7", "#166534"))
                + f'<div class="a c" style="top:1200px;padding:16px 26px;border-radius:14px;background:#0F172A;color:#E2E8F0;font:500 36px/1.3 M"><span style="color:#94A3B8">// </span>taller = more tall</div>')
    return (hdr("your_turn.txt") + box(ln(1, "−", '<span style="font-size:48px">Return back the book.</span>', "#FEE2E2", "#991B1B") + ln(2, "+", '<span style="opacity:.5">_ _ _ _ _ _ _ _</span>', "#DCFCE7", "#166534"))
            + f'<div class="a c" style="top:1200px;padding:16px 26px;border-radius:14px;background:#0F172A;color:#E2E8F0;font:500 36px/1.3 M"><span style="color:#94A3B8">// </span>line 2 aap likho: <span style="color:#F9A8D4">comment karo</span></div>')


jobs, out = [], []
for name, fn in (("A", pen), ("B", auto), ("C", diff)):
    for k in ("wrong", "right", "quiz"):
        f = H / f"_{name}_{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="bg/{k}.jpg">{fn(k)}</body></html>')
        o = H / f"{name}_{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(500);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=480:853[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 3) * 480}_{(i // 3) * 853}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board.jpg")], check=True)
