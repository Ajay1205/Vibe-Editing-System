"""Manisha 13 cover: her frame @ 8.05 s (smiling), moved down 220 px like the video; the 6 photos as a collage on top
with the topic; question card + Comment karo below her face. All text inside the 4:5 grid crop (y 285-1635)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
BER, CRE, INK = "#B3123F", "#FFF6E9", "#1A1014"
tiles = [("1.jpg", "50% 65%"), ("5.jpg", "50% 60%"), ("3.jpg", "50% 50%"), ("4.jpg", "80% 60%"), ("2.jpg", "50% 60%"), ("6.jpg", "50% 30%")]
grid = "".join(f'<div style="background:url(img/{f}) {p}/cover"></div>' for f, p in tiles)
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}}@font-face{{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}}
@font-face{{font-family:A;src:url(fonts/anton.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J;color:#fff}}
.bg{{position:absolute;inset:0;width:100%;height:100%}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.grid{{left:0;right:0;top:0;height:830px;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(2,1fr);gap:6px;background:{CRE};border-bottom:8px solid {CRE};box-shadow:0 14px 40px rgba(0,0,0,.4)}}
.shade{{left:0;right:0;top:0;height:830px;background:linear-gradient(rgba(26,16,20,.15),rgba(26,16,20,.62) 45%,rgba(26,16,20,.62) 70%,rgba(26,16,20,.1))}}
.st{{-webkit-text-stroke:10px {INK};paint-order:stroke fill;text-shadow:0 6px 24px rgba(0,0,0,.5)}}
.card{{left:60px;right:60px;top:1250px;padding:26px 28px 30px;border-radius:32px;background:{CRE};color:{INK};text-align:center;box-shadow:0 18px 44px rgba(0,0,0,.4)}}
.q{{font:800 50px/1.2 J;text-wrap:balance}}.q b{{color:{BER}}}
.chips{{display:flex;gap:12px;justify-content:center;margin-top:18px}}.chips div{{padding:11px 18px;border-radius:14px;background:#F6DCE3;font:800 30px/1 J;color:{BER}}}.chips .m{{background:{INK};color:#fff}}
.cta{{top:1530px;padding:20px 46px;border-radius:46px;background:#E1306C;font:800 50px/1 J;box-shadow:0 14px 34px rgba(0,0,0,.4)}}
</style></head><body><img class="bg" src="bg.png">
<div class="a grid">{grid}</div><div class="a shade"></div>
<div class="a c st" style="top:330px;font:400 150px/1 A">“FULL” KO</div>
<div class="a c st" style="top:485px;font:400 132px/1 A"><span style="display:inline-block;line-height:1;background:{BER};padding:10px 24px 2px;border-radius:16px;-webkit-text-stroke:0">6 TARAH</span> BOLO 🔥</div>
<div class="a card"><div class="q">Aap <b>“full”</b> ki jagah kya bologe? 🤔</div>
<div class="chips"><div>filled to the brim</div><div>fully packed</div><div class="m">+4 more 👀</div></div></div>
<div class="a c cta">Comment karo 👇</div>
</body></html>"""
(H / "index.html").write_text(html)
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await p.goto(%s);await p.waitForTimeout(500);await p.screenshot({path:%s});await b.close();})();""" % (json.dumps((H / "index.html").as_uri()), json.dumps(str(H / "manisha13_cover_4k.png")))
subprocess.run(["node", "-e", js], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "manisha13_cover_4k.png"), "-vf", "scale=1080:1920:flags=lanczos", "-q:v", "2", str(H / "manisha13_cover_1080.jpg")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "manisha13_cover_1080.jpg"), "-vf", "drawbox=y=285:h=1350:w=iw:x=0:color=red@0.9:t=4,scale=540:960", str(H / "snaps_grid.jpg")], check=True)
