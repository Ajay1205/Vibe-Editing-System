# Vibe Editing System

Talking-head video editing with HyperFrames, following the Ideabro Studio "Vibe Editing System" guide:
transcribe -> pull frames -> beat sheet (wait for OK) -> rough cut -> effects -> snapshot -> render.

## Cloud environment notes (verified 2026-10-17)

- Prefix every `npx hyperframes` command with
  `NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt`, or model downloads fail with "fetch failed".
- cdn.jsdelivr.net is blocked. The render browser can't load GSAP from it and fails with
  `sub_timeline_script_failure`. Copy `node_modules/gsap/dist/gsap.min.js` into the project's `vendor/`
  folder and point the `<script src>` at it. Load any other CDN library from npm the same way.
- Transcription: `hyperframes transcribe <video> --engine parakeet` (word timings to `transcript.json`).
  Fix the spelling of names afterwards. Parakeet misspells them, e.g. "Ajay" -> "Adjay", "Ideabro" -> "IdeaBro".
- faster-whisper can't decode files here (PyAV 19 clash). Decode with ffmpeg to 16 kHz mono float32 and pass the array.
- Before building, re-encode phone footage with regular keyframes, or seeks freeze:
  `ffmpeg -i take.mp4 -c:v libx264 -r 30 -g 30 -keyint_min 30 -movflags +faststart -c:a copy take.cfr.mp4`
- No GPU. `remove-background` runs at about 1.4 fps at 1080p. Cut out only the sections that need it.
- No empty-room shot? Run `python3 -I tools/make_clean_plate.py take.mp4 take.fg.webm -o clean_plate.png`
  (the cutout comes from remove-background). Check `never_uncovered_pct` in its output.
- Installs live only in this container. In a new session, reinstall with `npm ci`,
  `pip3 install --break-system-packages faster-whisper opencv-python-headless onnxruntime`,
  `npx hyperframes browser ensure` and `npx hyperframes models install parakeet`.
- Don't commit raw footage or renders.

## Fresh-session rebuild (verified 2026-11-18, Nikita 6 rebuilt end to end)

