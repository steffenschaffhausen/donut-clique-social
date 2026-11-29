"""Put a sketch together: several characters in one picture, the one who speaks hops, name tag and subtitle in sync.

    .venv-check/bin/python werkstatt/sketch.py shorts/02-erster-tag-als-chef.json [--music pop/<track>.mp3]
A sketch script has "scenes" (background, cast, props) and "cues" (scene, who, text to speak, optional "sub" for the
subtitle, optional "together": cues with the same number are spoken at the same time). Reads out/<id>/best/<cue>-<who>.wav
(check.py --keep), writes out/<id>/short.mp4 (1080x1920, 30 fps, H.264 + AAC 48 kHz), cover.png and timeline.json.
Music as in short.py: never committed, found in claude-sjs/assets/music/ or MUSIC_DIR.
"""
import argparse
import html
import json
import os
import subprocess
import textwrap
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

from common import OUT, ROOT

SR = 48000
LEAD, TAIL = 0.10, 0.16        # seconds before and after a line (TikTok pace)
MAX_GAP = 0.18                 # longest pause kept inside a line
END_CARD = 2.4                 # seconds of the end card
NAMES = {"mila": "Mila", "leo": "Leo", "aysha": "Aysha", "jonas": "Jonas", "vreni": "Tante Vreni"}
TINT = {"mila": "#ff7a5c", "leo": "#7fd6b5", "aysha": "#e8b22c", "jonas": "#1f6f78", "vreni": "#f4a6c0"}
SUB_Y, SUB_H = 1160, 300       # subtitles above TikTok's caption area

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("--music", help="background track, relative to claude-sjs/assets/music/")
ap.add_argument("--music-db", type=float, default=-18.0)
ap.add_argument("--reuse-picture", action="store_true")
ap.add_argument("--tempo", type=float, default=1.15, help="speak faster without changing the pitch")
args = ap.parse_args()
script = json.loads((ROOT / args.script).read_text(encoding="utf-8"))
work = OUT / script["id"]


def find_music(name):
    if not name:
        return None
    for d in [os.environ.get("MUSIC_DIR"), ROOT.parent.parent / "claude-sjs" / "assets" / "music"]:
        if d and (Path(d) / name).exists():
            return Path(d) / name
    raise SystemExit(f"music not found: {name}")


music = find_music(args.music or script.get("music", {}).get("file"))

# ---------- 1. voices on a timeline (cues with the same "together" start at the same time) ----------
cues, groups = script["cues"], []
for n, cue in enumerate(cues):
    if cue.get("together") and groups and groups[-1][0].get("together") == cue["together"]:
        groups[-1][1].append(n)
    else:
        groups.append((cue, [n]))
timeline, t, clips = [], 0.0, []
for first, ns in groups:
    longest = 0.0
    for n in ns:
        y, _ = librosa.load(work / "best" / f"{n:02d}-{cues[n]['who']}.wav", sr=SR, mono=True)
        y, _ = librosa.effects.trim(y, top_db=40)
        parts = librosa.effects.split(y, top_db=38)
        if len(parts) > 1:  # shorten long pauses inside the line
            keep, gap = [], int(MAX_GAP * SR)
            for i, (a, b) in enumerate(parts):
                if i:
                    keep.append(y[parts[i - 1][1]:parts[i - 1][1] + min(gap, a - parts[i - 1][1])])
                keep.append(y[a:b])
            y = np.concatenate(keep)
        if args.tempo != 1:
            y = librosa.effects.time_stretch(y, rate=args.tempo)
        clips.append((t + LEAD, y * (0.6 if len(ns) > 1 else 1.0)))
        longest = max(longest, len(y) / SR)
    for n in ns:
        timeline.append({"cue": n, "who": cues[n]["who"], "scene": cues[n]["scene"], "start": round(t + LEAD, 3),
                         "end": round(t + LEAD + longest, 3), "group": ns[0]})
    t += LEAD + longest + TAIL
