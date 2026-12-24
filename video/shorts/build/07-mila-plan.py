"""Builds the scenes of video/shorts/07-mila-plan.json (Mila 4/5): lists, plans B to Z, 300 Rüebli, the Saturday scroll."""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent / '07-mila-plan.json'
d = json.load(open(P, encoding='utf-8'))
INK = '#1d1d1b'
random.seed(11)


def rect(x, y, w, h, inner='', z=20, **kw):
    e = {"k": "rect", "x": x, "y": y, "w": w, "h": h, "z": z, "inner": inner,
         "style": "display:flex;align-items:center;justify-content:center"}
    e.update(kw)
    return e


def plain(x, y, w, h, style, z=2, **kw):
    e = {"k": "rect", "x": x, "y": y, "w": w, "h": h, "z": z, "style": style}
    e.update(kw)
    return e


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


def note(x, y, w, title, lines, at, rot=-4, tfs=52, fs=38, z=20):
    return {"k": "note", "title": title, "lines": lines, "x": x, "y": y, "w": w, "tfs": tfs, "fs": fs, "rot": rot, "z": z, "a": [["pop", at, 320]]}


SERIES = rect(40, 150, 1000, 90, '<div style="background:#1d1d1b;color:#fff6e6;border-radius:16px;padding:12px 26px 6px;'
              'font:400 40px var(--display)">Die Donut Clique stellt sich vor · Teil 4/5</div>', z=45)
SOLO = {"mila": [190, 470, 700]}
sc = {}

# 1 lists -------------------------------------------------------------
stack = [plain(600 + i * 4, 930 + i * 5, 400, 300, f"background:#fffdf6;border:5px solid {INK};border-radius:8px", z=18 + i // 4,
               a=[[[{"transform": "translateY(-1700px)"}, {"transform": "translateY(0)"}], "e0+2050", 300, "cubic-bezier(.3,1.4,.6,1)"]]) for i in range(10)]
sc["listen"] = {"bg": "coral", "cast": ["mila"], "enter": False, "pos": SOLO, "els": [SERIES,
    note(30, 370, 380, "Einkaufsliste", ["Teig ✓", "Glasur ✓", "Rüebli: 30"], "e0+300", rot=-8),
    note(640, 350, 410, "Liste meiner Listen", ["1. Einkaufsliste", "2. Liste meiner Listen ✓"], "e0+1150", rot=6, tfs=46, fs=34),
] + stack + [
    {"k": "note", "title": "Dinge, die ich vergessen könnte", "lines": ["Seite 1 von 47"], "x": 600, "y": 900, "w": 420, "tfs": 44, "fs": 38, "rot": -3, "z": 22,
     "a": [[[{"transform": "translateY(-1700px)"}, {"transform": "translateY(0)"}], "e0+2050", 300, "cubic-bezier(.3,1.4,.6,1)"]]}]}

# 2 plans B..Y dealt faster and faster behind her, then PLAN Z: PANIK --
letters = "BCDEFGHIJKLMNOPQRSTUVWXY"
cards, t = [], 150
for i, L in enumerate(letters):
    x, y, r = random.randint(-40, 820), random.randint(300, 1250), random.randint(-25, 25)
    cards.append(rect(x, y, 300, 160, f'<div style="background:#fff6e6;border:7px solid {INK};border-radius:16px;box-shadow:8px 8px 0 {INK};'
                      f'padding:14px 26px 6px;font:400 64px var(--display);transform:rotate({r}deg);white-space:nowrap">Plan {L}</div>', z=4,
                      a=[["pop", f"e1+{int(t)}", 220]]))
    t += max(45, 170 - i * 7)
deal_end = int(t)
alarm = [{"opacity": 0, "offset": 0}] + [{"opacity": .55 if k % 2 == 0 else 0, "offset": (k + 1) / 9} for k in range(8)] + [{"opacity": 0, "offset": 1}]
sweat = [{"k": "small", "text": "💦", "x": x, "y": y, "w": 130, "fs": 100, "z": 30, "a": [["pop", f"e1+{deal_end + 350 + k * 180}", 260]]}
         for k, (x, y) in enumerate(((180, 560), (760, 520), (210, 760)))]
