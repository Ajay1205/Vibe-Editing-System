"""Nikita 23 practice PDF ("Comment PDF" lead magnet), v2 (user: "add nice animations, and branding" -> chose "only the PDF,
more designed" + @speaksure.in). 6 A4 pages: cover with a hero illustration, rule page (illustrated PUSH / PULL cards, door
signs, trick), exercise 1 (10 Hindi situations with icons, tick PUSH / PULL), exercise 2 (10 fill in the blanks), bonus
phrases + own sentences, answer key + follow CTA. Brand band + footer + faint watermark on every page.
Same look as the reel: Anton words in tilted boxes, push coral / pull blue. Output: push_pull_practice.pdf"""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
FONTS = H.parent / "fonts"
PU, PL, INK, YE, GR, CR = "#FF5A36", "#2F6BFF", "#111111", "#FFD43B", "#6B7280", "#FFFBF3"
HANDLE = "@speaksure.in"

A = [("दरवाज़े को अपनी तरफ़ खींचो", "🚪", "Pull"), ("खराब गाड़ी को धक्का दो", "🚗", "Push"), ("Lift का button दबाओ", "🛗", "Push"),
     ("Drawer खोलो", "🗄️", "Pull"), ("रस्सी खींचो", "🪢", "Pull"), ("झूले को धक्का दो", "🎠", "Push"),
     ("कुर्सी अपनी तरफ़ खींचो", "🪑", "Pull"), ("Shopping trolley आगे ले जाओ", "🛒", "Push"), ("कुएँ से बाल्टी ऊपर खींचो", "🪣", "Pull"),
     ("Door bell दबाओ", "🔔", "Push")]
B = [("___ the button to call the lift.", "Push"), ("The sign says ___, so the door opens towards you.", "Pull"),
     ("Our car broke down, so we ___ed it to the side.", "push"), ("___ the plug out of the socket before cleaning.", "Pull"),
     ("Please ___ the trolley to the billing counter.", "push"), ("She ___ed the curtains to close them.", "pull"),
     ("Don't ___ people in the queue!", "push"), ("The dentist ___ed out my tooth.", "pull"),
     ("___ up a chair and sit with us.", "Pull"), ("The kids ___ the swing higher and higher.", "push")]
C = [("PULL OVER", "🚓", "गाड़ी साइड में रोकना", "The police asked him to pull over."),
     ("PUSH BACK", "📅", "आगे के लिए टालना", "Let's push back the meeting to Monday."),
     ("PULL OUT", "🖊️", "बाहर निकालना", "She pulled out a pen from her bag."),
     ("PUSH-UPS", "💪", "दंड (exercise)", "I do 20 push-ups every morning.")]