voice = np.zeros(int(round((t + END_CARD) * SR)) + SR // 10, dtype=np.float32)
for at, y in clips:
    i = int(round(at * SR))
    voice[i:i + len(y)] += y
voice *= 0.89 / max(1e-6, float(np.abs(voice).max()))
sf.write(work / "voice.wav", voice, SR)

# ---------- 2. pictures: one shot per run of cues in the same scene ----------
def frames_visible(windows, dur, fade=60):
    """Keyframes for opacity: visible only inside the windows (ms within the shot)."""
    kf = [{"opacity": 0, "offset": 0}]
    for a, b in windows:
        a, b = max(0, a), min(dur, b)
        kf += [{"opacity": 0, "offset": a / dur}, {"opacity": 1, "offset": min(b, a + fade) / dur},
               {"opacity": 1, "offset": max(a + fade, b - fade) / dur}, {"opacity": 0, "offset": b / dur}]
    kf.append({"opacity": 0, "offset": 1})
    return clean(kf)


def frames_hop(windows, dur, enter=True, period=300, height=34):
    """Keyframes for a figure: slides in at the start of the shot, hops while it speaks."""
    kf = [{"transform": "translateY(900px)", "offset": 0}] if enter else [{"transform": "translateY(0)", "offset": 0}]
    kf.append({"transform": "translateY(0)", "offset": min(1, 420 / dur)} if enter else {"transform": "translateY(0)", "offset": 0})
    for a, b in windows:
        x = max(a, 420 if enter else 0)
        kf.append({"transform": "translateY(0) scale(1,1)", "offset": x / dur})
        while x + period <= b:
            kf += [{"transform": f"translateY(-{height}px) scale(.97,1.04)", "offset": (x + period * 0.45) / dur},
                   {"transform": "translateY(0) scale(1.04,.96)", "offset": (x + period * 0.9) / dur},
                   {"transform": "translateY(0) scale(1,1)", "offset": (x + period) / dur}]
            x += period
    kf.append({"transform": "translateY(0)", "offset": 1})
    return clean(kf)


def clean(kf):
    """Offsets must rise and stay within 0..1."""
    out, last = [], -1
    for k in kf:
        o = min(1.0, max(0.0, k["offset"]))
        if o < last:
            continue
        k = dict(k, offset=round(o, 5))
        out.append(k)
        last = o
    return out


def layout(cast):
    n = len(cast)
    if n == 1:
        return {cast[0]: (190, 470, 700)}
    if n == 2:
        return {cast[0]: (-30, 560, 600), cast[1]: (510, 560, 600)}
    if n == 3:
        return {cast[0]: (-40, 640, 450), cast[1]: (315, 600, 450), cast[2]: (670, 640, 450)}
    return {c: (-40 + i * 265, 620 + (i % 2) * 60, 380) for i, c in enumerate(cast)}


def subtitle(text, windows, dur):
    lines = "<br>".join(html.escape(l) for l in textwrap.wrap(text, 26))
    inner = ('<div style="background:#fff6e6;border:7px solid #1d1d1b;box-shadow:8px 8px 0 #1d1d1b;border-radius:20px;'
             'padding:14px 26px;font:900 52px/1.18 Nunito,Arial,sans-serif;color:#1d1d1b;text-align:center">' + lines + '</div>')
    return {"k": "rect", "x": 70, "y": SUB_Y, "w": 940, "h": SUB_H, "z": 40,
            "style": "display:flex;align-items:flex-start;justify-content:center", "inner": inner,
            "a": [[frames_visible(windows, dur), 0, dur, "linear"]]}


def name_tag(who, x, y, w, windows, dur):
    inner = ('<div style="display:inline-block;background:' + TINT[who] + ';border:6px solid #1d1d1b;border-radius:999px;'
             'padding:10px 30px 4px;font:400 50px var(--display);color:#1d1d1b;box-shadow:6px 6px 0 #1d1d1b">'
             + html.escape(NAMES[who]) + '</div>')
    return {"k": "rect", "x": x, "y": max(330, y - 70), "w": w, "h": 100, "z": 35,
            "style": "display:flex;justify-content:center", "inner": inner,
            "a": [[frames_visible(windows, dur), 0, dur, "linear"]]}


def top_text(text, size=70):
    inner = ('<div style="background:#1d1d1b;color:#fff6e6;border-radius:22px;padding:22px 30px 14px;text-align:center;'
             'font:400 ' + str(size) + 'px/1.05 var(--display);box-shadow:8px 8px 0 #fff6e6">' + html.escape(text) + '</div>')
    return {"k": "rect", "x": 60, "y": 150, "w": 960, "h": 260, "z": 45,
            "style": "display:flex;align-items:flex-start;justify-content:center", "inner": inner, "a": [["pop", 0, 400]]}


def ms(s):
    return int(round(s * 1000))


runs = []
for c in timeline:
    if runs and runs[-1]["scene"] == c["scene"]:
        runs[-1]["cues"].append(c)
    else:
        runs.append({"scene": c["scene"], "cues": [c]})
shots, t0 = [], 0.0
for k, run in enumerate(runs):
    sc = script["scenes"][run["scene"]]
    t1 = runs[k + 1]["cues"][0]["start"] - LEAD if k + 1 < len(runs) else t
    dur = ms(t1 - t0)
    rel = lambda s: ms(s - t0)
    els = []
    if sc.get("scene"):
        els += [{"k": "scene", "key": sc["scene"], "x": 0, "y": 430, "w": 1080, "h": 700, "a": [["zoom", 0, dur, "linear"]]},
                {"k": "rect", "x": 0, "y": 421, "w": 1080, "h": 718, "style": "border-top:9px solid #1d1d1b;border-bottom:9px solid #1d1d1b"}]
    if sc.get("frame") == "phone":
        els.append({"k": "rect", "x": 120, "y": 380, "w": 840, "h": 1100, "z": 1,
                    "style": "border:16px solid #1d1d1b;border-radius:70px;background:rgba(255,246,230,.35);box-shadow:14px 14px 0 #1d1d1b",
                    "a": [["pop", 0, 350]]})
    pos = layout(sc["cast"])
    for who in sc["cast"]:
        x, y, w = pos[who]
        win = [(rel(c["start"]), rel(c["end"])) for c in run["cues"] if c["who"] == who]
        els.append({"k": "fig", "who": who, "x": x, "y": y, "w": w, "z": 10 if win else 5,
                    "a": [[frames_hop(win, dur), 0, dur, "linear"]]})
        solo = [(rel(c["start"]), rel(c["end"])) for c in run["cues"]
                if c["who"] == who and sum(1 for d in timeline if d["group"] == c["group"]) == 1]
        if solo:
            els.append(name_tag(who, x, y, w, solo, dur))
        if who == sc.get("cloud"):
            first = min((rel(c["start"]) for c in run["cues"] if c["who"] == who), default=0)
            els.append({"k": "small", "text": "☁️", "x": x + w * 0.25, "y": y - 150, "w": 300, "fs": 200, "z": 20,
                        "a": [["pop", max(0, first - 150), 400], ["wiggle", first + 300, 1600, "ease-in-out", 3]]})
    if sc.get("prop"):
        els.append({"k": "small", "text": sc["prop"], "x": 600 if len(sc["cast"]) == 1 else 330, "y": 360, "w": 520, "fs": 260, "z": 12,
                    "a": [["pop", 500, 400], ["wiggle", 900, 1200, "ease-in-out", 2]]})
    for i, tag in enumerate(sc.get("tags", [])):
        els.append({"k": "box", "text": tag + " Fr.", "x": 70 + i * 330, "y": 330, "fs": 64, "rot": (-4, 3, -2)[i], "z": 12,
                    "a": [["pop", 200 + i * 150, 350]]})
    if sc.get("burst"):
        hit = next((c for c in run["cues"] if c["cue"] == sc["burstAt"]), run["cues"][0])
        els.append({"k": "burst", "text": sc["burst"], "x": 560, "y": 230, "w": 480, "fs": 90, "fill": "#ff7a5c", "tc": "#fff6e6",
                    "z": 30, "a": [["pop", rel(hit["start"]) + 200, 380]]})
        if sc.get("tag"):
            els.append({"k": "box", "text": sc["tag"], "x": 640, "y": 560, "fs": 70, "rot": 4, "z": 31,
                        "a": [["pop", rel(hit["start"]) + 450, 350]]})
    if k == 0 and script.get("hook"):
        els.append(top_text(script["hook"], 62))
    if sc.get("top"):
        els.append(top_text(sc["top"], 84))
    seen = set()
    for c in run["cues"]:
        if c["group"] in seen:
            continue
        seen.add(c["group"])
        cue = cues[c["cue"]]
        els.append(subtitle(cue.get("sub", cue["text"]), [(rel(c["start"]), rel(c["end"]) + 120)], dur))
    shots.append({"dur": dur, "bg": sc["bg"], "els": els})
    t0 = t1
shots.append({"dur": ms(END_CARD), "bg": "coral", "rays": True, "els": [
    {"k": "brand", "x": 90, "y": 330, "w": 900, "fs": 170, "a": [["slam", 0, 500]]},
    {"k": "rect", "x": 90, "y": 1080, "w": 900, "h": 150, "z": 30, "style": "display:flex;align-items:center;justify-content:center",
     "inner": '<div style="background:#1d1d1b;color:#fff6e6;border-radius:999px;padding:22px 44px 14px;'
              'font:400 76px var(--display);box-shadow:8px 8px 0 #fff6e6">donutclique.ch</div>', "a": [["pop", 400, 450]]},
    {"k": "box", "text": "Gratis spielen", "x": 330, "y": 1290, "fs": 56, "a": [["up", 700, 400]]}]})
total = sum(s["dur"] for s in shots)
(work / "shots.json").write_text(json.dumps({"shots": shots, "cover": shots[0]["dur"] + 900}, ensure_ascii=False))
(work / "timeline.json").write_text(json.dumps(timeline, indent=1))
if not (args.reuse_picture and (work / "picture.mp4").exists()):
    subprocess.run(["node", str(ROOT / "werkstatt" / "render-short.js"), str(work / "shots.json"),
                    str(work / "picture.mp4"), str(work / "cover.png")], check=True)

# ---------- 3. sound: voices on top, music ducked under them, -14 LUFS ----------
secs = total / 1000
if music:
    flt = (f"[1:a]aresample={SR},volume={args.music_db}dB,afade=t=in:d=0.4,afade=t=out:st={max(0, secs - 1.5):.2f}:d=1.5,atrim=0:{secs:.2f}[m];"
           f"[2:a]aresample={SR},asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];"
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
