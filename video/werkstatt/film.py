"""Put a landscape film together from an approved script in films/<id>.json.

    .venv-qwen/bin/python werkstatt/speak.py films/<id>.json -n 2
    .venv-check/bin/python werkstatt/check.py out/<id>/takes --script films/<id>.json --keep out/<id>/best
    .venv-check/bin/python werkstatt/film.py films/<id>.json [--reuse-picture]
Every beat lasts as long as its line (lead + voice + pad) or its fixed 'dur'. Writes out/<id>/timeline.json, the
pictures (render-film.js), the sound (voices, sound effects made here from numbers, music lowered under the voices,
-14 LUFS), film.mp4 and film.srt (subtitles for YouTube). Music comes from claude-sjs/assets/music (MUSIC_DIR), the
map from sjs-donut-factory/world; nothing of either is copied here.
"""
import argparse
import json
import os
import subprocess
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

from common import OUT, ROOT, tidy
from stretch import stretch

SR = 48000
LEAD, PAD = 300, 450
VOICE_DB = -20  # every line at the same level, whoever speaks

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("--reuse-picture", action="store_true")
args = ap.parse_args()
film = json.loads((ROOT / args.script).read_text(encoding="utf-8"))
work = OUT / film["id"]
cues = film["cues"]


def music_file(name):
    for d in (os.environ.get("MUSIC_DIR"), ROOT.parent.parent / "claude-sjs" / "assets" / "music"):
        if d and (Path(d) / name).is_file():
            return Path(d) / name
    raise SystemExit(f"music not found: {name}")


# ---------- timeline ----------
beats, t, voices = [], 0, []
for b in film["beats"]:
    b = dict(b)
    if "cue" in b:
        c = cues[b["cue"]]
        y, _ = librosa.load(work / "best" / f"{b['cue']:02d}-{c['who']}.wav", sr=SR, mono=True)
        y = tidy(y, SR)  # trimmed, with a soft end
        if c.get("stretch"):  # drawn out, the pitch stays (e.g. a call with long vowels)
            y = stretch(y, 1 / c["stretch"], SR)
        loud = y[np.abs(y) > 0.02]  # the spoken part, without the quiet edges
        y = y * (10 ** (VOICE_DB / 20) / (np.sqrt(np.mean(loud ** 2)) + 1e-9))
        b.update(who=c["who"], line=c["text"], lead=b.get("lead", LEAD), voice=round(len(y) / SR * 1000))
        b["dur"] = b["lead"] + b["voice"] + b.get("pad", PAD)
        if b.get("freeze") == "end":  # the picture stops when the line is over
            b["freeze"] = b["lead"] + b["voice"] + 150
        voices.append((t + b["lead"], y))
    b["start"] = t
    t += b["dur"]
    beats.append(b)
total = t
(work / "timeline.json").write_text(json.dumps({"total": total, "beats": beats, "subtitles": film.get("subtitles", False)},
                                              ensure_ascii=False, indent=1))

# ---------- pictures ----------
if not (args.reuse_picture and (work / "picture.mp4").exists()):
    subprocess.run(["node", str(ROOT / "werkstatt" / "render-film.js"), str(work / "timeline.json"), str(work / "picture.mp4")], check=True)

# ---------- sound effects, made from numbers ----------
n = int(total / 1000 * SR) + SR
voice, sfx, bed = np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32)
for at, y in voices:
    i = int(at / 1000 * SR)
    voice[i:i + len(y)] += y[: max(0, n - i)]
rng = np.random.default_rng(7)


def env(length, attack, decay):
    x = np.arange(length) / SR
    return np.minimum(1, x / attack) * np.exp(-x / decay)


def heartbeat(sec):
    out = np.zeros(int(sec * SR), np.float32)
    for k in np.arange(0, sec - 0.4, 0.95):
        for off, amp in ((0, 1.0), (0.22, 0.7)):
            m = int(0.25 * SR); x = np.arange(m) / SR
            out[int((k + off) * SR):int((k + off) * SR) + m] += (amp * np.sin(2 * np.pi * (55 - 20 * x) * x) * env(m, 0.005, 0.07))[: len(out) - int((k + off) * SR)]
    return out * 0.9


def klonk():
    m = int(0.9 * SR); x = np.arange(m) / SR
    tone = sum(a * np.sin(2 * np.pi * f * x) for f, a in ((180, 1), (433, .6), (777, .4), (1310, .25)))
    return (tone * env(m, 0.002, 0.18) + rng.normal(0, 1, m) * env(m, 0.001, 0.02) * 0.8) * 0.5


def click():
    m = int(0.05 * SR); return rng.normal(0, 1, m) * env(m, 0.0005, 0.006) * 0.6


def hit():
    m = int(2.5 * SR); x = np.arange(m) / SR
    boom = np.sin(2 * np.pi * (70 * np.exp(-x * 2) + 30) * x) * env(m, 0.003, 0.6)
    return (boom + rng.normal(0, 1, m) * env(m, 0.001, 0.12) * 0.5) * 0.8


def buzz():  # a phone vibrating on a table: two short rattles
    m = int(0.75 * SR); x = np.arange(m) / SR
    gate = ((x % 0.38) < 0.22).astype(np.float32)
    return np.sign(np.sin(2 * np.pi * 150 * x)) * 0.5 * gate * np.minimum(1, (x % 0.38) / 0.01)


