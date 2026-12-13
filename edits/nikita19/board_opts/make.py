"""Nikita 19 ("going to") style board: three full-frame looks (no split screen).
A colour match (Hindi chunks and English chunks share colours), B plan timeline (NOW -> LATER), C sentence blocks.
Frames: hook (take 1), example (take 3 movie), rule (take 4)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
F = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}@font-face{font-family:K;src:url(fonts/caveat700.woff2)}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 4px 18px rgba(0,0,0,.55),0 2px 4px rgba(0,0,0,.6)}"""
Y, M, P = "#FFD43B", "#5EEAD4", "#F9A8D4"  # going to / verb phrase / subject


def hook_common(style):
    big = {"a": f'<span style="background:{Y};color:#111;padding:0 18px">GOING TO</span>',
           "b": f'<span style="background:#60A5FA;color:#0B1B33;padding:0 18px">GOING TO</span>',
           "c": f'<span style="background:#FB923C;color:#111;padding:0 18px">GOING TO</span>'}[style]
    return (f'<div class="a c sh" style="top:262px;font:800 34px/1 J;letter-spacing:3px;color:#fff">ENGLISH MEIN</div>'
            f'<div class="a c sh" style="top:330px;font:400 120px/1.05 A;color:#fff;white-space:nowrap">{big}</div>'
            f'<div class="a c sh" style="top:475px;font:400 76px/1 A;color:#fff">KAB USE KAREIN? 🤔</div>')


def colour(k):
    if k == "hook":
        return hook_common("a") + ('<div class="a c" style="top:1180px;padding:18px 30px;border-radius:24px;background:#fff;font:800 46px/1.3 J;color:#111">'
                                   f'I am <span style="background:{Y};padding:0 10px;border-radius:10px">going to</span> ...?</div>')
    if k == "ex":
        return (f'<div class="a c sh" style="top:262px;font:800 30px/1 J;letter-spacing:3px;color:#fff">HINDI</div>'
                f'<div class="a c sh" style="top:305px;font:800 60px/1.2 J;color:#fff">Main <u style="text-decoration-color:{M};text-decoration-thickness:8px;text-underline-offset:10px">movie dekhne</u> '
                f'<span style="background:{Y};color:#111;padding:0 12px;border-radius:12px;text-shadow:none">ja rahi hoon</span></div>'
                f'<div class="a c sh" style="top:420px;font:800 54px/1 J;color:#fff">⬇</div>'
                f'<div class="a c" style="top:1150px;width:900px;padding:26px 30px;border-radius:28px;background:#fff;box-shadow:0 16px 40px rgba(0,0,0,.35)">'
                f'<div style="font:800 26px/1 J;letter-spacing:3px;color:#9CA3AF;margin-bottom:14px">ENGLISH</div>'
                f'<div style="font:800 60px/1.2 J;color:#111">I am <span style="background:{Y};padding:0 12px;border-radius:12px">going to</span> '
                f'<u style="text-decoration-color:{M};text-decoration-thickness:8px;text-underline-offset:10px">watch a movie</u>.</div></div>'
                f'<div class="a c" style="top:1440px;display:flex;gap:16px;font:800 30px/1 J">'
                f'<span style="padding:10px 18px;border-radius:30px;background:{Y};color:#111">ja rahi hoon = going to</span>'
                f'<span style="padding:10px 18px;border-radius:30px;background:{M};color:#111">dekhne = watch</span></div>')
    return (f'<div class="a c sh" style="top:262px;font:800 34px/1 J;letter-spacing:3px;color:#fff">📌 YAAD RAKHIYE</div>'
            f'<div class="a c sh" style="top:330px;font:400 110px/1.05 A;color:#fff;white-space:nowrap"><span style="background:{Y};color:#111;padding:0 18px">GOING TO</span> + V1</div>'
            f'<div class="a c sh" style="top:470px;font:800 40px/1.2 J;color:#fff">verb ki first form: eat · watch · meet</div>'
            f'<div class="a c" style="top:1180px;width:900px;padding:22px 30px;border-radius:28px;background:#fff;font:800 50px/1.35 J;color:#111">'
            f'I am <span style="background:{Y};padding:0 10px;border-radius:10px">going to</span> <u style="text-decoration-color:{M};text-decoration-thickness:8px">eat</u> the food.<br>'
            f'I am <span style="background:{Y};padding:0 10px;border-radius:10px">going to</span> <u style="text-decoration-color:{M};text-decoration-thickness:8px">meet</u> my friend.</div>')


