"""Put a sketch together: several characters in one picture, the one who speaks hops, name tag and subtitle in sync.

    .venv-check/bin/python werkstatt/sketch.py shorts/<id>.json [--music pop/<track>.mp3] [--tempo 1.15]
Reads out/<id>/best/<cue>-<who>.wav (check.py --keep), writes out/<id>/short.mp4 (1080x1920, 30 fps, H.264 + AAC
48 kHz), cover.png and timeline.json. Music as in short.py: never committed, found in claude-sjs/assets/music/ or MUSIC_DIR.

Script
  cues    scene, who, text (spoken), optional: sub (subtitle), nosub, together (same number = spoken at the same time),
          pre / post (seconds before / after the line, default LEAD / TAIL)
  scenes  bg, cast, optional: pos {who: [x, y, w]}, enter (figures slide in, default true), halo, scene (a background
          band from templates/scenes.json), frame "phone", prop, tags, burst/burstAt/burstBox [x, y, w]/tag, cloud, top, els (renderer
          elements, see below)
  cam     {kf, delay, dur}: a free move of the camera layer (e.g. a shake), or {focus: who, like: [x, y, w], delay, dur}: elements with "cam" (and the scene's figures) start zoomed in on
          one figure, framed as it was in the shot before, then the camera pulls back to the full view
  hook    text on top of the first scene;  loop: true = no end card (the last line cuts back to the first)
  sfx     [{at, fx, gain, dur}] comic sounds (impact, whoosh, bloop, splash, splat, kaching, klonk, ding, cricket, wind)
  music_mute  [from, to] or a list of them: silence the music, e.g. for an awkward pause
  outro   {dur, bg, els}: an own last picture without a voice instead of the end card
Times in els and sfx are tokens: "c5+200" = 200 ms after cue 5 starts, "e5-100" = 100 ms before its voice ends,
"s+300" = 300 ms into the shot (els only), "end" = the end of the video. An element with "show": [from, to] is only
visible in between. "{DONUT}" in a rect's inner HTML is the one Donut Clique logo (the game's donut).
"""
import argparse
import html
import importlib.util
import json
import os
import re
import subprocess
import textwrap
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

from common import OUT, ROOT
from stretch import stretch

SR = 48000
LEAD, TAIL = 0.10, 0.16        # seconds before and after a line (TikTok pace)
MAX_GAP = 0.18                 # longest pause kept inside a line
END_CARD = 2.4                 # seconds of the end card (not for loops)
NAMES = {"mila": "Mila", "leo": "Leo", "aysha": "Aysha", "jonas": "Jonas", "vreni": "Tante Vreni"}
TINT = {"mila": "#ff7a5c", "leo": "#7fd6b5", "aysha": "#e8b22c", "jonas": "#1f6f78", "vreni": "#f4a6c0"}
SUB_Y, SUB_H = 1160, 300       # subtitles above TikTok's caption area
DONUT = ('<svg viewBox="0 0 46 46" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">'
         '<circle cx="23" cy="23" r="19" fill="#e8a961" stroke="#1d1d1b" stroke-width="4"/>'
         '<circle cx="23" cy="23" r="13.5" fill="#6b3e26" stroke="#1d1d1b" stroke-width="3.5"/>'
         '<path d="M13 23 L18 17 L23 27 L28 18 L33 25" fill="none" stroke="#7fd6b5" stroke-width="3.5" '
         'stroke-linecap="round" stroke-linejoin="round"/>'
         '<circle cx="23" cy="23" r="5" fill="#bfe3df" stroke="#1d1d1b" stroke-width="3.5"/></svg>')

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("--music", help="background track, relative to claude-sjs/assets/music/")
ap.add_argument("--music-db", type=float, default=-18.0)
ap.add_argument("--reuse-picture", action="store_true")
ap.add_argument("--tempo", type=float, default=1.15, help="speak faster without changing the pitch")
args = ap.parse_args()
script = json.loads((ROOT / args.script).read_text(encoding="utf-8"))
work = OUT / script["id"]
LOOP = bool(script.get("loop"))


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


def voice_of(n):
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
        y = stretch(y, args.tempo, SR)
    return y


