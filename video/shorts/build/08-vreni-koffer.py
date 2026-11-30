"""Builds the scenes of video/shorts/08-vreni-koffer.json (Tante Vreni 5/5): airport security, X-ray, Kurt, the garage key."""
import json
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent / '08-vreni-koffer.json'
d = json.load(open(P, encoding='utf-8'))
INK = '#1d1d1b'
random.seed(21)


def rect(x, y, w, h, inner='', z=20, **kw):
    e = {"k": "rect", "x": x, "y": y, "w": w, "h": h, "z": z, "inner": inner,
         "style": "display:flex;align-items:center;justify-content:center"}
    e.update(kw)
    return e


def plain(x, y, w, h, style, z=2, **kw):
    e = {"k": "rect", "x": x, "y": y, "w": w, "h": h, "z": z, "style": style}
    e.update(kw)
    return e


def svg(vb, body):
    return f'<svg viewBox="{vb}" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg" overflow="visible">{body}</svg>'


def kf_track(fn, dur, step=40):
    out, t = [], 0
    while t <= dur:
        k = fn(t)
        k["offset"] = round(t / dur, 5)
        out.append(k)
        t += step
    if out[-1]["offset"] < 1:
        k = fn(dur)
        k["offset"] = 1
        out.append(k)
    return out


SERIES = rect(40, 150, 1000, 90, '<div style="background:#1d1d1b;color:#fff6e6;border-radius:16px;padding:12px 26px 6px;'
              'font:400 40px var(--display)">Die Donut Clique stellt sich vor · Teil 5/5</div>', z=45)
SIGN = rect(150, 270, 780, 100, f'<div style="background:#1f6f78;color:#fff6e6;border:7px solid {INK};border-radius:14px;box-shadow:8px 8px 0 {INK};'
            f'padding:12px 30px 4px;font:400 54px var(--display);white-space:nowrap">✈ SICHERHEITSKONTROLLE</div>', z=6)
POS = {"vreni": [-60, 540, 620]}

SUITCASE = svg("0 0 520 330", f'<g stroke="{INK}" stroke-width="9" stroke-linejoin="round">'
               f'<path d="M30 70 Q20 30 70 26 L450 22 Q505 26 494 76 L500 280 Q500 320 450 318 L70 320 Q22 318 24 276 Z" fill="#ff7a5c"/>'
               f'<path d="M200 22 L200 0 L320 0 L320 22" fill="none"/>'
               f'<path d="M130 30 L130 318 M390 28 L390 318" stroke="#9a3f2c" stroke-width="22"/><path d="M130 30 L130 318 M390 28 L390 318" fill="none"/>'
               f'<rect x="108" y="150" width="44" height="34" rx="6" fill="#e8b22c"/><rect x="368" y="150" width="44" height="34" rx="6" fill="#e8b22c"/></g>'
               f'<g fill="#fff6e6" stroke="{INK}" stroke-width="4"><circle cx="70" cy="110" r="22"/><rect x="420" y="230" width="60" height="40" rx="6"/></g>'
               f'<text x="70" y="118" text-anchor="middle" font-family="Luckiest Guy" font-size="22">CH</text>')
BELT = [plain(430, 1190, 680, 70, f"background:#3b3f45;border:8px solid {INK};border-radius:20px", z=8),
        plain(440, 1198, 660, 54, "background:repeating-linear-gradient(90deg,#5b6068 0 40px,#3b3f45 40px 80px)", z=9,
              a=[[[{"backgroundPosition": "0 0"}, {"backgroundPosition": "-160px 0"}], "s+0", 900, "linear", 20]]),
        plain(1000, 700, 120, 560, f"background:#c9d3d6;border:8px solid {INK};border-radius:16px 0 0 16px", z=11),
        plain(1000, 760, 30, 420, "background:repeating-linear-gradient(#5b6068 0 18px,#3b3f45 18px 36px)", z=12)]


def bulge(t):  # the overstuffed suitcase: breathing, then a hard bump from inside
    b = 1 + 0.025 * (1 + __import__("math").sin(t / 140))
    bump = 1.08 if 900 < t % 1700 < 1000 else 1
    return {"transform": f"scale({b * bump:.3f},{1 / (b * bump) ** 0.4:.3f}) rotate({(bump - 1) * 30:.1f}deg)"}


CASE = rect(500, 880, 520, 330, SUITCASE, z=10, o="50% 100%", a=[[kf_track(bulge, 9000, 40), "s+0", 9000, "linear"]])
sc = {}
# 1 security check -----------------------------------------------------
sc["kontrolle"] = {"bg": "sky", "cast": ["vreni"], "enter": False, "pos": POS, "els": [SERIES, SIGN] + BELT + [CASE,
    {"k": "small", "text": "❓", "x": 760, "y": 720, "w": 140, "fs": 110, "z": 30, "a": [["pop", "e1+250", 260]]}]}

