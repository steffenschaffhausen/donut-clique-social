# Erzähl-Werkstatt – voices for the videos

Narrator and character voices for the videos of Die Donut Clique (YouTube, YouTube Shorts, TikTok,
Instagram Reels), and a tool any other project can use for spoken text. Everything runs on a normal CPU,
without a paid service.

For Claude: the skill `/ki-stimmen` in `claude-sjs` sums up rules and workflow; the knowledge and decisions are
on the Notion page «🎙️ KI-Stimmen» (under «🛠️ Arbeiten mit KI»).

## Rules

- **Only models that are free and may be used commercially.** Qwen3-TTS (Apache 2.0) for the voices,
  Whisper (MIT) for the check. Not allowed: models with a non-commercial licence (for example
  XTTS-v2, F5-TTS) and free plans of services without commercial rights. Decided on 29 November 2026.
- **No voice of a real person.** Every voice is designed from a description. No imitation of known voices.
  Recordings of real people are personal data and never go into this public repository.
- **Say that the voices are made by AI** in the description of every video.
- The game is the product: no ad revenue on YouTube.

## How a voice is made

1. **Describe** the character in `cast.json` (`design`): age, character, pace.
2. **Design**: Qwen3-TTS VoiceDesign speaks the `sample` sentence in several takes.
3. **Check**: Whisper writes down what it hears and compares it word for word with the script; the pitch must
   stay in the character's range (`f0`). The best take is kept.
4. **Fix the voice**: after Steffen has listened and approved, the take becomes `voices/<key>.wav`.
   Until then it stays in `out/` (not in git).
5. **Speak new lines** in that fixed voice (clone), so a character sounds the same in every video.

```
./setup.sh                                                          # once: two environments
.venv-qwen/bin/python werkstatt/design.py jonas -n 4                # takes in out/takes/design
.venv-check/bin/python werkstatt/check.py out/takes/design --keep out/best
.venv-qwen/bin/python werkstatt/clone.py mila 0 1 -n 2              # takes in out/takes/clone
.venv-check/bin/python werkstatt/check.py out/takes/clone --keep out/best
```

Models are downloaded from Hugging Face on first use (about 9 GB). On a CPU a sentence takes 20–40 seconds.
Chatterbox Multilingual (MIT) was tested as a second clone engine on 29 November 2026; Steffen preferred
Qwen3-TTS, so it is not used.

## Shorts

A Short (9:16, for YouTube Shorts, TikTok and Reels) is a script in `shorts/<id>.json`: one cue per line, with
the speaker, the text and the look of its picture, plus the music. Only scripts Steffen has approved go in here.

```
.venv-qwen/bin/python werkstatt/speak.py shorts/01-wer-ist-die-clique.json -n 3
.venv-check/bin/python werkstatt/check.py out/01-wer-ist-die-clique/takes --script shorts/01-wer-ist-die-clique.json --keep out/01-wer-ist-die-clique/best
.venv-check/bin/python werkstatt/short.py shorts/01-wer-ist-die-clique.json
```

`short.py` cuts each picture to the length of its line, draws it with the series' renderer (`templates/pop.html`)
and subtitles every line, lowers the music under the voices and brings the sound to -14 LUFS. The result,
`out/<id>/short.mp4`, stays out of git until Steffen approves it.

**Music** is never committed here: the Pixabay licence forbids passing on a track as a file of its own. Tracks live
in the private repository `claude-sjs` (`assets/music/`, checked out next to this one) or wherever `MUSIC_DIR`
points, the same as for `templates/sound.py`. A script names the file relative to that folder, with title, artist,
source and licence.

**Every video description** says that the voices are made by AI and lists the licences: voices Qwen3-TTS
(Apache 2.0), music (title, artist, Pixabay), fonts Luckiest Guy (Apache 2.0) and Nunito (SIL OFL 1.1).

## The cast

