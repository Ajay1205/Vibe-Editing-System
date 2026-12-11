"""Nikita 18 board v2: full-frame (no push-down / half screen, user 11 Dec). A text thread, B bold equation, C sticky notes."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
F = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}@font-face{font-family:K;src:url(fonts/caveat700.woff2)}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 4px 18px rgba(0,0,0,.55),0 2px 4px rgba(0,0,0,.6)}"""
D = {"hook": ("I don't like eating chocolates.", "Me too", False, "−"),
     "rule": ("I don't like eating chocolates.", "Me neither", True, "−"),
     "pos": ("I like to have coffee.", "Me too", True, "+")}
EMO = {"Me too": "🙋‍♀️", "Me neither": "🙅‍♀️"}


def thread(k):
    s, r, ok, sg = D[k]
    neg = sg == "−"; rc = "#22C55E" if ok else "#EF4444"
    return ('<div class="a" style="left:120px;top:262px;font:800 24px/1 J;letter-spacing:3px;color:#fff" class="sh">💬 REPLY KAISE KAREIN?</div>'
            f'<div class="a" style="left:120px;top:305px;max-width:640px;padding:22px 28px;border-radius:34px 34px 34px 8px;background:rgba(255,255,255,.96);box-shadow:0 14px 34px rgba(0,0,0,.25)">'
            f'<div style="font:800 22px/1 J;color:#8A8F98;letter-spacing:2px;margin-bottom:8px">NIKITA <span style="margin-left:10px;padding:3px 10px;border-radius:10px;background:{"#FEE2E2" if neg else "#DCFCE7"};color:{"#DC2626" if neg else "#15803D"}">{"➖ NEGATIVE" if neg else "➕ POSITIVE"}</span></div>'
            f'<div style="font:800 44px/1.15 J;color:#111">{s}</div></div>'
            f'<div class="a" style="right:120px;top:480px;padding:20px 30px;border-radius:34px 34px 8px 34px;background:{rc};box-shadow:0 14px 34px rgba(0,0,0,.25);font:800 56px/1 J;color:#fff">{r} {EMO[r]}</div>'
            f'<div class="a" style="right:96px;top:452px;width:64px;height:64px;border-radius:50%;background:#fff;color:{rc};font:800 42px/64px J;text-align:center;box-shadow:0 6px 14px rgba(0,0,0,.25)">{"✓" if ok else "✕"}</div>'
            + (f'<div class="a" style="right:150px;top:575px;font:800 26px/1 J;color:#fff" class="sh">Seen · galat reply 😬</div>' if not ok else '')
            + f'<div class="a c" style="top:1440px;padding:16px 30px;border-radius:22px;background:rgba(17,17,17,.82);font:800 40px/1.2 J;color:#fff">{"➖" if neg else "➕"} statement → <span style="color:#4ADE80">{"ME NEITHER" if neg else "ME TOO"}</span></div>')


def equation(k):
    s, r, ok, sg = D[k]
    neg = sg == "−"; th = "👎" if neg else "👍"
    big = (f'<div class="a c" style="top:262px;font:800 34px/1 J;letter-spacing:3px;color:#fff" class="sh">{th} {"NEGATIVE" if neg else "POSITIVE"} + {th} REPLY</div>'
           f'<div class="a c" style="top:318px;font:400 150px/1 A;color:#fff;{"" if ok else "opacity:.95"}" class="sh">= <span style="display:inline-block;padding:4px 26px;background:{"#FFD43B" if ok else "#fff"};color:#111;transform:rotate(-2deg);{"" if ok else "text-decoration:line-through;text-decoration-color:#EF4444;text-decoration-thickness:14px"}">{r.upper()}</span>{"" if ok else " ❌"}</div>'
           + ('' if ok else '<div class="a c sh" style="top:500px;font:800 40px/1 J;color:#fff">Statement negative hai! 🤔</div>'))
    words = s.upper().rstrip(".").split()
    hi = {"DON'T", "LIKE"} if neg else {"LIKE"}
    sub = " ".join(f'<span style="color:{"#FFD43B" if w in hi else "#fff"}">{w}</span>' for w in words)
    return (big + f'<div class="a c" style="top:1400px;max-width:840px;font:800 58px/1.15 J;-webkit-text-stroke:10px #111;paint-order:stroke fill;text-wrap:balance">{sub}</div>')


def sticky(k):
    s, r, ok, sg = D[k]
    neg = sg == "−"
    note = lambda x, y, w, rot, bg, lab, txt, sz: (f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;padding:22px 24px 26px;background:{bg};transform:rotate({rot}deg);box-shadow:0 18px 30px rgba(0,0,0,.28)">'
                                                   f'<i style="position:absolute;left:50%;top:-14px;width:120px;margin-left:-60px;height:30px;background:rgba(255,255,255,.55)"></i>'
                                                   f'<div style="font:800 22px/1 J;letter-spacing:3px;color:rgba(0,0,0,.55);margin-bottom:10px">{lab}</div><div style="font:700 {sz}px/1.05 K;color:#1a1a1a">{txt}</div></div>')
    return (note(120, 280, 430, -3, "#FFE45C", "YOU SAY " + ("➖" if neg else "➕"), s, 58)
            + note(600, 300, 360, 4, "#9EF0C2" if ok else "#FFB4B4", "FRIEND", f'{r}! {"✓" if ok else "✗"}', 76)
            + ('' if ok else '<div class="a" style="left:640px;top:330px;width:300px;height:150px;border:8px solid #E11D48;border-radius:50%;transform:rotate(-8deg)"></div>')
            + f'<div class="a c" style="top:1450px;padding:14px 34px 18px;background:#fff;transform:rotate(-1deg);box-shadow:0 12px 26px rgba(0,0,0,.25);font:700 62px/1 K;color:#111">{"negative" if neg else "positive"} → <span style="background:linear-gradient(transparent 55%,#FFE45C 55%)">{"me neither" if neg else "me too"}</span></div>')


jobs, out = [], []
for name, fn in (("A", thread), ("B", equation), ("C", sticky)):
    for k in ("hook", "rule", "pos"):
        f = H / f"_v2{name}_{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="bg2/{k}.jpg">{fn(k)}</body></html>')
        o = H / f"v2{name}_{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(500);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=480:853[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 3) * 480}_{(i // 3) * 853}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board_v2.jpg")], check=True)