def timeline(k):
    B = "#60A5FA"
    line = lambda icon, lab, prog: (f'<div class="a" style="left:140px;right:140px;top:330px;height:150px">'
                                    f'<div style="position:absolute;left:0;right:0;top:60px;height:8px;border-radius:4px;background:rgba(255,255,255,.35)"></div>'
                                    f'<div style="position:absolute;left:0;width:{prog}%;top:60px;height:8px;border-radius:4px;background:{B}"></div>'
                                    f'<div style="position:absolute;left:-14px;top:46px;width:36px;height:36px;border-radius:50%;background:#fff;border:6px solid {B}"></div>'
                                    f'<div class="sh" style="position:absolute;left:-30px;top:100px;font:800 28px/1 J;color:#fff">ABHI</div>'
                                    f'<div style="position:absolute;right:-30px;top:14px;width:104px;height:104px;border-radius:30px;background:#fff;font:64px/104px sans-serif;text-align:center;box-shadow:0 10px 24px rgba(0,0,0,.3)">{icon}</div>'
                                    f'<div class="sh" style="position:absolute;right:-40px;top:128px;font:800 28px/1 J;color:#fff;white-space:nowrap">{lab}</div>'
                                    f'<div style="position:absolute;left:{min(prog, 88)}%;top:30px;margin-left:-34px;font:60px/1 sans-serif">🚶‍♀️</div></div>')
    if k == "hook":
        return hook_common("b") + (f'<div class="a c" style="top:1180px;padding:18px 30px;border-radius:24px;background:#0B1B33;border:3px solid {B};font:800 44px/1.3 J;color:#fff">'
                                   'Plan bana liya? Toh bolo <span style="color:#60A5FA">going to</span> 🗓️</div>')
    if k == "ex":
        return (f'<div class="a c sh" style="top:262px;font:800 32px/1 J;letter-spacing:3px;color:#fff">🗓️ PLAN: movie dekhne ja rahi hoon</div>'
                + line("🎬", "BAAD MEIN", 55)
                + f'<div class="a c" style="top:1160px;width:900px;padding:24px 30px;border-radius:28px;background:#fff;box-shadow:0 16px 40px rgba(0,0,0,.35)">'
                f'<div style="font:800 60px/1.2 J;color:#111">I am <span style="color:#2563EB">going to</span> <span style="border:4px solid #111;border-radius:12px;padding:0 10px">watch</span> a movie.</div>'
                f'<div style="margin-top:12px;font:600 32px/1 J;color:#6B7280">going to + <b style="color:#111">V1</b> (watch)</div></div>')
    return (f'<div class="a c sh" style="top:262px;font:800 32px/1 J;letter-spacing:3px;color:#fff">📌 YAAD RAKHIYE</div>'
            + line("🍽️", "PLAN", 100)
            + f'<div class="a c" style="top:1160px;padding:26px 40px;border-radius:28px;background:#0B1B33;border:3px solid {B};text-align:center">'
            f'<div style="font:400 74px/1 A;color:#fff">AM / IS / ARE + <span style="color:{B}">GOING TO</span> + V1</div>'
            f'<div style="margin-top:14px;font:600 34px/1.2 J;color:#CBD5E1">jo plan already bana hai, uske liye</div></div>')


def blocks(k):
    O = "#FB923C"
    blk = lambda txt, bg, lab, fg="#111": (f'<div style="display:flex;flex-direction:column;align-items:center;gap:10px"><span style="padding:16px 22px;border-radius:16px;background:{bg};color:{fg};font:800 50px/1 J;'
                                           f'box-shadow:0 8px 0 rgba(0,0,0,.25)">{txt}</span><span class="sh" style="font:800 24px/1 J;letter-spacing:2px;color:#fff">{lab}</span></div>')
    row = lambda *b: f'<div class="a c" style="top:1180px;display:flex;gap:14px;align-items:flex-start">{"".join(b)}</div>'
    if k == "hook":
        return hook_common("c") + row(blk("I am", "#fff", "SUBJECT"), blk("going to", O, "GOING TO"), blk("?", "rgba(255,255,255,.25)", "V1", "#fff"))
    if k == "ex":
        return (f'<div class="a c sh" style="top:262px;font:800 30px/1 J;letter-spacing:3px;color:#fff">🎬 EXAMPLE 3</div>'
                f'<div class="a c sh" style="top:310px;font:700 76px/1.1 K;color:#fff">"Main movie dekhne ja rahi hoon"</div>'
                + row(blk("I am", "#fff", "SUBJECT"), blk("going to", O, "GOING TO"), blk("watch", "#86EFAC", "V1"), blk("a movie", "#E5E7EB", "OBJECT")))
    return (f'<div class="a c sh" style="top:262px;font:800 32px/1 J;letter-spacing:3px;color:#fff">📌 FORMULA</div>'
            f'<div class="a c" style="top:310px;display:flex;gap:14px;align-items:flex-start">' + blk("I am", "#fff", "SUBJECT") + blk("going to", O, "GOING TO") + blk("V1", "#86EFAC", "FIRST FORM") + '</div>'
            f'<div class="a c" style="top:1180px;width:880px;padding:20px 28px;border-radius:24px;background:#fff;font:800 44px/1.45 J;color:#111;text-align:left">'
            f'<span style="color:{O}">going to</span> + <span style="background:#86EFAC;padding:0 8px;border-radius:8px">eat</span> ✓<br>'
            f'<span style="color:{O}">going to</span> + <span style="background:#86EFAC;padding:0 8px;border-radius:8px">meet</span> ✓<br>'
            f'<span style="color:{O}">going to</span> + <s style="color:#9CA3AF">eating</s> ✗</div>')


jobs, out = [], []
for name, fn in (("A", colour), ("B", timeline), ("C", blocks)):
    for k in ("hook", "ex", "rule"):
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