CSS = f"""@font-face{{font-family:A;src:url({FONTS}/anton-latin-400-normal.woff2)}}
@font-face{{font-family:A;src:url({FONTS}/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:800;src:url({FONTS}/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url({FONTS}/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url({FONTS}/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url({FONTS}/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:J;color:{INK};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.pg{{width:210mm;height:297mm;padding:30mm 16mm 18mm;position:relative;page-break-after:always;background:{CR};overflow:hidden}}
.pg:last-child{{page-break-after:auto}}
.wm{{position:absolute;left:-20mm;top:120mm;width:260mm;transform:rotate(-24deg);font:400 54pt/1 A;color:{INK};opacity:.035;text-align:center;letter-spacing:4px;white-space:nowrap}}
.band{{position:absolute;left:0;right:0;top:0;height:20mm;background:{INK};display:flex;align-items:center;justify-content:space-between;padding:0 16mm;color:#fff}}
.band .t{{font:400 13pt/1 A;letter-spacing:1.5px;text-transform:uppercase;color:#fff}}
.brand{{display:flex;align-items:center;gap:2.4mm;font:800 14pt/1 J;color:#fff}} .brand b{{color:{YE}}}
.logo{{width:9mm;height:9mm}}
.strip{{position:absolute;left:0;right:0;top:20mm;height:1.6mm;background:linear-gradient(90deg,{PU} 50%,{PL} 50%)}}
.foot{{position:absolute;left:16mm;right:16mm;bottom:8mm;display:flex;justify-content:space-between;align-items:center;font:600 9pt/1 J;color:{GR}}}
.foot b{{color:{INK}}}
.box{{display:inline-block;padding:0 14px 4px;border-radius:10px;color:#fff;transform:rotate(-3deg)}}
h2{{font:400 22pt/1.1 A;text-transform:uppercase;margin:0 0 2mm;display:flex;align-items:center;gap:3mm}}
.num{{display:inline-block;padding:1mm 3mm;border-radius:3mm;background:{YE};font:400 13pt/1 A}}
.hint{{font:600 11pt/1.4 J;color:{GR};margin-bottom:3mm}}
.tip{{padding:4mm 5mm;border-radius:4mm;background:{YE};font:800 12pt/1.45 J;display:flex;gap:3mm;align-items:center}}
.q{{display:flex;align-items:center;gap:3.5mm;padding:2.6mm 3mm;margin-bottom:2mm;border-radius:3.5mm;background:#fff;box-shadow:0 1px 0 #E8E1D3;font:600 12.5pt/1.3 J}}
.n{{flex:none;width:8mm;height:8mm;border-radius:4mm;background:{INK};color:#fff;font:800 10pt/8mm J;text-align:center}}
.ic{{flex:none;width:11mm;height:11mm;border-radius:3mm;background:#F3EDE1;font-size:17pt;line-height:11mm;text-align:center}}
.opt{{margin-left:auto;display:flex;gap:2mm;flex:none}}
.opt span{{display:flex;align-items:center;gap:1.5mm;border:2px solid #CFC8BA;border-radius:5mm;padding:1.2mm 3mm;font:800 10pt/1 J;color:{GR}}}
.opt i{{display:inline-block;width:3.6mm;height:3.6mm;border:2px solid #B9B1A2;border-radius:1mm}}
.bl{{display:inline-block;width:24mm;border-bottom:2.4px solid {INK};margin:0 1mm;transform:translateY(-1mm)}}
.ph{{display:flex;gap:4mm;align-items:center;padding:3.5mm 4mm;margin-bottom:2.5mm;border-radius:4mm;background:#fff;box-shadow:0 1px 0 #E8E1D3}}
.ph .k{{flex:none;width:36mm;font:400 16pt/1.1 A}} .ph .hi{{font:800 12pt/1.3 J}} .ph .ex{{font:600 11pt/1.4 J;color:{GR};font-style:italic}}
.line{{height:12mm;border-bottom:2px dashed #CFC8BA;font:400 13pt/12mm A}}
"""

