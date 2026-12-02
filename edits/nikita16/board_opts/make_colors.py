"""Nikita 16: bold C accent-colour comparison (hook + meaning 1 in each colour)."""
import pathlib, subprocess, json, importlib.util, sys
H = pathlib.Path(__file__).resolve().parent
src = (H / "make_c.py").read_text()
src = src[:src.index("ROWS = [")]  # reuse styles + builders only
ns = {"__file__": str(H / "make_c.py")}; exec(src, ns)
COLS = [("YELLOW", "#FFD43B"), ("CORAL", "#FF7A59"), ("SKY BLUE", "#5BC0FF"), ("PINK", "#FF6FA8"), ("MINT", "#4BE3A4"), ("ORANGE", "#FFA62B")]
jobs, out = [], []
for row, (bg, body) in enumerate([("zhook", ns["hook"](False)), ("zm1", ns["meaning"](*ns["M"][0]))]):
    for name, c in COLS:
        css = ns["FONTS"].replace("#FFD43B", c)
        lab = f'<div class="a c" style="top:1700px;padding:12px 30px;border-radius:30px;background:#111;font:800 44px/1 J;color:{c}">{name}</div>'
        f = H / f"_col_{row}_{name[:3]}.html"
        f.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><img class="bg" src="bg/{bg}.jpg">{body.replace("#FFD43B", c)}{lab}</body></html>')
        o = H / f"col_{row}_{name[:3]}.png"; jobs.append([f.as_uri(), str(o)]); out.append(o)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});for(const [u,o] of %s){await p.goto(u);await p.waitForTimeout(300);await p.screenshot({path:o});}await b.close();})();" % json.dumps(jobs)
subprocess.run(["node", "-e", js], check=True)
args = []
for o in out: args += ["-i", str(o)]
fc = "".join(f"[{i}:v]scale=540:960[s{i}];" for i in range(len(out))) + "".join(f"[s{i}]" for i in range(len(out)))
fc += f"xstack=inputs={len(out)}:layout=" + "|".join(f"{(i % 6) * 540}_{(i // 6) * 960}" for i in range(len(out)))
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-q:v", "3", str(H / "board_colors.jpg")], check=True)
