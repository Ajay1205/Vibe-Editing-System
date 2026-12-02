"""Nikita 16 cover (bg.png = take 5 @ 9.10 s (smiling, user asked), crop 1.35 top 0.10, + the video lift gamma 1.14 sat 1.03 + subtle beauty pass): topic (LEVEL, 3 meanings) + question + comment CTA, all inside the 4:5 grid crop (y 285-1635)."""
import pathlib, subprocess, json
H = pathlib.Path(__file__).resolve().parent
ACC = "#5BC0FF"
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}}@font-face{{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}}
@font-face{{font-family:A;src:url(fonts/anton.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J;color:#fff}}
.bg{{position:absolute;inset:0;width:100%;height:100%}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 6px rgba(0,0,0,.6),0 12px 36px rgba(0,0,0,.55)}}
.top{{position:absolute;inset:0 0 auto 0;height:900px;background:linear-gradient(rgba(11,18,32,.55),rgba(11,18,32,0))}}
.chip{{top:300px;padding:12px 26px;border-radius:30px;background:#0B1220;font:800 32px/1 J;letter-spacing:4px}}.chip b{{color:{ACC}}}
.lv{{top:360px;font:400 250px/1 A;letter-spacing:4px}}.lv b{{font-weight:400;display:inline-block;background:{ACC};color:#0B1220;padding:10px 34px 0;border-radius:22px;text-shadow:none;transform:rotate(-3deg);box-shadow:0 16px 40px rgba(0,0,0,.4)}}
.sub{{top:650px;font:400 96px/1 A;letter-spacing:2px}}.sub span{{color:{ACC}}}
.card{{left:70px;right:70px;top:1235px;padding:30px 30px 34px;border-radius:36px;background:#fff;color:#0B1220;text-align:center;box-shadow:0 20px 50px rgba(0,0,0,.45)}}
.q{{font:800 50px/1.2 J;text-wrap:balance}}.q b{{color:#1F7FD1}}
.chips{{display:flex;gap:14px;justify-content:center;margin-top:22px}}.chips div{{padding:12px 20px;border-radius:16px;background:#EAF6FF;font:800 34px/1 J}}.chips div b{{color:#1F7FD1}}
.chips .m{{background:#0B1220;color:#fff}}
.cta{{top:1545px;padding:20px 44px;border-radius:46px;background:#E1306C;font:800 50px/1 J;box-shadow:0 14px 34px rgba(0,0,0,.4)}}
</style></head><body><img class="bg" src="bg.png"><div class="top"></div>
<div class="a chip c">📚 WORD SERIES · <b>PART 1</b></div>
<div class="a lv c sh"><b>LEVEL</b></div>
<div class="a sub c sh">1 WORD = <span>3 MEANINGS</span> 🤯</div>
<div class="a card"><div class="q">Kya aap jaante ho <b>"LEVEL"</b> ke 3 meanings? 🤔</div>
<div class="chips"><div>STRESS <b>level</b></div><div>NEXT <b>level</b></div><div class="m">??? level</div></div></div>
<div class="a cta c">Comment karo 👇</div>
</body></html>"""
(H / "index.html").write_text(html)
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
await p.goto(%s);await p.waitForTimeout(400);await p.screenshot({path:%s});await b.close();})();""" % (json.dumps((H / "index.html").as_uri()), json.dumps(str(H / "nikita16_cover_4k.png")))
subprocess.run(["node", "-e", js], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "nikita16_cover_4k.png"), "-vf", "scale=1080:1920:flags=lanczos", "-q:v", "2", str(H / "nikita16_cover_1080.jpg")], check=True)
# 4:5 grid check image
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "nikita16_cover_1080.jpg"), "-vf", "drawbox=y=285:h=1350:w=iw:x=0:color=red@0.9:t=4,scale=540:960", str(H / "snaps_grid.jpg")], check=True)
