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
chat), `terms` (with `termsBg`, e.g. a rival's colour for price tags), `check`, `rain`, `donut`, `slowmo`. With
`"subtitles": true` in the script every line also appears in the picture (for watching without sound, e.g. in the game). The map moves with `Brueckwil.animate` (fireworks, water, smoke …).
Music settings live in the script: `from` (seconds into the track), `level` (dB), or `hit` (a second of the track that
lands on the beat marked `"hit"`). Sound effects can be timed: `"hit@end"`, `"buzz@500"`.

`film.py` builds the timeline, draws the pictures with `render-film.js` (the map of Brückwil by day or by night from
`sjs-donut-factory/world/`, the portraits and fonts from the game), makes the sound effects from numbers (no sample
files, no licence), lowers the music under the voices, brings the sound to -14 LUFS and writes `film.srt` for YouTube.
To check pictures without a whole render: `STILLS=1200,5000 node werkstatt/render-film.js out/<id>/timeline.json
out/<id>/picture.mp4` writes `still-<ms>.png`. Like a Short, `out/<id>/film.mp4` stays out of git.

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
- **Soft ends (7 Dec 2026).** Qwen3-TTS often stops right after the last sound, sometimes inside it, so a line ends
  abruptly. `short.py` and `film.py` trim a take with `common.tidy`: a short margin around the line and a 120 ms fade at
  its end, so the last word dies away instead of stopping. Other tools (e.g. the prototype in `sjs-donut-factory`) fade
  the end and add a quarter second of silence.

## Lessons learned (December 2026)

- **No hall.** `librosa.effects.time_stretch` smears every pulse of a voice when it makes it faster; it sounds like a room. `stretch.py` uses
  ffmpeg `atempo` instead. The measurement is repeatable (see the comment at the top of the file).
- **Record without asking the server.** Many runs in a row end in «429 Too Many Requests» at Hugging Face; load the model from its folder.
- **Whisper is an ear for words, not a judge.** It writes digits for numbers and «Seid» for «Seit». A low score is a reason to listen.
- **New Swiss words need several spellings** side by side; the one Steffen chooses goes into the dictionary.
- **The lower fifth of a vertical video is covered** by the apps (name, text, buttons): subtitles and jokes go to the top.
- **Check the file, not the parts.** Listen for every voice and every sound in the finished video, and look at a contact sheet of all of it:
  a mix once never reached the file, subtitles once lay over a face.
- **Loudness:** −14 LUFS for social media, peaks at most −1 dBFS.

## Lessons learned (December 2026)

- **No hall.** `librosa.effects.time_stretch` smears every pulse of a voice when it makes it faster; it sounds like a room. `stretch.py` uses
  ffmpeg `atempo` instead. The measurement is repeatable (see the comment at the top of the file).
- **Record without asking the server.** Many runs in a row end in «429 Too Many Requests» at Hugging Face; load the model from its folder.
- **Whisper is an ear for words, not a judge.** It writes digits for numbers and «Seid» for «Seit». A low score is a reason to listen.
- **New Swiss words need several spellings** side by side; the one Steffen chooses goes into the dictionary.
- **The lower fifth of a vertical video is covered** by the apps (name, text, buttons): subtitles and jokes go to the top.
- **Check the file, not the parts.** Listen for every voice and every sound in the finished video, and look at a contact sheet of all of it:
  a mix once never reached the file, subtitles once lay over a face.
- **Loudness:** −14 LUFS for social media, peaks at most −1 dBFS.

## Files

| Path | What |
|---|---|
| `werkstatt/` | `common.py` (paths, reads `world/`), `stretch.py` (faster or slower voices without a hall: ffmpeg `atempo`, not the phase vocoder of `librosa`), `design.py`, `clone.py`, `check.py`; for Shorts `speak.py`, `short.py`, `render-short.js`; for films `film.py`, `render-film.js` (the scene pictures come from `templates/game-scenes.js`) |
| `shorts/` | approved scripts of the Shorts |
| `films/` | approved scripts of the landscape films |
| `requirements/` | the two environments: `qwen.txt`, `check.txt` |
| `out/` | takes and renders, not in git |
