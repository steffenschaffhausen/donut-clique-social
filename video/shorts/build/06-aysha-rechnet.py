"""Builds the scenes of video/shorts/06-aysha-rechnet.json (Aysha 3/5): the world through Aysha's calculating eyes."""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent / '06-aysha-rechnet.json'
d = json.load(open(P, encoding='utf-8'))
INK, MINT = '#1d1d1b', '#7fd6b5'
random.seed(3)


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
              'font:400 40px var(--display)">Die Donut Clique stellt sich vor · Teil 3/5</div>', z=45)
POS2 = lambda other: {other: [-40, 560, 560], "aysha": [520, 560, 560]}

# ---------------------------------------------------------------- Aysha-Vision: the HUD over the world
MONO = "font:900 46px/1.1 Nunito,Arial,sans-serif;color:#b9f5dd;letter-spacing:.02em;white-space:pre"


def hud_frame():
    br = lambda x, y, r: plain(x, y, 110, 110, f"border:0 solid {MINT};border-width:{r};", z=41)
    return [
        plain(0, 0, 1080, 1920, "background:rgba(10,40,34,.28)", z=39),
        plain(0, 0, 1080, 1920, "background:repeating-linear-gradient(transparent 0 6px,rgba(127,214,181,.10) 6px 8px)", z=40),
        br(40, 270, "10px 0 0 10px"), br(930, 270, "10px 10px 0 0"), br(40, 1500, "0 0 10px 10px"), br(930, 1500, "0 10px 10px 0"),
        rect(70, 280, 560, 60, f'<span style="{MONO};font-size:34px">● AYSHA-VISION™ v3.30</span>', z=42, style="display:flex;align-items:center"),
    ]


def target(x, y, w, h, label, at, color=MINT):
    """A crosshair box locking onto something, with a label."""
    return [plain(x, y, w, h, f"border:6px dashed {color};border-radius:12px", z=41,
                  a=[[[{"transform": "scale(1.6)", "opacity": 0}, {"transform": "scale(1)", "opacity": 1}], at, 280, "ease-out"]]),
            rect(x, y - 64, max(w, 520), 56, f'<span style="{MONO};font-size:36px;color:{color}">{label}</span>', z=42,
                 style="display:flex;align-items:center", a=[["type", at, 400]])]


def panel(x, y, rows, start, step=450):
    """Rows typing in one after another in a dark panel."""
    els = [plain(x - 20, y - 20, 1080 - 2 * (x - 20), 40 + len(rows) * 66, f"background:rgba(8,30,26,.78);border:4px solid {MINT};border-radius:14px", z=41,
                 a=[[[{"transform": "scaleY(0)"}, {"transform": "scaleY(1)"}], start, 220, "ease-out"]], o="50% 0%")]
    for i, r in enumerate(rows):
        els.append(rect(x, y + i * 66, 900, 60, f'<span style="{MONO}">{r}</span>', z=42, style="display:flex;align-items:center",
                        a=[["type", f"{start}+{250 + i * step}", 260]]))
    return els


def stamp(text, at, color="#e8b22c", rot=-6, y=1020, fs=76):
    return rect(60, y, 960, 150, f'<div style="border:10px solid {INK};background:{color};color:{INK};padding:16px 30px 8px;border-radius:16px;'
                f'font:400 {fs}px/1 var(--display);transform:rotate({rot}deg);box-shadow:12px 12px 0 {INK};white-space:nowrap">{text}</div>', z=43,
                a=[["slam", at, 300]])


CAKE = svg("0 0 300 220", f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round"><ellipse cx="150" cy="196" rx="146" ry="22" fill="#fff6e6"/>'
           f'<rect x="30" y="96" width="240" height="96" rx="18" fill="#f4a6c0"/><path d="M30 120 Q60 140 90 120 Q120 140 150 120 Q180 140 210 120 Q240 140 270 120" fill="none" stroke="#fff6e6" stroke-width="12"/>'
           f'<rect x="30" y="96" width="240" height="96" rx="18" fill="none"/></g>')


def candle(i, x0, y0, lit=True):
    c = svg("0 0 30 120", f'<rect x="6" y="40" width="18" height="80" rx="5" fill="{["#7fd6b5", "#e8b22c", "#ff7a5c", "#1f6f78"][i % 4]}" stroke="{INK}" stroke-width="5"/>'
            + ('<path d="M15 4 C24 18 24 30 15 36 C6 30 6 18 15 4 Z" fill="#ffd23f" stroke="#e07a1c" stroke-width="3"/>' if lit else ''))
    return c