sc["plaene"] = {"bg": "mustard", "cast": ["mila"], "enter": False, "pos": SOLO, "els": [SERIES] + cards + [
    plain(0, 0, 1080, 1920, "background:radial-gradient(circle at 50% 40%,rgba(255,40,40,.0),rgba(224,50,44,.85))", z=8,
          a=[[alarm, f"e1+{deal_end + 300}", 1800, "linear"]]),
    rect(90, 300, 900, 200, f'<div style="background:#e0322c;color:#fff;border:10px solid {INK};border-radius:22px;box-shadow:14px 14px 0 {INK};'
         f'padding:22px 40px 10px;font:400 110px var(--display);transform:rotate(-4deg);white-space:nowrap">PLAN Z: PANIK</div>', z=31,
         a=[["slam", f"e1+{deal_end + 250}", 320]]),
] + sweat}

# 3 market: the order slip with one zero too many, the carrot rain ----
slip = ('<div style="background:#fffdf6;border:7px solid #1d1d1b;border-radius:12px;box-shadow:10px 10px 0 #1d1d1b;padding:18px 30px;'
        'font:900 46px/1.3 Nunito,Arial,sans-serif;transform:rotate(4deg)"><div style="font:400 54px var(--display)">BESTELLUNG</div>'
        'Rüebli: 30<span style="display:inline-block;border:6px solid #e0322c;border-radius:50%;padding:0 10px;margin-left:4px;color:#e0322c">0</span></div>')
carrots = []
n_c = 90
for i in range(n_c):
    land = int(1520 - (i / n_c) * 560 + random.randint(-40, 40))  # the pile grows from the floor up to her chin
    x = random.randint(-30, 980)
    carrots.append({"k": "small", "text": "🥕", "x": x, "y": -160, "w": 140, "fs": 120, "z": 12 + i // 30,
                    "a": [[[{"transform": "translateY(0) rotate(0deg)"},
                            {"transform": f"translateY({land + 160}px) rotate({random.choice([-1, 1]) * random.randint(90, 420)}deg)"}],
                           f"e3+{900 + int(i * 18)}", 520, "cubic-bezier(.45,0,1,.7)"]]})
rain_end = 900 + n_c * 18 + 520
sc["markt"] = {"bg": "sky", "cast": ["mila"], "enter": False, "pos": SOLO, "scene": "market", "els": [SERIES,
    rect(560, 300, 480, 240, slip, z=30, a=[["pop", "e3+350", 300]]),
    rect(40, 300, 420, 120, f'<div style="background:#ff7a5c;border:7px solid {INK};border-radius:16px;box-shadow:8px 8px 0 {INK};padding:12px 26px 4px;'
         f'font:400 70px var(--display);color:#fff6e6">🥕 <span>0</span></div>', z=31, a=[["pop", "e3+900", 250], ["count", 0, 300, "e3+900", rain_end - 900]]),
] + carrots}

# 4 Saturday: Leo asks --------------------------------------------------
POS2 = {"leo": [-40, 560, 560], "mila": [520, 560, 560]}
sc["samstag"] = {"bg": "pink", "cast": ["leo", "mila"], "enter": False, "pos": POS2, "els": [SERIES]}

# 5 the scroll: Mila unrolls her Saturday, the camera follows it down, zooms on the highlight
rows = ["06:00  Aufstehen", "06:01  Liste lesen", "06:15  Liste für heute schreiben", "07:00  Zmorge (8 Min.)", "07:08  Zähne (3 Min. pro Seite)",
        "08:00  Plan B prüfen", "09:00  Plan C prüfen", "10:00  Rüebli zählen (300)", "11:30  Zmittag (pünktlich)", "12:30  Verdauen",
        "13:00  Liste nachführen", "13:45  Vorbereitung: spontan sein", "14:00–14:15  SPONTAN SEIN ★", "14:15  Spontaneität auswerten",
        "14:30  Liste für Sonntag"]