# 2 X-ray: clock (cuckoo!), a kayak that never ends, a living camel -----
XR = "filter:grayscale(1) invert(1) sepia(1) saturate(5) hue-rotate(150deg) brightness(1.15) drop-shadow(0 0 14px #7fe8ff);opacity:.95"
CLOCK = svg("0 0 300 360", f'<g stroke="{INK}" stroke-width="9" stroke-linejoin="round"><path d="M30 120 L150 20 L270 120 Z" fill="#9a6a44"/>'
            f'<rect x="50" y="110" width="200" height="200" fill="#c99a63"/><circle cx="150" cy="210" r="62" fill="#fff6e6"/>'
            f'<path d="M150 210 L150 166 M150 210 L182 222" stroke-width="8"/><rect x="120" y="70" width="60" height="44" fill="#1d1d1b"/>'
            f'<path d="M110 310 L110 350 M190 310 L190 340" stroke-width="6"/><circle cx="110" cy="352" r="12" fill="#e8b22c"/><circle cx="190" cy="342" r="12" fill="#e8b22c"/></g>')
BIRD = svg("0 0 120 80", f'<g stroke="{INK}" stroke-width="6" stroke-linejoin="round"><ellipse cx="60" cy="44" rx="40" ry="26" fill="#e8b22c"/>'
           f'<path d="M96 40 L118 46 L96 52 Z" fill="#ff7a5c"/></g><circle cx="80" cy="36" r="5" fill="{INK}"/>')
KAYAK = svg("0 0 2200 260", f'<g stroke="{INK}" stroke-width="12" stroke-linejoin="round"><path d="M20 130 Q1100 -20 2180 130 Q1100 280 20 130 Z" fill="#ff7a5c"/>'
            f'<ellipse cx="1100" cy="120" rx="160" ry="44" fill="#1d1d1b"/><path d="M700 60 L1500 200" stroke-width="16"/>'
            f'<ellipse cx="690" cy="58" rx="60" ry="24" fill="#e8b22c"/><ellipse cx="1510" cy="202" rx="60" ry="24" fill="#e8b22c"/></g>')
SCREEN = ('<div style="width:100%;height:100%;background:#0b1f3a;background-image:linear-gradient(rgba(127,214,181,.12) 2px,transparent 2px),'
          'linear-gradient(90deg,rgba(127,214,181,.12) 2px,transparent 2px);background-size:80px 80px"></div>')


def label(text, at, until, color="#7fd6b5"):
    return rect(60, 1180, 960, 110, f'<div style="font:400 66px var(--display);color:{color};text-shadow:0 0 18px {color}">{text}</div>', z=40,
                show=[at, until], a=[["pop", at, 250]])


x0 = "c2-5800"  # start of the X-ray shot
T = lambda ms: f"{x0}+{ms}"
heart_kf = [{"transform": "scale(1)"}, {"transform": "scale(1.35)", "offset": .15}, {"transform": "scale(1)", "offset": .3},
            {"transform": "scale(1.25)", "offset": .45}, {"transform": "scale(1)"}]