LOGO = (f'<svg class="logo" viewBox="0 0 40 40"><path d="M6 8 h28 a4 4 0 0 1 4 4 v14 a4 4 0 0 1 -4 4 h-16 l-8 7 v-7 h-4 a4 4 0 0 1 -4 -4 v-14 a4 4 0 0 1 4 -4z" fill="{YE}"/>'
        f'<path d="M12 19 l5 5 l11 -11" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
BRAND = f'<div class="brand">{LOGO}<span>speak<b>sure</b>.in</span></div>'


def page(title, n, body, cover=False):
    band = "" if cover else f'<div class="band">{BRAND}<span class="t">{title}</span></div><div class="strip"></div>'
    return (f'<div class="pg"{" style=padding:0" if cover else ""}><div class="wm">{HANDLE} · {HANDLE} · {HANDLE}</div>{band}{body}'
            + ("" if cover else f'<div class="foot"><span><b>{HANDLE}</b> · Follow for daily English 🔔</span><span>Push vs Pull · {n} / 6</span></div>') + '</div>')


# ---------------- illustrations ----------------
def person(x, y, s=1, col=INK):
    return (f'<g transform="translate({x},{y}) scale({s})"><circle cx="0" cy="-58" r="16" fill="{col}"/>'
            f'<rect x="-15" y="-40" width="30" height="48" rx="12" fill="{col}"/><rect x="-13" y="4" width="10" height="38" rx="5" fill="{col}"/>'
            f'<rect x="3" y="4" width="10" height="38" rx="5" fill="{col}"/></g>')


def parcel(x, y, s=1):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="0" y="0" width="90" height="80" rx="8" fill="#C98A4B" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M0 28 H90 M45 0 V28" stroke="{INK}" stroke-width="4"/></g>')


def chair(x, y, s=1):
    return (f'<g transform="translate({x},{y}) scale({s})" stroke="{INK}" stroke-width="5" fill="#8A5A3B"><rect x="62" y="0" width="20" height="64" rx="5"/>'
            '<rect x="0" y="50" width="82" height="18" rx="5"/><line x1="8" y1="68" x2="8" y2="104"/><line x1="74" y1="68" x2="74" y2="104"/></g>')


def arrow(x1, x2, y, col, w=10):
    d = 1 if x2 > x1 else -1
    return (f'<path d="M{x1} {y} H{x2}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x2 - 18 * d} {y - 16} L{x2 + 4 * d} {y} L{x2 - 18 * d} {y + 16}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def speed(x, y, col="#CFC8BA"):
    return (f'<g stroke="{col}" stroke-width="6" stroke-linecap="round"><line x1="{x}" y1="{y}" x2="{x + 60}" y2="{y}"/>'
            f'<line x1="{x + 12}" y1="{y + 22}" x2="{x + 66}" y2="{y + 22}"/><line x1="{x}" y1="{y + 44}" x2="{x + 60}" y2="{y + 44}"/></g>')


def hero():
    """Cover: YOU in the middle, a parcel shoved away to the right (PUSH), a chair pulled in from the left (PULL)."""
    return (f'<svg width="178mm" height="80mm" viewBox="0 0 712 320"><rect x="0" y="262" width="712" height="8" rx="4" fill="#E8E1D3"/>'
            + person(356, 220, 1.5) + f'<text x="356" y="300" text-anchor="middle" font-family="J" font-weight="800" font-size="22" fill="{INK}">YOU</text>'
            + arrow(420, 520, 150, PU, 12) + speed(440, 190) + parcel(560, 182, 1.0)
            + chair(70, 158, 1.0) + speed(176, 172) + arrow(290, 190, 150, PL, 12)
            + f'<text x="610" y="120" text-anchor="middle" font-family="A" font-size="40" fill="{PU}">PUSH</text>'
            + f'<text x="110" y="120" text-anchor="middle" font-family="A" font-size="40" fill="{PL}">PULL</text></svg>')


def card_push():
    return (f'<svg width="100%" height="34mm" viewBox="0 0 300 130">' + person(60, 110, 1.05, "#fff") + arrow(98, 150, 70, "#fff", 9)
            + speed(150, 50, "rgba(255,255,255,.6)") + parcel(200, 40, 0.95) + '</svg>')


def card_pull():
    return (f'<svg width="100%" height="34mm" viewBox="0 0 300 130">' + chair(10, 20, 1.0) + speed(110, 40, "rgba(255,255,255,.6)")
            + arrow(200, 150, 70, "#fff", 9) + person(240, 110, 1.05, "#fff") + '</svg>')


def plate(word, col):
    return (f'<div style="flex:1;padding:4mm 3mm 3mm;border-radius:4mm;background:linear-gradient(160deg,#F7F8FA,#C9CED6 55%,#EEF0F3);'
            f'border:2px solid #9AA1AC;text-align:center;box-shadow:0 3px 8px rgba(0,0,0,.15)"><div style="font:400 26pt/1 A;letter-spacing:3px;color:{col}">{word}</div></div>')


# ---------------- pages ----------------
cover = page("", 1, f'''
<div style="position:absolute;inset:0;background:{INK}"></div>
<div style="position:absolute;left:0;right:0;top:0;height:3mm;background:linear-gradient(90deg,{PU} 50%,{PL} 50%)"></div>
<div style="position:relative;padding:20mm 16mm 0;color:#fff">
  <div style="display:flex;justify-content:space-between;align-items:center">{BRAND.replace('class="brand"', 'class="brand" style="font-size:18pt"').replace('class="logo"', 'class="logo" style="width:12mm;height:12mm"')}
    <span style="padding:2mm 4mm;border-radius:5mm;background:{YE};color:{INK};font:800 10pt/1 J">FREE PRACTICE SHEET</span></div>
  <div style="margin-top:26mm;font:400 74pt/1.02 A;text-transform:uppercase"><span class="box" style="background:{PU}">PUSH</span><br>
    <span style="font-size:40pt;color:#9CA3AF">vs</span><br><span class="box" style="background:{PL}">PULL</span></div>
  <div style="margin-top:8mm;font:800 18pt/1.35 J">कभी confuse नहीं होंगे 💯</div>
  <div style="margin-top:3mm;font:600 12pt/1.5 J;color:#C9CED6">Rule · 20 practice questions · Bonus phrases · Answer key</div>
</div>
<div style="position:absolute;left:16mm;right:16mm;top:170mm;padding:6mm 0;border-radius:8mm;background:{CR}">{hero()}</div>
<div style="position:absolute;left:16mm;right:16mm;bottom:20mm;display:flex;justify-content:space-between;align-items:center;color:#fff">
  <div style="font:600 11pt/1.5 J;color:#C9CED6">Made with ❤️ for English learners<br><b style="color:#fff;font-size:14pt">{HANDLE}</b></div>
  <div style="padding:3mm 6mm;border-radius:8mm;background:#E1306C;font:800 12pt/1 J">🔔 Follow for daily English</div></div>''', cover=True)

rule = page("The Rule", 2, f'''
<h2>Rule <span class="num">1 minute</span></h2><div class="hint">बस एक सवाल पूछिए: चीज़ <b>आपसे दूर</b> जा रही है या <b>आपकी तरफ़</b> आ रही है?</div>
<div style="display:flex;gap:6mm;margin-top:3mm">
 <div style="flex:1;border-radius:6mm;padding:5mm 6mm;background:{PU};color:#fff">
   <div style="font:400 38pt/1 A">PUSH ➜</div><div style="font:800 14pt/1.35 J;margin-top:2mm">अपने से दूर करना<br><span style="opacity:.85">away from you</span></div>
   {card_push()}<div style="font:600 11pt/1.55 J">🚪 Push the door<br>🛒 Push the trolley<br>📦 Push the box</div></div>
 <div style="flex:1;border-radius:6mm;padding:5mm 6mm;background:{PL};color:#fff">
   <div style="font:400 38pt/1 A">⬅ PULL</div><div style="font:800 14pt/1.35 J;margin-top:2mm">अपनी तरफ़ खींचना<br><span style="opacity:.85">towards you</span></div>
   {card_pull()}<div style="font:600 11pt/1.55 J">🪢 Pull the rope<br>🗄️ Pull the drawer<br>🪑 Pull the chair</div></div></div>
<h2 style="margin-top:9mm">Door signs 🚪</h2><div class="hint">Shop या office के दरवाज़े पर ये sign दिखे तो:</div>
<div style="display:flex;gap:6mm;align-items:stretch">{plate("PUSH", PU)}<div style="flex:1.4;font:600 11.5pt/1.5 J;align-self:center">PUSH लिखा है → दरवाज़े को <b>आगे धकेलिए</b><br>PULL लिखा है → handle पकड़कर <b>अपनी तरफ़ खींचिए</b></div>{plate("PULL", PL)}</div>
<div class="tip" style="margin-top:9mm"><span style="font-size:20pt">📌</span><span>Trick: चीज़ आपसे दूर जा रही है = <span style="color:{PU}">PUSH</span>. चीज़ आपकी तरफ़ आ रही है = <span style="color:{PL}">PULL</span>.</span></div>''')

ex1 = page("Exercise 1", 3, '<h2>Exercise 1 <span class="num">10 Qs</span> Push या Pull?</h2><div class="hint">हर situation पढ़िए और सही box पर ✓ लगाइए।</div>'
           + "".join(f'<div class="q"><span class="n">{i + 1}</span><span class="ic">{e}</span>{h}<span class="opt"><span><i></i>PUSH</span><span><i></i>PULL</span></span></div>'
                     for i, (h, e, _) in enumerate(A))
           + '<div class="tip" style="margin-top:4mm"><span style="font-size:18pt">💡</span><span>Hint: धक्का देना / दबाना = PUSH · खींचना = PULL</span></div>')

ex2 = page("Exercise 2", 4, '<h2>Exercise 2 <span class="num">10 Qs</span> Fill in the blank</h2><div class="hint">push / pull लिखिए (past के लिए pushed / pulled)।</div>'
           + "".join(f'<div class="q" style="padding:3.6mm 4mm"><span class="n">{i + 1}</span><span>' + s.replace("___", '<span class="bl"></span>') + '</span></div>'
                     for i, (s, _) in enumerate(B))
           + '<div class="tip" style="margin-top:4mm"><span style="font-size:18pt">⏱️</span><span>Challenge: सारे 20 questions 5 minute में! अपना score comments में बताइए।</span></div>')

bonus = page("Bonus", 5, '<h2>Bonus <span class="num">🎁</span> Push / Pull वाले phrases</h2><div class="hint">Natives ये phrases रोज़ use करते हैं:</div>'
             + "".join(f'<div class="ph"><span class="ic">{e}</span><span class="k" style="color:{PU if k.startswith("PUSH") else PL}">{k}</span>'
                       f'<div><div class="hi">{hi}</div><div class="ex">“{ex}”</div></div></div>' for k, e, hi, ex in C)
             + '<h2 style="margin-top:8mm">Exercise 3 <span class="num">Your turn</span></h2><div class="hint">अपनी daily life से PUSH के 3 और PULL के 3 sentences लिखिए।</div>'
             + "".join(f'<div class="line" style="color:{PU if i < 3 else PL}">{"PUSH" if i < 3 else "PULL"} ·</div>' for i in range(6))
             + f'<div class="tip" style="margin-top:6mm"><span style="font-size:18pt">💬</span><span>अपना best sentence reel के comments में लिखिए, {HANDLE} पर हम check करेंगे!</span></div>')

key = page("Answer key", 6, '<h2>Answer key <span class="num">✅</span></h2><div class="hint">पहले खुद solve कीजिए, फिर check कीजिए 😉</div>'
           '<div style="display:flex;gap:6mm"><div style="flex:1;padding:5mm;border-radius:5mm;background:#fff"><div style="font:400 15pt/1 A;margin-bottom:3mm">Exercise 1</div>'
           + "".join(f'<div style="font:600 12pt/1.95 J">{i + 1}. {e} <b style="color:{PU if a == "Push" else PL}">{a.upper()}</b></div>' for i, (_, e, a) in enumerate(A))
           + '</div><div style="flex:2.2;padding:5mm;border-radius:5mm;background:#fff"><div style="font:400 15pt/1 A;margin-bottom:3mm">Exercise 2</div>'
           + "".join(f'<div style="font:600 11.5pt/1.95 J">{i + 1}. ' + s.replace("___", f'<b style="color:{PU if a.lower().startswith("push") else PL}">{a}</b>') + '</div>'
                     for i, (s, a) in enumerate(B))
           + '</div></div>'
           f'<div style="margin-top:8mm;padding:7mm;border-radius:6mm;background:{INK};color:#fff;display:flex;align-items:center;gap:6mm">'
           f'<div style="flex:1"><div style="font:400 22pt/1.1 A">SCORE: ___ / 20</div><div style="font:600 11pt/1.5 J;color:#C9CED6;margin-top:2mm">18+ = Pro 🏆 · 12-17 = Almost there 💪 · 12 से कम = reel फिर से देखिए 🔁</div></div>'
           f'<div style="text-align:center"><div style="padding:3mm 6mm;border-radius:8mm;background:#E1306C;font:800 12pt/1 J">🔔 Follow {HANDLE}</div>'
           '<div style="font:600 10pt/1.4 J;color:#C9CED6;margin-top:2mm">रोज़ एक English trick</div></div></div>')

(H / "sheet.html").write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{cover}{rule}{ex1}{ex2}{bonus}{key}</body></html>')
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
      f"await p.goto('file://{H}/sheet.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);"
      f"await p.pdf({{path:'{H}/push_pull_practice.pdf',format:'A4',printBackground:true}});await b.close();}})();")
subprocess.run(["node", "-e", js], check=True)
print(H / "push_pull_practice.pdf")