HI = 12
PX, PY, PW, RH, TOP = 330, 980, 720, 104, 150
row_html = "".join(
    (f'<div style="height:{RH}px;display:flex;align-items:center;border-bottom:3px solid #cfe7e6;font:900 40px Nunito,Arial,sans-serif;white-space:nowrap;'
     + ('background:#ffe46b;font:400 46px var(--display);color:#e0322c;' if i == HI else '') + f'">{r}</div>')
    for i, r in enumerate(rows))
paper_h = TOP + RH * len(rows) + 60
SCROLL = (f'<div style="width:100%;height:100%;background:#fffdf6;border:7px solid {INK};border-radius:10px;box-shadow:10px 10px 0 {INK};'
          f'padding:20px 26px;box-sizing:border-box;overflow:hidden"><div style="font:400 80px var(--display);height:{TOP - 20}px">SAMSTAG</div>{row_html}</div>')
hi_y = PY + 20 + TOP - 20 + HI * RH + RH / 2  # middle of the highlighted row
cx = PX + PW / 2
k = 1.35
zoom_to = (540 - k * cx, 760 - k * hi_y)
pan_to = 760 - hi_y
UNROLL, PAN0, PAN1, ZOOM1 = 500, 900, 3000, 3500
cam = [{"transform": "translate(0px,0px) scale(1)", "offset": 0},
       {"transform": "translate(0px,0px) scale(1)", "offset": PAN0 / ZOOM1},
       {"transform": f"translate(0px,{pan_to:.0f}px) scale(1)", "offset": PAN1 / ZOOM1, "easing": "ease-in-out"},
       {"transform": f"translate({zoom_to[0]:.0f}px,{zoom_to[1]:.0f}px) scale({k})", "offset": 1}]
cam[1]["easing"] = "cubic-bezier(.6,0,.4,1)"
sc["rolle"] = {"bg": "pink", "cast": ["leo", "mila"], "enter": False, "pos": POS2,
               "cam": {"kf": cam, "delay": "c6-3900", "dur": ZOOM1, "easing": "linear"},
               "els": [SERIES,
    rect(PX, PY, PW, paper_h, SCROLL, z=14, cam=True,
         a=[[[{"clipPath": "inset(0 0 100% 0)"}, {"clipPath": "inset(0 0 0% 0)"}], f"c6-{3900 - UNROLL}", 2300, "cubic-bezier(.3,0,.5,1)"]]),
    plain(PX - 20, PY - 30, PW + 40, 60, f"background:#e8d9b5;border:7px solid {INK};border-radius:30px", z=15, cam=True),
    {"k": "small", "text": "✨", "x": PX + PW - 60, "y": int(hi_y - 90), "w": 140, "fs": 100, "z": 16, "cam": True, "a": [["pop", f"c6-{3900 - ZOOM1}", 300]]},
    {"k": "small", "text": "✨", "x": PX - 70, "y": int(hi_y - 10), "w": 140, "fs": 80, "z": 16, "cam": True, "a": [["pop", f"c6-{3900 - ZOOM1 - 150}", 300]]},
]}
d["scenes"] = sc
d["cues"][2]["pre"] = round((deal_end + 250 + 700) / 1000 - 0.2, 2)  # the PANIK card lands, then she says it
d["cues"][4]["pre"] = round((rain_end + 600) / 1000 - 0.2, 2)        # buried, a beat, then the line
d["outro"] = {"dur": 2.8, "bg": "mustard", "els": [
    rect(390, 330, 300, 300, '<div style="width:100%;height:100%;filter:drop-shadow(10px 10px 0 #1d1d1b)">{DONUT}</div>', z=5, a=[["pop", "s+0", 400]]),
    {"k": "big", "text": "Morgen:", "x": 60, "y": 720, "w": 960, "fs": 130, "align": "center", "a": [["slam", "s+250", 350]]},
    {"k": "big", "text": "Tante Vreni 🧳", "x": 30, "y": 880, "w": 1020, "fs": 150, "align": "center", "tc": "#f4a6c0", "a": [["slam", "s+650", 380]]},
    rect(40, 1200, 1000, 90, '<div style="background:#1d1d1b;color:#fff6e6;border-radius:16px;padding:12px 26px 6px;font:400 40px var(--display)">'
         'Die Donut Clique stellt sich vor · Teil 5/5</div>', z=10, a=[["up", "s+900", 400]])]}