sc["roentgen"] = {"bg": "petrol", "cast": [], "enter": False, "els": [
    rect(0, 0, 1080, 1920, SCREEN, z=1),
    rect(60, 260, 960, 80, '<div style="font:900 40px Nunito,Arial,sans-serif;color:#7fd6b5;letter-spacing:.1em">● RÖNTGEN · GATE 3 · BAND 2</div>', z=40),
    plain(0, 380, 14, 760, "background:#7fd6b5;box-shadow:0 0 30px #7fd6b5", z=30,
          a=[[[{"transform": "translateX(0)"}, {"transform": "translateX(1080px)"}], T(0), 1400, "linear", 6]]),
    # cuckoo clock
    rect(310, 400, 460, 552, CLOCK, z=10, style="display:flex;" + XR,
         a=[[[{"transform": "translateX(1200px)"}, {"transform": "translateX(0)", "offset": .3}, {"transform": "translateX(0)", "offset": .75},
              {"transform": "translateX(-1300px)"}], T(100), 2000, "linear"]]),
    rect(500, 450, 200, 134, BIRD, z=9, style="display:flex;" + XR,
         a=[[[{"transform": "translateX(1200px)"}, {"transform": "translateX(0)", "offset": .3}, {"transform": "translateX(0)", "offset": .36},
              {"transform": "translate(170px,0)", "offset": .42}, {"transform": "translate(170px,0)", "offset": .55}, {"transform": "translate(0,0)", "offset": .6},
              {"transform": "translate(170px,0)", "offset": .64}, {"transform": "translate(0,0)", "offset": .75}, {"transform": "translateX(-1300px)"}], T(100), 2000, "linear"]]),
    {"k": "burst", "text": "KUCKUCK!", "x": 620, "y": 330, "w": 420, "fs": 74, "fill": "#e8b22c", "z": 35, "show": [T(800), T(1600)], "a": [["pop", T(800), 220]]},
    label("ERKANNT: KUCKUCKSUHR ✓", T(900), T(1900)),
    # the kayak that does not end
    rect(1100, 560, 2200, 260, KAYAK, z=10, style="display:flex;" + XR,
         a=[[[{"transform": "translateX(0)"}, {"transform": "translateX(-3400px)"}], T(2000), 2700, "linear"]]),
    label("ERKANNT: KAJAK …", T(2300), T(3300)),
    label("… IMMER NOCH KAJAK", T(3300), T(4500), color="#e8b22c"),
    # the camel stops, its heart beats
    {"k": "rect", "x": 160, "y": 330, "w": 760, "h": 760, "z": 10, "inner": '<span style="font-size:600px;line-height:1">🐪</span>', "style": "display:flex;align-items:center;justify-content:center;" + XR,
     "a": [[[{"transform": "translateX(1300px)"}, {"transform": "translateX(0)", "offset": .5}, {"transform": "translateX(-20px)", "offset": .6},
             {"transform": "translateX(0)"}], T(4300), 900, "ease-out"]]},
    {"k": "small", "text": "❤️", "x": 470, "y": 640, "w": 140, "fs": 110, "z": 12, "show": [T(5000), "s+60000"],
     "a": [[heart_kf, T(5000), 800, "linear", 6]]},
    label("⚠ LEBEND", T(5150), "s+60000", color="#ff4a3a"),
]}

# 3 Kurt: the camel's head pushes out of the suitcase ------------------
sc["kurt"] = {"bg": "sky", "cast": ["vreni"], "enter": False, "pos": POS, "els": [SERIES, SIGN] + BELT + [CASE,
    {"k": "small", "text": "🐪", "x": 600, "y": 560, "w": 480, "fs": 400, "z": 9,
     "a": [[[{"transform": "translateY(260px) rotate(-10deg)"}, {"transform": "translateY(-20px) rotate(6deg)", "offset": .7},
             {"transform": "translateY(0) rotate(0deg)"}], "s+250", 600, "ease-out"]]},
    rect(700, 600, 300, 100, f'<div style="background:#fff6e6;border:6px solid {INK};border-radius:12px;box-shadow:6px 6px 0 {INK};'
         f'padding:10px 24px 2px;font:400 60px var(--display);transform:rotate(-6deg)">KURT</div>', z=31, a=[["pop", "e3+100", 280]]),
]}

# 4 the garage key: glowing, the camera moves in -----------------------
KEY = svg("0 0 260 140", f'<g stroke="{INK}" stroke-width="9" stroke-linejoin="round"><circle cx="60" cy="70" r="46" fill="#e8b22c"/>'
          f'<circle cx="60" cy="70" r="16" fill="#fff6e6"/><path d="M104 60 L240 60 L240 80 L222 80 L222 100 L204 100 L204 80 L104 80 Z" fill="#e8b22c"/></g>')
TAG = (f'<div style="background:#fff6e6;border:6px solid {INK};border-radius:10px;box-shadow:6px 6px 0 {INK};padding:8px 20px 2px;'
       f'font:400 50px var(--display);transform:rotate(8deg)">GARAGE</div>')
key_els = [plain(250, 760, 420, 420, "border-radius:50%;background:radial-gradient(rgba(255,224,90,.9),rgba(255,224,90,0) 65%)", z=14, cam=True,
                 a=[["fade", "e4+300", 400], [[{"transform": "scale(.9)"}, {"transform": "scale(1.1)"}, {"transform": "scale(.9)"}], "e4+700", 900, "ease-in-out", 8]]),
           rect(330, 900, 260, 140, KEY, z=15, cam=True, a=[["pop", "e4+300", 320]]),
           rect(400, 1030, 260, 90, TAG, z=16, cam=True, a=[["pop", "e4+500", 280]])]
kx, ky, kk = 460, 1000, 2.0
sc["schluessel"] = {"bg": "petrol", "cast": ["vreni"], "enter": False, "pos": POS,
                    "cam": {"kf": [{"transform": "translate(0px,0px) scale(1)"},
                                   {"transform": f"translate({540 - kk * kx:.0f}px,{860 - kk * ky:.0f}px) scale({kk})"}],
                            "delay": "e5+200", "dur": 1400, "easing": "cubic-bezier(.4,0,.2,1)"},
                    "els": [SERIES, dict(SIGN, cam=True)] + [dict(e, cam=True) for e in BELT] + [dict(CASE, cam=True)] + key_els}