timeline, t, clips = [], 0.0, []
for first, ns in groups:
    pre, post = first.get("pre", LEAD), first.get("post", TAIL)
    ys = [voice_of(n) for n in ns]
    longest = max(len(y) for y in ys) / SR
    for n, y in zip(ns, ys):
        clips.append((t + pre, y * (0.6 if len(ns) > 1 else 1.0)))
        timeline.append({"cue": n, "who": cues[n]["who"], "scene": cues[n]["scene"], "pre": pre,
                         "start": round(t + pre, 3), "end": round(t + pre + longest, 3), "group": ns[0]})
    t += pre + longest + post
OUTRO = script.get("outro")
total_s = t + (OUTRO["dur"] if OUTRO else 0 if LOOP else END_CARD)
voice = np.zeros(int(round(total_s * SR)) + SR // 10, dtype=np.float32)
for at, y in clips:
    i = int(round(at * SR))
    voice[i:i + len(y)] += y
voice *= 0.89 / max(1e-6, float(np.abs(voice).max()))
CUE = {c["cue"]: c for c in timeline}


def at(token, t0=0.0):
    """A time token as ms relative to t0 (seconds): numbers stay, "c5+200", "e5-100", "s+300", "end"."""
    if isinstance(token, (int, float)):
        return token
    m = re.fullmatch(r"\s*(c|e|s|end)(\d*)((?:\s*[+-]\s*\d+)*)\s*", str(token))
    if not m:
        raise SystemExit(f"bad time token: {token}")
    kind, num = m.group(1), m.group(2)
    off = sum(int(x.replace(" ", "")) for x in re.findall(r"[+-]\s*\d+", m.group(3)))
    base = {"c": lambda: CUE[int(num)]["start"], "e": lambda: CUE[int(num)]["end"], "s": lambda: t0,
            "end": lambda: total_s}[kind]()
    return int(round((base - t0) * 1000)) + off


# ---------- 2. pictures: one shot per run of cues in the same scene ----------
def clean(kf):
    """Offsets must rise and stay within 0..1."""
    out, last = [], -1
    for k in kf:
        o = min(1.0, max(0.0, k["offset"]))
        if o < last:
            continue
        out.append(dict(k, offset=round(o, 5)))
        last = o
    return out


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
    """Keyframes for a figure: slides in at the start of the shot (if enter), hops while it speaks."""
    kf = [{"transform": "translateY(900px)" if enter else "translateY(0)", "offset": 0},
          {"transform": "translateY(0)", "offset": min(1, 420 / dur) if enter else 0}]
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
    return {"k": "rect", "x": 70, "y": SUB_Y, "w": 940, "h": SUB_H, "z": 50,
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


def resolve(el, t0, dur, windows):
    """Time tokens in a scene element's animations and "show"; "follow" (hop with a figure, optionally after flying
    in from "fly" within "flyMs"); the logo placeholder."""
    el = json.loads(json.dumps(el))
    a = []
    if el.get("follow"):
        kf = frames_hop(windows.get(el.pop("follow"), []), dur, enter=False)
        if el.get("fly"):
            kf = clean([{"transform": el.pop("fly"), "offset": 0},
                        {"transform": "translateY(0)", "offset": el.pop("flyMs", 380) / dur}] + kf[2:])
        a.append([kf, 0, dur, "linear"])
    for an in el.get("a", []):
        an = list(an)
        if an[0] == "count":
            an[3] = at(an[3], t0)
        elif len(an) > 1:
            an[1] = at(an[1], t0)
        a.append(an)
    if el.get("show"):
        f, to = el.pop("show")
        a.append([frames_visible([(at(f, t0), at(to, t0))], dur), 0, dur, "linear"])
    el["a"] = a
    if el.get("inner"):
        el["inner"] = el["inner"].replace("{DONUT}", DONUT)
    return el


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
    t1 = runs[k + 1]["cues"][0]["start"] - runs[k + 1]["cues"][0]["pre"] if k + 1 < len(runs) else t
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
    pos = dict(layout(sc["cast"]), **{w: tuple(p) for w, p in sc.get("pos", {}).items()})
    for who in sc["cast"]:
        x, y, w = pos[who]
        win = [(rel(c["start"]), rel(c["end"]) + cues[c["cue"]].get("hop_extra", 0)) for c in run["cues"] if c["who"] == who]
        els.append({"k": "fig", "who": who, "x": x, "y": y, "w": w, "z": 10 if win else 5, **({"cam": True} if sc.get("cam") else {}),
                    "a": [[frames_hop(win, dur, sc.get("enter", True)), 0, dur, "linear"]]})
        solo = [(rel(c["start"]), rel(c["end"])) for c in run["cues"]
                if c["who"] == who and sum(1 for d in timeline if d["group"] == c["group"]) == 1]
        if solo and len(sc["cast"]) > 1:
            els.append(dict(name_tag(who, x, y, w, solo, dur), **({"cam": True} if sc.get("cam") else {})))
        if sc.get("halo"):
            els.append({"k": "rect", "x": x + w * 0.27, "y": y + w * 0.07, "w": w * 0.46, "h": w * 0.13, "z": 11,
                        "style": "border:11px solid #e8b22c;border-radius:50%;box-shadow:0 0 34px #fff6e6,inset 0 0 18px #fff6e6",
                        "a": [["wiggle", 0, 1400, "ease-in-out", 3]]})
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
        bx, by, bw = sc.get("burstBox", (560, 230, 480))  # x, y, width: higher when the figure on the right has a name tag
        els.append({"k": "burst", "text": sc["burst"], "x": bx, "y": by, "w": bw, "fs": 90 * bw / 480, "fill": "#ff7a5c", "tc": "#fff6e6",
                    "z": 30, "a": [["pop", rel(hit["start"]) + 200, 380]]})
        if sc.get("tag"):
            els.append({"k": "box", "text": sc["tag"], "x": bx + 80, "y": by + 330, "fs": 70, "rot": 4, "z": 31,
                        "a": [["pop", rel(hit["start"]) + 450, 350]]})
    wins = {who: [(rel(c["start"]), rel(c["end"])) for c in run["cues"] if c["who"] == who] for who in sc["cast"]}
    els += [resolve(e, t0, dur, wins) for e in sc.get("els", [])]
    if k == 0 and script.get("hook"):
        els.append(top_text(script["hook"], 62))
    if sc.get("top"):
        els.append(top_text(sc["top"], 84))
    seen = set()
    for c in run["cues"]:
        cue = cues[c["cue"]]
        if c["group"] in seen or cue.get("nosub"):
            continue
        seen.add(c["group"])
        els.append(subtitle(cue.get("sub", cue["text"]), [(rel(c["start"]), rel(c["end"]) + 120)], dur))
    shot = {"dur": dur, "bg": sc["bg"], **({"speed": sc["speed"]} if sc.get("speed") else {}), "els": els}
    if sc.get("cam"):  # a camera move: start close on one figure, framed like "like" [x, y, w], then move to the full view
        cm = sc["cam"]
    if sc.get("cam") and cm.get("kf"):  # a free camera move, e.g. a shake
        shot["cam"] = {"kf": cm["kf"], "delay": at(cm.get("delay", "s+0"), t0), "dur": cm.get("dur", 900),
                       "easing": cm.get("easing", "linear")}
    elif sc.get("cam"):
        fx, fy, fw = pos[cm["focus"]]
        lx, ly, lw = cm["like"]
        k_ = lw / fw
        shot["cam"] = {"kf": [{"transform": f"translate({lx - k_ * fx:.1f}px,{ly - k_ * fy:.1f}px) scale({k_:.4f})"},
                              {"transform": "translate(0px,0px) scale(1)"}],
                       "delay": at(cm.get("delay", "s+0"), t0), "dur": cm.get("dur", 900), "easing": cm.get("easing")}
    shots.append(shot)
    t0 = t1
if OUTRO:  # an own last picture without a voice, e.g. "Morgen: Jonas"
    od = ms(OUTRO["dur"])
    shots.append({"dur": od, "bg": OUTRO.get("bg", "coral"), "rays": True,
                  "els": [resolve(e, t, od, {}) for e in OUTRO.get("els", [])]})
elif not LOOP:
    shots.append({"dur": ms(END_CARD), "bg": "coral", "rays": True, "els": [
        {"k": "brand", "x": 90, "y": 330, "w": 900, "fs": 170, "a": [["slam", 0, 500]]},
        {"k": "rect", "x": 90, "y": 1080, "w": 900, "h": 150, "z": 30, "style": "display:flex;align-items:center;justify-content:center",
         "inner": '<div style="background:#1d1d1b;color:#fff6e6;border-radius:999px;padding:22px 44px 14px;'
                  'font:400 76px var(--display);box-shadow:8px 8px 0 #fff6e6">donutclique.ch</div>', "a": [["pop", 400, 450]]}]})
total = sum(s["dur"] for s in shots)
cover = script.get("cover")
(work / "shots.json").write_text(json.dumps({"shots": shots, "cover": at(cover) if cover else shots[0]["dur"] + 900}, ensure_ascii=False))
(work / "timeline.json").write_text(json.dumps(timeline, indent=1))
if not (args.reuse_picture and (work / "picture.mp4").exists()):
    subprocess.run(["node", str(ROOT / "werkstatt" / "render-short.js"), str(work / "shots.json"),
                    str(work / "picture.mp4"), str(work / "cover.png")], check=True)

# ---------- 3. comic sounds on their own track ----------
spec = importlib.util.spec_from_file_location("seriesound", ROOT.parent / "templates" / "sound.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
rng = np.random.default_rng(11)


def cricket(dur=1.2):
    n, out = int(dur * S.SR), None
    out = np.zeros(n)
    t = 0.05
    while t < dur - 0.2:
        for k in range(3):  # three chirps, then a breath
            i = int((t + k * 0.055) * S.SR)
            m = int(0.035 * S.SR)
            if i + m < n:
                out[i:i + m] += np.sin(2 * np.pi * 4300 * S.t_(m)) * np.sin(np.pi * S.t_(m) / 0.035) * 0.22
        t += 0.42
    return out


def recorder(dur=2.2):
    """A school recorder played badly: off-key notes, a wobble, a squeak at the end."""
    notes = [(880, .32), (988, .32), (1060, .45), (790, .3), (905, .5)]
    out, t = [], 0.0
    for f, d in notes:
        n = int(d * S.SR)
        tt = S.t_(n)
        fr = f * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * tt)) * (1 + 0.02 * np.sin(2 * np.pi * 0.7 * (tt + t)))
        ph = 2 * np.pi * np.cumsum(fr) / S.SR
        x = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * S.noise(n)
        env = np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.04)
        out.append(x * env * 0.35)
        t += d
    n = int(0.16 * S.SR)
    out.append(np.sin(2 * np.pi * np.cumsum(np.linspace(2100, 2600, n)) / S.SR) * np.sin(np.pi * S.t_(n) / 0.16) * 0.25)
    return np.concatenate(out)[:int(dur * S.SR)]


