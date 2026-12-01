# Erzähl-Werkstatt – voices and videos

The tools that make voices and videos for Die Donut Clique (YouTube, YouTube Shorts, TikTok, Instagram Reels), and
for any other project with spoken text. Everything runs on a normal CPU, without a paid service.

**The data is not here.** The cast (voices, pronunciation) and Brückwil (map, camera shots) live only in the private
repository `sjs-donut-factory`, folder `world/` ([world/README.md](https://github.com/steffenschaffhausen/sjs-donut-factory/blob/main/world/README.md)),
checked out next to this one or wherever `WORLD_DIR` points. This public repository holds only the tools, the approved
scripts and, once approved, the finished videos. Music comes from `claude-sjs/assets/music/` (private).

For Claude: the skill `/ki-stimmen` in `claude-sjs`; knowledge and decisions on the Notion page «🎙️ KI-Stimmen».

## Rules

- **Only models that are free and may be used commercially.** Qwen3-TTS (Apache 2.0) for the voices, Whisper (MIT) for
  the check. Not allowed: models with a non-commercial licence (for example XTTS-v2, F5-TTS) and free plans of services
  without commercial rights. Decided on 29 November 2026.
- **No voice of a real person.** Every voice is designed from a description; no imitation of known voices. Recordings of
  real people are personal data and never go into a repository.
- **Every video description** says that the voices are made by AI and lists the licences: voices Qwen3-TTS
  (Apache 2.0), music (title, artist, Pixabay), fonts Luckiest Guy (Apache 2.0) and Nunito (SIL OFL 1.1).
- The game is the product: no ad revenue on YouTube. Publishing only with Steffen's «Freigabe social-media».

## A new voice

1. **Describe** the character in `world/cast/cast.json` (`design`): age, character, pace.
2. **Design**: Qwen3-TTS VoiceDesign speaks the `sample` sentence in several takes.
3. **Check**: Whisper writes down what it hears and compares it word for word with the script; the pitch must stay in the
   character's range (`f0`). Show Steffen the best three; he chooses.
4. **Fix the voice**: the chosen take becomes `world/cast/voices/<key>.wav` (in `sjs-donut-factory`).
5. **New lines** are spoken in that fixed voice (clone), so a character sounds the same in every video.

```
./setup.sh                                                          # once: two environments
.venv-qwen/bin/python werkstatt/design.py jonas -n 4                # takes in out/takes/design
.venv-check/bin/python werkstatt/check.py out/takes/design --keep out/best
.venv-qwen/bin/python werkstatt/clone.py mila 0 1 -n 2              # takes in out/takes/clone
.venv-check/bin/python werkstatt/check.py out/takes/clone --keep out/best
```

Models are downloaded from Hugging Face on first use (about 9 GB): the network must reach `huggingface.co`,
`us.aws.cdn.hf.co`, `cas-bridge.xethub.hf.co`, `cas-server.xethub.hf.co`, `transfer.xethub.hf.co` and `cdn-lfs.hf.co`.
On a CPU a take takes 20–40 seconds. Chatterbox Multilingual (MIT) was tested as a second clone engine on
29 November 2026; Steffen preferred Qwen3-TTS, so it is not used.

## Shorts

A Short (9:16) is a script in `shorts/<id>.json`: one cue per line with the speaker, the text and the look of its picture,
plus the music. Only scripts Steffen has approved go in here.

```
.venv-qwen/bin/python werkstatt/speak.py shorts/01-wer-ist-die-clique.json -n 3
.venv-check/bin/python werkstatt/check.py out/01-wer-ist-die-clique/takes --script shorts/01-wer-ist-die-clique.json --keep out/01-wer-ist-die-clique/best
.venv-check/bin/python werkstatt/short.py shorts/01-wer-ist-die-clique.json
```

`short.py` cuts each picture to the length of its line, draws it with the series' renderer (`templates/pop.html`),
subtitles every line, lowers the music under the voices and brings the sound to -14 LUFS (Shorts, TikTok and Reels).
`out/<id>/short.mp4` stays out of git until Steffen approves it. A music file is never committed here: the Pixabay licence
forbids passing on a track as a file of its own.

## Films (16:9)

A landscape film is a script in `films/<id>.json`: the music, the cues (who says what) and the **beats**, one per shot.
A beat names its scene (`night`, `day`, `black`, `title`, `image`), its camera (`cam: [from, to]`, shots of
`world/brueckwil/brueckwil.json`; `tour` adds stops in between) and its effects (`letterbox`, `rec` for Leo's camera,
`shake`, `bubble` for the speaker's portrait, `sticker`, `smoke`, `sfx`, `music`). A beat with a cue lasts as long as
its line; others have a fixed `dur`.

```
.venv-qwen/bin/python werkstatt/speak.py films/mach-was-draus.json -n 2
.venv-check/bin/python werkstatt/check.py out/mach-was-draus/takes --script films/mach-was-draus.json --keep out/mach-was-draus/best
.venv-check/bin/python werkstatt/film.py films/mach-was-draus.json
```

More kinds of beats: `game` (a scene picture of the game with the clique, drawn by the game itself through
`templates/game-scenes.js`, with its own animations; `freeze` and `card` stop it and slam in a name), `studio`, `rays`,
`end` and `credits`; and on top `presenter` (Leo big as the game draws him, blinking and talking; `tie`, `tieFly`),
`stamp` (a chapter, as in the game), `big`, `note`, `phone` (a message on the lock screen), `chat` and `pick` (the group
chat), `terms`, `check`, `rain`, `donut`, `slowmo`. The map moves with `Brueckwil.animate` (fireworks, water, smoke …).
Music settings live in the script: `from` (seconds into the track), `level` (dB), or `hit` (a second of the track that
lands on the beat marked `"hit"`). Sound effects can be timed: `"hit@end"`, `"buzz@500"`.

`film.py` builds the timeline, draws the pictures with `render-film.js` (the map of Brückwil by day or by night from
`sjs-donut-factory/world/`, the portraits and fonts from the game), makes the sound effects from numbers (no sample
files, no licence), lowers the music under the voices, brings the sound to -14 LUFS and writes `film.srt` for YouTube.
To check pictures without a whole render: `STILLS=1200,5000 node werkstatt/render-film.js out/<id>/timeline.json
out/<id>/picture.mp4` writes `still-<ms>.png`. Like a Short, `out/<id>/film.mp4` stays out of git.

## Thumbnails

A video is found by its thumbnail and its title before anyone hears a voice. Every film gets its own thumbnail;
Shorts, reels and TikToks get a frame that works as one.

```
THUMBS=drafts.json node templates/render-thumb.js mach-was-draus --sheet   # video/out/thumbs/<id>/<variant>.png, sheet.png
```

`video/thumbnails.json` describes the variants with the elements of the reels (`templates/pop.html`), without animation:
1280 x 720 for YouTube (under 2 MB; the renderer falls back to JPEG), or 1080 x 1920 for a cover. `sheet.png` shows
all variants small and side by side, as in a feed: choose there, not at full size. Only the approved variant goes into
`thumbnails.json` in git, and its picture in `video/thumbnails/<id>.png`; drafts stay outside the public repository.

What makes a thumbnail work:
- **One idea, at most five words**, readable on a phone; not the same words as the title (title and thumbnail
  complete each other).
- **A big face** of the clique, cut off by the edge rather than small and whole.
- **Strong contrast** with the series' colours (coral, mustard, petrol, cream), thick ink outlines.
- **Nothing in the bottom right corner**: YouTube puts the duration there. The logo goes elsewhere.
- **A promise the video keeps.** No clickbait: no fake reactions, no things that do not happen in the video.

**Buffer cannot upload a custom thumbnail** (checked 1 December 2026: for YouTube it only takes `thumbnailOffset`, a
frame of the video, and YouTube may ignore even that). So:
- **Films:** Buffer publishes the video; Steffen then sets the approved thumbnail in the YouTube Studio app
  (video → edit → thumbnail → custom). Needs a verified channel.
- **Shorts, reels, TikToks:** the script names a cover moment, a still frame with the punchline and a big face;
  Buffer gets its time as `thumbnailOffset` (Instagram and TikTok use it as the cover).

## Lessons learned (29 Nov 2026)

- **Design once, then clone.** VoiceDesign invents a new voice on every call.
- **Several takes, then check.** Whisper picks the clearest of 2–4 takes.
- **Claude cannot hear.** Whisper and the pitch catch mumbling and wrong words, not an accent, an age or a mood. Offering
  Steffen three candidates side by side worked best.
- **Very hyped descriptions swallow words**; the clone of a fixed voice speaks more clearly.
- **English words** («Bro», «Food-Truck») pull some takes into English. Against an accent: «native German speaker, no
  English or American accent» in the description.
- **Swiss words, places and web addresses** go into `world/cast/lexicon.json`; it works for every voice.
- **Write numbers as words.** Whisper sometimes adds «Euro» to a price by itself; ask Steffen to listen.
- **Pitch is only a hint.** Jonas at 91 Hz sounded «creepy and too old», at 220 Hz «super»; Vreni at 189 Hz not female
  enough. The `f0` range in `cast.json` keeps takes near the approved voice.
- **Something in front can hide the thing a camera looks at**: check every camera shot as an image.

## Files

| Path | What |
|---|---|
| `werkstatt/` | `common.py` (paths, reads `world/`), `design.py`, `clone.py`, `check.py`; for Shorts `speak.py`, `short.py`, `render-short.js`; for films `film.py`, `render-film.js` (the scene pictures come from `templates/game-scenes.js`) |
| `shorts/` | approved scripts of the Shorts |
| `films/` | approved scripts of the landscape films |
| `thumbnails/` | approved thumbnails, ready for YouTube Studio |
| `thumbnails.json` | thumbnails and covers of the videos (approved variants), rendered by `templates/render-thumb.js` |
| `requirements/` | the two environments: `qwen.txt`, `check.txt` |
| `out/` | takes and renders, not in git |
