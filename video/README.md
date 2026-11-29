# Erzähl-Werkstatt – voices for the videos

Narrator and character voices for the videos of Die Donut Clique (YouTube, YouTube Shorts, TikTok,
Instagram Reels). Everything runs on a normal CPU, without a paid service.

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
