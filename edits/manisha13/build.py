"""Manisha 13 -- "6 ways to say FULL" (one 18 s take: glass filled to the brim / train fully packed / stadium at capacity /
hotel completely booked / road congested / bin overflowing). The user sent one image per sentence, shown as she says it.
Three looks to compare in preview (board_opts/make.py):  A = polaroid above her head, B = full-screen cutaway, C = photo
band on top. Berry #B3123F + cream from her maroon top; Anton hook, Plus Jakarta Sans. Hook readable on frame 1, Hinglish
meaning per sentence, mid follow nudge, end recap + comment + follow tap. No grade.

  python3 -I build.py prep <a|b|c> [--preview] ; python3 -I mix.py ; hyperframes render overlay_<s> ; python3 -I build.py compose <s> [--preview]
"""
import json, subprocess, sys, pathlib, shutil
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "manisha13" / "raw" / "take.mov"
IMG = ROOT / "footage" / "manisha13" / "img"
FPS, SR, CLIP, TAIL = 30, 48000, 17.45, 0.4  # user, 4 Dec: "just end the video as it is" -> no end screen, short hold
DUR = CLIP + TAIL
BER, CRE, INK, PINK = "#B3123F", "#FFF6E9", "#1A1014", "#FF8FA9"
# (image, sentence start, phrase start, sentence end, English with <b>phrase</b>, Hinglish, phrase for the recap)
S = [("1.jpg", 0.00, 1.70, 3.24, "The glass is <b>filled to the brim</b>.", "Gilaas muh tak bhara hua hai 🥛", "filled to the brim"),
     ("5.jpg", 3.62, 4.84, 6.02, "The train is <b>fully packed</b>.", "Train khachakhach bhari hui hai 🚇", "fully packed"),
     ("3.jpg", 6.58, 7.94, 9.02, "The stadium is <b>at capacity</b>.", "Stadium poora bhar chuka hai 🏟️", "at capacity"),
     ("4.jpg", 9.56, 10.86, 12.10, "The hotel is <b>completely booked</b>.", "Hotel mein ek bhi room khaali nahi 🏨", "completely booked"),
     ("2.jpg", 12.46, 13.94, 14.86, "The road is <b>congested</b>.", "Sadak pe bahut traffic jam hai 🚗", "congested"),
     ("6.jpg", 15.14, 16.44, 17.18, "The bin is <b>overflowing</b>.", "Dustbin bhar ke bahar gir raha hai 🗑️", "overflowing")]
HOOK_END = 1.25
NUDGE = (12.36, 14.9)
SHIFT = {"c": 220}  # stage px: user, 4 Dec "push manisha a little below to create space for images" (top filled with her blurred wall)  # mid-reel follow nudge (section change past halfway)


def win(k):
    s0 = 0.0 if k == 0 else S[k][1] - 0.15  # user: the glass image must be there as she says "The glass is" (frame 1)
    s1 = (S[k + 1][1] - 0.15) if k + 1 < len(S) else (CLIP if TAIL >= 1 else DUR)
    return s0, s1


