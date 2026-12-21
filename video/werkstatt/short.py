"""Put a Short together: the best take of each cue, pictures and subtitles in the look of the series, music.

    .venv-check/bin/python werkstatt/short.py shorts/01-wer-ist-die-clique.json [--music jazzhop/<track>.mp3]
Reads out/<id>/best/<cue>-<who>.wav (from check.py --keep), writes out/<id>/short.mp4 (1080x1920, 30 fps,
H.264 + AAC 48 kHz), cover.png and timeline.json. The music is lowered under the voices (ducking).
A music file is never committed: licences such as Pixabay's forbid passing on the track on its own. Tracks live in
the private repository claude-sjs (assets/music/, checked out next to this one) or wherever MUSIC_DIR points,
the same as for templates/sound.py; the script's "music" names the file relative to that folder.
"""
import os
import argparse
import html
import json
import subprocess
import textwrap
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

from common import CAST, OUT, ROOT

SR = 48000
LEAD, TAIL, END = 0.30, 0.45, 1.6       # seconds: before a line, after a line, after the last line
NAMES = {"erzaehler": "Erzähler", "mila": "Mila", "leo": "Leo", "aysha": "Aysha", "jonas": "Jonas", "vreni": "Tante Vreni"}
FIG = {"mila", "leo", "aysha", "jonas", "vreni"}

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("--music", help="background track, relative to claude-sjs/assets/music/ (default: the script's music)")
ap.add_argument("--music-db", type=float, default=-17.0, help="music level under the voices")
ap.add_argument("--reuse-picture", action="store_true", help="keep out/<id>/picture.mp4, only mix the sound again")
args = ap.parse_args()

script = json.loads((ROOT / args.script).read_text(encoding="utf-8"))
work = OUT / script["id"]


def find_music(name):
    if not name:
        return None
    dirs = [os.environ.get("MUSIC_DIR"), ROOT.parent.parent / "claude-sjs" / "assets" / "music"]
    for d in [None] + dirs:
        p = Path(name) if d is None else Path(d) / name
        if p.is_file():
            return p
    raise SystemExit(f"music not found: {name} (looked in MUSIC_DIR and ../claude-sjs/assets/music/)")


music = find_music(args.music or script.get("music", {}).get("file"))


def subtitle(text, y=1290, h=270):
    lines = "<br>".join(html.escape(l) for l in textwrap.wrap(text, 28))
    inner = ('<div style="background:#fff6e6;border:7px solid #1d1d1b;box-shadow:8px 8px 0 #1d1d1b;border-radius:20px;'
             'padding:16px 28px;font:900 50px/1.2 Nunito,Arial,sans-serif;color:#1d1d1b;text-align:center">' + lines + '</div>')
    return {"k": "rect", "x": 70, "y": y, "w": 940, "h": h, "z": 30,
            "style": "display:flex;align-items:flex-end;justify-content:center", "inner": inner, "a": [["up", 120, 420]]}


def shot_character(cue, dur):
    who, look = cue["who"], cue["look"]
    els = []
    if look.get("scene"):
        els += [{"k": "scene", "key": look["scene"], "x": 0, "y": 520, "w": 1080, "h": 760, "a": [["zoom", 0, dur, "linear"]]},
                {"k": "rect", "x": 0, "y": 511, "w": 1080, "h": 778, "style": "border-top:9px solid #1d1d1b;border-bottom:9px solid #1d1d1b"}]
    els += [{"k": "big", "text": NAMES[who], "x": 80, "y": 160, "w": 920, "fs": 150 if len(NAMES[who]) <= 6 else 118, "a": [["slam", 0, 380]]},
            {"k": "fig", "who": who, "x": 160, "y": 420, "w": 760, "a": [["up", 80, 600]]},
            {"k": "burst", "text": look["burst"], "x": 600, "y": 330, "w": 420, "fs": 84, "fill": look["fill"],
             **({"tc": look["tc"]} if look.get("tc") else {}), "a": [["pop", 450, 400]]},
            subtitle(cue["text"])]
    return {"dur": dur, "bg": look["bg"], "els": els}


def shot_intro(cue, dur):
    look = cue["look"]
    return {"dur": dur, "bg": look["bg"], "els": [
        {"k": "scene", "key": look["scene"], "x": 0, "y": 520, "w": 1080, "h": 760, "a": [["zoom", 0, dur, "linear"]]},
        {"k": "rect", "x": 0, "y": 511, "w": 1080, "h": 778, "style": "border-top:9px solid #1d1d1b;border-bottom:9px solid #1d1d1b"},
        {"k": "big", "text": look["title"], "x": 80, "y": 190, "w": 920, "fs": 170, "a": [["slam", 0, 420]]},
        subtitle(cue["text"])]}