d["sfx"] = ([{"at": "e0+300", "fx": "bloop", "gain": 0.35}, {"at": "e0+1150", "fx": "bloop", "gain": 0.35},
             {"at": "e0+2050", "fx": "whoosh", "gain": 0.4, "dur": 0.25}, {"at": "e0+2250", "fx": "impact", "gain": 0.7}] +
            [{"at": f"e1+{int(150 + sum(max(45, 170 - j * 7) for j in range(i)))}", "fx": "tick", "gain": 0.5} for i in range(len(letters))] +
            [{"at": f"e1+{deal_end + 250}", "fx": "impact", "gain": 0.8}, {"at": f"e1+{deal_end + 300}", "fx": "glitch", "gain": 0.35, "dur": 1.6},
             {"at": "e3+350", "fx": "bloop", "gain": 0.35}, {"at": "e3+900", "fx": "whoosh", "gain": 0.4, "dur": 0.4}] +
            [{"at": f"e3+{900 + int(i * 18 * 6) + 450}", "fx": "tick", "gain": 0.45} for i in range(n_c // 6)] +
            [{"at": f"e3+{rain_end - 100}", "fx": "impact", "gain": 0.4},
             {"at": f"c6-{3900 - UNROLL}", "fx": "whoosh", "gain": 0.45, "dur": 0.6}, {"at": f"c6-{3900 - PAN0}", "fx": "riser", "gain": 0.4, "dur": 2.0},
             {"at": f"c6-{3900 - ZOOM1}", "fx": "ding", "gain": 0.45},
             {"at": "end-2750", "fx": "whoosh", "gain": 0.4, "dur": 0.3}, {"at": "end-2150", "fx": "impact", "gain": 0.5}])
d["music_mute"] = [["e1+0", "e2+900"], ["e3+300", "e4+900"], [f"c6-{3900 - ZOOM1}", "end-2800"]]
d["cover"] = f"e3+{rain_end}"

# ---------------------------------------------------------------- crash opening: Mila sprints into the camera
SPRINT, HIT, BACK = 0, 650, 1350          # ms after the shot start
fx_, fy_ = 540, 860                        # her face
far = 0.22
crash_cam = [{"transform": f"translate({540 - far * 540:.0f}px,{900 - far * 900:.0f}px) scale({far})", "offset": 0, "easing": "cubic-bezier(.55,0,1,.45)"},
             {"transform": f"translate({540 - 3.2 * fx_:.0f}px,{860 - 3.2 * fy_:.0f}px) scale(3.2)", "offset": HIT / BACK},
             {"transform": f"translate({540 - 3.2 * fx_ - 18:.0f}px,{860 - 3.2 * fy_ + 10:.0f}px) scale(3.2)", "offset": (HIT + 60) / BACK},
             {"transform": f"translate({540 - 3.2 * fx_ + 14:.0f}px,{860 - 3.2 * fy_ - 8:.0f}px) scale(3.2)", "offset": (HIT + 120) / BACK, "easing": "cubic-bezier(.2,.9,.3,1)"},
             {"transform": "translate(0px,0px) scale(1)", "offset": 1}]
sheets = []
for i in range(18):
    ang = i / 18 * 6.283 + random.uniform(-.2, .2)
    dx, dy = math.cos(ang) * random.randint(420, 700), math.sin(ang) * random.randint(380, 650)
    sway = random.choice([-1, 1]) * random.randint(30, 80)
    sheets.append(plain(480, 820, 130, 170, f"background:#fffdf6 repeating-linear-gradient(transparent 0 22px,#cfe7e6 22px 25px);border:5px solid {INK};border-radius:6px", z=30,
                        a=[[[{"transform": "translate(0,0) rotate(0deg) scale(.3)", "opacity": 0, "offset": 0},
                             {"transform": "translate(0,0) rotate(0deg) scale(.6)", "opacity": 1, "offset": .02},
                             {"transform": f"translate({dx:.0f}px,{dy:.0f}px) rotate({random.randint(-200, 200)}deg) scale(1)", "opacity": 1, "offset": .25},
                             {"transform": f"translate({dx + sway:.0f}px,{dy + 420:.0f}px) rotate({random.randint(-60, 60)}deg) scale(1)", "opacity": 1, "offset": .6},
                             {"transform": f"translate({dx - sway:.0f}px,{dy + 1300:.0f}px) rotate({random.randint(-90, 90)}deg) scale(1)", "opacity": 1, "offset": 1}],
                            f"s+{HIT}", 3200, "linear"]]))
sc["listen"]["cam"] = {"kf": crash_cam, "delay": "s+0", "dur": BACK, "easing": "linear"}
sc["listen"]["els"] += sheets + [
    plain(0, 0, 1080, 1920, "background:#fff", z=44, a=[[[{"opacity": 0, "offset": 0}, {"opacity": .95, "offset": .05}, {"opacity": 0, "offset": 1}], f"s+{HIT}", 260, "linear"]]),
    {"k": "burst", "text": "KRACH!", "x": 200, "y": 380, "w": 680, "fs": 150, "fill": "#e8b22c", "z": 46,
     "show": [f"s+{HIT}", f"s+{HIT + 750}"], "a": [["slam", f"s+{HIT}", 200]]}]
d["cues"][0]["pre"] = round((BACK + 300) / 1000, 2)

# ---------------------------------------------------------------- heart ending: her favourite list
DU = ('<div style="background:#fffdf6;border:8px solid #1d1d1b;border-radius:14px;box-shadow:12px 12px 0 #1d1d1b;padding:26px 36px;'
      'background-image:repeating-linear-gradient(transparent 0 70px,#cfe7e6 70px 74px);background-position:0 96px;transform:rotate(-3deg)">'
      '<div style="font:400 58px/1.05 var(--display)">Leute, die meine<br>Listen lesen:</div></div>')
hearts = [{"k": "small", "text": "💗", "x": 280 + random.randint(-200, 420), "y": 900, "w": 120, "fs": 90, "z": 33,
           "a": [[[{"transform": "translateY(0) scale(.3)", "opacity": 0}, {"transform": "translateY(-60px) scale(1)", "opacity": 1, "offset": .2},
                   {"transform": f"translate({random.randint(-80, 80)}px,-520px) scale(1.1)", "opacity": 0}], f"e7+{1300 + i * 230}", 1700, "ease-out"]]} for i in range(8)]
sc["lieblingsliste"] = {"bg": "mint", "cast": ["mila"], "enter": False, "pos": {"mila": [-90, 700, 700]}, "els": [SERIES,
    rect(470, 330, 580, 330, DU, z=30, a=[["pop", "e7+250", 350]]),
    rect(540, 610, 420, 140, '<span style="font:400 120px var(--display);color:#1f3fa8">1. Du.</span>', z=31,
         a=[[[{"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0 0 0)"}], "e7+800", 600, "linear"]]),
    plain(520, 590, 430, 180, "border:9px solid #e0322c;border-radius:50%", z=32,
          a=[[[{"clipPath": "inset(0 100% 0 0)", "transform": "rotate(-6deg)"}, {"clipPath": "inset(0 0 0 0)", "transform": "rotate(-6deg)"}], "e7+1500", 380, "ease-out"]]),
    rect(520, 790, 470, 90, '<span style="font:900 52px Nunito,Arial,sans-serif;color:#1f3fa8;transform:rotate(-4deg);display:inline-block">(ja, genau du!)</span>', z=33,
         a=[[[{"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0 0 0)"}], "e7+1800", 500, "linear"]]),
] + hearts}
d["sfx"] += [{"at": "s+0", "fx": "whoosh", "gain": 0.6, "dur": 0.65}, {"at": f"{HIT}", "fx": "impact", "gain": 1.0}] if False else []
d["sfx"] = [s_ for s_ in d["sfx"]] + [
    {"at": "c0-1650", "fx": "whoosh", "gain": 0.65, "dur": 0.6}, {"at": f"c0-{1650 - HIT}", "fx": "impact", "gain": 1.0},
    {"at": f"c0-{1650 - HIT}", "fx": "scratch", "gain": 0.5}, {"at": f"c0-{1650 - HIT - 200}", "fx": "wind", "gain": 0.5, "dur": 1.6},
    {"at": "e7+250", "fx": "bloop", "gain": 0.35}, {"at": "e7+800", "fx": "scribble", "gain": 0.4, "dur": 0.6},
    {"at": "e7+1500", "fx": "scribble", "gain": 0.3, "dur": 0.38}, {"at": "e7+1800", "fx": "scribble", "gain": 0.3, "dur": 0.5}, {"at": "e7+2300", "fx": "ding", "gain": 0.4}]
d["music_mute"] = [m for m in d["music_mute"] if m[1] != "end-2800"] + [[f"c6-{3900 - ZOOM1}", "e7+1700"], ["c0-1650", "c0+0"]]

# ---------------------------------------------------------------- Plan B ... Z rain down on her, PLAN Z bonks her, she faints
d["cues"][1]["scene"] = "planb"
sc["planb"] = {"bg": "mustard", "cast": ["mila"], "enter": False, "pos": SOLO, "els": [SERIES]}
FIG = {"k": "fig", "who": "mila", "x": 190, "y": 470, "w": 700}
falls, t_, lands = [], 150, []
for i, L in enumerate(letters):
    side = i % 3
    lx = random.randint(-40, 230) if side == 0 else random.randint(640, 860) if side == 1 else random.randint(220, 640)
    ly = (random.randint(1130, 1330) - int(i * 6)) if side == 2 else random.randint(880, 1300) - int(i * 5)
    r = random.randint(-35, 35)
    falls.append(rect(lx, -260, 300, 160, f'<div style="background:#fff6e6;border:7px solid {INK};border-radius:16px;box-shadow:8px 8px 0 {INK};'
                      f'padding:14px 26px 6px;font:400 64px var(--display);white-space:nowrap">Plan {L}</div>', z=12 + i // 8,
                      a=[[[{"transform": "translateY(0) rotate(0deg)"}, {"transform": f"translateY({ly + 260}px) rotate({r}deg)", "offset": .85},
                           {"transform": f"translateY({ly + 230}px) rotate({r}deg)", "offset": .93}, {"transform": f"translateY({ly + 260}px) rotate({r}deg)"}],
                          f"e1+{int(t_)}", 420, "cubic-bezier(.5,0,1,.5)"]]))
    lands.append(int(t_) + 360)
    t_ += max(60, 230 - i * 9)
rain_done = int(t_) + 400
BONK = rain_done + 200


def tremble(t):
    amp = 2 + 10 * min(1, t / rain_done) + (8 if t > BONK else 0)
    return {"transform": f"translate({random.uniform(-amp, amp):.1f}px,{random.uniform(-amp / 2, amp / 2):.1f}px) rotate({random.uniform(-amp / 6, amp / 6):.2f}deg)"}


TR = 9000
faint_kf = [{"transform": "rotate(0deg)", "offset": 0}, {"transform": "rotate(7deg)", "offset": .18}, {"transform": "rotate(-5deg)", "offset": .34},
            {"transform": "rotate(3deg)", "offset": .48, "easing": "cubic-bezier(.6,0,1,.6)"},
            {"transform": "translate(0px,20px) rotate(-72deg)", "offset": .9}, {"transform": "translate(0px,6px) rotate(-68deg)", "offset": .95},
            {"transform": "translate(0px,20px) rotate(-72deg)", "offset": 1}]
stars = [{"k": "small", "text": "💫", "x": 40 + dx, "y": 960 + dy, "w": 140, "fs": 100, "z": 30,
          "a": [["pop", f"e2+{1300 + k * 120}", 260], [[{"transform": "rotate(0deg) translateX(0)"}, {"transform": "rotate(360deg) translateX(0)"}], f"e2+{1500 + k * 120}", 900, "linear", 4]]}
         for k, (dx, dy) in enumerate(((0, 0), (110, -40), (-90, -60)))]
sc["plaene"] = {"bg": "mustard", "cast": [], "enter": False, "els": [SERIES,
    dict(FIG, z=10, show=["s", "e2+400"], a=[[kf_track(tremble, TR, 40), "e1+0", TR, "linear"]]),
    dict(FIG, z=20, o="50% 100%", show=["e2+400", "s+60000"], a=[[faint_kf, "e2+400", 1300, "linear"]]),
] + falls + [
    rect(220, -320, 640, 200, f'<div style="background:#e0322c;color:#fff;border:10px solid {INK};border-radius:22px;box-shadow:14px 14px 0 {INK};'
         f'padding:22px 40px 10px;font:400 96px var(--display);white-space:nowrap">PLAN Z: PANIK</div>', z=31,
         a=[[[{"transform": "translateY(0) rotate(0deg)"}, {"transform": "translateY(830px) rotate(-6deg)", "offset": .8},
              {"transform": "translateY(790px) rotate(-3deg)", "offset": .9}, {"transform": "translateY(830px) rotate(-6deg)"}], f"e1+{BONK - 330}", 420, "cubic-bezier(.55,0,1,.45)"]], show=["s", "e2+900"]),
    rect(220, 510, 640, 200, f'<div style="background:#e0322c;color:#fff;border:10px solid {INK};border-radius:22px;box-shadow:14px 14px 0 {INK};'
         f'padding:22px 40px 10px;font:400 96px var(--display);white-space:nowrap">PLAN Z: PANIK</div>', z=31, show=["e2+900", "s+60000"],
         a=[[[{"transform": "translate(0,0) rotate(-6deg)"}, {"transform": "translate(-380px,760px) rotate(-80deg)"}], "e2+900", 650, "cubic-bezier(.5,0,1,.6)"]]),
    {"k": "burst", "text": "BONK!", "x": 640, "y": 330, "w": 400, "fs": 100, "fill": "#e8b22c", "z": 33, "show": [f"e1+{BONK}", f"e1+{BONK + 900}"], "a": [["pop", f"e1+{BONK}", 220]]},
    plain(0, 0, 1080, 1920, "background:radial-gradient(circle at 50% 40%,rgba(255,40,40,.0),rgba(224,50,44,.85))", z=8,
          a=[[[{"opacity": 0, "offset": 0}] + [{"opacity": .6 if k_ % 2 == 0 else 0, "offset": (k_ + 1) / 13} for k_ in range(12)] + [{"opacity": 0, "offset": 1}],
              f"e1+{BONK}", 3000, "linear"]]),
] + [{"k": "small", "text": "💦", "x": x, "y": y, "w": 130, "fs": 100, "z": 30, "a": [["pop", f"e1+{600 + k * 450}", 260]]}
     for k, (x, y) in enumerate(((180, 560), (780, 520), (230, 760), (740, 760)))] + stars}
d["cues"][2]["pre"] = round((BONK + 900) / 1000 - 0.2, 2)
d["cues"][2]["post"] = 2.6
d["sfx"] = [s_ for s_ in d["sfx"] if not (s_["fx"] == "tick" and s_["at"].startswith("e1+")) and not s_["at"].startswith("e1+")] + \
    [{"at": f"e1+{l}", "fx": "tick", "gain": 0.6} for l in lands] + [{"at": f"e1+{l}", "fx": "bloop", "gain": 0.12} for l in lands[::3]] + \
    [{"at": f"e1+{BONK}", "fx": "klonk", "gain": 0.8}, {"at": f"e1+{BONK}", "fx": "impact", "gain": 0.5},
     {"at": f"e1+{BONK + 100}", "fx": "glitch", "gain": 0.3, "dur": 1.5},
     {"at": "e2+700", "fx": "faint", "gain": 1.0, "dur": 0.7}, {"at": "e2+1320", "fx": "impact", "gain": 0.6}, {"at": "e2+1500", "fx": "ding", "gain": 0.3}]
d["music_mute"] = [m for m in d["music_mute"] if m[0] != "e1+0"] + [["e1+0", "e2+2600"]]
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("ok", {k_: len(v["els"]) for k_, v in sc.items()}, "deal_end", deal_end, "rain_end", rain_end)
