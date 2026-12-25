"""Nikita 23 board v2 (user on v1 arrows / door signs / tug meter: "the edits arent good honestly"). Bolder, more visual:
D Bold Box    -- Nikita 16 C2 language: Anton, the word in a tilted colour box, dark Hindi pill, her example sentence big
                 and bold with the verb on a highlight box, one small motion graphic (box sliding away / chair coming in).
E Scene Card  -- a flat illustrated scene above her head shows the action (door swinging, box shoved away with speed lines,
                 chair pulled towards a YOU marker), English line big on a white card at her chest.
F Big Words + Subtitles -- Nikita 12 mix: bold caps subtitles of what she says on her chest (power word yellow) plus one
                 huge Anton statement above her head per section.
Rows D / E / F; columns hook / V2 black and white / PUSH meaning / example."""
import pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
PU, PL, INK, YE, PK = "#FF5A36", "#2F6BFF", "#111111", "#FFD43B", "#E1306C"
F = f"""@font-face{{font-family:A;src:url(fonts/anton-latin-400-normal.woff2)}}
@font-face{{font-family:A;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/plus-jakarta-sans-latin-800-normal.woff2)}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/plus-jakarta-sans-latin-600-normal.woff2)}}
@font-face{{font-family:J;font-weight:800;src:url(fonts/mukta-devanagari-800-normal.woff2);unicode-range:U+0900-097F}}
@font-face{{font-family:J;font-weight:600;src:url(fonts/mukta-devanagari-600-normal.woff2);unicode-range:U+0900-097F}}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;font-family:J}}
.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.a{{position:absolute}}.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 4px 20px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.4)}}
.an{{font-family:A;color:#fff;text-transform:uppercase;-webkit-text-stroke:12px {INK};paint-order:stroke fill;letter-spacing:1px}}
.box{{display:inline-block;padding:2px 22px 6px;border-radius:14px;color:#fff;-webkit-text-stroke:0;transform:rotate(-3deg);box-shadow:0 10px 26px rgba(0,0,0,.35)}}
.dk{{display:inline-block;padding:12px 26px;border-radius:20px;background:rgba(17,17,17,.82);color:#fff;font:800 40px/1.25 J}}
.card{{background:#fff;border-radius:30px;box-shadow:0 18px 44px rgba(0,0,0,.3)}}
.btn{{display:inline-block;padding:14px 28px;border-radius:40px;color:#fff;font:800 36px/1 J;box-shadow:0 8px 20px rgba(0,0,0,.3)}}
.sub{{font:800 50px/1.25 J;color:#fff;text-transform:uppercase;-webkit-text-stroke:10px #000;paint-order:stroke fill;max-width:840px}}
.sub b{{color:{YE}}}"""
tag = lambda t: f'<div class="a" style="left:30px;top:30px;padding:8px 16px;border-radius:10px;background:rgba(0,0,0,.6);font:800 28px/1 J;color:#fff">{t}</div>'
bg = lambda n, bw=False: f'<img class="bg" src="bg/{n}.jpg"' + (' style="filter:grayscale(1) contrast(1.1)"' if bw else '') + '>'
follow_q = lambda: ''


def bw(t, extra=""):
    return (bg("bw", True) + tag(t) +
            '<div class="a c an" style="top:270px;font-size:96px;line-height:1.05">END तक <span class="box" style="background:' + YE + ';color:#111">देखिए</span></div>'
            f'<div class="a c" style="top:420px"><span class="btn" style="background:{PK};font-size:48px;padding:18px 34px">Comment “PDF” 📩</span></div>'
            '<div class="a c sh" style="top:530px;font:800 38px/1.3 J;color:#fff">Push / Pull quizzes सीधे DM में ✍️</div>' + extra)


# ---------------- D Bold Box ----------------
def slide_box(away=True):
    """Small motion graphic: a parcel shoved away (push) or a chair coming in (pull), with speed lines."""
    if away:
        return ('<svg width="420" height="150" viewBox="0 0 420 150"><g stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".9">'
                '<line x1="40" y1="50" x2="150" y2="50"/><line x1="70" y1="80" x2="160" y2="80"/><line x1="40" y1="110" x2="150" y2="110"/></g>'
                f'<rect x="190" y="25" width="120" height="110" rx="10" fill="#C98A4B" stroke="{INK}" stroke-width="7"/><path d="M190 62 H310" stroke="{INK}" stroke-width="6"/>'
                f'<path d="M330 80 H400 M380 58 L404 80 L380 102" stroke="{PU}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return ('<svg width="460" height="160" viewBox="0 0 460 160">'
            f'<path d="M130 80 H30 M52 56 L26 80 L52 104" stroke="{PL}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<g stroke="{INK}" stroke-width="7" fill="#8A5A3B"><rect x="170" y="20" width="26" height="80" rx="6"/><rect x="170" y="82" width="110" height="24" rx="6"/>'
            '<line x1="182" y1="106" x2="182" y2="150"/><line x1="268" y1="106" x2="268" y2="150"/></g>'
            '<g stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".9"><line x1="310" y1="60" x2="430" y2="60"/><line x1="320" y1="95" x2="420" y2="95"/><line x1="310" y1="130" x2="430" y2="130"/></g></svg>')


