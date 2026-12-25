"""Nikita 23 practice PDF ("Comment PDF" lead magnet): Push vs Pull rule, 3 exercises, bonus phrases, answer key.
A4, same look as the reel (Anton words in tilted boxes, push coral / pull blue). Output: push_pull_practice.pdf"""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
FONTS = H.parent / "fonts"
PU, PL, INK, YE, GR = "#FF5A36", "#2F6BFF", "#111111", "#FFD43B", "#6B7280"

A = [("दरवाज़े को अपनी तरफ़ खींचो 🚪", "Pull"), ("खराब गाड़ी को धक्का दो 🚗", "Push"), ("Lift का button दबाओ 🛗", "Push"),
     ("Drawer खोलो 🗄️", "Pull"), ("रस्सी खींचो 🪢", "Pull"), ("झूले को धक्का दो 🎠", "Push"),
     ("कुर्सी अपनी तरफ़ खींचो 🪑", "Pull"), ("Shopping trolley आगे ले जाओ 🛒", "Push"), ("कुएँ से बाल्टी ऊपर खींचो 🪣", "Pull"),
     ("Door bell दबाओ 🔔", "Push")]
B = [("___ the button to call the lift.", "Push"), ("The sign says ___, so the door opens towards you.", "Pull"),
     ("Our car broke down, so we ___ed it to the side.", "push"), ("___ the plug out of the socket before cleaning.", "Pull"),
     ("Please ___ the trolley to the billing counter.", "push"), ("She ___ed the curtains to close them.", "pull"),
     ("Don't ___ people in the queue!", "push"), ("The dentist ___ed out my tooth.", "pull"),
     ("___ up a chair and sit with us.", "Pull"), ("The kids ___ the swing higher and higher.", "push")]
C = [("PULL OVER", "गाड़ी साइड में रोकना", "The police asked him to pull over."),
     ("PUSH BACK", "आगे के लिए टालना", "Let's push back the meeting to Monday."),
     ("PULL OUT", "बाहर निकालना / पीछे हटना", "She pulled out a pen from her bag."),
     ("PUSH-UPS", "दंड (exercise) 💪", "I do 20 push-ups every morning.")]

CSS = f"""@font-face{{font-family:A;src:url({FONTS}/anton-latin-400-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url({FONTS}/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url({FONTS}/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url({FONTS}/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url({FONTS}/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:J;color:{INK};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.pg{{width:210mm;height:297mm;padding:16mm 16mm 12mm;position:relative;page-break-after:always;background:#FFFBF3;overflow:hidden}}
.pg:last-child{{page-break-after:auto}}
.an{{font-family:A;text-transform:uppercase;letter-spacing:1px}}
.box{{display:inline-block;padding:0 14px 3px;border-radius:10px;color:#fff;transform:rotate(-3deg)}}
h1{{font:400 46pt/1 A;text-transform:uppercase}} h2{{font:400 22pt/1.1 A;text-transform:uppercase;margin:0 0 4mm}}
.sub{{font:600 12pt/1.4 J;color:{GR};margin-top:3mm}}
.rule{{display:flex;gap:6mm;margin:8mm 0 6mm}}
.rc{{flex:1;border-radius:6mm;padding:6mm;color:#fff}}
.rc .w{{font:400 34pt/1 A}} .rc .m{{font:800 13pt/1.4 J;margin-top:2mm}} .rc .e{{font:600 11pt/1.5 J;margin-top:3mm;opacity:.95}}
.q{{display:flex;align-items:center;gap:4mm;padding:2.6mm 0;border-bottom:1px dashed #D6D0C4;font:600 12.5pt/1.3 J}}
.n{{flex:none;width:8mm;height:8mm;border-radius:4mm;background:{INK};color:#fff;font:800 10pt/8mm J;text-align:center}}
.opt{{margin-left:auto;display:flex;gap:2mm;flex:none}} .opt span{{border:2px solid #CFC8BA;border-radius:5mm;padding:1mm 4mm;font:800 10pt/1 J;color:{GR}}}
.bl{{display:inline-block;width:26mm;border-bottom:2px solid {INK};margin:0 1mm}}
.ph{{display:flex;gap:4mm;align-items:flex-start;padding:3mm 0;border-bottom:1px dashed #D6D0C4}}
.ph .k{{flex:none;width:34mm;font:400 15pt/1.1 A}} .ph .hi{{font:800 11.5pt/1.3 J}} .ph .ex{{font:600 11pt/1.4 J;color:{GR};font-style:italic}}
.line{{height:11mm;border-bottom:2px solid #D6D0C4}}
.tip{{margin-top:6mm;padding:4mm 5mm;border-radius:4mm;background:{YE};font:800 12pt/1.45 J}}
.foot{{position:absolute;left:16mm;right:16mm;bottom:9mm;display:flex;justify-content:space-between;font:600 9pt/1 J;color:{GR}}}
.ans{{columns:2;column-gap:8mm;font:600 12pt/1.9 J}}
"""