| Key | Voice | Approved |
|---|---|---|
| `erzaehler` | narrator: warm, deep, calm, a smile in the voice | 29 Nov 2026 |
| `mila` | the voice designed as the female narrator: warm, bright, lively | 29 Nov 2026 |
| `leo` | cheerful, hyped teenage boy, clear | 29 Nov 2026 |
| `aysha` | smart, confident teenage girl, precise, dry humour | 29 Nov 2026 |
| `jonas` | the friendliest of the clique: warm, gentle teenage boy (candidate C) | 29 Nov 2026 |
| `vreni` | Swiss grandmother: clearly female, slow, a little trembling, warm (candidate E) | 29 Nov 2026 |

The descriptions, sample sentences and pitch ranges are in `cast.json`. These voices belong to these characters:
another project gets its own cast (new entries in `cast.json`, its own approval), so a voice never stands for
two characters.

## Using the voices elsewhere

- **Any Claude session** with this repository can speak new lines: `werkstatt/clone.py` or a script for
  `werkstatt/speak.py`. The network must reach Hugging Face (`huggingface.co`, `us.aws.cdn.hf.co`,
  `cas-bridge.xethub.hf.co`, `cas-server.xethub.hf.co`, `transfer.xethub.hf.co`, `cdn-lfs.hf.co`).
- **In the game or the app** (`sjs-donut-factory`, `sjs-donut-clique-app`): only as finished audio files shipped
  with the game. The app sends nothing and must keep it that way, so no speech is generated on the device or
  fetched from a server. A spoken line is an asset like a picture: approved by Steffen, then built in.
- **Trailers and the website**: the same; the trailers in `sjs-donut-factory/assets/video` could get a narrator.
- **Other games** (Gods & Commandments, Two Cradles): design their own cast with `design.py`.
- **Not for Caro's AI**: this repository and the voices are in Steffen's area (ai-collaboration RULES.md).

## Lessons learned (29 Nov 2026)

- **Design once, then clone.** VoiceDesign invents a new voice on every call; a character only sounds the same
  in every video when its approved take is fixed in `voices/` and new lines are cloned from it.
- **Several takes, then check.** 2–4 takes per line; Whisper picks the clearest. About 20–40 s per take on 4 CPUs.
- **Claude cannot hear.** Whisper and the pitch catch mumbling and wrong words, not an accent, an age or a mood.
  Steffen listens to every new voice; offering 3 candidates side by side worked best.
- **Very hyped descriptions swallow words.** Leo's design take was unclear; the clone of his fixed voice is clear.
- **English words** («Bro», «Food-Truck») pull some takes into English. Against an accent: «native German speaker,
  no English or American accent» in the description.
- **Swiss words, places and web addresses** go into `lexicon.json`: Glace → Glasse, Brückwil → Brückwiel,
  donutclique.ch → Donut-Clique Punkt C H. It works for every voice.
- **Write numbers as words.** Whisper sometimes adds «Euro» to a price by itself; ask Steffen to listen.
- **Pitch is only a hint.** Jonas at 91 Hz sounded «creepy and too old», at 220 Hz «super»; Vreni at 189 Hz not
  female enough. The `f0` range in `cast.json` keeps takes near the approved voice.
- **Chatterbox Multilingual** (MIT) was tried as a second clone engine: it keeps the pitch better but made more
  mistakes in German; Steffen preferred Qwen3-TTS.
- **Loudness:** Shorts, TikTok and Reels expect about -14 LUFS; `short.py` sets it.

## Swiss words

A Standard German voice says some Swiss words wrong, for example «Glace» (Swiss: [ˈɡlasə], stress on the
first syllable). `lexicon.json` respells them for the voice only (`Glace` → `Glasse`); texts and subtitles keep
the normal spelling. When a take gets a word wrong, add it there and check it by ear.

## Files

| Path | What |
|---|---|
| `cast.json` | the characters: voice description, sample sentence, lines, pitch range, approval status |
| `lexicon.json` | Swiss words and how the voice says them |
| `voices/` | the fixed voice of each approved character (reference clips) |
| `shorts/` | approved scripts of the Shorts |
| `werkstatt/` | `design.py`, `clone.py`, `check.py`, `common.py`; for Shorts `speak.py`, `short.py`, `render-short.js` |
| `requirements/` | the two environments: `qwen.txt`, `check.txt` |
| `out/` | takes and renders, not in git |