def voice():
    (HERE / "build").mkdir(exist_ok=True)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(RAW), "-t", f"{CLIP}", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()[:int(CLIP * SR)]
    f = int(0.03 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
    x = np.vstack([x, np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=x.tobytes(), check=True)


def cues():
    fx = [dict(name="impact-bass-1", t=0.05, lu=-14)]
    for k, s in enumerate(S):
        fx.append(dict(name="whoosh-short", t=round(max(0.0, win(k)[0] - 0.05), 3), lu=-17)) if k else None
        fx.append(dict(name="pop", t=s[2], lu=-13))
    fx += [dict(name="ping", t=NUDGE[0] + 0.1, lu=-16)]
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


CSS = f"""@font-face{{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}}@font-face{{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}}
@font-face{{font-family:A;src:url(fonts/anton.woff2)}}
html,body{{margin:0;background:transparent}}*{{box-sizing:border-box}}
#root{{position:relative;overflow:hidden}}
#stage{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;font-family:J;color:#fff}}
.clip,.layer{{position:absolute;inset:0}}#hook,#nudge{{z-index:20}}#end{{z-index:30}}[id^=cut]{{z-index:10}}.layer>div{{position:absolute}}
.c{{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}}
.sh{{text-shadow:0 3px 4px rgba(0,0,0,.55),0 10px 30px rgba(0,0,0,.5)}}
.stroke{{-webkit-text-stroke:10px {INK};paint-order:stroke fill}}
.chip{{padding:10px 22px;border-radius:24px;background:{INK};font:800 28px/1 J;letter-spacing:3px;box-shadow:0 6px 20px rgba(0,0,0,.35)}}.chip b{{color:{PINK}}}
.card{{left:70px;right:70px;padding:26px 30px;border-radius:30px;background:{CRE};color:{INK};text-align:center;box-shadow:0 16px 40px rgba(0,0,0,.35)}}
.en{{font:800 54px/1.25 J;text-wrap:balance}}.en b{{display:inline-block;padding:0 14px 4px;border-radius:12px;transform:rotate(-1.5deg)}}
.hi{{margin-top:12px;font:600 34px/1.25 J;color:#7A5A63}}
.pola{{left:270px;top:305px;width:540px;padding:14px 14px 18px;background:#fff;border-radius:10px;box-shadow:0 18px 40px rgba(0,0,0,.4)}}
.pola .f{{position:relative;width:512px;height:300px;overflow:hidden;border-radius:4px}}.fit{{position:relative;width:100%;height:100%;overflow:hidden;background:#111}}.fit .bl{{position:absolute;inset:-40px;width:calc(100% + 80px);height:calc(100% + 80px);object-fit:cover;filter:blur(22px) brightness(.75)}}.fit .fg{{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 8px 24px rgba(0,0,0,.5))}}
.band{{left:0;right:0;top:0;height:var(--bh,610px);overflow:hidden;border-bottom:8px solid {CRE};box-shadow:0 14px 40px rgba(0,0,0,.4)}}
.full{{inset:0;overflow:hidden}}.full img{{width:100%;height:100%;object-fit:cover;display:block}}
.grad{{inset:0;background:linear-gradient(rgba(0,0,0,.35),rgba(0,0,0,0) 30%,rgba(0,0,0,0) 55%,rgba(0,0,0,.75))}}
.big{{left:70px;right:70px;top:1250px;text-align:center;font:800 66px/1.25 J;text-wrap:balance}}.big b{{display:inline-block;background:{BER};padding:0 14px 4px;border-radius:12px}}
.dots{{display:flex;gap:10px}}.dots i{{width:16px;height:16px;border-radius:50%;background:rgba(255,255,255,.5)}}.dots i.on{{background:{PINK}}}
.cta{{padding:22px 40px;border-radius:44px;font:800 44px/1 J;box-shadow:0 12px 30px rgba(0,0,0,.35)}}
.rec{{left:70px;right:70px;top:270px;padding:22px 26px;border-radius:30px;background:{CRE};color:{INK};box-shadow:0 18px 50px rgba(0,0,0,.4)}}
.rec h3{{margin:0 0 10px;text-align:center;font:400 64px/1 A}}.rec h3 span{{background:{BER};color:#fff;padding:0 14px;border-radius:10px}}
.rec .r{{display:flex;align-items:center;gap:18px;padding:9px 0;border-top:2px solid #EADCCB;font:800 40px/1.1 J}}
.rec .r img{{width:92px;height:70px;object-fit:cover;border-radius:10px}}.rec .r small{{display:block;font:600 26px/1.2 J;color:#7A5A63}}
"""


def overlay(style, preview):
    W = 1080 if preview else 2160
    od = HERE / f"overlay_{style}"
    (od / "img").mkdir(parents=True, exist_ok=True)
    for sub in ("fonts", "vendor"):
        if not (od / sub).exists():
            shutil.copytree(HERE / "board_opts" / "fonts" if sub == "fonts" else ROOT / "edits/nikita16/overlay/vendor", od / sub)
    for s in S:
        shutil.copy(IMG / s[0], od / "img" / s[0])
    (od / "hyperframes.json").write_text(json.dumps({"name": f"manisha13-{style}"}))
    els, js = [], []
    A = js.append
    clip = lambda i, s, e, tr, inner: els.append(f'<div id="{i}" class="clip" data-start="{s:.3f}" data-duration="{max(.05, e - s):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    fade = lambda cid, t: A(f'tl.to("#{cid} .layer > div", {{opacity: 0, duration: 0.12}}, {t - 0.12:.3f});')
    # hook, readable on frame 1
    clip("hook", 0, HOOK_END, 3, '<div class="c sh stroke" style="top:262px;font:400 124px/1 A">“FULL” KO</div>'
         f'<div class="c sh stroke" style="top:405px;font:400 124px/1 A"><span style="display:inline-block;line-height:1;background:{BER};padding:8px 20px 2px;border-radius:14px;-webkit-text-stroke:0">6 TARAH</span> BOLO 🔥</div>'
         '<div class="c chip" style="top:560px;font-size:32px">Sirf “full” bolna band karo 👀</div>')
    A('tl.fromTo("#hook .layer > div", {scale: 1.06}, {scale: 1, duration: 0.5, ease: "power2.out"}, 0);')
    fade("hook", HOOK_END)
    for k, (img, s0_, ph, end, en, hi, short) in enumerate(S):
        s0, s1 = win(k)
        chip = f'<div class="c chip" id="ch{k}" style="top:262px">“FULL” · <b>{k + 1}</b>/6</div>'
        card = f'<div class="card" id="cd{k}" style="top:1330px"><div class="en">{en}</div><div class="hi" id="hi{k}">{hi}</div></div>'
        pic = f'<img src="img/{img}" id="im{k}">'  # full-screen cutaway (B): cover is fine there
        fit = f'<div class="fit"><img class="bl" src="img/{img}"><img class="fg" src="img/{img}" id="im{k}"></div>'  # A/C: whole image, blurred fill (user: objects were cut off)
        if style == "a":
            rot = -3 if k % 2 == 0 else 3
            inner = chip + f'<div class="pola" id="pf{k}" style="transform:rotate({rot}deg)"><div class="f">{fit}</div></div>' + card
            A(f'tl.fromTo("#pf{k}", {{opacity: 0, scale: 0.6, rotation: {rot * 4}}}, {{opacity: 1, scale: 1, rotation: {rot}, duration: 0.4, ease: "back.out(1.8)"}}, {s0:.3f});')
        elif style == "c":
            dots = f'<div class="c dots" id="dt{k}" style="top:548px">' + "".join(f'<i class="{"on" if j <= k else ""}"></i>' for j in range(6)) + '</div>'
            inner = f'<div class="band" id="pf{k}" style="--bh:{610 + SHIFT["c"]}px">{fit}</div>' + chip + dots.replace("top:548px", f"top:{548 + SHIFT['c']}px") + card.replace("top:1330px", "top:1385px")
            if k:  # the first image is already in place on frame 1, under the hook title
                A(f'tl.fromTo("#pf{k}", {{y: -860}}, {{y: 0, duration: 0.35, ease: "power3.out"}}, {s0:.3f});')
        else:  # b: full-screen cutaway, back on her (card) shortly after the phrase starts
            cut_end = max(s0 + 1.3, ph + 0.6)
            big = en.replace("<b>", "<b>")
            clip(f"cut{k}", s0, cut_end, 4, f'<div class="full" id="pf{k}">{pic}</div><div class="grad"></div>'
                 f'<div class="c chip" style="top:262px">“FULL” · <b>{k + 1}</b>/6</div><div class="big sh" id="bg{k}">{big}</div>'
                 f'<div class="c sh" style="top:1500px;font:600 40px/1.2 J">{hi}</div>')
            A(f'tl.fromTo("#bg{k}", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}}, {s0 + 0.1:.3f});')
            A(f'tl.fromTo("#bg{k} b", {{scale: 1}}, {{scale: 1.08, duration: 0.15, yoyo: true, repeat: 1}}, {ph:.3f});')
            inner = chip + card
            A(f'tl.set("#cd{k}", {{opacity: 0}}, {s0:.3f});')
        A(f'tl.fromTo("#im{k}", {{scale: 1.0}}, {{scale: 1.08, duration: {s1 - s0:.3f}, ease: "none"}}, {s0:.3f});')
        clip(f"s{k}", s0, s1, 2, inner)
        A(f'tl.fromTo("#ch{k}", {{opacity: 0, y: -12}}, {{opacity: 1, y: 0, duration: 0.25}}, {(HOOK_END if k == 0 else s0):.3f});')
        A(f'tl.set("#dt{k}", {{opacity: 0}}, 0);') if (k == 0 and style == "c") else None
        A(f'tl.to("#dt{k}", {{opacity: 1, duration: 0.25}}, {HOOK_END:.3f});') if (k == 0 and style == "c") else None
        A(f'tl.fromTo("#cd{k}", {{opacity: 0, y: 40, scale: 0.95}}, {{opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(1.6)"}}, {(max(s0 + 1.3, ph + 0.6) if style == "b" else s0 + 0.08):.3f});')
        A(f'tl.fromTo("#cd{k} .en b", {{backgroundColor: "rgba(179,18,63,0)", color: "{INK}", scale: 1}}, {{backgroundColor: "{BER}", color: "#ffffff", scale: 1.08, duration: 0.2, ease: "back.out(3)"}}, {ph:.3f});')
        A(f'tl.to("#cd{k} .en b", {{scale: 1, duration: 0.2}}, {ph + 0.2:.3f});')
        A(f'tl.fromTo("#hi{k}", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {ph + 0.35:.3f});')
        fade(f"s{k}", s1)
    # mid-reel follow nudge
    clip("nudge", NUDGE[0], NUDGE[1], 5, f'<div class="c cta" id="nd" style="top:{1135 if style != "c" else 1260}px;background:#E1306C">🔔 Follow karo · roz ek English trick</div>')
    A(f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {NUDGE[0]:.3f});')
    fade("nudge", NUDGE[1])
    # end screen (recap + comment + follow tap) only when there is a tail for it; user, 4 Dec: "just end the video as it is"
    s = CLIP
    if TAIL >= 1:
        rows = "".join(f'<div class="r"><img src="img/{x[0]}"><div>{x[6]}<small>{x[5]}</small></div></div>' for x in S)
        clip("end", s, DUR + 0.1, 6, f'<div class="rec" id="rc"><h3>“FULL” = <span>6 WAYS</span></h3>{rows}</div>'
             '<div class="c cta" id="c1" style="top:1300px;background:#FFF6E9;color:#1A1014">Apna “full” sentence comment karo 👇</div>'
             '<div class="c cta" id="fb" style="top:1415px;background:#E1306C">👉 Follow karo · roz ek English trick</div>'
             '<div id="hd" style="left:700px;top:1460px;font:96px/1 sans-serif">👆</div>')
        js.extend([f'tl.fromTo("#rc", {{opacity: 0, y: 40, scale: 0.95}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)"}}, {s:.3f});',
                   f'tl.fromTo("#rc .r", {{opacity: 0, x: -24}}, {{opacity: 1, x: 0, duration: 0.22, stagger: 0.1}}, {s + 0.25:.3f});',
                   f'tl.fromTo("#c1", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 1.0:.3f});',
                   f'tl.fromTo("#fb", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 1.8:.3f});',
                   f'tl.fromTo("#hd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 2.4:.3f});',
                   f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.95:.3f});',
                   f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💖", backgroundColor: "#1A1014"}}, {s + 3.05:.3f});',
                   f'tl.to("#hd", {{opacity: 0, duration: 0.3}}, {s + 3.4:.3f});'])

    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}
