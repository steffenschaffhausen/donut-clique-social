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
| `werkstatt/` | `design.py`, `clone.py`, `check.py`, `common.py` |
| `requirements/` | the two environments: `qwen.txt`, `check.txt` |
| `out/` | takes and renders, not in git |
