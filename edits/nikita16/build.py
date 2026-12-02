"""Nikita 16 -- "LEVEL: 1 word, 3 meanings" (word series, part 1), 2 Dec.

User: drop take 1 (slow intro), open straight on take 2's second line "Ek word lekin 3 alag meanings", then
"Aaj hum aisa hi ek word seekhenge: Level", then the explanation from takes 3-6. "Second," / "Third," are cut so the two
meanings flow as #1 and #2. Her first meaning was never recorded, so the 3rd slot stays a "?" and becomes the comment
question on the end screen ("Teesra meaning kya hai? Comment karo").
Teaching style (Nikita 13 rule): Plus Jakarta Sans only, white text + shadow on the wall above her head, white card at
chest with black text, ONE accent (yellow #FFD43B). No grade. Follow nudge on her "series" line + end follow tap.
Fonts: edits/nikita14/board/fonts -> overlay/fonts. GSAP: node_modules/gsap/dist -> overlay/vendor.

  python3 -I build.py all  ->  python3 -I mix.py  ->  hyperframes render overlay  ->  python3 -I build.py compose
"""
import json, subprocess, sys, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "footage" / "nikita16" / "raw"
FPS, SR, TAIL = 30, 48000, 4.6
# (take, in, out) -- edges sit in silences measured from the audio energy (never inside a word)
SEGS = [(2, 2.94, 5.30), (2, 0.15, 2.58), (3, 0.80, 10.65), (4, 0.65, 9.75), (5, 0.00, 8.10), (6, 0.05, 5.40)]


def edl():
    out, t = [], 0.0
    for i, (tk, a, b) in enumerate(SEGS):
        n = round((b - a) * FPS)
        out.append(dict(i=i, take=tk, a=a, n=n, start=t, end=t + n / FPS)); t += n / FPS
    return out


def T(seg, s):
    e = edl()[seg]
    return round(e["start"] + s - e["a"], 3)


CLIP = edl()[-1]["end"]; DUR = CLIP + TAIL
# meanings: (seg, title onset, example onset, highlight onset, hindi onset, "level means" onset, end-of-seg)
M = [dict(seg=2, t=1.02, ex=1.90, hl=3.56, hi=4.47, lm=7.08, title=("NEXT", "LEVEL"), em="🪜", mean="agla padaav · next stage",
          en='I think I am ready for the <b>next level</b>.', hin="Main agle stage ke liye ready hoon."),
     dict(seg=3, t=0.98, ex=1.86, hl=2.20, hi=4.47, lm=7.38, title=("PERSONAL", "LEVEL"), em="🙋‍♀️", mean="apna nazariya · own view",
          en='On a <b>personal level</b>, I agree with you.', hin="Personally main aapse agree karti hoon.")]


def voice():
    (HERE / "build").mkdir(exist_ok=True)
    parts = []
    for e in edl():
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{e['a']}", "-i", str(RAW / f"take_{e['take']}.mov"), "-t", f"{e['n'] / FPS:.4f}",
                              "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(pcm, np.float32).reshape(-1, 2).copy()[:int(round(e["n"] / FPS * SR))]
        x = np.vstack([x, np.zeros((int(round(e["n"] / FPS * SR)) - len(x), 2), np.float32)])
        f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        parts.append(x)
    a = np.vstack(parts + [np.zeros((int(TAIL * SR), 2), np.float32)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(HERE / "build" / "voice_raw.wav")], input=a.tobytes(), check=True)


def cues():
    fx = []
    for e in edl()[1:]:
        fx.append(dict(name="whoosh-short", t=round(e["start"] - 0.08, 3), gain=0.5, lu=-16))
    fx.append(dict(name="pop", t=T(0, 4.20), lu=-13))                 # "three" -> 3 tiles
    fx.append(dict(name="impact-bass-1", t=T(1, 2.30), lu=-12))       # "Level"
    for m in M:
        fx.append(dict(name="pop", t=T(m["seg"], m["t"]), lu=-12))     # meaning title
        fx.append(dict(name="click-soft", t=T(m["seg"], m["ex"]), lu=-14))  # example card
        fx.append(dict(name="ping", t=T(m["seg"], m["lm"]), lu=-15))  # meaning tile unlocks
    fx.append(dict(name="click-soft", t=T(4, 4.16), lu=-15)); fx.append(dict(name="click-soft", t=T(4, 5.98), lu=-15))
    fx.append(dict(name="pop", t=T(4, 7.44), lu=-14))
    fx.append(dict(name="ping", t=T(5, 2.04), lu=-15))                # follow nudge on "series"
    fx.append(dict(name="whoosh-short", t=round(CLIP - 0.05, 3), lu=-14))
    fx.append(dict(name="click", t=round(CLIP + 3.0, 3), lu=-14))      # follow tap
    fx.append(dict(name="chime", t=round(CLIP + 3.1, 3), lu=-14))
    fx.sort(key=lambda x: x["t"])
    json.dump({"duration": round(DUR, 3), "sfx": fx}, open(HERE / "build" / "cues.json", "w"), indent=1)