def d_hook():
    return (bg("hook") + tag("D") +
            f'<div class="a c an" style="top:262px;font-size:104px;line-height:1.05"><span class="box" style="background:{PU}">PUSH</span> या <span class="box" style="background:{PL}">PULL</span>?</div>'
            '<div class="a c" style="top:420px"><span class="dk">दरवाज़े को अपनी तरफ़ खींचना 🚪</span></div>'
            '<div class="a c sh" style="top:520px;font:800 36px/1.2 J;color:#fff">90% लोग यहाँ confuse होते हैं 😬</div>')


def d_push():
    return (bg("push") + tag("D") +
            f'<div class="a c an" style="top:262px;font-size:150px;line-height:1"><span class="box" style="background:{PU}">PUSH</span></div>'
            '<div class="a c" style="top:450px"><span class="dk">force लगाकर अपने से दूर करना</span></div>'
            f'<div class="a c" style="top:1190px">{slide_box(True)}</div>'
            '<div class="a c an" style="top:1360px;font-size:78px;line-height:1.1">Push the <span class="box" style="background:' + YE + ';color:#111">trolley</span> 🛒</div>')


def d_ex():
    return (bg("ex") + tag("D") +
            f'<div class="a c an" style="top:262px;font-size:150px;line-height:1"><span class="box" style="background:{PL}">PULL</span></div>'
            '<div class="a c" style="top:450px"><span class="dk">अपनी तरफ़ खींचना</span></div>'
            f'<div class="a c" style="top:1180px">{slide_box(False)}</div>'
            f'<div class="a c an" style="top:1360px;font-size:84px;line-height:1.1"><span class="box" style="background:{PL}">Pull</span> the chair 🪑</div>')


