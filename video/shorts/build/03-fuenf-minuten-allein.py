"""Reworks video/shorts/03-fuenf-minuten-allein.json (the group video, after the five introductions):
a question card at the start, more time for every gag, a clear «Du kommst zurück.», running gags (Kurt, Leo's followers).
Run once after inserting Leo's line «Oh … Chef. Du bist schon zurück.» as cue 10."""
import json
import pathlib
import re

P = pathlib.Path(__file__).resolve().parent.parent / '03-fuenf-minuten-allein.json'
d = json.load(open(P, encoding='utf-8'))
INK = '#1d1d1b'


def retoken(x):
    """Old cue numbers 10 and 11 moved to 11 and 12."""
    if isinstance(x, str):
        x = re.sub(r'\b([ce])11\b', r'\g<1>12', x)
        return re.sub(r'\b([ce])10\b', r'\g<1>11', x)
    if isinstance(x, list):
        return [retoken(v) for v in x]
    if isinstance(x, dict):
        return {k: retoken(v) for k, v in x.items()}
    return x


if not d.get("_reworked"):
    d["scenes"] = retoken(d["scenes"])
    d["sfx"] = retoken(d["sfx"])
    d["music_mute"] = retoken(d["music_mute"])
    d["_reworked"] = True


def rect(x, y, w, h, inner='', z=20, **kw):
    e = {"k": "rect", "x": x, "y": y, "w": w, "h": h, "z": z, "inner": inner,
         "style": "display:flex;align-items:center;justify-content:center"}
    e.update(kw)
    return e


def card(text, until, bg="#e8b22c", fs=110):
    return rect(0, 0, 1080, 1920, f'<div style="width:100%;height:100%;background:{bg};display:flex;align-items:center;justify-content:center;'
                f'padding:0 70px;box-sizing:border-box;background-image:radial-gradient(rgba(29,29,27,.12) 32%,transparent 34%);background-size:26px 26px">'
                f'<div style="font:400 {fs}px/1.02 var(--display);color:#fff6e6;-webkit-text-stroke:12px {INK};paint-order:stroke fill;'
                f'text-shadow:10px 10px 0 {INK};text-align:center">{text}</div></div>', z=48, show=["s", until], a=[["slam", "s+0", 380]])


TAG = lambda x, y, at: rect(x, y, 260, 90, f'<div style="background:#fff6e6;border:6px solid {INK};border-radius:12px;box-shadow:6px 6px 0 {INK};'
                                         f'padding:8px 22px 2px;font:400 54px var(--display);transform:rotate(-6deg)">KURT</div>', z=40, a=[["pop", at, 280]])
sc = d["scenes"]
d["hook"] = "Was passiert, wenn du dein Team 5 Minuten allein lässt?"
cues = d["cues"]
# 1 the question first, alone
sc["unschuld"]["els"] = [e for e in sc["unschuld"]["els"] if not (e.get("k") == "rect" and "Was passiert" in e.get("inner", ""))]
sc["unschuld"]["els"].append(card("Was passiert, wenn du dein Team 5 Minuten allein lässt?", "s+2600"))
cues[0]["pre"] = 2.9
# 2 more time for every gag
for i, post in ((5, 0.8), (6, 1.0), (7, 1.3), (8, 1.0), (9, 1.2)):
    cues[i]["post"] = max(cues[i].get("post", 0.16), post)
# 3 Kurt gets his name tag at Vreni's call and stands in the back at the end
sc["vreni"]["els"] = [e for e in sc["vreni"]["els"] if "KURT" not in e.get("inner", "")] + [TAG(700, 760, "c9+1200")]
# 4 «Du kommst zurück.»: card, door bell, everybody freezes
er = sc["erklaeren"]["els"]
er[:] = [e for e in er if not (e.get("k") == "rect" and ("Du kommst" in e.get("inner", "") or "KURT" in e.get("inner", "") or "👥" in e.get("inner", "")))]
er += [card("Du kommst zurück.", "c10-1000", bg="#1f6f78", fs=130),
       TAG(830, 520, "c10-900"),
       rect(40, 260, 420, 100, f'<div style="background:#e0322c;color:#fff;border:6px solid {INK};border-radius:16px;padding:10px 24px 4px;'
            f'font:400 46px var(--display);box-shadow:6px 6px 0 {INK}">● LIVE · 👥 1\'996</div>', z=40)]
cues[10]["pre"] = 2.6
d["sfx"] = [s for s in d["sfx"] if s.get("_tag") != "rework"] + [
    {"at": "c0-2900", "fx": "impact", "gain": 0.6, "_tag": "rework"},
    {"at": "c9+1200", "fx": "bloop", "gain": 0.35, "_tag": "rework"},
    {"at": "c10-2600", "fx": "whoosh", "gain": 0.4, "dur": 0.3, "_tag": "rework"},
    {"at": "c10-2200", "fx": "ding", "gain": 0.55, "_tag": "rework"}, {"at": "c10-1850", "fx": "ding", "gain": 0.4, "_tag": "rework"},
    {"at": "c10-1000", "fx": "scratch", "gain": 0.5, "_tag": "rework"}]
d["music_mute"] = [["c10-2600", "end-2400"]]  # silence from «Du kommst zurück.» to the end card
d["cover"] = "c7+500"
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("ok", [(c["scene"], c["pre"], c.get("post")) for c in cues], d["music_mute"])
