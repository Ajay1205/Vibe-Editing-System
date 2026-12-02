"""Title kept neutral: no highlight on any option, the answer is never hinted (quiz rule).
Nikita 15 cover (A / An / The quiz): frame take @ 3.95 s (smiling), raw framing, no grade. Her face fills y 360-920,
so the topic + question sit on a dark quiz panel LOW (y 1000-1635, over her hand and checked shirt, never her face) and
a small QUIZ sticker sits on the wall right of her head. All text inside the 4:5 grid crop (y 285-1635)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
Y = "#FFD43B"
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}}@font-face{{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}}
@font-face{{font-family:A;src:url(fonts/anton.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J;color:#fff}}
.bg{{position:absolute;inset:0;width:100%;height:100%}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.stk{{left:770px;top:330px;padding:16px 24px;border-radius:22px;background:{Y};color:#111;font:800 44px/1 J;transform:rotate(8deg);box-shadow:0 12px 30px rgba(0,0,0,.3)}}
.stk small{{display:block;font:800 24px/1.2 J;margin-top:6px;letter-spacing:1px}}
.panel{{left:44px;right:44px;top:1000px;height:635px;border-radius:40px;background:rgba(11,14,24,.9);box-shadow:0 20px 50px rgba(0,0,0,.45)}}
.ttl{{top:1030px;font:400 118px/1 A;letter-spacing:1px}}.ttl b{{font-weight:400;display:inline-block;background:{Y};color:#111;padding:4px 18px 0;border-radius:14px;transform:rotate(-3deg);margin-left:10px}}
.q{{left:80px;right:80px;top:1182px;text-align:center;font:800 46px/1.3 J;text-wrap:balance}}
.blank{{display:inline-block;min-width:150px;border-bottom:7px dashed {Y};color:{Y};margin:0 6px}}
.opts{{top:1350px;display:flex;gap:22px}}.opts div{{display:flex;align-items:center;gap:14px;padding:16px 30px 16px 16px;border-radius:24px;background:#fff;color:#111;font:400 62px/1 A}}
.opts span{{width:56px;height:56px;border-radius:16px;background:#111;color:{Y};display:flex;align-items:center;justify-content:center;font:800 32px/1 J}}
.cta{{top:1500px;padding:22px 46px;border-radius:46px;background:#E1306C;font:800 50px/1 J}}
</style></head><body><img class="bg" src="bg.png">
<div class="a stk">🧠 QUIZ<small>sirf 1 sahi</small></div>
<div class="a panel"></div>
<div class="a ttl c">A, AN ya THE<b>?</b> 🤔</div>
<div class="a q">I saw <span class="blank">?</span> sun shining brightly in the sky.</div>
<div class="a opts c"><div><span>1</span>A</div><div><span>2</span>AN</div><div><span>3</span>THE</div></div>
<div class="a cta c">Comment karo 👇</div>
</body></html>"""
(H / "index.html").write_text(html)
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await p.goto(%s);await p.waitForTimeout(400);await p.screenshot({path:%s});await b.close();})();""" % (json.dumps((H / "index.html").as_uri()), json.dumps(str(H / "nikita15_cover_4k.png")))
subprocess.run(["node", "-e", js], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "nikita15_cover_4k.png"), "-vf", "scale=1080:1920:flags=lanczos", "-q:v", "2", str(H / "nikita15_cover_1080.jpg")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "nikita15_cover_1080.jpg"), "-vf", "drawbox=y=285:h=1350:w=iw:x=0:color=red@0.9:t=4,scale=540:960", str(H / "snaps_grid.jpg")], check=True)