#root{{width:{W}px;height:{W * 16 // 9}px}}#stage{{transform:scale({W / 1080})}}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="{W}" data-height="{W * 16 // 9}" data-fps="30"><div id="stage">
{chr(10).join(els)}
</div></div><script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (od / "index.html").write_text(page)


def compose(style, preview):
    W, H = (1080, 1920) if preview else (2160, 3840)
    ov = HERE / "build" / f"overlay_{style}_{W}.webm"
    d = round(SHIFT.get(style, 0) * W / 1080)
    base = f"[0:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,trim=end={CLIP},setpts=PTS-STARTPTS"
    if d:  # move her down by d px; the strip above is her own wall, blurred
        base += f",split[m][n];[n]gblur=sigma={40 * W // 1080}[nb];[m]crop={W}:{H - d}:0:0[mc];[nb][mc]overlay=0:{d}"
    fc = (base + ","
          f"tpad=stop_mode=clone:stop_duration={TAIL}," + (f"gblur=sigma={34 if not preview else 17}:enable='gte(t,{CLIP:.3f})',"
          f"eq=brightness=-0.06:enable='gte(t,{CLIP:.3f})'," if TAIL >= 1 else "") + f"format=yuv420p[b];[1:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / (f"manisha13_{style}_preview.mp4" if preview else f"manisha13_{style}_4k.mp4"); out.parent.mkdir(exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if preview else ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", "-i", str(RAW), "-c:v", "libvpx-vp9", "-i", str(ov), "-i", str(HERE / "build" / "mix.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", "2:a", *enc, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]; pv = "--preview" in sys.argv
    if c == "prep":
        voice(); cues(); overlay(sys.argv[2], pv)
    elif c == "overlay":
        overlay(sys.argv[2], pv)
    else:
        compose(sys.argv[2], pv)