def typing():  # soft keys for half a second
    m = int(0.6 * SR); out = np.zeros(m, np.float32)
    for k in range(7):
        i = int((k * 0.08 + rng.uniform(0, 0.02)) * SR); n = int(0.03 * SR)
        out[i:i + n] += rng.normal(0, 1, n) * env(n, 0.0005, 0.004) * 0.5
    return out


def whoosh():  # air: noise that swells and falls, darker at the end
    m = int(0.8 * SR); x = np.arange(m) / SR
    y = np.convolve(rng.normal(0, 1, m), np.ones(12) / 12, mode="same")
    return y * np.sin(np.pi * x / 0.8) ** 2 * 1.2


def rain(sec):  # a soft rain bed
    m = int(sec * SR)
    y = np.convolve(rng.normal(0, 1, m), np.ones(6) / 6, mode="same") * 0.35
    drops = np.zeros(m, np.float32)
    for i in rng.integers(0, m, int(sec * 40)):
        n = int(0.01 * SR); drops[i:i + n] += rng.normal(0, 1, min(n, m - i)) * 0.25
    fade = np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (0.4 * SR))
    return (y + drops) * fade


SFX = {"heartbeat": None, "rain": None, "klonk": klonk, "click": click, "hit": hit, "buzz": buzz, "typing": typing, "whoosh": whoosh}
GAIN = {"heartbeat": 0.35, "rain": 0.5, "klonk": 0.5, "click": 0.35, "hit": 0.6, "buzz": 0.35, "typing": 0.6, "whoosh": 0.5}
for b in beats:
    names = list(b.get("sfx", []))
    if "chat" in b:  # keys while each message is typed
        step = (b.get("voice") or b["dur"]) / (len(b["chat"]) + 1)
        names += [f"typing@{int(b.get('lead', 0) + k * step)}" for k in range(len(b["chat"]))]
    for item in names:
        name, _, at = item.partition("@")  # "hit@1200": 1200 ms into the beat; "hit@end": when the line is over
        at = (b.get("lead", 0) + b.get("voice", 0) + 150) if at == "end" else int(at or 0)
        i = int((b["start"] + at) / 1000 * SR)
        if name == "rain":
            y = rain(b["dur"] / 1000) * GAIN[name]
            bed[i:i + len(y)] += y[: max(0, n - i)]
        elif name == "heartbeat":  # under this beat and the next one
            y = heartbeat(b["dur"] / 1000 + (beats[beats.index(b) + 1]["dur"] / 1000 if b is not beats[-1] else 0)) * GAIN[name]
            bed[i:i + len(y)] += y[: max(0, n - i)]
        else:
            y = SFX[name]() * GAIN[name]
            sfx[i:i + len(y)] += y[: max(0, n - i)]

# ---------- music: a part starts at a beat and runs until the next "music" change ----------
parts, current = [], None
for b in beats:
    if "music" in b:
        if current:
            current["end"] = b["start"]
            parts.append(current)
        current = None if b["music"] == "stop" else {"key": b["music"], "start": b["start"]}
    if current and "hit" in b:  # this beat (plus "hit" ms) is where the track's hit point should land
        current["hit"] = b["start"] + (0 if b["hit"] is True else b["hit"])
if current:
    current["end"] = total
    parts.append(current)
music = np.zeros(n, np.float32)
for p in parts:
    meta = film["music"][p["key"]]
    start = meta.get("from", 0.0)  # seconds into the track
    if "hit" in p and "hit" in meta:
        start = meta["hit"] - (p["hit"] - p["start"]) / 1000
    pad = max(0.0, -start)  # the track would have to start before the part: begin later instead
    y, _ = librosa.load(music_file(meta["file"]), sr=SR, mono=True, offset=max(0.0, start), duration=(p["end"] - p["start"]) / 1000 + 1.5 - pad)
    y = np.concatenate([np.zeros(int(pad * SR), np.float32), y]) * (10 ** (meta.get("level", -12) / 20))
    m = len(y); fade = int(0.8 * SR)
    y[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    y[-fade:] *= np.linspace(1, 0, fade)
    i = int(p["start"] / 1000 * SR)
    music[i:i + m] += y[: max(0, n - i)]
# lower the music under the voices (simple ducking with a smoothed envelope)
envv = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
duck = 1 - 0.6 * np.clip(envv / (envv.max() * 0.15 + 1e-9), 0, 1)
mix = voice + (music + bed) * duck + sfx
sf.write(work / "sound.wav", np.stack([mix, mix], axis=1) * 0.8, SR)

# ---------- subtitles ----------
def ts(ms):
    return f"{int(ms // 3600000):02d}:{int(ms // 60000) % 60:02d}:{int(ms // 1000) % 60:02d},{int(ms % 1000):03d}"


srt, k = [], 1
for b in beats:
    if "line" in b:
        a = b["start"] + b["lead"]
        srt.append(f"{k}\n{ts(a)} --> {ts(a + b['voice'] + 300)}\n{b['line']}\n")
        k += 1
(work / "film.srt").write_text("\n".join(srt), encoding="utf-8")

probe = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(work / "sound.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(probe[probe.rindex("{"):probe.rindex("}") + 1])
norm = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / "picture.mp4"), "-i", str(work / "sound.wav"),
                "-filter_complex", f"[1:a]{norm},aresample=48000,alimiter=limit=0.84:level=false[a]", "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", "-map_metadata", "-1",
                str(work / "film.mp4")], check=True)
print(f"film.mp4: {total / 1000:.1f} s, {len(beats)} beats, {len(srt)} subtitles")