def sad():
    """Bwomp: two falling notes, for a lost follower."""
    out = []
    for f0, f1, d in ((392, 370, .16), (330, 262, .34)):
        n = int(d * S.SR)
        f = np.linspace(f0, f1, n)
        x = S.filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / S.SR)), 'lowpass', 1200)
        out.append(x * np.minimum(1, S.t_(n) / 0.01) * np.exp(-S.t_(n) / (d * 0.8)) * 0.4)
    return np.concatenate(out)


def scratch():
    """A record scratch: noise swept fast up and down."""
    n = int(0.35 * S.SR)
    x = S.sweep_filter(S.noise(n), 'lowpass', 400, 5000, 16)
    return x * np.abs(np.sin(2 * np.pi * 3 * S.t_(n))) * 0.8


def glitch(dur=0.7):
    """A broken screen: buzzing square bursts and crackle."""
    n = int(dur * S.SR)
    t = S.t_(n)
    gate = (np.sin(2 * np.pi * 13 * t) > 0.2).astype(float) * (np.sin(2 * np.pi * 3.1 * t) > -0.6)
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.3 + np.sign(np.sin(2 * np.pi * 2400 * t)) * 0.08
    crackle = S.noise(n) * (S.noise(n) > 2.2) * 0.8
    return S.filt(buzz * gate + crackle, 'lowpass', 6000) * 0.6