def foot(n):
    return f'<div class="foot"><span>Push vs Pull · Practice sheet</span><span>{n} / 4</span></div>'


p1 = (f'<div class="pg"><h1><span class="box" style="background:{PU}">PUSH</span> vs <span class="box" style="background:{PL}">PULL</span></h1>'
      '<div class="sub">इस sheet को solve कीजिए, और फिर कभी doubt नहीं होगा 💯 · Answers last page पर हैं।</div>'
      f'<div class="rule"><div class="rc" style="background:{PU}"><div class="w">PUSH ➜</div><div class="m">अपने से दूर करना<br>away from you</div>'
      '<div class="e">force लगाकर किसी चीज़ को अपने आप से दूर करना।<br>🚪 Push the door · 🛒 Push the trolley · 📦 Push the box</div></div>'
      f'<div class="rc" style="background:{PL}"><div class="w">⬅ PULL</div><div class="m">अपनी तरफ़ खींचना<br>towards you</div>'
      '<div class="e">किसी चीज़ को अपनी तरफ़ खींचना या लाना।<br>🪢 Pull the rope · 🗄️ Pull the drawer · 🪑 Pull the chair</div></div></div>'
      '<div class="tip">📌 Trick: चीज़ आपसे दूर जा रही है = PUSH. चीज़ आपकी तरफ़ आ रही है = PULL.</div>'
      '<h2 style="margin-top:8mm">Exercise 1 · Push या Pull? ✍️</h2><div style="font:600 11pt/1.4 J;color:' + GR + ';margin-bottom:2mm">सही option पर tick कीजिए।</div>'
      + "".join(f'<div class="q"><span class="n">{i + 1}</span>{h}<span class="opt"><span>PUSH</span><span>PULL</span></span></div>' for i, (h, _) in enumerate(A[:5]))
      + foot(1) + '</div>')
p2 = ('<div class="pg"><h2>Exercise 1 · continued</h2>'
      + "".join(f'<div class="q"><span class="n">{i + 6}</span>{h}<span class="opt"><span>PUSH</span><span>PULL</span></span></div>' for i, (h, _) in enumerate(A[5:]))
      + '<h2 style="margin-top:9mm">Exercise 2 · Fill in the blank 📝</h2><div style="font:600 11pt/1.4 J;color:' + GR + ';margin-bottom:2mm">push / pull (या pushed / pulled) लिखिए।</div>'
      + "".join(f'<div class="q"><span class="n">{i + 1}</span>' + s.replace("___", '<span class="bl"></span>') + '</div>' for i, (s, _) in enumerate(B))
      + foot(2) + '</div>')
p3 = ('<div class="pg"><h2>Bonus · Push / Pull वाले phrases 🎁</h2>'
      + "".join(f'<div class="ph"><span class="k" style="color:{PU if k.startswith("PUSH") else PL}">{k}</span><div><div class="hi">{hi}</div><div class="ex">{ex}</div></div></div>' for k, hi, ex in C)
      + '<h2 style="margin-top:10mm">Exercise 3 · अपने sentences बनाइए ✍️</h2>'
      '<div style="font:600 11pt/1.4 J;color:' + GR + ';margin-bottom:2mm">PUSH से 3 और PULL से 3 sentences लिखिए — अपनी daily life से।</div>'
      + "".join(f'<div class="line" style="font:400 13pt/11mm A;color:{PU if i < 3 else PL}">{"PUSH" if i < 3 else "PULL"} ·</div>' for i in range(6))
      + '<div class="tip">💬 अपना सबसे अच्छा sentence reel के comments में लिखिए — हम check करेंगे!</div>' + foot(3) + '</div>')
p4 = ('<div class="pg"><h2>Answer key ✅</h2><h2 style="font-size:15pt;color:' + GR + '">Exercise 1</h2><div class="ans">'
      + "".join(f'<div>{i + 1}. <b style="color:{PU if a == "Push" else PL}">{a.upper()}</b></div>' for i, (_, a) in enumerate(A))
      + '</div><h2 style="font-size:15pt;color:' + GR + ';margin-top:6mm">Exercise 2</h2><div style="font:600 12pt/1.9 J">'
      + "".join(f'<div>{i + 1}. ' + s.replace("___", f'<b style="color:{PU if a.lower().startswith("push") else PL}">{a}</b>') + '</div>' for i, (s, a) in enumerate(B))
      + '</div><div class="tip" style="margin-top:8mm">🔔 रोज़ एक English trick के लिए Follow कीजिए · Next quiz जल्दी आ रहा है!</div>' + foot(4) + '</div>')

(H / "sheet.html").write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{p1}{p2}{p3}{p4}</body></html>')
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
      f"await p.goto('file://{H}/sheet.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);"
      f"await p.pdf({{path:'{H}/push_pull_practice.pdf',format:'A4',printBackground:true}});"
      "for(let i=0;i<4;i++){} await b.close();})();")
subprocess.run(["node", "-e", js], check=True)
print(H / "push_pull_practice.pdf")