CSS = """
@font-face { font-family: J; src: url(fonts/pjs800.woff2); font-weight: 800; }
@font-face { font-family: J; src: url(fonts/pjs600.woff2); font-weight: 600; }
:root { --y: #FFD43B; --sh: 0 2px 3px rgba(0,0,0,.55), 0 8px 26px rgba(0,0,0,.5); }
html, body { margin: 0; background: transparent; }
#root { position: relative; width: 2160px; height: 3840px; overflow: hidden; }
#stage { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform: scale(2); transform-origin: 0 0; font-family: J; color: #fff; }
.clip, .layer { position: absolute; inset: 0; } .layer > div { position: absolute; }
.c { left: 0; right: 0; margin: 0 auto; width: fit-content; text-align: center; }
.sh { text-shadow: var(--sh); }
.hk { top: 272px; font: 800 74px/1.08 J; letter-spacing: -1px; }
.hk .b, .tt .b, .big .b { display: inline-block; padding: 2px 18px 6px; border-radius: 14px; background: var(--y); color: #111; text-shadow: none; }
.tiles { top: 470px; display: flex; gap: 22px; }
.tile { width: 150px; height: 112px; border-radius: 22px; background: rgba(255,255,255,.16); border: 3px solid rgba(255,255,255,.75);
        display: flex; align-items: center; justify-content: center; font: 800 56px/1 J; box-shadow: 0 8px 24px rgba(0,0,0,.3); }
.tile small { font: 800 24px/1 J; position: absolute; margin: -78px 0 0 -100px; opacity: .8; }
.tile.on { background: var(--y); color: #111; border-color: var(--y); }
.big { top: 610px; font: 800 120px/1 J; letter-spacing: 2px; }
.chip { top: 262px; padding: 9px 22px; border-radius: 24px; background: rgba(0,0,0,.5); font: 800 28px/1 J; letter-spacing: 3px; }
.chip b { color: var(--y); }
.tt { top: 330px; font: 800 82px/1.05 J; } .tt .em { font: 76px/1 sans-serif; margin-left: 10px; }
.mn { top: 470px; font: 600 44px/1.2 J; } .mn b { font-weight: 800; color: var(--y); }
.card { left: 80px; right: 80px; top: 1150px; padding: 28px 34px 26px; border-radius: 30px; background: #fff; color: #111;
        box-shadow: 0 14px 40px rgba(0,0,0,.35); text-align: center; }
.card .en { font: 800 44px/1.25 J; } .card .en b { background: linear-gradient(transparent 12%, var(--y) 12%, var(--y) 92%, transparent 92%); background-size: 0% 100%; background-repeat: no-repeat; padding: 0 4px; }
.card .hi { margin-top: 14px; font: 600 34px/1.25 J; color: #6B7280; }
.ul { position: relative; display: inline-block; }
.rc { top: 1150px; left: 110px; right: 110px; padding: 24px 30px; border-radius: 30px; background: #fff; color: #111; box-shadow: 0 14px 40px rgba(0,0,0,.35); }
.rc div { display: flex; justify-content: space-between; font: 800 44px/1.5 J; } .rc div i { font-style: normal; color: #16A34A; } .rc div.x i { color: #DC2626; }
.nudge { top: 1160px; padding: 18px 34px; border-radius: 40px; background: #E1306C; font: 800 44px/1.1 J; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
.nudge small { display: block; margin-top: 6px; font: 600 30px/1 J; opacity: .9; }
.end { left: 90px; right: 90px; top: 300px; padding: 34px 36px; border-radius: 34px; background: #fff; color: #111; box-shadow: 0 18px 50px rgba(0,0,0,.4); }
.end h3 { margin: 0 0 18px; font: 800 64px/1 J; text-align: center; } .end h3 .b { background: var(--y); padding: 0 14px; border-radius: 12px; }
.end .r { display: flex; align-items: center; gap: 20px; padding: 16px 0; border-top: 2px solid #EEE; font: 800 44px/1.15 J; }
.end .r .n { flex: 0 0 64px; height: 64px; border-radius: 16px; background: #111; color: var(--y); display: flex; align-items: center; justify-content: center; font-size: 38px; }
.end .r small { display: block; font: 600 32px/1.2 J; color: #6B7280; } .end .r.q { color: #9CA3AF; } .end .r.q .n { background: var(--y); color: #111; }
.cta { padding: 20px 36px; border-radius: 40px; font: 800 46px/1 J; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
.hand { font: 96px/1 sans-serif; }
"""


