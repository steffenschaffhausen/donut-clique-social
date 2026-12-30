"""Check takes: Whisper writes down what it hears, compared word for word with the script; plus the pitch.

    .venv-check/bin/python werkstatt/check.py out/takes/design [--keep voices]
    .venv-check/bin/python werkstatt/check.py out/<id>/takes --script shorts/<id>.json --keep out/<id>/best
Takes are named <key>_<i>.wav (a voice: the sample sentence), <key>-<line>_<i>.wav (a line of world/cast/cast.json)
or <cue>-<key>_<i>.wav (a cue of a script).
A take outside the character's pitch range (world/cast/cast.json, "f0") loses. --keep copies the best take of each
group to that folder as <key>.wav or <key>-<line>.wav.
"""
import argparse
import difflib
import json
import re
import shutil
from pathlib import Path

import librosa
import numpy as np
from faster_whisper import WhisperModel

from common import CAST, ROOT, line, speak

# How Whisper writes numbers, back into words
NUM = {"4.50": "vier franken fünfzig", "4,50": "vier franken fünfzig", "1.20": "einen franken zwanzig",
       "1,20": "einen franken zwanzig", "2%": "zwei prozent", "2 %": "zwei prozent", "1": "eins"}


def norm(s):
    s = s.lower()
    for k, v in NUM.items():
        s = s.replace(k, v)
    s = s.replace("-", " ").replace("ß", "ss")
    return " ".join(re.sub(r"[^a-zäöüéè ]", " ", s).split())


ap = argparse.ArgumentParser()
ap.add_argument("folder", type=Path)
ap.add_argument("--keep", type=Path)
ap.add_argument("--script", help="a script in shorts/: takes are its cues")
args = ap.parse_args()
cues = json.loads((ROOT / args.script).read_text(encoding="utf-8"))["cues"] if args.script else None

whisper = WhisperModel("small", device="cpu", compute_type="int8")
best, report = {}, {}
for f in sorted(args.folder.glob("*.wav")):
    group = f.stem.rsplit("_", 1)[0]
    if cues:
        cue, _, key = group.partition("-")
        want = speak(cues[int(cue)].get("say", cues[int(cue)]["text"]))
    else:
        key, _, n = group.partition("-")
        want = speak(line(key, n or "sample"))
    y, sr = librosa.load(f, sr=16000)
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=600, sr=sr)
    f0 = f0[~np.isnan(f0)]
    pitch = float(np.median(f0)) if len(f0) else 0.0
    lang = "en" if cues and cues[int(f.stem.split("-")[0])].get("lang") == "English" else "de"
    heard = " ".join(s.text.strip() for s in whisper.transcribe(str(f), language=lang, beam_size=5)[0])
    match = difflib.SequenceMatcher(None, norm(want), norm(heard)).ratio()
    lo, hi = CAST[key].get("f0", [0, 9999])
    score = match - (0 if lo <= pitch <= hi else 0.5)
    print(f"{f.stem:16s} {len(y) / sr:4.1f}s  f0 {pitch:4.0f} Hz  match {match:.2f} | {heard}", flush=True)
    if group not in best or score > best[group][0]:
        best[group] = (score, f)
        report[group] = {"take": f.name, "match": round(match, 2), "f0": round(pitch)}

if args.keep:
    args.keep.mkdir(parents=True, exist_ok=True)
    for group, (_, f) in best.items():
        shutil.copy(f, args.keep / f"{group}.wav")
    print("kept", json.dumps(report, ensure_ascii=False))
