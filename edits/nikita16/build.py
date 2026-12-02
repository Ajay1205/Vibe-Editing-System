"""Nikita 16 -- "LEVEL: 1 word, 3 meanings" (word series, part 1). v2 = approved bold C2 in sky blue (board_opts/make_c.py).

Order (user): take 2 line 2 "One word but three different meanings" -> take 2 line 1 "...one such word, Level" ->
take 7 stress level (her FIRST meaning, sent later) -> take 3 next level -> take 4 personal level -> take 5 recap ->
take 6 series line. Take 1 dropped; "First," / "Second," / "Third," cut so the meanings flow.
Look: punch-in (1.30 / 1.36 alternating, so every cut is a punch), Anton titles with the "LEVEL" word in a sky-blue box,
dark meaning pills, LEVEL 1/3 progress bar, one small graphic per meaning (stress meter / steps / ME badge), her example
sentence BIG and bold at chest with the phrase on a blue highlight box (user: "usage in sentence should be bold and
highlighted"), Hinglish under it. Follow nudge on her "series" line + end screen with recap, comment CTA and follow tap.
No grade. Fonts: edits/nikita14/board/fonts -> overlay/fonts. GSAP -> overlay/vendor.

  python3 -I build.py all -> python3 -I mix.py -> hyperframes render overlay -> python3 -I build.py compose
"""
import json, subprocess, sys, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita16" / "raw"
FPS, SR, TAIL = 30, 48000, 4.6
ACC = "#5BC0FF"
# (take, in, out, zoom) -- edges sit in silences measured from the audio energy (never inside a word)
SEGS = [(2, 2.94, 5.30, 1.30), (2, 0.15, 2.58, 1.36), (7, 0.55, 12.30, 1.30), (3, 0.80, 10.65, 1.36),
        (4, 0.65, 9.75, 1.30), (5, 0.00, 8.10, 1.36), (6, 0.05, 5.40, 1.30)]
FACE_Y = 0.47
# user, 2 Dec: "brush up her face" -> subtle beauty pass (option A of 3): 55 % bilateral skin smoothing, light unsharp, a touch warmer
BEAUTY = "split[{i}k][{i}b];[{i}b]bilateral=sigmaS=10:sigmaR=0.06[{i}s];[{i}k][{i}s]blend=all_expr='A*0.45+B*0.55',unsharp=5:5:0.25,colorbalance=rm=0.015:bm=-0.015"
GRADE = "eq=gamma=1.14:saturation=1.03"  # user, 2 Dec: "nikita is looking dark" -- gentle lift on HER picture only (compared with the raw)


def edl():
    out, t = [], 0.0
    for i, (tk, a, b, z) in enumerate(SEGS):
        n = round((b - a) * FPS)
        out.append(dict(i=i, take=tk, a=a, z=z, n=n, start=t, end=t + n / FPS)); t += n / FPS
    return out


def T(seg, s):
    e = edl()[seg]
    return round(e["start"] + s - e["a"], 3)


CLIP = edl()[-1]["end"]; DUR = CLIP + TAIL
cols = ["#3DDC84", "#A3E635", "#FFD43B", "#FF9F43", "#FF5A4E"]
# meanings: seg, onsets in source seconds (title, example, highlight, hindi, "level means"), texts, graphic
M = [dict(seg=2, t=0.84, ex=1.78, hl=2.02, hi=4.10, lm=7.55, w="STRESS", mh="kitna zyada", me="amount",
          en="My <u><b>stress level</b></u> is very high these days.", hin="In dino mera stress bahut zyada hai.",
          vis='<div class="meter">' + "".join(f'<i style="height:{16 + k * 9}px;background:{c}"></i>' for k, c in enumerate(cols)) + '<em>HIGH 📈</em></div>'),
     dict(seg=3, t=1.02, ex=1.90, hl=3.56, hi=4.47, lm=7.08, w="NEXT", mh="agla padaav", me="next stage",
          en="I think I am ready for the <u><b>next level</b>.</u>", hin="Main agle stage ke liye ready hoon.",
          vis='<div class="steps"><i style="height:34px">1</i><i style="height:52px">2</i><i class="on" style="height:70px">3</i><em>NEXT ⬆</em></div>'),
     dict(seg=4, t=0.98, ex=1.86, hl=2.20, hi=4.47, lm=7.38, w="PERSONAL", mh="apna nazariya", me="own view",
          en="On a <u><b>personal level</b>,</u> I agree with you.", hin="Personally main aapse agree karti hoon.",
          vis='<div class="me"><b>ME</b>meri soch · my view 💭</div>')]