def shots_outro(cue, dur, split):
    """Two pictures for the last line: the clique and the truck, then the logo and the link."""
    a = {"dur": split, "bg": "petrol", "els": [
        {"k": "scene", "key": "garage", "x": 0, "y": 520, "w": 1080, "h": 760, "a": [["zoom", 0, split, "linear"]]},
        {"k": "rect", "x": 0, "y": 511, "w": 1080, "h": 778, "style": "border-top:9px solid #1d1d1b;border-bottom:9px solid #1d1d1b"},
        {"k": "head", "who": "leo", "x": 40, "y": 150, "w": 250, "rot": -6, "a": [["pop", 0, 350]]},
        {"k": "head", "who": "jonas", "x": 290, "y": 130, "w": 250, "rot": 5, "a": [["pop", 150, 350]]},
        {"k": "head", "who": "aysha", "x": 540, "y": 150, "w": 250, "rot": -4, "a": [["pop", 300, 350]]},
        {"k": "head", "who": "mila", "x": 790, "y": 130, "w": 250, "rot": 6, "a": [["pop", 450, 350]]},
        subtitle(outro_parts(cue)[0])]}
    b = {"dur": dur - split, "bg": cue["look"]["bg"], "rays": True, "els": [
        {"k": "brand", "x": 90, "y": 330, "w": 900, "fs": 170, "a": [["slam", 0, 500]]},
        {"k": "rect", "x": 90, "y": 1080, "w": 900, "h": 150, "z": 30, "style": "display:flex;align-items:center;justify-content:center",
         "inner": '<div style="background:#1d1d1b;color:#fff6e6;border-radius:999px;padding:22px 44px 14px;'
                  'font:400 76px var(--display);box-shadow:8px 8px 0 #fff6e6">' + html.escape(cue["look"]["link"]) + '</div>',
         "a": [["pop", 600, 450]]},
        subtitle(outro_parts(cue)[1])]}
    return [a, b]


def outro_parts(cue):
    """The last line in two parts: under the clique, and under the logo. look.split names where the second begins
    (default: «Die Donut Clique»), look.end overrides the second subtitle."""
    look = cue["look"]
    if look.get("split"):
        i = cue["text"].index(look["split"])
        return cue["text"][:i].strip(), look.get("end", cue["text"][i:].strip())
    return cue["text"].split(". Die Donut Clique")[0] + ".", look.get("end", "Die Donut Clique. Gratis spielen auf donutclique.ch.")


# 1. voices: trim, place on the timeline
pieces, timeline, t = [], [], 0.0
cues = script["cues"]
for n, cue in enumerate(cues):
    y, _ = librosa.load(work / "best" / f"{n:02d}-{cue['who']}.wav", sr=SR, mono=True)
    y, _ = librosa.effects.trim(y, top_db=40)
    tail = END if n == len(cues) - 1 else TAIL
    start = t + LEAD
    dur = LEAD + len(y) / SR + tail
    timeline.append({"cue": n, "who": cue["who"], "start": round(start, 3), "voice": round(len(y) / SR, 3), "shot": round(dur, 3), "y": y})
    t += dur
voice = np.zeros(int(round(t * SR)) + SR // 10, dtype=np.float32)
for c in timeline:
    i = int(round(c["start"] * SR))
    voice[i:i + len(c["y"])] += c["y"]
voice *= 0.89 / max(1e-6, float(np.abs(voice).max()))
sf.write(work / "voice.wav", voice, SR)

# 2. pictures: one shot per cue (two for the last), durations from the voices
shots = []
for n, (cue, c) in enumerate(zip(cues, timeline)):
    ms = int(round(c["shot"] * 1000))
    if n == len(cues) - 1:
        # split where the voice pauses before "Die Donut Clique"
        y = c["y"]
        gaps = librosa.effects.split(y, top_db=35)
        ends = [e / SR for _, e in gaps[:-1]]
        guess = len(outro_parts(cue)[0]) / len(cue["text"]) * len(y) / SR
        cut = min(ends, key=lambda e: abs(e - guess)) if ends else guess
        shots += shots_outro(cue, ms, int(round((LEAD + cut + 0.15) * 1000)))
    elif cue["who"] in FIG:
        shots.append(shot_character(cue, ms))
    else:
        shots.append(shot_intro(cue, ms))
total_ms = sum(s["dur"] for s in shots)
(work / "shots.json").write_text(json.dumps({"shots": shots, "cover": int(timeline[1]["start"] * 1000) + 900}, ensure_ascii=False))
(work / "timeline.json").write_text(json.dumps([{k: v for k, v in c.items() if k != "y"} for c in timeline], indent=1))
if not (args.reuse_picture and (work / "picture.mp4").exists()):
    subprocess.run(["node", str(ROOT / "werkstatt" / "render-short.js"), str(work / "shots.json"),
                    str(work / "picture.mp4"), str(work / "cover.png")], check=True)

# 3. sound: voices on top, music lowered under them, faded out at the end; -14 LUFS like Shorts, TikTok and Reels
secs = total_ms / 1000
if music:
    fade = max(0.0, secs - 2.0)
    flt = (f"[1:a]aresample={SR},volume={args.music_db}dB,afade=t=in:d=0.6,afade=t=out:st={fade:.2f}:d=2,atrim=0:{secs:.2f}[m];"
           f"[2:a]aresample={SR},asplit=2[v][sc];"
           f"[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];"
           f"[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample={SR}[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / "picture.mp4"), "-stream_loop", "-1", "-i", str(music),
           "-i", str(work / "voice.wav"), "-filter_complex", flt, "-map", "0:v", "-map", "[a]"]
else:
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / "picture.mp4"), "-i", str(work / "voice.wav"),
           "-filter_complex", f"[1:a]apad,atrim=0:{secs:.2f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample={SR}[a]", "-map", "0:v", "-map", "[a]"]
cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", "-movflags", "+faststart",
        "-map_metadata", "-1", str(work / "short.mp4")]
subprocess.run(cmd, check=True)
print(f"short.mp4: {secs:.1f} s, {len(shots)} shots, music: {music.name if music else 'none'}")