# 5 what is in the garage? the wink --------------------------------------
sc["garage"] = {"bg": "petrol", "cast": ["vreni"], "enter": False, "pos": POS, "els": [SERIES, SIGN] + BELT + [CASE] +
                [dict(e, cam=False, a=[a_ for a_ in e.get("a", []) if a_[0] != "pop" and a_[0] != "fade"]) for e in key_els] + [
    {"k": "small", "text": "✨", "x": 300, "y": 780, "w": 140, "fs": 100, "z": 30,
     "a": [[[{"transform": "scale(0) rotate(0deg)"}, {"transform": "scale(1.4) rotate(90deg)", "offset": .4}, {"transform": "scale(1) rotate(180deg)"}], "c7-550", 450, "ease-out"]]}]}
d["scenes"] = sc

# outro: the garage at night, KLONK from inside --------------------------
d["outro"] = {"dur": 4.6, "bg": "petrol", "els": [
    {"k": "scene", "key": "garage", "x": 0, "y": 380, "w": 1080, "h": 900, "a": [["zoom", "s+0", 4600, "linear"]]},
    plain(0, 371, 1080, 918, f"border-top:9px solid {INK};border-bottom:9px solid {INK}", z=3),
    plain(280, 1170, 520, 40, "background:radial-gradient(#fff6c2,rgba(255,220,120,0) 70%)", z=4,
          a=[[[{"opacity": .2}, {"opacity": 1}, {"opacity": .4}, {"opacity": 1}], "s+300", 1800, "linear"]]),
    {"k": "burst", "text": "KLONK!", "x": 540, "y": 420, "w": 440, "fs": 96, "fill": "#e8b22c", "z": 30, "a": [["pop", "s+900", 220]]},
    {"k": "small", "text": "?!", "x": 120, "y": 480, "w": 200, "fs": 150, "tc": "#fff6e6", "z": 30, "a": [["pop", "s+1500", 250]]},
    rect(40, 1330, 1000, 110, '<div style="font:400 64px var(--display);color:#fff6e6;text-shadow:5px 5px 0 #1d1d1b">Morgen:</div>', z=30, a=[["up", "s+1900", 400]]),
    rect(40, 1430, 1000, 200, '<div style="font:400 58px/1.1 var(--display);color:#e8b22c;text-align:center;text-shadow:5px 5px 0 #1d1d1b">'
         'Was passiert, wenn du dein Team<br>5 Minuten allein lässt …</div>', z=30, a=[["up", "s+2200", 450]]),
    rect(40, 150, 1000, 90, '<div style="background:#1d1d1b;color:#fff6e6;border-radius:16px;padding:12px 26px 6px;font:400 40px var(--display)">'
         'Die Donut Clique</div>', z=45)]}
d["sfx"] = ([{"at": "s+0", "fx": "wind", "gain": 0.25, "dur": 1.2}] +
            [{"at": t_, "fx": "impact", "gain": 0.3} for t_ in ("c0-300", "c0+1400", "c0+3100")] +
            [{"at": T(150), "fx": "bloop", "gain": 0.3}, {"at": T(800), "fx": "kuckuck", "gain": 1.0}, {"at": T(900), "fx": "bloop", "gain": 0.35},
             {"at": T(2300), "fx": "bloop", "gain": 0.35}, {"at": T(3300), "fx": "bloop", "gain": 0.35}, {"at": T(2000), "fx": "wind", "gain": 0.3, "dur": 2.6},
             {"at": T(4300), "fx": "whoosh", "gain": 0.4, "dur": 0.4}] +
            [{"at": T(5000 + k * 800), "fx": "heart", "gain": 0.8} for k in range(6)] +
            [{"at": T(5150), "fx": "glitch", "gain": 0.25, "dur": 0.4},
             {"at": "c3-1050", "fx": "whoosh", "gain": 0.4, "dur": 0.3}, {"at": "c3-700", "fx": "bloop", "gain": 0.3}, {"at": "e3+100", "fx": "bloop", "gain": 0.35},
             {"at": "e4+300", "fx": "ding", "gain": 0.45}, {"at": "e5+200", "fx": "riser", "gain": 0.6, "dur": 1.5},
             {"at": "c7-500", "fx": "ding", "gain": 0.35},
             {"at": "end-3700", "fx": "klonk", "gain": 0.9}, {"at": "end-3650", "fx": "impact", "gain": 0.5}])
d["music_mute"] = [[T(4300), "c2+1400"], ["e5+0", "e7+600"], ["end-4600", "end-0"]]
d["cover"] = T(5300)
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("ok", {k: len(v["els"]) for k, v in sc.items()})