BOX = svg("0 0 260 200", f'<g stroke="{INK}" stroke-width="8" stroke-linejoin="round"><path d="M20 60 L240 60 L226 190 L34 190 Z" fill="#c99a63"/>'
          f'<path d="M20 60 L60 20 L200 20 L240 60 Z" fill="#e0b47c"/></g>'
          f'<text x="130" y="140" text-anchor="middle" font-family="Luckiest Guy" font-size="30" fill="{INK}">NÄCHSTES</text>'
          f'<text x="130" y="172" text-anchor="middle" font-family="Luckiest Guy" font-size="30" fill="{INK}">JAHR</text>')
RECEIPT = ('<div style="width:100%;height:100%;background:#fffdf6;border:6px solid #1d1d1b;box-shadow:10px 10px 0 #1d1d1b;padding:26px 34px;box-sizing:border-box;'
           'font:900 40px/1.5 Nunito,Arial,sans-serif;color:#1d1d1b;background-image:radial-gradient(circle at 12px 0,transparent 12px,#fffdf6 13px);'
           'background-size:24px 24px;background-repeat:repeat-x;background-position:0 100%">'
           '<div style="font:400 58px var(--display);text-align:center">QUITTUNG</div>'
           '<div>Schuldner: Jonas</div><div>Betrag: 1.00 Fr.</div><div>Zins: 0.05 Fr.</div><div>Total: 1.05 Fr.</div>'
           '<div style="margin-top:18px">Unterschrift: ________</div></div>')

sc = {}
# 1 Glace ------------------------------------------------------------
sc["glace"] = {"bg": "mint", "cast": ["leo", "aysha"], "enter": False, "pos": POS2("leo"), "els": [SERIES]}
h0 = "c1-3400"
sc["hud_glace"] = {"bg": "sky", "cast": ["leo"], "enter": False, "pos": {"leo": [140, 700, 760]}, "els": [SERIES] + hud_frame() +
                   target(330, 690, 420, 380, "ZIEL: LEO · WILL GLACE 🍦", f"{h0}+250") +
                   panel(80, 400, ["Kiosk .......... 4.50", "Laden .......... 1.20", "Ersparnis ...... 3.30"], f"{h0}+700") +
                   [stamp("LAUFEN LOHNT SICH ✓", f"{h0}+2500", y=1000)]}
# 2 Franken ----------------------------------------------------------
sc["franken"] = {"bg": "coral", "cast": ["jonas", "aysha"], "enter": False, "pos": POS2("jonas"), "els": [SERIES]}
h1 = "c3-3200"
sc["hud_franken"] = {"bg": "mustard", "cast": ["jonas"], "enter": False, "pos": {"jonas": [140, 700, 760]}, "els": [SERIES] + hud_frame() +
                     target(330, 690, 420, 380, "RISIKO: SEHR HOCH ⚠", f"{h1}+250", color="#ff8a6a") +
                     panel(80, 400, ["Betrag ......... 1.00", "Zins ............ 5 %", "Rückzahlung .... unwahrsch."], f"{h1}+650") +
                     [stamp("NUR GEGEN QUITTUNG", f"{h1}+2400", color="#ff7a5c", rot=5, y=1000),
                      rect(220, 1930, 640, 620, RECEIPT, z=44, a=[[[{"transform": "translateY(0)"}, {"transform": "translateY(-1260px)"}], "e3+250", 1300, "steps(13,end)"]])]}
# 3 Birthday ---------------------------------------------------------
sc["geburtstag"] = {"bg": "pink", "cast": ["mila", "aysha"], "enter": False, "pos": POS2("mila"), "els": [SERIES,
                    rect(300, 860, 300, 220, CAKE, z=13), ] + [rect(340 + i * 52, 860 + 96 + 6 - 120, 30, 120, candle(i, 0, 0), z=14) for i in range(5)] +
                    [{"k": "small", "text": "🎉", "x": 40, "y": 400, "w": 200, "fs": 140, "z": 30, "a": [["pop", "c4+100", 300]]}]}
h2 = "c5-3000"
cake_x, cake_y = 290, 900
candles = []
for i in range(5):
    cx = cake_x + 50 + i * 85
    # in the HUD view: candles burn, then fly one by one into the box "Nächstes Jahr"
    cy = int(cake_y + 96 * 380 / 220 + 8 - 180)
    candles.append(rect(cx, cy, 46, 180, candle(i, 0, 0), z=14,
                        a=[[[{"transform": "translate(0,0) rotate(0deg)"}, {"transform": "translate(0,-160px) rotate(20deg)", "offset": .4},
                             {"transform": f"translate({830 - cx}px,{1010 - cy}px) rotate(160deg) scale(.6)", "opacity": 1, "offset": .95},
                             {"transform": f"translate({830 - cx}px,{1010 - cy}px) rotate(160deg) scale(.6)", "opacity": 0, "offset": 1}],
                            f"e5+{200 + i * 230}", 650, "ease-in-out"]]))