def voice():
    (HERE / "build").mkdir(exist_ok=True)
    parts = []
    for e in edl():
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{e['a']}", "-i", str(RAW / f"take_{e['take']}.mov"), "-t", f"{e['n'] / FPS:.4f}",
                              "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        L = int(round(e["n"] / FPS * SR))
        x = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()[:L]
        x = np.vstack([x, np.zeros((L - len(x), 2), np.float32)])
        f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        parts.append(x)
    a = np.vstack(parts + [np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=a.tobytes(), check=True)


def cues():
    fx = []
    for e in edl()[1:]:
        fx.append(dict(name="whoosh-short", t=round(e["start"] - 0.08, 3), lu=-17))
    fx.append(dict(name="pop", t=T(0, 4.20), lu=-14))                  # "three"
    fx.append(dict(name="impact-bass-1", t=T(1, 2.30), lu=-12))        # "Level"
    for m in M:
        fx.append(dict(name="pop", t=T(m["seg"], m["t"]) - 0.03, lu=-12))
        fx.append(dict(name="click-soft", t=T(m["seg"], m["hl"]), lu=-14))
        fx.append(dict(name="ping", t=T(m["seg"], m["lm"]), lu=-15))
    for s, lu in ((4.16, -15), (5.98, -15), (7.44, -13)):
        fx.append(dict(name="click-soft" if lu < -14 else "pop", t=T(5, s), lu=lu))
    fx.append(dict(name="ping", t=T(6, 2.0), lu=-15))
    fx.append(dict(name="whoosh-short", t=round(CLIP - 0.05, 3), lu=-15))
    fx.append(dict(name="click", t=round(CLIP + 3.0, 3), lu=-14))
    fx.append(dict(name="chime", t=round(CLIP + 3.1, 3), lu=-14))
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


CSS = """@font-face{font-family:J;src:url(fonts/pjs800.woff2);font-weight:800}@font-face{font-family:J;src:url(fonts/pjs600.woff2);font-weight:600}
@font-face{font-family:A;src:url(fonts/anton.woff2)}
:root{--a:ACC}
html,body{margin:0;background:transparent}*{box-sizing:border-box}
#root{position:relative;width:2160px;height:3840px;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;transform:scale(2);transform-origin:0 0;font-family:J;color:#fff}
.clip,.layer{position:absolute;inset:0}.layer>div{position:absolute}
.c{left:0;right:0;margin:0 auto;width:fit-content;text-align:center}
.sh{text-shadow:0 3px 4px rgba(0,0,0,.6),0 10px 30px rgba(0,0,0,.55)}
.bar{top:258px;display:flex;gap:10px;align-items:center;font:800 26px/1 J;letter-spacing:3px}
.bar i{display:block;width:90px;height:12px;border-radius:6px;background:rgba(255,255,255,.35)}.bar i.on{background:var(--a)}
.big{top:300px;font:400 158px/0.95 A;letter-spacing:1px;white-space:nowrap}
.big b{font-weight:400;display:inline-block;background:var(--a);color:#0B1220;padding:6px 18px 0;border-radius:12px;text-shadow:none;transform:rotate(-2deg)}
.pill{top:478px;padding:14px 28px;border-radius:18px;background:rgba(11,18,32,.84);font:800 44px/1.1 J}.pill span{color:var(--a)}
.vis{top:572px;transform:scale(1.45);transform-origin:50% 0}
.sub{left:50px;right:50px;top:1215px;text-align:center;text-wrap:balance;font:800 58px/1.3 J;-webkit-text-stroke:10px #0B1220;paint-order:stroke fill}
.sub u{text-decoration:none;white-space:nowrap}
.sub b{display:inline-block;background:var(--a);color:#0B1220;-webkit-text-stroke:0;padding:0 14px 4px;border-radius:12px;transform:rotate(-1.5deg);box-shadow:0 6px 18px rgba(0,0,0,.4);background-size:100% 100%}
.sub .h{display:block;margin-top:14px;font:600 38px/1.25 J;-webkit-text-stroke:7px #0B1220}
.cta{padding:22px 40px;border-radius:44px;font:800 46px/1 J;box-shadow:0 12px 30px rgba(0,0,0,.35)}
.meter{display:flex;gap:8px;align-items:flex-end;padding:12px 20px;border-radius:16px;background:rgba(11,18,32,.84)}.meter i{display:block;width:34px;border-radius:5px}
.meter em{font:800 30px/1 J;font-style:normal;margin-left:10px;color:#FF5A4E}
.steps{display:flex;align-items:flex-end;padding:12px 20px;border-radius:16px;background:rgba(11,18,32,.84)}.steps i{display:block;width:60px;background:#fff;border-radius:4px 4px 0 0;margin-right:4px;font:800 22px/1 J;color:#111;text-align:center;font-style:normal;padding-top:6px}
.steps i.on{background:var(--a)}.steps em{font:800 30px/1 J;font-style:normal;color:var(--a);margin-left:12px;align-self:center}
.me{display:flex;align-items:center;gap:14px;padding:12px 24px;border-radius:16px;background:rgba(11,18,32,.84);font:800 32px/1 J}.me b{width:64px;height:64px;border-radius:50%;background:var(--a);color:#0B1220;display:flex;align-items:center;justify-content:center;font-size:26px}
.lines{left:0;right:0;top:1180px;text-align:center}.lines div{font:800 60px/1.35 J;-webkit-text-stroke:10px #0B1220;paint-order:stroke fill}
.lines b{display:inline-block;background:var(--a);color:#0B1220;-webkit-text-stroke:0;padding:0 14px 4px;border-radius:12px;transform:rotate(-1.5deg)}
.lines i{font-style:normal;color:#3DDC84}.lines .x{color:#FF5A4E}
""".replace("ACC", ACC)


def overlay():
    els, js = [], []
    A = js.append
    clip = lambda i, s, e, tr, inner: els.append(f'<div id="{i}" class="clip" data-start="{s:.3f}" data-duration="{max(.05, e - s):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    E = edl()
    fade = lambda cid, t: A(f'tl.to("#{cid} .layer > div", {{opacity: 0, duration: 0.12}}, {t - 0.12:.3f});')
    # hook (readable on frame 1) -> LEVEL reveal
    lv = T(1, 2.30)
    h_end = T(2, M[0]["t"]) - 0.06
    clip("hook", 0, lv, 2, '<div class="big c sh" style="top:262px;font-size:128px">1 WORD</div>'
                           '<div class="big c sh" style="top:410px;font-size:118px"><b>3 MEANINGS</b> 🤯</div>'
                           '<div class="pill c" id="hp" style="top:585px">Teesra wala <span>90% log</span> nahi jaante 👀</div>')
    A('tl.fromTo("#hook .big", {scale: 1.05}, {scale: 1, duration: 0.5, ease: "power2.out"}, 0);')
    A(f'tl.fromTo("#hp", {{scale: 1}}, {{scale: 1.06, duration: 0.18, yoyo: true, repeat: 1}}, {T(0, 4.20):.3f});')
    fade("hook", lv)
    clip("lvl", lv, h_end, 2, '<div class="pill c" id="lp" style="top:290px">Aaj ka word 👇</div><div class="big c sh" id="lb" style="top:370px;font-size:210px"><b>LEVEL</b></div>')
    A(f'tl.fromTo("#lb", {{opacity: 0, scale: 1.8, filter: "blur(12px)"}}, {{opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.3, ease: "power3.out"}}, {lv:.3f});')
    A(f'tl.fromTo("#lp", {{opacity: 0, y: -14}}, {{opacity: 1, y: 0, duration: 0.25}}, {lv + 0.1:.3f});')
    fade("lvl", h_end)
    # meanings
    for k, m in enumerate(M):
        s0 = h_end if k == 0 else E[m["seg"]]["start"]
        s1 = E[m["seg"]]["end"]
        t0, ex, hl, hi, lm = (T(m["seg"], m[x]) for x in ("t", "ex", "hl", "hi", "lm"))
        bar = '<div class="bar c sh" id="br%d">LEVEL ' % k + "".join(f'<i class="{"on" if j < k else ""}" id="b{k}{j}"></i>' for j in range(3)) + f' {k + 1}/3</div>'
        fs = min(158, int(1500 / (len(m["w"]) + 6.5)))
        clip(f"m{k}", s0, s1, 2, bar + f'<div class="big c sh" id="tt{k}" style="font-size:{fs}px">{m["w"]} <b>LEVEL</b></div>'
                                 f'<div class="pill c" id="mn{k}">= <span>{m["mh"]}</span> · {m["me"]}</div><div class="vis c" id="vs{k}">{m["vis"]}</div>'
                                 f'<div class="sub" id="sb{k}">{m["en"]}<span class="h" id="hi{k}">{m["hin"]}</span></div>')
        A(f'tl.fromTo("#br{k}", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {s0:.3f});')
        A(f'tl.fromTo("#b{k}{k}", {{background: "rgba(255,255,255,.35)"}}, {{background: "{ACC}", duration: 0.3}}, {t0:.3f});')
        A(f'tl.fromTo("#tt{k}", {{opacity: 0, scale: 1.6, filter: "blur(10px)"}}, {{opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.28, ease: "power3.out"}}, {t0 - 0.05:.3f});')
        A(f'tl.fromTo("#sb{k}", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}}, {ex - 0.05:.3f});')
        A(f'tl.fromTo("#sb{k} b", {{backgroundColor: "rgba(0,0,0,0)", color: "#ffffff", scale: 1}}, {{backgroundColor: "{ACC}", color: "#0B1220", scale: 1.08, duration: 0.2, ease: "back.out(3)"}}, {hl:.3f});')
        A(f'tl.to("#sb{k} b", {{scale: 1, duration: 0.2}}, {hl + 0.2:.3f});')
        A(f'tl.fromTo("#hi{k}", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {hi:.3f});')
        A(f'tl.fromTo("#mn{k}", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}}, {lm:.3f});')
        A(f'tl.fromTo("#vs{k}", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1.45, duration: 0.35, ease: "back.out(2)"}}, {lm + 0.25:.3f});')
        if k == 0:
            A(f'tl.fromTo("#vs0 .meter i", {{scaleY: 0, transformOrigin: "50% 100%"}}, {{scaleY: 1, duration: 0.18, stagger: 0.1}}, {lm + 0.4:.3f});')
        if k == 1:
            A(f'tl.fromTo("#vs1 .steps i", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.2, stagger: 0.15}}, {lm + 0.4:.3f});')
        if k == 2:
            A(f'tl.fromTo("#vs2 .me b", {{rotation: -180, scale: 0}}, {{rotation: 0, scale: 1, duration: 0.4, ease: "back.out(2)"}}, {lm + 0.4:.3f});')
        fade(f"m{k}", s1)
    # recap (take 5)
    s0, s1 = E[5]["start"], E[5]["end"]
    stack = "".join(f'<div class="big c sh" id="rk{i}" style="top:{262 + i * 116}px;font-size:90px">{i + 1}. {m["w"]} <b>LEVEL</b></div>' for i, m in enumerate(M))
    clip("rec", s0, s1, 2, stack + '<div class="lines" id="ln"><div id="l0">Same pronunciation <i>✓</i></div><div id="l1">Same spelling <i>✓</i></div>'
                                   '<div id="l2">Meaning <b>ALAG</b> <span class="x">✗</span></div></div>')
    A(f'tl.fromTo("#rec .big", {{opacity: 0, x: -30}}, {{opacity: 1, x: 0, duration: 0.25, stagger: 0.12}}, {s0:.3f});')
    for j, s in enumerate((4.16, 5.98, 7.44)):
        A(f'tl.fromTo("#l{j}", {{opacity: 0, scale: 1.3}}, {{opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)"}}, {T(5, s) - 0.05:.3f});')
    fade("rec", s1)
    # series line -> follow nudge
    s0, s1 = E[6]["start"], E[6]["end"]
    clip("ser", s0, s1, 2, '<div class="big c sh" id="sr" style="top:300px;font-size:120px">WORD <b>SERIES</b> 📚</div>'
                           '<div class="pill c" id="sp" style="top:450px">Part 1 · <span>LEVEL</span> · roz ek naya word</div>'
                           '<div class="cta c" id="nd" style="top:1240px;background:#E1306C">🔔 Follow karo · miss mat karna</div>')
    A(f'tl.fromTo("#sr", {{opacity: 0, scale: 1.4}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "power3.out"}}, {s0:.3f});')
    A(f'tl.fromTo("#sp", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.25}}, {s0 + 0.2:.3f});')
    A(f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {T(6, 1.95):.3f});')
    A(f'tl.to("#nd", {{scale: 1.06, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut"}}, {T(6, 2.6):.3f});')
    fade("ser", s1)
    # end screen over her blurred last frame
    s = CLIP
    stack = "".join(f'<div class="big c sh" style="top:{262 + i * 118}px;font-size:90px">{i + 1}. {m["w"]} <b>LEVEL</b></div>' for i, m in enumerate(M))
    clip("end", s, DUR + 0.1, 3, f'{stack}'
         f'<div class="cta c" id="c1" style="top:1080px;background:{ACC};color:#0B1220">Apna sentence comment karo 👇</div>'
         '<div class="cta c" id="fb" style="top:1200px;background:#E1306C">👉 Follow karo · roz ek naya word</div>'
         '<div id="hd" style="left:720px;top:1250px;font:96px/1 sans-serif">👆</div>')
    js.extend([f'tl.fromTo("#end .big", {{opacity: 0, x: -30}}, {{opacity: 1, x: 0, duration: 0.25, stagger: 0.15}}, {s:.3f});',
               f'tl.fromTo("#c1", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 0.9:.3f});',
               f'tl.fromTo("#fb", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 1.7:.3f});',
               f'tl.fromTo("#hd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 2.4:.3f});',
               f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.95:.3f});',
               f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💙", backgroundColor: "#0B1220"}}, {s + 3.05:.3f});',
               f'tl.to("#hd", {{opacity: 0, duration: 0.3}}, {s + 3.4:.3f});'])
    page = f'''<!doctype html><html><head><meta charset="utf-8"><script src="vendor/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="2160" data-height="3840" data-fps="30"><div id="stage">
{chr(10).join(els)}
</div></div><script>window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;</script></body></html>'''
    (HERE / "overlay" / "index.html").write_text(page)