- Raw takes live in Google Drive (`Insta English Account/Raw Videos/<Name> Raw Videos/Video N...`). The environment
  allows drive.google.com and drive.usercontent.google.com, so download link-shared files with
  `curl -L "https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t"` (the Drive
  connector's download returns base64 and is unusable for video). Put them in `footage/<edit>/raw/` under the names
  the edit's scripts expect (e.g. `footage/nikita6/raw/nikita_6.1.mov`).
- mix.py reads SFX from `~/.claude/skills/media-use/audio/assets/sfx`. After `npm ci`, link it:
  `ln -sfn "$PWD/node_modules/hyperframes/dist/skills/media-use" ~/.claude/skills/media-use`.
- `edits/*/overlay/fonts/` is git-ignored: copy the edit's fonts from `board/fonts/` into `overlay/fonts/` before
  rendering the overlay.
- Overlay render: `npx hyperframes render overlay --format webm -o build/overlay_v1_<1080|2160>.webm` (from the edit
  folder, with the proxy env vars above), then `mix.py` and `compose.py v1 [--preview]`.
- skia-python (used by some toolkit scripts) needs `apt-get install -y libegl1 libgl1 libfontconfig1`.

## GitHub is for the English-speaking account only (user rule)

This repo and its GitHub remote hold ONLY the English-speaking account's work (Nikita, Manisha). One-off client jobs
for other brands stay entirely local: work in a git-ignored folder (`footage/<client>/`), never commit or push their
scripts, notes or renders, and don't mention them in this file.

## Quality bar (non-negotiable, set by the user)

No compromise on video quality, sound, transitions, captions or sound effects.
- Picture: cut and zoom straight from the raw 4K files (Lanczos), deliver 2160x3840, H.264 CRF 15. Never re-encode a
  delivered file to make a new one; rebuild from the raw footage.
- Captions: render the HyperFrames layer natively at 4K for masters (1080p only for previews).
- Sound: voice is the hero at -14 LUFS; effects levelled by perceived loudness (EBU R128 momentary) to about her speaking
  level; true peak at or below -1.5 dBFS after AAC. Check with `ffmpeg -af ebur128=peak=true`.
- Safe zone (1080x1920 stage): nothing in the top 250 px, the bottom 320 px or 120 px each side. Never cover her face.
- Before sending any render: decode the whole file, check loudness and peaks, and look at frames at every caption beat.
- Never put a full colour filter on the speaker as part of a design (sepia/warm tint + dark vignette over the whole frame was
  called "so bad, it puts a full filter on her", 28 Dec). Style lives in the graphics; her picture stays as shot.
- Never let two encodes write the same output file; wait loops must not `pgrep` their own command line.

## Where final videos go

Final masters go, untouched (no re-encode, no size reduction), into the speaker's Google Drive folder:
- Nikita: https://drive.google.com/drive/folders/18O_CX2kY7W_qWNL5P_cW8LlSi1v1QAod (folder id 18O_CX2kY7W_qWNL5P_cW8LlSi1v1QAod)
- Manisha: folder link to come from the user. (Manisha 7 was shared from a Drive file owned by another account.)
The Drive connector only uploads content passed inline (fine for small files, not for 4K videos of hundreds of MB), so
send the master in chat and the user drags it into the folder. Never shrink a master to make it fit an upload path.
Chat file limit is 400 MiB. A bigger master (Nikita 6: 426 MiB at CRF 15; slower x264 presets don't shrink it) is split
losslessly at a keyframe (`ffmpeg -i m.mp4 -c copy -map 0 -f segment -segment_times <t> -reset_timestamps 1 m_part%d.mp4`),
checked by rejoining (concat demuxer) and comparing the video MD5 with the master, then sent as parts.
BUT a Reel must be ONE file (user, 18 Nov: "it will go on Instagram, I cannot upload it in 2 parts"). For a reel master
over the limit, encode the final composite at CRF 16 instead (`compose.py v1 --crf 16`; Nikita 6: 361 MiB, -15 %),
built from the same 4K base + caption layer, never from the delivered file. Parts are only for non-reel deliveries.

## Approved style: Nikita 3 "version 2" (`edits/nikita3`)

The reference for future reels in this account.
- Raw framing, light punch-ins (1.07-1.12x) on the hook, each word title and the word inside each example; face never lifted.
- Captions above her head (y 262-850): Bricolage Grotesque + Poppins Italic for Hinglish; white / electric lime #D7FF3F /
  coral #FF7A59 / peach #FFE2CF on soft dark glass; words blur in one by one; keyword turns lime when it is spoken;
  lime light-sweep transitions between sections; small top chip "1/3 Word Meaning" after each title.
- Hinglish in Roman script ("Yaad rakhiye"), key captions only, never full subtitles.
- Sound: no music; whoosh per section, pop/ping on each example keyword, hits on "better" and "confident", click on the
  comment tap; the user's riser (assets/user/riser_user.mp3) only at its crest (0:02-0:03) and its last 2 s at the end;
  first 2 s voice only.
- Build: `edits/nikita3/build_all.sh` (preview, then 4K master).

## Approved style: Manisha 3 "Chat Pop" (`edits/manisha3`)

Each video gets a NEW presentation style; only the core rules above carry over. Learned from this one:
- Chat theme for a WhatsApp-replies lesson: notification cards (typing dots, ticks turning blue), ONE reply at a time,
  Hinglish meaning OUTSIDE the card with key words on pink pills; Plus Jakarta Sans + Caveat; mint/teal/cream + pink.
- Text sits straight on the wall with a strong soft shadow. The user disliked solid coloured panels behind Hinglish.
- Pink-peach light-leak bloom transitions (light-style transitions are liked).
- Pacing: keep natural pauses for learners (shorten only long ones), but cut moments where the speaker looks
  down or away, and end right after the last word. Never cut into a word to hit an exact time.
- Readable on a phone but not oversized: modest sizes, contrast from shadows rather than big fonts.
- Manisha's Drive folder: not shared yet; she gets the master from chat.

## Template: "Situation Series" (`edits/nikita4`, v3 "Close & Bold")

The user wants this as the reusable template for all situation-based videos (restaurant, airport, hospital...).
New video: copy `edits/nikita4`, point `edl.py` at the new footage (CLIPS, EXCLUDE, HOLD_AFTER), then edit only
the CONTENT block of `cues.py` (series banner, hook lines, situations with word times and sticker emoji, recap,
CTA ideas) and run `build_all.sh`.
- The v2 "restaurant menu/ticket" look (wide shot, small text on the wall far above her head, cream tickets,
  letter board) was called boring and unappealing. Kept only as `build_overlay_v2_menu.py`; don't go back to it.
- Picture: shots from `cues.json` cut between mid (1.30x), ask (1.46x, on "English mein kaise bologe?") and
  close (1.68x, on every English line), each slowly pushing in 3.5%; warm edge flash on close cut-ins.
- Captions big and bold at CHEST level (y 1100-1600), like the reference reels; question title ("Restaurant mein / English kaise bolein?", user picked it over a label pill) + progress
  dots at the top; a big emoji sticker pops beside her head for each situation.
- Hindi need: big white Outfit 64 px, heavy shadow, NO panel (the user dislikes panels behind Hinglish).
  English line: butter-yellow card, maroon Outfit 900, key words on a tomato pill, "please" green + "🙏 polite".
- Reading time: keep her whole pause after each English line (HOLD_AFTER) and hold the card READ_HOLD (0.7 s)
  into the next situation. The user flagged a line that was gone half a second after she finished.
- Sound: no long or bright rings (the desk bell and receipt printer were "unbearable"). Pop when the English
  card lands, a soft synthesised cha-ching plus flying 💸 on money moments, quiet whooshes, the riser rules as before.

### Situation Series: Manisha 4 (`edits/manisha4`, bank English)
- Same template; palette from the footage (her navy top + warm lamp): ivory cards, navy ink, royal-blue key words
  on a soft gold marker, gold light sweeps, gold neon. The user asked: same placements and fonts, only colours change
  per reel.
- `cues.py` here is the multi-clip version of the content file: every situation, the recap and the CTA name their
  own clip. Optional per situation: `tag` (e.g. "⭐ IMPORTANT") and `hi2`/`hi2_t` (the Hindi meaning she gives after
  the English line). Use this version for new reels.
- Manisha's voice is more dynamic: loudnorm target -13.1 lands the limited mix at about -14 LUFS.

## Approved style: Manisha 5 "Pep Talk" (`edits/manisha5`, cheer-up / motivation sentences)

User reaction: "Looks amazing". Designed from a style board first (`edits/manisha5/board`).
- Palette from the footage (navy top + warm lamp): navy #1B2340, cream #FFF8EE, sunflower #FFC94A, apricot #FF9E6B,
  rose #FF7E9D. Fraunces (soft serif) for English and titles, Nunito (italic) for Hinglish and labels.
- A MOOD meter at the top fills from 😔 to 🤩 as each sentence is taught (ties the lesson together).
- English line in a cream speech bubble; key word gets a hand-drawn sunflower underline that draws in as she says it;
  Hinglish line on the wall above (white italic, shadow, no panel). Optional "more natural" upgrade swaps the bubble.
- One motion graphic per sentence (sun rays, floating hearts, 💪 pop, 👏 + confetti); hook rain cloud turns into a sun.
- "Sunrise glow" transitions (golden bloom + soft rays) on section cuts; soft chime per English line, sparkle when
  the meter rises; camera glides mid (1.24x) -> close (1.40x) with her face at 60% height so captions sit above her.

## Approved style: Nikita 6 "WH Family" (`edits/nikita6`, a set of words taught as a family)

Board: `edits/nikita6/board`. Cocoa #4A2E22 / latte #FFF4E6 / heart red #E8475A, one pastel per word; Baloo 2 (English)
+ Quicksand (Hinglish).
- Squircle tiles, one per word: locked "?" in the hook, then each flips "?" -> Hindi -> English as she says it.
- Examples: mini family bar at the top (full words) lights the current word; Hindi question on the wall; English question
  on a latte card with the word as a coloured chip; "QUESTION LEADER = FIRST WORD" below. Quiz card with a blank "?"
  chip + "Comment karo!" for engagement; ending 🔖 "Save karo!" + recap strip.
- "Tile shuffle" transitions (pastel columns sweep up) on section cuts, soft warm flash on other jump cuts.
- Sound: soft marimba notes (make_sfx.py) for the tiles. The user found the synthesised paper-flick/card-flip
  sound "very annoying"; never use it again.

### Nikita 6 cutaways (19 Nov): grown-up animated scenes on every example
- On each example's Hindi question the picture cuts to a 1.3-2 s animated scene (no AI apps: built in code with
  HyperFrames, `anim/make_scenes_grown.py`, rendered to `footage/nikita6/broll/*_v2_anim.mp4`) and the question pops
  BIG in the middle word by word with the WH word on a heart-red chip; back on her (0.1 s before the English card)
  the small caption returns. `cues.py` EXAMPLES[].broll + kw drive it; `compose.py` lays the clips with hard cuts.
- Audience is 20+: the first cartoon set (clock with eyes-and-bounce style, waving teacher, 👀) felt childish and was
  replaced by GROWN-UP scenes: real adult moments (food-delivery order, desk from above, family chat, class schedule,
  streaming grid, lost-and-found notice, lock screen with work notifications), flat editorial look, NO characters,
  calm power3 slides, few emoji. The key beat of each scene must land within the cutaway (shortest is 1.3 s).
- AI clips from Gemini work too (muted; prompts must show the person ASKING, adults only, "no dialogue, mouth
  closed"), but the user chose not to use other apps.

## Approved style: Nikita 7 "Feelings in English" (`edits/nikita7`, Hindi -> English word list)

Built from the user's reference (a full Hindi -> English list over the speaker), made more attention-grabbing.
- Curiosity hook: every Hindi word on screen from frame 1, every English answer blurred ("Guess before I say it! 👀");
  each answer pops out of the blur (yellow) as she says it, its emoji at the row end, counter 00 -> 11. Last row is her
  comment question (ईर्ष्या -> "? ? ?" + "Comment karo 👇"), answer left out on purpose for comments.
- Rows side by side like the reference: white Mukta Hindi pill -> big white Fraunces Black English with a thick plum
  outline; full width, may run over her (user: learning first, readability over face rule for this format).
- Video untouched: no grade, no zoom; soft marimba note per reveal (rising), no riser at the start, soft riser tail at
  the end.
- iPhone HDR (HLG) footage: every SDR tone-map made her look glossy/white. Deliver in HDR instead (`build.py hdr`):
  her video passes through untouched (10-bit HEVC, HLG/BT.2020 tags), only the caption layer is converted into HLG,
  colour and alpha separately, +1.8 stops and more saturated (at reference white the captions looked grey).
  Check her pixels against the raw and caption white against the wall brightness.
- Nikita 8 (`edits/nikita8`, positive feelings) reused this style: 8 bigger rows, her example sentence and a Follow tap
  below the list. A translate-app card (one word at a time, `build_v1_translate.py`) and a sticker-card idea were
  rejected: with a word list the user wants every word to STAY on screen so viewers can read and write them down.
- Nikita 10 (`edits/nikita10`, "Positive Words", 8 words, 25 Nov; user: "the style is similar to feelings in english"):
  copied from nikita8/build.py (words + onsets, `EXAMPLE` = her closing "practice kijiye" line, Follow tap). The whole
  list and "Guess before I say it!" are on screen from frame 1 (hook + cover). Hindi pills 44 px, longest row 37 px so it
  clears the frame edge. Her raw clip ended inside an extra syllable: cut on her last word (CLIP_OUT) and hold the last
  frame HOLD 1.2 s (tpad) for the tap. Voice loudnorm -13.1 + 0.4 dB -> -14.1 LUFS.

## Approved style: Manisha 7 "Pick One" quiz (`edits/manisha7`, fill in the blank + options + comment CTA)

Short single-take quiz (19 Nov). Built from `build.py` (cues / base / overlay / compose) + `mix.py` (Manisha's -13.1 chain).
- Palette from the footage (window plants, warm wood, her beige top): forest #1F4D3A, mint #D6F0DF, cream #FFF8EE,
  sunflower #FFC94A. Bricolage Grotesque for the sentence and options, Plus Jakarta Sans for the chip and letters,
  Caveat for the handwritten comment line.
- She is framed close (face fills the top half), so everything sits LOW (y 1075-1550): "FILL IN THE BLANK" chip top-left,
  the sentence on one line with a pulsing dashed yellow blank, option pills A and B side by side with C centred below
  (user's layout), each slides in as she reads it and lights yellow on the word; "Comment karo — A, B ya C?" at the end.
- Video untouched; trimmed to start on her first word and end before she lowers the phone. Whoosh, pop per option,
  ping on the CTA. The answer is never shown (for comments).

## Approved: Manisha 8 "NPAT Notebook" (`edits/manisha8`, nouns via the Name-Place-Animal-Thing game, 5 takes)

Multi-version reel (20-21 Nov). `lines.py` (24 lines with audio-measured cuts + trimmed variants) -> `render_base.py`
(alternating zoom so every cut is a punch, face at (0.50,0.54)) -> `overlay.py` (captions) -> `build.py` (cues, mix,
compose; `all <v> [--preview]`). Scenes: `anim/make_scenes.py`. Delivered: V2 and V3 4K (V1 kept, V4 dropped).
- Palette from the footage: deep teal #17423C, mint #CFEADF, paper #FFF9EE, pencil yellow #FFC94A, red #E8475A;
  Anton hook, Bricolage sentences, Caveat handwriting, Plus Jakarta chips. Notebook with NAME/PLACE/ANIMAL/THING columns
  fills on her words; examples get a noun highlight, a label chip and her "kyunki..." reason; Part-2 card at the end.
- Hooks: "Ratta? No!" (slashed textbook definition + stamp) or, when a version opens cold on "Name, place, animal,
  thing", the text hook "Bachpan ka YE game = poori NOUN grammar" readable on frame 1.
- User notes: highlight each column as she says "place, person, animal, thing"; cut her badly pronounced last
  "common noun" sentence (end on "dekhiye hamara part 2" + card held 1.2 s); Whisper can stop early on a take, so
  check every line's end against the audio energy; user timestamps for cuts refer to the V1 timeline.
- Animated scenes the user asked for: Ria = an illustrated girl waving ("Hi, I'm Ria!"), tiger = an illustrated tiger
  that growls, Mumbai = night skyline + Bandra-Worli Sea Link. Other scenes in the grown-up flat style.
- She looked a bit dark: the Nikita 6 grade is applied to HER picture only (build.py GRADE), before scenes and
  captions are laid on, so graphic colours never change. Mix: voice target -12.5 + 0.7 dB into a 0.75 limiter
  -> -13.9 LUFS, -2.0 dBFS after AAC. 4K masters at CRF 15 were 276-341 MiB (one file each).

## Manisha 9 "being: 3 uses" (`edits/manisha9`, two versions, 22-23 Nov)

Six single-line takes (iPhone HLG 4K60). `cut.py` (segments, energy-checked edges, T() source->output time) ->
`keys.py` (word times) -> `overlay.py a|b` -> `build.py cues|caps|compose <v> [--crf N]` + `mix.py` (M9_VERSION).
Delivered in HDR (HLG passthrough, captions converted into HLG as Nikita 7), 4K, one file each.
- A "Gold Tabs" (board/): Playfair "being" + numbered tabs 🎭🪪🏗️, chip + rule on the wall, ivory card with the
  being-phrase on a gold pill, Hinglish meaning under it, "is / are + being + V3" chip, recap tabs, comment box.
  In HDR, gold text straight on her warm wall vanished: wall highlights sit on dark ink pills, "being" has an ink outline.
- B "Explainer Panel" (board_b/), copied from the user's reference reel (a grammar-challenge reel): top progress bar
  (user: NO series title), one dark-glass panel at chest height with concept widgets (branches, toggles, ID slot,
  progress bar, tilted stamp), English sentence grey -> lit word by word in yellow, short subtitle pill under the
  panel, recap + typed comment box with her picture blurred at the end. Yellow #FFC83D, blue #5AA9FF, Poppins.
- Mix: loudnorm -13.1 then master volume +0.1 dB into the 0.75 limiter -> -14.0 LUFS, -2.0 dBFS.
- Sizes at 66.6 s: B 225 MiB (CRF 16); A was 400.07 MiB at CRF 16, so A ships at CRF 17 (344 MiB).

## Manisha 10 "Tag It" (`edits/manisha10`, prepositions on/in/under/at taught on real desk props, 23 Nov)

Seven single-line takes (SDR 4K30). `cut.py` -> `keys.py` -> `overlay.py` -> `build.py cues|caps|compose [--hevc] [--crf N]`
+ `mix.py`. User cut "0:02-0:05" = her question sentence in take 1 (cut at word edges, not the exact seconds).
- Look: AR corner brackets + name tags land on the real props (lamp, table, box, mic, pen, napkin) as she names them
  (`cut.stage()` maps raw-frame positions through each take's zoom); big amber word with ink outline + Caveat Hinglish
  meaning + mini icon; sentence card with the preposition on an amber pill; ON·IN·UNDER·AT strip with ✓; AT = clock
  turning to 5 PM, then a map pin "Gandhinagar"; quiz card (pulsing blank, A-D options, "Comment karo", no answer).
  Charcoal / cream / lamp amber #FFB547 / sage / tomato; Bricolage 800, Plus Jakarta Sans, Caveat.
- User: "make her look a little better, just the video" -> Nikita 6 grade + saturation 1.06 + light unsharp on her
  picture only (captions untouched). Gold/amber words on the wall need a dark pill.
- Size: 80.6 s was 558 MiB as H.264 CRF 15 and 409 MiB as HEVC CRF 16; delivered HEVC CRF 17 (353 MiB, one file).
  For long reels (> ~70 s) go straight to `--hevc --crf 17`.

## Nikita 9 "Office Chat" (`edits/nikita9`, 5 + 1 bonus office sentences, two versions, 25 Nov)

Seven takes (SDR 4K30). `cut.py` -> `keys.py` -> `overlay.py` -> `scenes_plan.py` + `anim/make_scenes.py render` ->
`build.py cues|compose <v>` + `mix.py` (N9_VERSION). V1 = captions only; V2 = V1 + an animated scene during each
situation (user: "version 2 with animations related EXACTLY to those sentences"), hard cuts, ending 0.12 s before her
English line so she is on screen with the chat card when she says it.
- Her head sits high in the frame: situation = yellow sticky note on the wall LEFT of her head (Caveat Hinglish,
  numbered 01/05..05/05, "BONUS 🎁" because she says 5 but teaches 6); English = a work-chat message at chest level typed
  word by word, key phrases on an indigo highlight, Sent ✓✓ + reaction, then meaning chips ("slight = thoda sa") for an
  explanatory edit; each card holds READ_HOLD 0.7 s into the next situation. Hook = "darr" pill + a message typed and
  struck out; quiz = message box + "Comment karo". Ink / sticky yellow #FFE45C / indigo #5E5CE6; Bricolage, Plus Jakarta,
  Caveat. Nikita 6 grade on her picture only.
- Scenes (grown-up flat office UI, no characters): video-call grid with your tile muted + lock, Kanban card moving to
  In Progress with a progress ring, deadline flag sliding +1 day + bell updates, teammate cursor fixing a "?" line,
  checklist + COMPLETED stamp, scattered tasks sorted 1-5 with HIGH flag, idea bulb + suggestion sticky + votes,
  calendar with tomorrow circled "Leave?" + empty message box. Visual wrapper scaled 1.07 (1.16 clipped wide scenes).
- Mix: Nikita's voice is louder: loudnorm -13.1, master -0.3 dB -> -14.0 LUFS. 81 s at HEVC CRF 17: V1 294 MiB, V2 181 MiB.

## Nikita 11 "Stop Saying OPEN" (`edits/nikita11`, 6 wrong -> right verbs + quiz, 25 Nov)

Three takes (SDR 4K, variable frame rate 600/19 fps -> fps=30 in compose). `cut.py` -> `overlay.py` (ITEMS with onsets
of "Open the X" / "you don't open" / "you <verb>" / verb) -> `build.py cues|compose` + `mix.py`.
- User: "a little simple editing, don't strip it down to nothing" + bigger fonts. Kept: wrong phrase above her head
  (Bricolage 88 px, 74 px for long ones), red strike + ❌ on "you don't open"; white card at chest with the right verb on a
  green pill as she says it (76 px, long ones 54 px so they stay on one line); 6 progress dots. Dropped from the board:
  device tiles and the WRONG stamp. Hook on frame 1 = big crossed-out OPEN (Anton) + "6 galtiyan jo sab karte hain";
  quiz "Open the tap 🚰" + "✅ ____ the tap" + "Answer comment karo" (she says "tab"; read as the water tap).
- Red #FF4D4D / green #1FBF6A / yellow #FFD43B / ink; -14.1 LUFS; 33 s H.264 CRF 15 = 127 MiB.
- User, 25 Nov: "You have made her look EXTREMELY WHITE" -- the Nikita 6 grade (midtone lift 0.5 -> 0.66) washed out her
  skin on this already-bright footage; delivered with NO grade. RULE: never apply a grade by default. Only grade when the
  footage is visibly dark or the user asks, and always compare her face side by side with the raw before rendering.

## Nikita 12 motivational (`edits/nikita12`, "kids learn English fast because they don't fear mistakes", 27 Nov)

Nine takes, two alternates (take 2 over 1, takes 5+6 over 4). `cut.py` -> `overlay.py v1|v2` -> `build.py cues|compose <v>`.
- The first board ("Keep Driving": fear bubbles, pothole road, quote card) was rejected ("not liking the design");
  of three directions (board_opts: A reel subtitles, B big statements, C handwritten) C was rejected, user torn A/B ->
  COMBINED: A subtitles through the whole reel (Poppins 800 caps, black outline, power word yellow, chest height) +
  B big ANTON statements above her head at 5 key moments, one word boxed yellow, hook readable on frame 1.
- Statements must contain the point ("BACHCHE ITNI JALDI KAISE?" was rejected: "there is no English in it") ->
  "BACHCHE ENGLISH JALDI KYUN SEEKHTE HAIN? 🤔". Never write "gaddhe" in Roman script (reads as "gadhe").
- Two versions: v1 Hinglish in Roman script; v2 "Hindi as in words written in Hindi language" = Devanagari with English
  words kept in English (Mukta 800 from nikita7/board/fonts). Motivational reel: no music, whoosh on cuts, soft bass
  hit on each statement, chime at the end. Light lift only (eq gamma 1.10, sat 1.03) after "looking a bit dark".
  69 s HEVC CRF 17: 179 / 182 MiB.

## Nikita 13 "Thank You: 6 better ways" (`edits/nikita13`, Clean List, 29 Nov) -- TEACHING STYLE RULE

Four takes. `cut.py` -> `overlay.py` -> `build.py cues|compose` + `mix.py`. Board history: v1 cream cards (rejected: "same
same designs, no changes in colour scheme, no innovation"), board_opts game HUD / neon signs / scrapbook (rejected:
"should be readable, not too many stupid colours or neons, we are teaching here"), board_v3 "Clean List" (approved).
- RULE for teaching reels: readability first. One font (Plus Jakarta Sans), white text + soft shadow above her head, a
  plain WHITE card at chest with black text, ONE accent (blue #1F5BD8) on the key word, grey meaning under each line.
  Innovation comes from the layout/idea, not from colours: here the sentences STAY and build into a numbered list
  (OFFICE 1-3, FRIENDS & FAMILY 4-6, current number turns blue), recap card with all 6 + "Save karo". Text straight on a
  busy shirt (checks) is unreadable -- give lists a card.
- "Make the speaker's face look bright": eq gamma 1.18 + saturation 1.04 (compared with the raw: brighter, not white).
  43 s H.264 CRF 15 = 208 MiB; -14.0 LUFS.

## Manisha 11 "Basic vs Better" (`edits/manisha11`, 6 phrase upgrades + "Be careful" quiz, 2 Dec) + REEL COVERS

Start take + take 2 0:05-0:20 (user) + end take; wide framing punched in (1.40 / 1.28, FACE (0.5,0.18)), no grade.
- Rejected: a BASIC|BETTER white table at chest ("not liking the edit style"). Approved (board_opts B): one pair at a time,
  BIG on the wall above her head: grey "😐 BASIC" + phrase (a strike line sweeps across when she says the better one),
  then a huge white "😎 BETTER" phrase with a yellow pill label; 6 dots; the finished pair stays as a small
  "✓ basic → better" line under the dots while she says the next pair (she speaks fast: ~1 s per better phrase).
  Quiz: "YOUR TURN · Be careful → ? ? ? · Comment karo". Plus Jakarta Sans, yellow #FFD43B. 28 s H.264 CRF 15 = 109 MiB.
- COVERS (user now tests reel covers): `edits/<edit>/cover/` -> 1080 JPG for Instagram + 4K PNG. Pick a frame of the
  speaker (the user chooses the frame: here take 2 @ 8.7 s), punched in. Cover = the TOPIC as the big title (Anton, one word
  in a yellow box: "SIMPLE ENGLISH KO BETTER BANAO ✨") + a white card with the QUESTION she asks + "Comment karo 👇"
  ("'Be careful' ki jagah kya bologe? 🤔"). Keep all text inside the 4:5 grid crop (y 285-1635 of 1920).

## Manisha 12 "Could · Would · Should" (`edits/manisha12`, 3 modals x 2-3 uses, 2 Dec) -- VIRAL + FOLLOW RULES

11 takes (take 1 is 1080p; several are 600/19 fps). `cut.py` (M12_VERSION a = full 2:53 with every example + her
Hinglish; b = viral cut 1:39, one example per use, English line only) -> `overlay.py` -> `build.py cues|compose` + `mix.py`.
Order: intro t1, retention t10 ("end tak dekhiye, quiz hai"), COULD t2-4, WOULD t5-7, SHOULD t8-9, quiz t11. User: "I love it".
- Viral levers: frame-1 open loop = her END QUIZ ("___ YOU HELP ME?" + 3 option pills + "90% log yahan galti karte
  hain 😬 · Answer end mein 👀"); retention line on t10; colour-coded modals (could blue #2563EB, would violet #7C3AED,
  should green #059669) with a tab strip, "MODAL · USE n/3" + title + Hinglish above her head, example on a white card;
  END SCREEN over her blurred last frame = 3x3 cheat sheet + "Screenshot / Save karo" + "Quiz ka answer comment karo".
- FOLLOW (user, 2 Dec: "add Follow Karo -- remember this, I need followers"): EVERY reel from now gets (1) a small
  mid-reel nudge "🔔 Follow karo for daily English" (~2.5 s, at a section change past the halfway point) and (2) an
  end-screen pink #E1306C button "👉 Follow karo · roz ek English trick" that a hand taps -> "Following ✓".
- Cover: topic in the modal colours + the quiz card (options + "Comment karo"), frame take 2 @ 1.5 s.
- Sizes (HEVC): b 262 MiB at CRF 17; a was 425 MiB at CRF 17 -> CRF 18 = 365 MiB (one file). Reels > ~2:30 go CRF 18.

## Nikita 14 "Phrasal Verbs at Home" (`edits/nikita14`, she ACTS 9 phrasal verbs in 8 short clips, 2 Dec)

`build.py all|compose` (+ mix.py), raw framing (actions need context), no grade, 22 s H.264 CRF 15.
- User: no title hook ("ghar ke kaam... not required, start with come in"). Each action: big Anton verb + particle in a
  yellow box + emoji, Hindi meaning pill, "PHRASAL VERBS · n/9" counter; end screen = 3x3 recap + comment + follow tap.
- RULE (user, strongly): NEVER put text on her face; pick the label position PER SHOT from a face check (gridded frames):
  wall/top when she is far or out of frame, LOW (on her skirt, y ~1175-1450) when she is close to camera (`LOW` set).
- Cover: title + question card placed low (her face clear), frame take 1 @ 2.2 s.

## Nikita 15 cover (A / An / The quiz, `edits/nikita15/cover`)
Frame take @ 3.95 s (smiling, eyes on camera). Her face fills y 360-920, so a dark quiz panel sits LOW (y 1000-1635):
Anton "A, AN ya THE?" (only the "?" boxed yellow -- never highlight an option on a quiz cover, it hints the answer),
the sentence with a dashed yellow blank, option pills 1 A / 2 AN / 3 THE, pink "Comment karo"; "🧠 QUIZ" sticker on the wall.

## Nikita 16 "LEVEL: 1 word, 3 meanings" (`edits/nikita16`, word series part 1, 2 Dec)

Takes 2-7 (take 1 dropped; take 7 = her FIRST meaning "stress level", sent later). Order: take 2 line 2 ("One word but
three different meanings") -> take 2 line 1 ("...one such word, Level") -> 7 -> 3 -> 4 -> recap 5 -> series line 6;
"First,/Second,/Third," cut. `build.py all|compose` + `mix.py`, punch-in 1.30/1.36 alternating, light lift gamma 1.14
sat 1.03 + subtle beauty pass (BEAUTY: 55 % bilateral skin smoothing, light unsharp, a touch warmer; option A of 3, user: "subtle only") on her picture only.
- Design history: v1 (title + white card, yellow) "I HATE THE DESIGN"; boards A dictionary / B meaning map rejected;
  user liked only bold C (board_opts/make_c.py) -> C2 in SKY BLUE #5BC0FF (compared 6 accents on her warm wall).
- C2: Anton title with "LEVEL" in a tilted blue box, dark meaning pill, LEVEL 1/3 progress bar, one small graphic per
  meaning (stress meter / steps / ME badge), and HER EXAMPLE SENTENCE BIG + BOLD with the phrase on a blue highlight box
  (user: "the usage in sentence should also be bold and highlighted"). Hook on frame 1: "1 WORD / 3 MEANINGS 🤯 /
  Teesra wala 90% log nahi jaante". End: 3 phrases + "Apna sentence comment karo" + follow tap.
- RULE (user, 2 Dec): after a design is disliked, never build 4K without approval -- send boards first.
- Cover: LEVEL in the blue box + "1 WORD = 3 MEANINGS" + white question card with STRESS / NEXT / ??? chips + pink
  "Comment karo", frame take 5 @ 9.10 s (user: "a little smiling face"), with the lift + subtle beauty pass. 53.6 s H.264 CRF 15 = 220 MiB (smoothing shrinks it), -14.0 LUFS; the bilateral pass slows compose to ~0.1x (9 min).

## Manisha 13 "6 ways to say FULL" (`edits/manisha13`, one 18 s take + 6 user photos, 4 Dec)

`build.py prep|overlay|compose <a|b|c> [--preview]` + `mix.py` (her -13.1 chain, master -0.1 dB -> -14.0 LUFS).
The user sent one photo per sentence ("attach them where she says the respective thing"). Previews of A polaroid / B
full-screen cutaway / C photo band on top -> user chose C, after fixes:
- Show every photo WHOLE (object-fit contain + a blurred copy of the same photo as fill): a wide band with cover-crop cut
  the glass/hotel sign/bin out ("not showing the main object, resizing has not been done").
- "Push her a little below to create space for images": her picture moved down 220 stage px (SHIFT, the strip above is
  her own wall blurred), band 830 px tall; card at y 1385, nudge at 1260 so neither touches her face.
- Images land exactly when she starts the sentence; the first one is on frame 1 under the hook title (z-index above).
- "Just end the video as it is": no end screen (TAIL 0.4, last card held), mid-reel follow nudge kept.
- Berry #B3123F / cream / ink, Anton hook + Plus Jakarta Sans, Hinglish meaning per line. 17.9 s H.264 CRF 15 = 71 MiB.
- Cover: smiling frame @ 8.05 s moved down like the video, 3x2 collage of the 6 photos with the title, question card.

## Nikita 17 "IN vs ON (vehicles)" (`edits/nikita17`, 4 takes, four finals, 7 Dec)

Take 1 quiz hook (I am ___ the train -> ON), take 2 big vehicles = ON (stand + walk, 4 examples), take 3 small vehicles =
IN (only sit), take 4 her van quiz. `build.py prep|overlay|compose <a|c|d|r> [--preview]` + `mix.py` (-14.1 LUFS).
The user asked for several looks + two reference reels; delivered all four in 4K (H.264 CRF 15, 154-222 MiB each):
- A colour-coded rule (ON blue / IN orange, Anton titles above her head, white card at chest).
- C/D/R share an ANIMATED STORY (`story()`, `veh()`): drawn train/plane/ship/bus drive in with people standing + walking
  inside (= ON), car/taxi where the person stands up and bumps the roof 💥 (= IN), van with "?" for her quiz, red ring that
  draws itself around the wrong "in", full subtitles of her speech with ON/IN colour-coded, ON|IN "Save karo" cheat-sheet.
- REFERENCE RULE (user, strongly): in both reference reels a coloured PANEL SLIDES DOWN FROM THE TOP AND PUSHES THE
  SPEAKER'S VIDEO DOWN (not a fixed strip, not a blur). `panel()` animates the panel height and `compose()` moves her
  picture with the same smoothstep (`push_expr`). D = black panel + series header + PART bars (2nd reference), R = cream
  graph paper + orange edge + numbered chips (1st reference); in D and R the push happens right at the start (PUSH_AT).
  C = sky + road panel (vehicles drive on the road), pushed in on the quiz answer. The blurred-wall top was rejected.
- "Don't just copy the references, make it better" / then "copy as it is or better it": keep the reference mechanics
  (push-down panel, chips, tiles, subtitles) and add explanatory animation on top.

## Manisha 14 "Afforestation vs Deforestation" (`edits/manisha14`, 6 takes, three 4K finals, 8 Dec)

Hook / afforestation / deforestation / Great Nicobar example (her words: ~7 lakh trees for an airport) / "yaad rakhiye" /
outro. `build.py prep|overlay|compose <l|d|n> [--preview]` + `mix.py` (her chain, master +0.3 dB -> -14.0 LUFS).
Push-down panel at the start (Nikita 17 mechanic: zoom 1.15, her picture pushed 420 px, panel 1080 px), subtitles of
everything she says on her chest (green = afforestation, red = deforestation), max-width 840 px so long lines wrap
inside the side safe zone; follow nudge at the "yaad rakhiye" take; end recap + follow tap.
- l = nature panel (sky + grass), d = black panel: saplings grow into a jungle, an axe fells trees into stumps, island +
  plane + counter to 7,00,000. n = "Living Landscape + Dictionary" (user: "I like this"): the panel is a sunrise
  landscape whose hills turn green as trees sprout / brown as a chainsaw fells them; dictionary cards type each word
  with IPA + "bolo: a-for-es-TAY-shun" + noun + meaning (pronunciation = extra learning value); sea scene with dotted
  flight route + "📍 Great Nicobar, India" lower third. 56 s H.264 CRF 15 = 230-236 MiB each.
- Hook elements must wait until the panel has slid in (otherwise they flash over her face for 0.3 s).

## Manisha 15 "Rain scale" (`edits/manisha15`, one 9 s take, 10 Dec)

It's sprinkling / drizzling / raining / pouring / lashing. `build.py prep|overlay|compose [--preview]` + `mix.py`.
Push-down sky panel from the start (panel 1010 px, her picture pushed 420 px). Per word: the sky darkens (five stacked
gradient layers crossfading -- GSAP does not tween gradient strings), more/faster/slanted drops, a 5-step RAIN METER
fills, the cloud greys, a puddle grows; lightning flashes + thunder on "lashing". Word in Anton + Hinglish meaning pill.
A synthesised rain bed (filtered noise stepping up per word, `rain_bed()`) sits under her voice. Short reel with a 4 s
tail: master +1.2 dB to land -14.0 LUFS. Follow nudge at 1528 px (1470 touched her chin). 13.3 s H.264 CRF 15.
- GSAP gotchas: fromTo in a paused timeline renders its start state at t=0 (bolt and drops showed from frame 1) --
  use tl.set + tl.to, or immediateRender: false.

## Nikita 18 "Me too vs Me neither" (`edits/nikita18`, 5 takes, 11 Dec)

- User, 11 Dec: "let's not do the half-half screen anymore, I don't like these designs" -> NO push-down panel / split
  screen from now on (overrides the Nikita 17 push-down rule for new reels); she stays full frame, text on the wall above
  her head (y 262-600, her hair starts ~620) and at chest/desk (y 1400-1560). Board v2 (`board_opts/make2.py`):
  A text thread, B bold equation + subtitles, C sticky notes. Remove all pauses/breaks (cut at energy edges, never in a word).
- Built all three (`build.py prep|overlay|compose <a|b|c> [--preview]` + `mix.py <st>`); user chose A + C for 4K.
  `edl()` cuts every gap >= 0.30 s from the energy segments (pad 0.07 / 0.14, on the 30 fps grid), alternating 1.00 / 1.08
  punch per piece (pivot (0.5,0.42)); takes decoded once each with `select` (no 40-input graphs). 40.4 s + 3.9 s end.
  Mix: -13.1 chain, master -0.5 dB -> -14.0 LUFS. Long chat messages must stay on one line (max-width 840) or the reply
  bubble overlaps them.

## Nikita 19 "Going to" (`edits/nikita19`, 4 takes, 13 Dec)

Take 1 intro (kab use karte hain? + 3 Hindi lines out/walk/school + "in sentences mein going to" + "chaliye examples"),
takes 2-3 Hindi -> English examples (school, eat the food, watch a movie, meet my friend), take 4 rule (going to + V1) and
quiz ("Main sone ja rahi hoon" -> English? answer never shown). `build.py prep|overlay|compose <a|b> [--preview]` + `mix.py <st>`
(same pause-free EDL as Nikita 18; voice files per style because the cuts differ; master -0.7 dB -> -14.0 LUFS).
- Board `board_opts/make.py` (A colour match / B plan timeline / C sentence blocks); user chose A + B.
- A = full length 41 s: Hindi on the wall, English on a white card, "ja rahi hoon" = "going to" share yellow, verb phrase
  shares a mint underline, meaning pills. B = SHORT 37 s (user: "one of the reels a few seconds shorter"): drops "Chaliye
  dekhte hain examples" + the walk line (`EXCLUDE`); ABHI -> PLAN timeline with a walker above her head, verb boxed as V1,
  AM / IS / ARE + GOING TO + V1 card. Coloured words straight on the bright wall are unreadable: put them on a pill.
- Her "going to school / going out" are go + place, not going to + V1; B labels the school card "going to + jagah (place)".

## Nikita 20 "Wrong -> Right English" (`edits/nikita20`, 4 takes, 14 Dec)

7 pairs (didn't went / she don't know / am having two brothers / more taller / discuss about / return back / one of my
friend) + quiz "Return back the book" (answer never shown). `build.py prep|overlay|compose [--preview]` + `mix.py n`.
- Boards: board_opts/make.py (red pen / autocorrect / diff), make_list.py (list on a dark panel) -> user: "the left should
  be wrong, then an arrow, then on the right the right answer, similar to the positive feelings words" -> make_rows.py
  (Nikita 7/10 rows over her, approved; user then said "4k directly", no preview).
- Rows: wrong sentence on a white Outfit pill with a red ✗ (coral while she says it) -> big Fraunces 800 answer with an
  8 px plum stroke, blurred until she says it (yellow while current), ✅ at the row end; per-row font fit so the ✅ ends by
  x 1040 (measure offsetLeft/offsetWidth, not getBoundingClientRect, so it also works under the 4K scale transform).
- GSAP `textContent: "03"` renders "3" (parsed as a number): keep the leading 0 in the markup and set only the digit.
- 30 s H.264 CRF 15 = 110 MB, -14.1 LUFS; pause-free EDL as Nikita 18; marimba note per answer, click per wrong line.

## Manisha 16 "Much vs Many" (`edits/manisha16`, 7 takes, 14 Dec) -- PREMIUM "Broadcast" look

User: "very premium editing ... make this the bestest edit". Board `board/make.py` ("This looks amazing"), built 4K directly.
`build.py prep|overlay|compose [--preview] [--hevc] [--crf N]` + `mix.py` (her -13.1 chain, master 0 dB -> -14.2 LUFS).
- Intro (her question): her picture B&W (`hue=s=` expression) + CRT overlay (scanlines, animated SVG static, rolling band,
  vignette), TV switch-on on frame 1 (black halves open from a bright line). User: keep the QUESTION IN COLOUR (yellow
  blank, amber MUCH / teal MANY pills) and NO REC / channel / timecode. Colour snaps back in 0.25 s with a soft flash +
  RGB glitch strips as she starts explaining (user: "very swift and nice"). User's riser (assets/intro_sfx.mp3) crests
  on the colour return.
- REVISED (15 Dec, user: "the black and white edit hasn't worked at all, give me another style"): the B&W + CRT opening
  was dropped; board/make_intro.py offered poll / quiz countdown / spotlight, user picked the QUIZ COUNTDOWN: dark card
  "QUIZ · 1 QUESTION" above her head with a yellow blank + A MUCH / B MANY buttons, ring ticking 3-2-1 over the question,
  on her explanation the blank becomes "many", B turns green ✓, "✓ Sahi jawab" + confetti, card leaves 1.25 s later.
  Her picture stays in full colour throughout. HEVC CRF 17 = 137 MiB.
- Instrument Serif italic titles (teal Many / amber Much), Inter, glass sentence cards low on her chest (y 1430: she sits
  low, face ~900-1110); friends count 1-5, day tiles light 1-7, night sky over the WHOLE top (user) with a star counter
  spinning to ∞ + "still MANY" stamp, beaker that fills on "measure" + chips lit per example, two-column summary.
- Gotchas: an escaped-quote typo in one JS line killed the whole GSAP timeline (snapshots then show every element static)
  -- probe the page with playwright (`tl.seek`) and watch for pageerror. 79 s at H.264 CRF 15 ran past 636 MB and the
  ffmpeg grain filter at 4K made x265 crawl (0.7 fps, 200 Mbit/s): dropped it (overlay static is enough), HEVC CRF 17
  preset fast -> 153 MiB, ~15 min.

## Manisha 17 "Har Generation ka naam" (`edits/manisha17`, 3 takes, 15 Dec)

User: "similar make as Nikita's feelings in English", inspired by another creator's reel (years on white pills, each
generation name in its own bright colour). `build.py prep|overlay|compose [--preview]` + `mix.py n` (master +0.6 dB ->
-14.0 LUFS). 11 rows: year range pill (Fraunces 44) -> name (Fraunces 64, navy 10 px outline, one colour per generation),
names blurred until she says them, pill yellow while current, counter 00 -> 11 (two digit spans: a selector bound to a
node replaced by innerHTML updates a detached node). Take 1's flub ("yaad main bhool gayi") cut. End: "Aap kaunsi
generation ho? Comment karo" + follow tap. User: "make the font a little bigger" (was 38 / 56). 19 s H.264 CRF 15 = 64 MB.

## Nikita 21 quiz "Kya aapne khana khaya?" (`edits/nikita21`, 1 take, 17 Dec)

`build.py prep|overlay|compose [--preview]` + `mix.py n` (master -0.8 dB -> -14.0 LUFS); 4K H.264 CRF 15, 16.9 s, 48 MiB.
- User's layout: question ABOVE her head on a yellow #FFD43B card ("highlight the question"), four options ONE BELOW ANOTHER
  under her chin (white cards, blue letter circles, 44 px Plus Jakarta Sans; a 2x2 grid was too small). Each option lights blue
  only as she reads its letter; the answer is never shown. Chips: "2 options sahi lagenge" -> "sahi sirf 1" -> "Comment karo".
- Options (user): A Do you had food? / B Did you have food? (correct, user's choice over "Have you eaten") / C Did you ate food?
  / D Did you had food?
- User: "take breaks between A, B, C and D, it goes extremely fast" -> "use her natural breaks as it is": the pause-free cut
  is switched off from "Option A" to the end (NATURAL_FROM); a looped ping-pong hold was tried and dropped. RULE for quiz
  option read-outs: keep her own pauses between options. Compose now uses one input per EDL piece (-ss/-t), setsar after scale.

## Manisha 18 "Personality Words" (`edits/manisha18`, 3 takes, 20 Dec)

User: "hindi to english words, similar edit done before for nikita -- use same template" -> the Nikita 7/10 + Manisha 17
list (`build.py prep|overlay|compose [--preview]` + `mix.py n`, master +0.2 dB -> -14.0 LUFS). She says the ENGLISH word
first, then the Hindi meaning, then a short explanation: Blunt/मुँहफट, Fickle/चंचल, Stingy/कंजूस, Naive/भोला-भाला (Whisper
heard "Knife"), Impulsive/उतावला, Talkative/बातूनी. Hindi pill (Mukta 800) visible from frame 1 -> English (Fraunces, navy
stroke) unblurs on her English word, pill pulses on her Hindi word, her explanation on a white pill at y 1452.
- User: "a little readable and a little bigger fonts" -> Hindi 52 px, English 76 px with a 13 px navy stroke, rows 88 px
  (list 384-912, ends just above her head; she sits low). 31.2 s H.264 CRF 15 = 129 MiB.
- New container: template fonts are git-ignored, re-fetched from npm (@fontsource-variable/fraunces, /outfit,
  @fontsource/mukta 800); GSAP copied from node_modules (edits/nikita16/overlay/vendor no longer exists).

## Working rules (from the guide)

- NEW video with a new design: first send the user a style-board IMAGE (3-4 real frames of the speaker with the new
  captions, colours and motion graphics, composited from the raw footage) and wait for OK before building the video
  (user request, Manisha 5).

- Plan with a beat sheet and wait for approval before building.
- Rough cut first, effects after. Never cut inside a word.
- Snapshot frames and check them before showing work. Save a version (v1, v2...) before each round of notes.
- Reels safe zone: no text in the bottom 20% or near the right edge.

## Nikita 22 "had to" Word Bridge (`edits/nikita22`, 2 takes, 22 Dec)

मुझे ___ पड़ा -> I had to + V1: intro lines, "पड़ा = had to" + important / routine काम, 4 examples, quiz "मुझे मीटिंग कैंसल
करनी पड़ी". `build.py prep|overlay|compose [--preview]` + `mix.py n` (master -0.4 dB -> -14.1 LUFS); 37.6 s H.264 CRF 15 = 132 MiB.
- User asked for "nice designs where people can learn from"; board (`board/make.py`) A formula map / B to-do list / C word
  bridge -> user chose C: Hindi word chips above English word chips on her chest, coloured connector lines draw from each
  Hindi word to the English word it becomes (पड़ा -> had to yellow, verb -> V1 blue). Paths are baked from chip positions
  measured in a browser first (two-pass overlay). English sentence above her head with n/4.
- Quiz (user): translate every word except the target: "I ? ? ? cancel the meeting" -- only "had to" is blanked.

## Manisha 19 "हम · तुम · वो → English" (`edits/manisha19`, 3 takes, 23 Dec)

User: "same side written things as last manisha" -> the Manisha 18 list (`build.py prep|overlay|compose [--preview]` +
`mix.py n`, master +0.4 dB -> -14.0 LUFS); 22.5 s H.264 CRF 15 = 75 MiB. She says the HINDI first, then the English: hum sab
-> all of us, none of us, none of you, both of them, all of them, none of them, some of you, most of us. Row lights on her
Hindi, English unblurs on her English. 8 rows (84 px, Hindi 52 / English 76 with fit) split in two blocks of 4: above her
head (338-674) and on her chest (1190-1526) so her face stays clear; "Guess before I say it" / follow nudge / follow tap at
y 1540; end comment line replaces the title.
- Take 3 opened with "हम में से एक" -> she said "one of you" (should be "one of us"): user chose to CUT that pair.
- Drive "Sign-in" HTML instead of video = the files were not link-shared yet; after sharing, the same curl works.

## Nikita 23 "PUSH vs PULL" (`edits/nikita23`, 6 takes V1-V6 in the user's order, 25 Dec)

V1 quiz hook (door towards you: push or pull? -> pull ✓), V2 retention "end tak dekhiye, comment PDF, DM mein quizzes",
V3 push, V4 pull, V5 "yaad rakhiye" away / towards you, V6 pull the chair / push the box. `build.py prep|overlay|compose
[--preview]` + `mix.py n` (master -0.6 dB -> -14.0 LUFS); 61.6 s H.264 CRF 15 = 254 MiB.
- User: V2 "should be BLACK AND WHITE, without the weird sound effect, just to get people hooked" -> `BW = {2}` (hue=s=0 +
  contrast 1.08 on that take only), every SFX inside V2 dropped in cues(); only the CTA (yellow "देखिए", pink Comment "PDF")
  stays in colour.
- Board v1 (arrows card / metal door signs / tug meter slider) -> "the edits arent good honestly". Board v2 (`make2.py`):
  D Bold Box / E illustrated scene card / F big words + subtitles -> user: "d is better". D = Nikita 16 C2 language: Anton
  word in a tilted colour box (push coral #FF5A36, pull blue #2F6BFF) + dark Hindi pill above her head, a small moving
  graphic under her chin (parcel shoved away / chair pulled in, speed lines), English example in Anton with the verb boxed +
  Hindi meaning pill (she says only Hindi examples in V3/V4; we add the English: push the door/trolley, pull the rope/drawer).
- End: "PDF चाहिए? Comment “PDF” 📩" + follow tap. The user prefers BOLD, punchy text over cards/diagrams for Nikita.

## Manisha 20 "5 daily phrases" Tear-off Calendar (`edits/manisha20`, 3 takes, 26 Dec)

You got this! / That makes sense / What a shame / What's the catch? / So far so good, each + her Hindi meaning; take 1
intro, take 3 follow line. User asked for TWO videos: `a` = my own edit (her intro first), `b` = starts at 0:03 straight on
"You got this" (`RANGE[1]` from 3.12). `build.py prep|overlay|compose <a|b> [--preview]` + `mix.py <a|b>` (her chain,
master +0.4 dB -> -14.0 LUFS); overlays in `overlay_a/`, `overlay_b/`. a 28.8 s = 110 MiB, b 25.8 s = 96 MiB (H.264 CRF 15).
- Board (`board/make.py`) G calendar / H sticker pop / I highlighter notes -> user: "G is better". G = a cream desk-calendar
  page above her head (berry #C2185B header "DAILY PHRASE 01/05" + binder rings, Fraunces English, Hindi meaning in red,
  "🗣️ kab bolein" chip that we add); each page tears away (rotates -9°, drops, fades) to reveal the next; recap page with all
  5 + "Save karo" during her follow line. Soft whoosh per page, marimba note on each Hindi meaning.
- The first page must be fully on screen at t=0 (a fade-in made frame 1 unreadable in the first 4K render).
- Account name for branding: @speaksure.in (Nikita 23 practice PDF, `edits/nikita23/pdf/make_pdf.py`).

## Nikita 24 quiz "Mujhe isme mat ghasito!" (`edits/nikita24`, 1 take, 30 Dec)

Nikita 21 layout reused (yellow question card above her head, 4 options stacked under her chin, each lights blue on her
letter, answer never shown, natural pauses from "Option A" via NATURAL_FROM). `build.py prep|overlay|compose [--preview]` +
`mix.py n` (master -0.5 dB -> -14.0 LUFS); 15.2 s H.264 CRF 15 = 39 MiB. She doesn't read the options aloud, so we write them.
- RULE (user): in a 4-option quiz exactly ONE option is grammatically correct, the other three are grammatically WRONG (not
  just unnatural): A Don't dragged me into this. / B Doesn't drag me into this. / C Don't drag me into this. ✓ / D Not drag me
  in this. Options stay on one line (box 820 px, nowrap).

## Nikita 25 "POINT: 1 word, 3 meanings" (`edits/nikita25`, word series part 2 after LEVEL, 5 takes, 31 Dec)

Intro / you have a point (आपकी बात में दम है, सही है) / get straight to the point (मुद्दे की बात) / meet at this point (जगह) /
"next word comment karo". `build.py prep|overlay|compose [--preview]` + `mix.py n` (-14.0 LUFS); 43.7 s H.264 CRF 15 = 214 MiB.
- Board (`board/make.py`) S1 series bold (LEVEL look) / S2 dictionary entry / S3 meaning tabs -> user: "s3". S3 = three tabs
  on top from frame 1 (💬 सही बात · 🎯 मुद्दा · 📍 जगह, current one sky blue #5BC0FF), Anton "POINT = <meaning>" + dark Hindi
  pill above her head, her sentence on a white card at chest with "point" on sky blue (her check shirt needs a card),
  CTA "NEXT WORD? 🤔 / अगला word comment करो" + follow tap. She sits low: head ~615-960, cards at 1170.

## Nikita 26 "LEVEL: 1 word, 3 meanings" re-shoot (`edits/nikita26`, 7 takes, 2 Jan)

Intro / "Level" / stress level (कितना ज़्यादा) / next level (अगला पड़ाव) / personal level (अपना नज़रिया) / recap / series line.
`build.py prep|overlay|compose [--preview]` + `mix.py n` (-14.0 LUFS); 61.5 s H.264 CRF 15 = 256 MiB.
- User: "refreshing editing, new colors, something like wh question of nikitas video" -> Nikita 6 flip-tile mechanic in new
  palettes (board T1 sorbet / T2 midnight / T3 sunset) -> "T3": chocolate "?" squircles flip to tangerine / rose / butter
  faces, Baloo 2 + Quicksand, "n/3 STRESS LEVEL" title, sentence on a cream card with "level" on the tile colour, her Hindi
  translation then "level = ..." on a chocolate pill, recap + "Reel Series" card + follow tap.
- User: "make Nikita's face a little brighter without altering quality" -> GRADE = curves all '0/0 0.25/0.30 0.5/0.56
  0.75/0.79 1/1' + saturation 1.03 on her picture only (midtones lifted, highlights untouched; compared with the raw).