sc["hud_kerzen"] = {"bg": "pink", "cast": ["mila"], "enter": False, "pos": {"mila": [-60, 560, 700]}, "els": [SERIES] + hud_frame() + [
                    rect(cake_x, cake_y, 520, 380, CAKE, z=13)] + candles +
                    target(cake_x - 10, cake_y - 20, 540, 420, "KERZEN ERKANNT: 5", f"{h2}+250", color="#ffd23f") +
                    panel(80, 400, ["Kerzen ......... 1.80", "Ausblasen ..... −1.80"], f"{h2}+650", step=420) +
                    [stamp("AUSBLASEN = VERSCHWENDUNG", f"{h2}+1900", color="#e8b22c", rot=-4, y=650, fs=64),
                     rect(760, 960, 260, 200, BOX, z=15, a=[["pop", "e5+0", 300]])]}
# 4 The best: value counter, unbezahlbar, FEHLER, blue screen --------
v0 = "e6+300"
glitch_kf = [{"opacity": 0, "offset": 0}, {"opacity": .9, "offset": .1}, {"opacity": 0, "offset": .2}, {"opacity": .7, "offset": .35}, {"opacity": 0, "offset": .5},
             {"opacity": 1, "offset": .7}, {"opacity": .2, "offset": .8}, {"opacity": 1, "offset": 1}]
BSOD = ('<div style="width:100%;height:100%;background:#1f4fd8;color:#fff;padding:340px 90px 0;box-sizing:border-box;font:900 52px/1.3 Nunito,Arial,sans-serif">'
        '<div style="font:400 220px/1 Nunito,Arial,sans-serif;margin-bottom:60px">:(</div>'
        '<div style="font-size:66px;margin-bottom:40px">Aysha.exe reagiert nicht.</div>'
        '<div style="opacity:.9">Ein Gefühl konnte nicht berechnet werden.</div>'
        '<div style="opacity:.9;margin-top:30px">Gefühle werden verarbeitet …</div></div>')
sc["hud_beste"] = {"bg": "mint", "cast": ["leo"], "enter": False, "pos": {"leo": [140, 700, 760]}, "els": [SERIES] + hud_frame() +
                   target(330, 690, 420, 380, "LEO · BEWERTUNG LÄUFT …", f"{v0}+0") + [
    plain(60, 380, 960, 230, f"background:rgba(8,30,26,.78);border:4px solid {MINT};border-radius:14px", z=41, a=[["pop", f"{v0}+200", 250]]),
    rect(80, 400, 900, 70, f'<span style="{MONO}">WERT VON LEO:</span>', z=42, style="display:flex;align-items:center", a=[["type", f"{v0}+300", 250]]),
    rect(80, 480, 900, 110, '<span style="font:400 100px var(--display);color:#b9f5dd">0</span>', z=42, style="display:flex;align-items:center",
         show=[f"{v0}+500", f"{v0}+1800"], a=[["count", 0, 9999999, f"{v0}+500", 1300]]),
    rect(80, 480, 900, 110, '<span style="font:400 92px var(--display);color:#ffd23f">UNBEZAHLBAR</span>', z=42, style="display:flex;align-items:center",
         show=[f"{v0}+1800", f"{v0}+2600"], a=[["pop", f"{v0}+1800", 250]]),
    rect(80, 480, 900, 110, '<span style="font:400 92px var(--display);color:#ff4a3a">FEHLER ⚠ FEHLER</span>', z=42, style="display:flex;align-items:center",
         show=[f"{v0}+2600", "s+60000"], a=[["shake", f"{v0}+2600", 500, "linear", 3]]),
    plain(0, 0, 1080, 1920, "background:repeating-linear-gradient(0deg,rgba(255,40,40,.35) 0 22px,rgba(40,80,255,.35) 22px 40px,transparent 40px 90px)", z=44,
          a=[[glitch_kf, f"{v0}+2700", 700, "linear"]], show=[f"{v0}+2700", f"{v0}+3400"]),
    rect(0, 0, 1080, 1920, BSOD, z=46, a=[["fade", f"{v0}+3400", 40]]),
    plain(90, 1370, 900, 30, "background:rgba(255,255,255,.25);border-radius:15px", z=47, a=[["fade", f"{v0}+3400", 40]]),
    plain(90, 1370, 900, 30, "background:#fff;border-radius:15px", z=48, o="0% 50%",
          a=[["fade", f"{v0}+3400", 40], [[{"transform": "scaleX(0)"}, {"transform": "scaleX(.02)"}], f"{v0}+3600", 3000, "linear"]]),
    rect(90, 1420, 900, 70, '<span style="font:900 46px Nunito,Arial,sans-serif;color:#fff">0</span>', z=48, style="display:flex;align-items:center",
         a=[["fade", f"{v0}+3400", 40], ["count", 0, 1, f"{v0}+3600", 3000]]),
    rect(122, 1420, 600, 70, '<span style="font:900 46px Nunito,Arial,sans-serif;color:#fff">% abgeschlossen</span>', z=48, style="display:flex;align-items:center",
         a=[["fade", f"{v0}+3400", 40]]),
]}
# 5 Danke: Aysha blushes ----------------------------------------------
hearts = [{"k": "small", "text": "💗", "x": 700 + random.randint(-120, 160), "y": 760, "w": 120, "fs": 90, "z": 30,
           "a": [[[{"transform": "translateY(0) scale(.3)", "opacity": 0}, {"transform": "translateY(-60px) scale(1)", "opacity": 1, "offset": .2},
                   {"transform": f"translate({random.randint(-80, 80)}px,-460px) scale(1.1)", "opacity": 0}], f"s+{300 + i * 260}", 1500, "ease-out"]]} for i in range(7)]