def compose():
    W, H = 2160, 3840
    ins, parts = [], []
    for i, e in enumerate(edl()):
        z = e["z"]
        ins += ["-ss", f"{e['a']}", "-t", f"{e['n'] / FPS + 0.3:.3f}", "-i", str(RAW / f"take_{e['take']}.mov")]
        parts.append(f"[{i}:v]fps={FPS},crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:ih*{FACE_Y}-ih/{z}*{FACE_Y},scale={W}:{H}:flags=lanczos,setsar=1,{GRADE},"
                     f"trim=end_frame={e['n']},setpts=PTS-STARTPTS," + BEAUTY.format(i=f"g{i}") + f",format=yuv420p[v{i}]")
    k = len(SEGS)
    fc = (";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},"
          f"gblur=sigma=34:enable='gte(t,{CLIP:.3f})',eq=brightness=-0.06:enable='gte(t,{CLIP:.3f})',format=yuv420p[b];"
          f"[{k}:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / "nikita16_v2_4k.mp4"; out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ins, "-c:v", "libvpx-vp9", "-i", str(HERE / "build" / "overlay_2160.webm"), "-i", str(HERE / "build" / "mix.wav"),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "5.2",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart",
                    "-t", f"{DUR:.3f}", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "all":
        voice(); overlay(); cues(); print("clip", CLIP, "dur", DUR)
    else:
        {"voice": voice, "overlay": overlay, "cues": cues, "compose": compose}[c]()