# ---------------- E Scene Card ----------------
def scene(kind):
    you = (f'<g><circle cx="{{x}}" cy="128" r="30" fill="{INK}"/><text x="{{x}}" y="137" text-anchor="middle" font-family="J" font-weight="800" '
           'font-size="22" fill="#fff">YOU</text></g>')
    floor = '<rect x="0" y="210" width="840" height="110" fill="#E9DCC8"/><rect x="0" y="0" width="840" height="210" fill="#FFF6E8"/>'
    if kind == "door":
        body = (floor + '<rect x="300" y="20" width="240" height="190" fill="#D7C2A3"/>'
                f'<path d="M300 20 L420 50 L420 230 L300 210 Z" fill="#9C6B43" stroke="{INK}" stroke-width="6"/><circle cx="400" cy="140" r="9" fill="{YE}" stroke="{INK}" stroke-width="4"/>'
                f'<path d="M560 140 Q470 70 430 120" stroke="{PL}" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M445 100 L428 124 L456 128" stroke="{PL}" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                + you.replace("{x}", "640") + f'<text x="420" y="300" text-anchor="middle" font-family="J" font-weight="800" font-size="44" fill="{INK}">🚪 ? ? ?</text>')
    elif kind == "push":
        body = (floor + you.replace("{x}", "150")
                + '<g stroke="#9CA3AF" stroke-width="8" stroke-linecap="round"><line x1="230" y1="110" x2="380" y2="110"/><line x1="250" y1="150" x2="390" y2="150"/></g>'
                f'<rect x="420" y="70" width="150" height="140" rx="12" fill="#C98A4B" stroke="{INK}" stroke-width="7"/><path d="M420 115 H570" stroke="{INK}" stroke-width="6"/>'
                f'<path d="M600 140 H760 M730 112 L764 140 L730 168" stroke="{PU}" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<text x="680" y="290" text-anchor="middle" font-family="J" font-weight="800" font-size="40" fill="{PU}">दूर ➜</text>')
    else:
        body = (floor + you.replace("{x}", "150")
                + f'<path d="M190 140 H330" stroke="{PL}" stroke-width="14" stroke-linecap="round"/><path d="M216 112 L186 140 L216 168" stroke="{PL}" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<g stroke="{INK}" stroke-width="7" fill="#8A5A3B"><rect x="420" y="40" width="30" height="110" rx="6"/><rect x="420" y="130" width="140" height="28" rx="6"/>'
                '<line x1="434" y1="158" x2="434" y2="210"/><line x1="546" y1="158" x2="546" y2="210"/></g>'
                '<g stroke="#9CA3AF" stroke-width="8" stroke-linecap="round"><line x1="600" y1="100" x2="760" y2="100"/><line x1="610" y1="150" x2="750" y2="150"/></g>'
                f'<text x="230" y="290" text-anchor="middle" font-family="J" font-weight="800" font-size="40" fill="{PL}">⬅ अपनी तरफ़</text>')
    return (f'<div class="a c" style="top:262px;width:840px;height:330px;border-radius:34px;overflow:hidden;border:6px solid #fff;box-shadow:0 18px 44px rgba(0,0,0,.35)">'
            f'<svg width="840" height="320" viewBox="0 0 840 320">{body}</svg></div>')


def e_card(main, hi, col):
    return (f'<div class="a c card" style="top:1210px;width:880px;padding:26px 34px">'
            f'<div style="font:800 70px/1.15 J;color:{INK}">{main}</div><div style="margin-top:10px;font:600 34px/1.3 J;color:#6B7280">{hi}</div></div>')


def e_hook():
    return (bg("hook") + tag("E") + scene("door") + e_card(f'<span style="color:{PU}">Push</span> या <span style="color:{PL}">Pull</span>? 🤔', "दरवाज़े को अपनी तरफ़ खींचना", INK))


def e_push():
    return (bg("push") + tag("E") + scene("push") + e_card(f'<span style="background:{PU};color:#fff;border-radius:14px;padding:0 14px">PUSH</span> = दूर करना', "force लगाकर चीज़ को अपने से दूर करना", PU))


def e_ex():
    return (bg("ex") + tag("E") + scene("pull") + e_card(f'<span style="background:{PL};color:#fff;border-radius:14px;padding:0 14px">Pull</span> the chair', "chair को अपनी तरफ़ लाना", PL))


# ---------------- F Big Words + Subtitles ----------------
def f_hook():
    return (bg("hook") + tag("F") + f'<div class="a c an" style="top:262px;font-size:92px;line-height:1.08">दरवाज़ा खींचना =<br><span class="box" style="background:{YE};color:#111">PUSH?</span> या <span class="box" style="background:{YE};color:#111">PULL?</span></div>'
            '<div class="a c sub" style="top:1260px">दरवाज़े को <b>अपनी तरफ़</b> खींचना</div>')


def f_push():
    return (bg("push") + tag("F") + f'<div class="a c an" style="top:262px;font-size:110px;line-height:1.05">PUSH = <span class="box" style="background:{PU}">दूर</span> 👐</div>'
            '<div class="a c sub" style="top:1260px">उस चीज़ को अपने से <b>दूर</b> करते हैं</div>')


def f_ex():
    return (bg("ex") + tag("F") + f'<div class="a c an" style="top:262px;font-size:110px;line-height:1.05">PULL = <span class="box" style="background:{PL}">अपनी तरफ़</span></div>'
            '<div class="a c sub" style="top:1260px"><b>PULL</b> THE CHAIR 🪑</div>')


FR = [("dh", d_hook()), ("db", bw("D")), ("dp", d_push()), ("de", d_ex()),
      ("eh", e_hook()), ("eb", bw("E")), ("ep", e_push()), ("ee", e_ex()),
      ("fh", f_hook()), ("fb", bw("F", '<div class="a c sub" style="top:1260px">कभी <b>DOUBT</b> नहीं होगा 💯</div>')), ("fp", f_push()), ("fe", f_ex())]
for n, body in FR:
    (H / f"_2{n}.html").write_text(f"<!doctype html><html><head><meta charset=utf-8><style>{F}</style></head><body>{body}</body></html>")
names = [f"2{n}" for n, _ in FR]
(H / "_shot2.js").write_text("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const n of %s){await p.goto('file://%s/_'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:'%s/'+n+'.png'});}
await b.close();})();""" % (names, H, H))
subprocess.run(["node", str(H / "_shot2.js")], check=True)
ins = sum([["-i", str(H / f"{n}.png")] for n in names], [])
lay = "|".join(f"{(i % 4) * 540}_{(i // 4) * 960}" for i in range(12))
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", "".join(f"[{i}]scale=540:960[s{i}];" for i in range(12)) + "".join(f"[s{i}]" for i in range(12)) + f"xstack=inputs=12:layout={lay}[o]",
                "-map", "[o]", "-q:v", "2", str(H / "board2.jpg")], check=True)
print("ok")