sc["danke"] = {"bg": "pink", "cast": ["leo", "aysha"], "enter": False, "pos": POS2("leo"), "els": [SERIES,
               plain(520 + 70 * 2.8 - 48, 560 + 122 * 2.8 - 30, 96, 60, "border-radius:50%;background:rgba(255,70,110,.65);filter:blur(5px)", z=12,
                     follow="aysha", a=[["fade", "s+200", 500]]),
               plain(520 + 130 * 2.8 - 48, 560 + 122 * 2.8 - 30, 96, 60, "border-radius:50%;background:rgba(255,70,110,.65);filter:blur(5px)", z=12,
                     follow="aysha", a=[["fade", "s+200", 500]]),
               ] + hearts}
d["scenes"] = sc
d["cues"][6]["post"] = 7.0  # the blue screen stays a good 3 seconds
d["outro"] = {"dur": 2.8, "bg": "mustard", "els": [
    rect(390, 330, 300, 300, '<div style="width:100%;height:100%;filter:drop-shadow(10px 10px 0 #1d1d1b)">{DONUT}</div>', z=5, a=[["pop", "s+0", 400]]),
    {"k": "big", "text": "Morgen:", "x": 60, "y": 720, "w": 960, "fs": 130, "align": "center", "a": [["slam", "s+250", 350]]},
    {"k": "big", "text": "Mila 📋", "x": 60, "y": 880, "w": 960, "fs": 190, "align": "center", "tc": "#ff7a5c", "a": [["slam", "s+650", 380]]},
    rect(40, 1200, 1000, 90, '<div style="background:#1d1d1b;color:#fff6e6;border-radius:16px;padding:12px 26px 6px;font:400 40px var(--display)">'
         'Die Donut Clique stellt sich vor · Teil 4/5</div>', z=10, a=[["up", "s+900", 400]])]}


def hud_sfx(h, rows, step=450, stamp_at=None):
    s = [{"at": f"{h}+150", "fx": "glitch", "gain": 0.25, "dur": 0.2}, {"at": f"{h}+250", "fx": "bloop", "gain": 0.3}]
    s += [{"at": f"{h}+{650 + 250 + i * step}", "fx": "scribble", "gain": 0.3, "dur": 0.25} for i in range(rows)]
    if stamp_at:
        s += [{"at": f"{h}+{stamp_at}", "fx": "impact", "gain": 0.6}]
    return s


d["sfx"] = (hud_sfx(h0, 3, stamp_at=2500) + [{"at": f"{h0}+2500", "fx": "kaching", "gain": 0.5}] +
            hud_sfx(h1, 3, stamp_at=2400) + [{"at": "e3+250", "fx": "scribble", "gain": 0.5, "dur": 1.3}] +
            hud_sfx(h2, 2, step=420, stamp_at=1900) + [{"at": f"e5+{200 + i * 230}", "fx": "whoosh", "gain": 0.3, "dur": 0.3} for i in range(5)] +
            [{"at": "e5+1400", "fx": "bloop", "gain": 0.3},
             {"at": f"{v0}+500", "fx": "riser", "gain": 0.5, "dur": 1.3}, {"at": f"{v0}+1800", "fx": "ding", "gain": 0.45},
             {"at": f"{v0}+2600", "fx": "glitch", "gain": 0.8, "dur": 1.0}, {"at": f"{v0}+3400", "fx": "impact", "gain": 0.4},
             {"at": "c7-700", "fx": "ding", "gain": 0.35},
             {"at": "end-2750", "fx": "whoosh", "gain": 0.4, "dur": 0.3}, {"at": "end-2150", "fx": "impact", "gain": 0.5}])
d["music_mute"] = [[f"{h0}+0", "c1+0"], [f"{h1}+0", "c3+0"], [f"{h2}+0", "c5+0"], [f"{v0}+2600", "end-2800"]]
d["cover"] = f"{v0}+3700"
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("ok", {k: len(v["els"]) for k, v in sc.items()})