def roar(dur=2.5):
    """A rocket engine: deep rumble and hiss, swelling in and fading out."""
    n = int(dur * S.SR)
    t = S.t_(n)
    rumble = S.filt(S.noise(n), 'lowpass', 180) * 2.2
    hiss = S.filt(S.noise(n), 'bandpass', [600, 4000]) * 0.5
    crackle = S.noise(n) * (S.noise(n) > 2.4) * 0.5
    env = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.9)
    return np.tanh((rumble + hiss + crackle) * env * 1.4) * 0.8


def wind(dur=1.5):
    n = int(dur * S.SR)
    x = S.sweep_filter(S.noise(n), 'lowpass', 500, 1400, 10)
    return x * np.sin(np.pi * S.t_(n) / dur) ** 2 * 0.5


FX = {
    "impact": lambda g, d: S.impact(g), "whoosh": lambda g, d: S.whoosh(g, d or 0.35), "bloop": lambda g, d: S.bloop(g),
    "splash": lambda g, d: S.splash(g), "kaching": lambda g, d: S.kaching(g), "klonk": lambda g, d: S.klonk(g),
    "splat": lambda g, d: S.splash(g * 0.8) + np.pad(S.impact(g * 0.5), (0, 0))[:len(S.splash(g))],
    "ding": lambda g, d: sum(np.pad(S.pluck(m, g, 0.9), (int(i * 0.06 * S.SR), int(1.2 * S.SR)))[:int(1.2 * S.SR)]
                             for i, m in enumerate((84, 88, 91, 96))),
    "cricket": lambda g, d: cricket(d or 1.2) * g, "wind": lambda g, d: wind(d or 1.5) * g,
    "recorder": lambda g, d: recorder(d or 2.2) * g, "sad": lambda g, d: sad() * g, "scratch": lambda g, d: scratch() * g,
    "glitch": lambda g, d: glitch(d or 0.7) * g,
    "kuckuck": lambda g, d: np.concatenate([np.sin(2 * np.pi * f * S.t_(int(.2 * S.SR))) * np.minimum(1, S.t_(int(.2 * S.SR)) / .02)
                                            * np.exp(-S.t_(int(.2 * S.SR)) / .12) * 0.4 * g for f in (784, 622, 784, 622)]),
    "heart": lambda g, d: np.concatenate([S.kick(g), np.zeros(int(.05 * S.SR)), S.kick(g * .7)])[:int(.7 * S.SR)],
    "faint": lambda g, d: np.sin(2 * np.pi * np.cumsum(np.geomspace(1400, 260, int((d or 0.7) * S.SR))) / S.SR)
                          * np.minimum(1, S.t_(int((d or 0.7) * S.SR)) / 0.05) * 0.35 * g,
    "riser": lambda g, d: S.riser(d or 1.2, g), "roar": lambda g, d: roar(d or 2.5) * g, "tick": lambda g, d: S.tick(g),
    "scribble": lambda g, d: sum(np.pad(S.tick(g), (int(i * 0.045 * S.SR), int((d or 1.0) * S.SR)))[:int((d or 1.0) * S.SR)]
                                 for i in range(int((d or 1.0) / 0.045))),
}
fxt = np.zeros_like(voice)
for s in script.get("sfx", []):
    x = FX[s["fx"]](s.get("gain", 0.6), s.get("dur"))
    x = librosa.resample(np.asarray(x, dtype=np.float32), orig_sr=S.SR, target_sr=SR)
    i = int(round(at(s["at"]) / 1000 * SR))
    j = min(len(fxt), i + len(x))
    if i < len(fxt):
        fxt[i:j] += x[:j - i]
if np.abs(fxt).max() > 0:
    fxt *= 0.7 / max(0.7, float(np.abs(fxt).max()))
sf.write(work / "voice.wav", voice + fxt * 0.8, SR)

# ---------- 4. sound: voices and comic sounds on top, music ducked under them, -14 LUFS ----------
secs = total / 1000
mute = ""
mm = script.get("music_mute") or []
for a_, b_ in ([mm] if mm and not isinstance(mm[0], list) else mm):
    a_, b_ = at(a_) / 1000, at(b_) / 1000
    mute += f",volume=enable='between(t,{a_:.2f},{b_:.2f})':volume=0"
if music:
    fade_out = f"afade=t=out:st={max(0, secs - 1.5):.2f}:d=1.5," if not LOOP else ""
    flt = (f"[1:a]aresample={SR},volume={args.music_db}dB,afade=t=in:d={0.4 if not LOOP else 0.02},{fade_out}atrim=0:{secs:.2f}{mute}[m];"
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