def overlay():
    els, js = [], []
    A = js.append
    clip = lambda i, s, e, tr, inner: els.append(f'<div id="{i}" class="clip" data-start="{s:.3f}" data-duration="{max(.05, e - s):.3f}" data-track-index="{tr}"><div class="layer">{inner}</div></div>')
    E = edl()
    # --- hook (frame 1 readable) + LEVEL reveal: seg 0-1
    h_end = T(2, M[0]["t"]) - 0.05  # LEVEL stays up until meaning 1 pops
    tiles = "".join(f'<div class="tile" id="tl{k}"><small>{k + 1}</small>?</div>' for k in range(3))
    clip("hook", 0, h_end, 2, f'<div class="hk c sh" id="hk">1 WORD = <span class="b">3 MEANINGS</span> 🤯</div>'
                              f'<div class="tiles c" id="tls">{tiles}</div><div class="big c sh" id="bg"><span class="b">LEVEL</span></div>')
    A('tl.fromTo("#hk", {scale: 1.04}, {scale: 1, duration: 0.6, ease: "power2.out"}, 0);')
    A(f'tl.fromTo("#tls .tile", {{opacity: 0, y: 30, scale: 0.7}}, {{opacity: 1, y: 0, scale: 1, duration: 0.3, stagger: 0.12, ease: "back.out(2.2)"}}, {T(0, 4.15):.3f});')
    lv = T(1, 2.30)
    A(f'tl.fromTo("#bg", {{opacity: 0, scale: 1.8, filter: "blur(12px)"}}, {{opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.3, ease: "power3.out"}}, {lv:.3f});')
    A(f'tl.to("#hook .layer > div", {{opacity: 0, duration: 0.12}}, {h_end - 0.12:.3f});')
    A('tl.set("#bg", {opacity: 0}, 0);')
    # --- meanings
    for k, m in enumerate(M):
        s0, s1 = (h_end if k == 0 else E[m["seg"]]["start"]), E[m["seg"]]["end"]
        t0, ex, hl, hi, lm = (T(m["seg"], m[x]) for x in ("t", "ex", "hl", "hi", "lm"))
        a, b = m["title"]
        clip(f"m{k}", s0, s1, 2, f'<div class="chip c" id="ch{k}">LEVEL · MEANING <b>{k + 1}</b> / 3</div>'
                                 f'<div class="tt c sh" id="tt{k}">{a} <span class="b">{b}</span><span class="em">{m["em"]}</span></div>'
                                 f'<div class="mn c sh" id="mn{k}">= <b>{m["mean"].split(" · ")[0]}</b> · {m["mean"].split(" · ")[1]}</div>'
                                 f'<div class="card" id="cd{k}"><div class="en">{m["en"]}</div><div class="hi" id="hi{k}">{m["hin"]}</div></div>')
        A(f'tl.fromTo("#ch{k}", {{opacity: 0, y: -14}}, {{opacity: 1, y: 0, duration: 0.25}}, {s0:.3f});')
        A(f'tl.fromTo("#tt{k}", {{opacity: 0, scale: 1.6, filter: "blur(10px)"}}, {{opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.28, ease: "power3.out"}}, {t0 - 0.05:.3f});')
        A(f'tl.fromTo("#cd{k}", {{opacity: 0, y: 40, scale: 0.95}}, {{opacity: 1, y: 0, scale: 1, duration: 0.32, ease: "back.out(1.6)"}}, {ex - 0.05:.3f});')
        A(f'tl.to("#cd{k} .en b", {{backgroundSize: "100% 100%", duration: 0.35, ease: "power2.out"}}, {hl:.3f});')
        A(f'tl.fromTo("#hi{k}", {{opacity: 0}}, {{opacity: 1, duration: 0.3}}, {hi:.3f});')
        A(f'tl.set("#mn{k}", {{opacity: 0}}, 0);')
        A(f'tl.fromTo("#mn{k}", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.3, ease: "power3.out"}}, {lm:.3f});')
        A(f'tl.to("#m{k} .layer > div", {{opacity: 0, duration: 0.12}}, {s1 - 0.12:.3f});')
    # --- recap line (seg 4): same spelling / same pronunciation / meaning alag
    s0, s1 = E[4]["start"], E[4]["end"]
    rows = [("Same pronunciation", "✓", 4.16, ""), ("Same spelling", "✓", 5.98, ""), ("Meaning", "ALAG ✗", 7.44, "x")]
    clip("rec", s0, s1, 2, '<div class="hk c sh" id="rh">1 WORD · <span class="b">LEVEL</span></div>'
                           '<div class="rc" id="rcb">' + "".join(f'<div class="{c}" id="rr{j}"><span>{a}</span><i>{b}</i></div>' for j, (a, b, t, c) in enumerate(rows)) + '</div>')
    A(f'tl.fromTo("#rh", {{opacity: 0, y: -16}}, {{opacity: 1, y: 0, duration: 0.3}}, {s0:.3f});')
    A(f'tl.fromTo("#rcb", {{opacity: 0, y: 40}}, {{opacity: 1, y: 0, duration: 0.3, ease: "back.out(1.6)"}}, {T(4, 4.10):.3f});')
    for j, (a, b, t, c) in enumerate(rows):
        A(f'tl.fromTo("#rr{j}", {{opacity: 0.0, x: -20}}, {{opacity: 1, x: 0, duration: 0.25}}, {T(4, t) - 0.05:.3f});')
    A(f'tl.to("#rec .layer > div", {{opacity: 0, duration: 0.12}}, {s1 - 0.12:.3f});')
    # --- series line (seg 5) -> follow nudge
    s0, s1 = E[5]["start"], E[5]["end"]
    clip("ser", s0, s1, 2, '<div class="hk c sh" id="sh1">WORD SERIES · <span class="b">PART 1</span> 📚</div>'
                           '<div class="nudge c" id="nd">🔔 Follow karo<small>roz ek naya word · daily English</small></div>')
    A(f'tl.fromTo("#sh1", {{opacity: 0, y: -16}}, {{opacity: 1, y: 0, duration: 0.3}}, {s0:.3f});')
    A(f'tl.fromTo("#nd", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {T(5, 1.95):.3f});')
    A(f'tl.to("#nd", {{scale: 1.06, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut"}}, {T(5, 2.5):.3f});')
    A(f'tl.to("#ser .layer > div", {{opacity: 0, duration: 0.12}}, {s1 - 0.12:.3f});')
    # --- end screen over her blurred last frame
    s = CLIP
    clip("end", s, DUR + 0.1, 3,
         '<div class="end" id="ec"><h3><span class="b">LEVEL</span> · 3 meanings</h3>'
         '<div class="r"><span class="n">1</span><div>Next level<small>= agla padaav</small></div></div>'
         '<div class="r"><span class="n">2</span><div>Personal level<small>= apna nazariya</small></div></div>'
         '<div class="r q"><span class="n">3</span><div>? ? ?<small>Teesra meaning aap batao</small></div></div></div>'
         '<div class="cta c" id="c1" style="top:1000px;background:var(--y);color:#111">Teesra meaning? Comment karo 👇</div>'
         '<div class="cta c" id="fb" style="top:1120px;background:#E1306C;color:#fff">👉 Follow karo · roz ek naya word</div>'
         '<div class="hand" id="hd" style="left:690px;top:1165px">👆</div>')
    js.extend([f'tl.fromTo("#ec", {{opacity: 0, y: 40, scale: 0.94}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)"}}, {s:.3f});',
               f'tl.fromTo("#ec .r", {{opacity: 0, x: -24}}, {{opacity: 1, x: 0, duration: 0.25, stagger: 0.15}}, {s + 0.3:.3f});',
               f'tl.fromTo("#c1", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 1.0:.3f});',
               f'tl.fromTo("#fb", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)"}}, {s + 1.8:.3f});',
               f'tl.fromTo("#hd", {{opacity: 0, x: 140, y: 140}}, {{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.out"}}, {s + 2.4:.3f});',
               f'tl.to("#fb", {{scale: 0.92, duration: 0.08, yoyo: true, repeat: 1}}, {s + 2.95:.3f});',
               f'tl.set("#fb", {{textContent: "Following ✓ · see you tomorrow 💛", backgroundColor: "#111827"}}, {s + 3.05:.3f});',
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
        ins += ["-ss", f"{e['a']}", "-t", f"{e['n'] / FPS + 0.3:.3f}", "-i", str(RAW / f"take_{e['take']}.mov")]
        parts.append(f"[{i}:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p,trim=end_frame={e['n']},setpts=PTS-STARTPTS[v{i}]")
    k = len(SEGS)
    fc = (";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},"
          f"gblur=sigma=34:enable='gte(t,{CLIP:.3f})',eq=brightness=-0.05:enable='gte(t,{CLIP:.3f})',format=yuv420p[b];"
          f"[{k}:v]format=yuva420p[o];[b][o]overlay=0:0:format=yuv420,format=yuv420p[v]")
    out = HERE / "renders" / "nikita16_4k.mp4"; out.parent.mkdir(exist_ok=True)
    pv = "--preview" in sys.argv
    if pv:
        out = HERE / "renders" / "nikita16_preview.mp4"; fc = fc.replace("[v]", "[v0p];[v0p]scale=1080:1920[v]") if False else fc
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
