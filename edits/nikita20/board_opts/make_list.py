"""Nikita 20 board v2: the whole list stays on screen (user: all rights and wrongs on screen, over her face and body is
fine, inside the Instagram safe area). Frame 1 shows all 7 wrong lines ("Kya galat hai?"); each gets fixed as she says it.
Three looks: A red pen (typewriter + red marks), B autocorrect (squiggle -> green tick), C diff (− / + lines).
Frames: hook (nothing fixed), middle (4 fixed), end (7 fixed + quiz row)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
F = """@font-face{font-family:K;src:url(fonts/caveat700.woff2)}@font-face{font-family:T;src:url(fonts/courier700.woff2)}
@font-face{font-family:I;src:url(fonts/inter500.woff2);font-weight:500}@font-face{font-family:I;src:url(fonts/inter800.woff2);font-weight:800}
@font-face{font-family:M;src:url(fonts/jbm500.woff2);font-weight:500}@font-face{font-family:M;src:url(fonts/jbm700.woff2);font-weight:700}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:I}
.bg{position:absolute;inset:0;width:100%;height:100%}.a{position:absolute}
.sh{text-shadow:0 3px 10px rgba(0,0,0,.7),0 1px 3px rgba(0,0,0,.8)}"""
RED, GRN = "#FF4D5E", "#4ADE80"
P = [("I didn't <x>went</x>.", "I didn't <y>go</y>."), ("She <x>don't</x> know.", "She <y>doesn't</y> know."),
     ("I <x>am having</x> two brothers.", "I <y>have</y> two brothers."), ("He is <x>more</x> taller.", "He is taller."),
     ("Discuss <x>about</x> it.", "Discuss it."), ("Return <x>back</x>.", "Return."), ("One of my <x>friend</x>.", "One of my <y>friends</y>.")]
QUIZ = "Return back the book."
PANEL = "left:110px;right:110px;top:250px;max-height:1350px;border-radius:28px"


def plain(s): return s.replace("<x>", "").replace("</x>", "").replace("<y>", "").replace("</y>", "")


def pen(k, n):
    rows = []
    for i, (w, r) in enumerate(P):
        num = f'<span style="flex:0 0 52px;font:700 34px/1 T;color:rgba(255,255,255,.55)">{i + 1:02d}</span>'
        if i < n:
            ww = w.replace("<x>", f'<span style="text-decoration:line-through;text-decoration-color:{RED};text-decoration-thickness:5px">').replace("</x>", "</span>")
            rr = r.replace("<y>", f'<span style="color:{GRN}">').replace("</y>", "</span>")
            rows.append(f'<div style="display:flex;align-items:flex-start;padding:12px 0;border-bottom:2px dashed rgba(255,255,255,.18)">{num}<div>'
                        f'<div style="font:700 32px/1.2 T;color:rgba(255,255,255,.6)">{ww} <span style="font:700 40px/1 K;color:{RED}">✗</span></div>'
                        f'<div style="font:700 48px/1.2 T;color:#fff">{rr} <span style="font:700 46px/1 K;color:{GRN}">✓</span></div></div></div>')
        else:
            ww = w.replace("<x>", "").replace("</x>", "")
            rows.append(f'<div style="display:flex;align-items:center;padding:22px 0;border-bottom:2px dashed rgba(255,255,255,.18)">{num}<div style="font:700 46px/1.2 T;color:#fff">{ww}</div></div>')
    quiz = (f'<div style="margin-top:14px;padding:14px 18px;border:3px solid {RED};border-radius:14px;font:700 40px/1.2 T;color:#fff">🧠 {QUIZ} '
            f'<span style="font:700 46px/1 K;color:{RED}">kya galat? comment karo</span></div>') if k == "end" else ""
    head = (f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><span style="font:700 40px/1 K;color:#fff">Wrong English ✗ → Right ✓</span>'
            f'<span style="padding:4px 12px;border:3px solid {RED};color:{RED};font:700 26px/1 T;transform:rotate(5deg)">FIXED {n}/7</span></div>')
    return f'<div class="a" style="{PANEL};padding:26px 30px;background:rgba(20,16,12,.55)">{head}{"".join(rows)}{quiz}</div>'


def auto(k, n):
    rows = []
    for i, (w, r) in enumerate(P):
        if i < n:
            rows.append(f'<div style="display:flex;align-items:center;gap:16px;padding:12px 0">'
                        f'<span style="flex:0 0 46px;height:46px;border-radius:50%;background:#16A34A;color:#fff;font:800 30px/46px I;text-align:center">✓</span><div>'
                        f'<div style="font:500 28px/1.2 I;color:rgba(255,255,255,.55);text-decoration:line-through">{plain(w)}</div>'
                        f'<div style="font:800 48px/1.15 I;color:#fff">{r.replace("<y>", "<span style=color:#7DD3FC>").replace("</y>", "</span>")}</div></div></div>')
        else:
            ww = w.replace("<x>", f'<span style="text-decoration:underline wavy {RED};text-decoration-thickness:4px;text-underline-offset:10px">').replace("</x>", "</span>")
            rows.append(f'<div style="display:flex;align-items:center;gap:16px;padding:20px 0">'
                        f'<span style="flex:0 0 46px;height:46px;border-radius:50%;border:4px solid {RED};color:{RED};font:800 30px/38px I;text-align:center">!</span>'
                        f'<div style="font:800 46px/1.15 I;color:#fff">{ww}</div></div>')
    head = (f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><span style="font:800 34px/1 I;color:#fff">Grammar check</span>'
            f'<span style="padding:8px 16px;border-radius:30px;background:{"#16A34A" if n == 7 else "rgba(255,255,255,.15)"};color:#fff;font:800 26px/1 I">✍️ Fixed {n}/7</span></div>')
    quiz = (f'<div style="margin-top:12px;padding:16px 18px;border-radius:18px;background:#fff;font:800 38px/1.2 I;color:#111">🧠 {QUIZ}'
            f'<div style="margin-top:8px;font:800 28px/1 I;color:#E1306C">Fix karke comment karo 👇</div></div>') if k == "end" else ""
    return f'<div class="a" style="{PANEL};padding:26px 30px;background:rgba(10,12,20,.55)">{head}{"".join(rows)}{quiz}</div>'


def diff(k, n):
    hl = lambda s, c: s.replace("<x>", f'<span style="background:{c};border-radius:6px;padding:0 4px">').replace("</x>", "</span>").replace("<y>", f'<span style="background:{c};border-radius:6px;padding:0 4px">').replace("</y>", "</span>")
    rows = []
    for i, (w, r) in enumerate(P):
        if i < n:
            rows.append(f'<div style="margin:6px 0;border-radius:10px;overflow:hidden">'
                        f'<div style="padding:6px 14px;background:rgba(248,113,113,.28);font:700 32px/1.25 M;color:#FECACA">− {hl(w, "rgba(248,113,113,.55)")}</div>'
                        f'<div style="padding:6px 14px;background:rgba(74,222,128,.25);font:700 40px/1.25 M;color:#DCFCE7">+ {hl(r, "rgba(74,222,128,.5)")}</div></div>')
        else:
            rows.append(f'<div style="margin:6px 0;padding:14px 14px;border-radius:10px;background:rgba(248,113,113,.22);font:700 40px/1.25 M;color:#FECACA">− {plain(w)}</div>')
    quiz = (f'<div style="margin-top:12px;border-radius:10px;overflow:hidden"><div style="padding:8px 14px;background:rgba(248,113,113,.28);font:700 36px/1.25 M;color:#FECACA">− {QUIZ}</div>'
            f'<div style="padding:8px 14px;background:rgba(74,222,128,.22);font:700 36px/1.25 M;color:#DCFCE7">+ _ _ _ <span style="color:#F9A8D4">// comment karo</span></div></div>') if k == "end" else ""
    head = (f'<div style="display:flex;justify-content:space-between;margin-bottom:10px;font:700 28px/1 M;color:#94A3B8">'
            f'<span>wrong_vs_right.txt</span><span style="color:{GRN}">{n}/7 fixed</span></div>')
    return f'<div class="a" style="{PANEL};padding:24px 26px;background:rgba(13,17,23,.62)">{head}{"".join(rows)}{quiz}</div>'


FR = (("hook", "wrong", 0), ("mid", "right", 4), ("end", "quiz", 7))
jobs, out = [], []
for name, fn in (("A", pen), ("B", auto), ("C", diff)):
    for k, bg, n in FR:
        f = H / f"_L{name}_{k}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body><img class="bg" src="bg/{bg}.jpg">{fn(k, n)}</body></html>')
        o = H / f"L{name}_{k}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(500);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=480:853[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 3) * 480}_{(i // 3) * 853}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board_list.jpg")], check=True)
