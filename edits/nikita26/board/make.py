"""Nikita 26 "LEVEL: 1 word, 3 meanings" (re-shoot, 7 takes) style board. User: "i really need some refreshing editing,
new colors, something like wh question of nikitas video" -> the Nikita 6 WH Family mechanic (squircle tiles that flip
"?" -> meaning, word chip on a card, Baloo 2 + Quicksand) in NEW palettes. Her picture +a little brighter (gamma 1.08).
Meanings: stress level (amount / degree · कितना ज़्यादा), next level (अगला पड़ाव), personal level (आपका अपना नज़रिया).
Rows T1 / T2 / T3, columns = hook / meaning 1 / 2 / 3. She sits low (head ~730-1115): tiles + title above her head,
sentence card at chest (~1150).
T1 Sorbet   -- mint / lilac / peach tiles, plum ink, coral accent, cream card.
T2 Midnight -- deep navy tiles that flip to lemon / aqua / pink faces, white card with navy ink.
T3 Sunset   -- tangerine / rose / butter tiles, chocolate ink, the word chip colour follows the lit tile."""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
F = """@font-face{font-family:B;src:url(fonts/baloo.woff2) format("woff2");font-weight:400 800}
@font-face{font-family:Q;src:url(fonts/quicksand.woff2) format("woff2");font-weight:300 700}
@font-face{font-family:D;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}
@font-face{font-family:D;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.a{position:absolute}.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}"""
tag = lambda t: f'<div class="a" style="left:30px;top:30px;padding:8px 16px;border-radius:10px;background:rgba(0,0,0,.6);font:700 28px/1 Q;color:#fff">{t}</div>'
bg = lambda n: f'<img class="bg" src="bg/{"abcd"[n]}.jpg">'
M = [("📊", "STRESS LEVEL", "कितना ज़्यादा", "My stress <b>level</b> is very high these days."),
     ("🚀", "NEXT LEVEL", "अगला पड़ाव", "I think I'm ready for the next <b>level</b>."),
     ("🙋", "PERSONAL LEVEL", "अपना नज़रिया", "On a personal <b>level</b>, I agree with you.")]
PAL = {
    "T1": dict(tiles=["#BFF0D4", "#D9C8FF", "#FFD3B6"], back="#3B1F4A", ink="#3B1F4A", acc="#FF6B6B", card="#FFF8EE", title="#fff"),
    "T2": dict(tiles=["#FFE66D", "#7FE7E0", "#FF9EC7"], back="#1C2541", ink="#1C2541", acc="#FFE66D", card="#FFFFFF", title="#fff"),
    "T3": dict(tiles=["#FFB36B", "#FF8FA3", "#FFE49A"], back="#4A2A1C", ink="#4A2A1C", acc="#FF7A3D", card="#FFFBF2", title="#fff"),
}


def tile(p, i, state):
    """state: 'q' locked ?, 'on' current (flipped, big), 'done' flipped small."""
    ic, nm, hi, _ = M[i]
    if state == "q":
        return (f'<div style="width:230px;height:200px;border-radius:56px;background:{p["back"]};display:flex;align-items:center;justify-content:center;'
                f'box-shadow:0 12px 28px rgba(0,0,0,.3);font:800 110px/1 B;color:#fff;border:5px solid rgba(255,255,255,.55)">?</div>')
    big = state == "on"
    return (f'<div style="width:230px;height:200px;border-radius:56px;background:{p["tiles"][i]};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;'
            f'box-shadow:0 {16 if big else 10}px {36 if big else 22}px rgba(0,0,0,.32);transform:scale({1.12 if big else .94}) rotate({-3 if big else 0}deg);opacity:{1 if big else .85}">'
            f'<div style="font-size:64px;line-height:1">{ic}</div><div style="font:800 30px/1 D;color:{p["ink"]}">{hi}</div></div>')


def frame(name, n):
    p = PAL[name]
    states = ["q"] * 3 if n == 0 else [("on" if i == n - 1 else ("done" if i < n - 1 else "q")) for i in range(3)]
    row = f'<div class="a c" style="top:420px;display:flex;gap:26px">{"".join(tile(p, i, s) for i, s in enumerate(states))}</div>'
    if n == 0:
        title = (f'<div class="a c" style="top:262px;font:800 96px/1 B;color:#fff;text-shadow:0 6px 0 {p["back"]},0 10px 26px rgba(0,0,0,.35)">'
                 f'<span style="background:{p["acc"]};padding:0 26px;border-radius:30px;color:{p["ink"] if name == "T2" else "#fff"}">LEVEL</span></div>')
        card = (f'<div class="a c" style="top:1240px;padding:22px 34px;border-radius:32px;background:{p["card"]};box-shadow:0 16px 40px rgba(0,0,0,.3);'
                f'font:700 46px/1.25 Q;color:{p["ink"]}">1 word · <b style="font-family:B;color:{p["acc"]}">3 meanings</b> 🤯<br><span style="font:600 34px/1.3 D;opacity:.75">स्पेलिंग same, meaning अलग!</span></div>')
        return bg(0) + tag(name) + title + row + card
    ic, nm, hi, en = M[n - 1]
    col = p["tiles"][n - 1]
    title = (f'<div class="a c" style="top:262px;display:flex;gap:16px;align-items:center">'
             f'<span style="padding:8px 20px;border-radius:24px;background:{p["back"]};font:800 30px/1 B;color:#fff">{n}/3</span>'
             f'<span style="font:800 76px/1 B;color:#fff;text-shadow:0 5px 0 {p["back"]},0 10px 24px rgba(0,0,0,.35)">{nm}</span></div>')
    card = (f'<div class="a c" style="top:1230px;max-width:920px;padding:26px 34px;border-radius:32px;background:{p["card"]};box-shadow:0 16px 40px rgba(0,0,0,.3);'
            f'font:700 52px/1.3 Q;color:{p["ink"]};white-space:normal">{en.replace("<b>", f"<b style=font-family:B;font-weight:800;background:{col};padding:0_16px;border-radius:18px>".replace("_", " "))}'
            f'<div style="margin-top:10px;font:600 36px/1.2 D;opacity:.8">= {hi}</div></div>')
    return bg(n) + tag(name) + title + row + card


FR = [(f"{k.lower()}{n}", frame(k, n)) for k in ("T1", "T2", "T3") for n in range(4)]
for n, body in FR:
    (H / f"_{n}.html").write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{F}</style></head><body>{body}</body></html>")
names = [n for n, _ in FR]
(H / "_shot.js").write_text("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const n of %s){await p.goto('file://%s/_'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:'%s/'+n+'.png'});}
await b.close();})();""" % (names, H, H))
subprocess.run(["node", str(H / "_shot.js")], check=True)
ins = sum([["-i", str(H / f"{n}.png")] for n in names], [])
lay = "|".join(f"{(i % 4) * 540}_{(i // 4) * 960}" for i in range(12))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", "".join(f"[{i}]scale=540:960[s{i}];" for i in range(12)) + "".join(f"[s{i}]" for i in range(12)) + f"xstack=inputs=12:layout={lay}[o]",
                "-map", "[o]", "-q:v", "2", str(H / "board.jpg")], check=True)
print("ok")
