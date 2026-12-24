"""Builds the scenes of video/shorts/05-jonas-turbo.json (Jonas 2/5): toast into the ceiling, burning list, rocket piggy."""
import json
import math
import random

import pathlib
P = pathlib.Path(__file__).resolve().parent.parent / '05-jonas-turbo.json'
d = json.load(open(P, encoding='utf-8'))
INK = '#1d1d1b'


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
    """Keyframes sampled from fn(t_ms) -> dict, over dur ms."""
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
              'font:400 40px var(--display)">Die Donut Clique stellt sich vor · Teil 2/5</div>', z=45)


def bench(cam=False):
    c = {"cam": True} if cam else {}
    return [plain(380, 1040, 760, 64, f"background:#9a6a44;border:8px solid {INK};border-radius:8px", z=12, **c),
            plain(430, 1100, 26, 220, f"background:#7a5034;border:6px solid {INK}", z=11, **c),
            plain(1010, 1100, 26, 220, f"background:#7a5034;border:6px solid {INK}", z=11, **c)]


TOASTER = svg("0 0 240 150", f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round"><rect x="10" y="22" width="220" height="120" rx="34" fill="#c9d3d6"/>'
              f'<rect x="50" y="8" width="56" height="26" rx="8" fill="#3b3b3b"/><rect x="134" y="8" width="56" height="26" rx="8" fill="#3b3b3b"/>'
              f'<rect x="226" y="60" width="18" height="40" rx="6" fill="#ff7a5c"/><rect x="40" y="100" width="160" height="14" rx="7" fill="#9fb3b5"/></g>')
TOASTER_TURBO = svg("0 0 240 150", f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round"><rect x="10" y="22" width="220" height="120" rx="34" fill="#c9d3d6"/>'
                    f'<path d="M20 110 L120 70 L220 110 L220 128 L20 128 Z" fill="#ff7a5c"/>'
                    f'<rect x="50" y="8" width="56" height="26" rx="8" fill="#3b3b3b"/><rect x="134" y="8" width="56" height="26" rx="8" fill="#3b3b3b"/>'
                    f'<rect x="-30" y="70" width="44" height="30" rx="6" fill="#5f6f72"/><path d="M-30 74 L-62 85 L-30 96 Z" fill="#e8b22c"/></g>'
                    f'<text x="120" y="66" text-anchor="middle" font-family="Luckiest Guy" font-size="34" fill="{INK}">TURBO</text>')
TOAST = svg("0 0 120 120", '<path d="M14 50 Q6 14 40 10 Q60 0 80 10 Q114 14 106 50 L104 112 L16 112 Z" fill="#f1c27d" stroke="#9a5b2d" stroke-width="10" stroke-linejoin="round"/>'
            '<path d="M30 52 Q26 28 46 26 Q60 20 74 26 Q94 28 90 52 L88 96 L32 96 Z" fill="#f8dcae"/>')
PEN = svg("0 0 260 40", f'<g stroke="{INK}" stroke-width="6" stroke-linejoin="round"><rect x="40" y="6" width="190" height="28" rx="10" fill="#1f6f78"/>'
          f'<path d="M40 6 L4 20 L40 34 Z" fill="#fff6e6"/><rect x="200" y="0" width="16" height="22" rx="4" fill="#e8b22c"/></g>')
PEN_TURBO = svg("0 0 260 40", f'<g stroke="{INK}" stroke-width="6" stroke-linejoin="round"><rect x="40" y="6" width="190" height="28" rx="10" fill="#ff7a5c"/>'
                f'<path d="M40 6 L4 20 L40 34 Z" fill="#fff6e6"/><path d="M230 10 L262 0 L252 20 L262 40 L230 30 Z" fill="#e8b22c"/></g>')
PAPER = ('<div style="width:100%;height:100%;background:#fffdf6;border:7px solid #1d1d1b;border-radius:10px;box-shadow:8px 8px 0 #1d1d1b;'
         'background-image:repeating-linear-gradient(transparent 0 46px,#cfe7e6 46px 50px);background-position:0 60px;padding:12px 20px;box-sizing:border-box">'
         '<div style="font:400 40px var(--display)">Milas Liste</div></div>')


def scribble(seed):
    random.seed(seed)
    pts = " ".join(f"L{10 + i * 14} {14 + random.randint(-10, 10)}" for i in range(24))
    return svg("0 0 350 30", f'<path d="M6 14 {pts}" fill="none" stroke="#1f3fa8" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')


def pig(rocket):
    r = (f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round"><rect x="30" y="150" width="70" height="44" rx="10" fill="#c9d3d6"/>'
         f'<rect x="150" y="150" width="70" height="44" rx="10" fill="#c9d3d6"/><path d="M30 166 L100 166 M150 166 L220 166" stroke="#1d1d1b" stroke-width="5"/>'
         f'<path d="M44 194 L56 206 L74 206 L86 194 Z M164 194 L176 206 L194 206 L206 194 Z" fill="#5f6f72"/>'
         f'<path d="M20 150 L30 118 L30 150 Z M230 150 L220 118 L220 150 Z" fill="#ff7a5c"/></g>') if rocket else ''
    return svg("0 0 260 210", r + f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round">'
               f'<rect x="60" y="150" width="26" height="36" rx="8" fill="#5fbf9b"/><rect x="170" y="150" width="26" height="36" rx="8" fill="#5fbf9b"/>'
               f'<ellipse cx="128" cy="105" rx="112" ry="74" fill="#7fd6b5"/><path d="M70 42 L84 8 L106 36 Z" fill="#7fd6b5"/>'
               f'<ellipse cx="236" cy="108" rx="24" ry="30" fill="#a9e8cf"/><circle cx="232" cy="98" r="5" fill="{INK}"/><circle cx="232" cy="118" r="5" fill="{INK}"/>'
               f'<rect x="100" y="38" width="60" height="12" rx="6" fill="{INK}"/></g><circle cx="196" cy="84" r="9" fill="{INK}"/>')


COIN = svg("0 0 80 80", f'<circle cx="40" cy="40" r="34" fill="#e8b22c" stroke="{INK}" stroke-width="7"/><circle cx="40" cy="40" r="22" fill="none" stroke="#b88a14" stroke-width="4"/>'
           f'<text x="40" y="52" text-anchor="middle" font-family="Luckiest Guy" font-size="34" fill="{INK}">5</text>')
CLOUD = svg("0 0 640 560", f'<g fill="#efe9dc" stroke="{INK}" stroke-width="10">' + "".join(
    f'<circle cx="{cx}" cy="{cy}" r="{r}"/>' for cx, cy, r in ((170, 250, 150), (330, 190, 170), (480, 260, 150), (250, 390, 160), (420, 400, 150), (320, 300, 170))) +
    '</g><g fill="#efe9dc"><circle cx="320" cy="300" r="150"/><circle cx="250" cy="330" r="120"/><circle cx="410" cy="320" r="120"/></g>')


def flame_svg(i, hot=False):
    return svg("0 0 100 160",
               f'<defs><linearGradient id="fl{i}{"h" if hot else ""}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff6c2"/>'
               f'<stop offset=".35" stop-color="#ffd23f"/><stop offset=".7" stop-color="#ff8a2a"/><stop offset="1" stop-color="#e0322c"/></linearGradient></defs>'
               f'<path d="M50 4 C62 40 96 62 92 104 C90 138 70 156 50 156 C30 156 10 138 8 104 C6 74 30 60 34 30 C42 46 46 56 50 4 Z" '
               f'fill="url(#fl{i}{"h" if hot else ""})" stroke="#c2401c" stroke-width="5"/>'
               '<path d="M50 70 C58 92 72 104 68 124 C66 140 58 148 50 148 C42 148 34 140 32 124 C30 108 44 98 50 70 Z" fill="#fff8d6"/>')


PLUME = svg("0 0 120 420",
            '<defs><linearGradient id="plume" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".18" stop-color="#fff3a6"/>'
            '<stop offset=".45" stop-color="#ffb02e"/><stop offset=".75" stop-color="#ff5a1f" stop-opacity=".85"/><stop offset="1" stop-color="#e0322c" stop-opacity="0"/></linearGradient></defs>'
            '<path d="M38 0 L82 0 C96 90 112 200 92 300 C80 360 70 400 60 420 C50 400 40 360 28 300 C8 200 24 90 38 0 Z" fill="url(#plume)"/>'
            '<path d="M48 0 L72 0 C78 60 80 120 70 180 C64 210 56 210 50 180 C40 120 42 60 48 0 Z" fill="#ffffff" opacity=".9"/>')


def fight(c_from, c_to, x=330, y=560):
    els = [rect(x, y, 640, 560, CLOUD, z=30, show=[c_from, c_to], a=[["shake", c_from, 420, "linear", 8]])]
    tools = [("🔧", -380, -420, -540), ("🔨", 360, -460, 620), ("⚙️", -420, 120, -720), ("🔩", 420, 160, 700), ("🪛", 60, -560, 480), ("🔧", -200, -520, -400)]
    for i, (t, dx, dy, r) in enumerate(tools):
        els.append({"k": "small", "text": t, "x": x + 260, "y": y + 200, "w": 160, "fs": 120, "z": 31,
                    "a": [[[{"transform": "translate(0,0) rotate(0deg)", "opacity": 0, "offset": 0}, {"transform": "translate(0,0)", "opacity": 1, "offset": .05},
                            {"transform": f"translate({dx}px,{dy}px) rotate({r}deg)", "opacity": 0, "offset": 1}], f"{c_from}+{150 + i * 190}", 700, "ease-out"]]})
    for i, (txt, bx, by, fill) in enumerate((("KLONK!", x - 60, y - 40, "#e8b22c"), ("BONK!", x + 360, y + 40, "#ff7a5c"), ("ZISCH!", x + 80, y + 380, "#7fd6b5"))):
        els.append({"k": "burst", "text": txt, "x": bx, "y": by, "w": 360, "fs": 84, "fill": fill, "z": 32,
                    "show": [f"{c_from}+{200 + i * 420}", c_to], "a": [["pop", f"{c_from}+{200 + i * 420}", 260]]})
    return els


def puff(x, y, size, at, dx, dy, grow, dur, color="#f4f1ea", z=36, keep=True, **kw):
    end_op = 0.95 if keep else 0
    return plain(x, y, size, size, f"border-radius:50%;background:{color};border:6px solid #c9c3b6", z=z,
                 a=[[[{"transform": "translate(0,0) scale(.2)", "opacity": 0, "offset": 0},
                      {"transform": "translate(0,0) scale(.4)", "opacity": 1, "offset": .05},
                      {"transform": f"translate({dx}px,{dy}px) scale({grow})", "opacity": end_op, "offset": 1}], at, dur, "cubic-bezier(.1,.7,.3,1)"]], **kw)


random.seed(7)
sc = {}
# ---------------------------------------------------------------- 1 toaster: rumble, launch, toast into the ceiling
impact = 1450
crack = svg("0 0 340 150", f'<g fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M170 140 L150 100 L168 70 L140 30 L150 4"/><path d="M170 140 L200 110 L190 76 L226 50 L240 10"/>'
            '<path d="M170 140 L112 120 L80 96 L40 100 L8 80"/><path d="M170 140 L236 128 L270 100 L310 106 L336 84"/>'
            '<path d="M150 100 L118 90 M190 76 L210 70 M80 96 L76 64 M270 100 L280 70"/></g>')
debris = []
for i in range(8):
    dx = random.randint(-220, 220)
    debris.append(plain(505 + random.randint(-40, 40), 400, 40, 30, f"background:#d9d2c3;border:5px solid {INK};border-radius:6px;transform:rotate({random.randint(0, 90)}deg)", z=15,
                        a=[[[{"transform": "translate(0,0) rotate(0deg)", "opacity": 0, "offset": 0}, {"transform": "translate(0,0)", "opacity": 1, "offset": .04},
                             {"transform": f"translate({dx}px,{620 + random.randint(-20, 20)}px) rotate({random.choice([-1, 1]) * random.randint(200, 600)}deg)", "opacity": 1, "offset": 1}],
                            f"e1+{impact + 40 + i * 45}", 700 + random.randint(0, 200), "cubic-bezier(.5,0,1,.6)"]]))
dust = [puff(470 + random.randint(-60, 60), 360 + random.randint(-10, 30), 120, f"e1+{impact + i * 30}", random.randint(-200, 200), random.randint(20, 160),
             random.uniform(1.4, 2.4), 1300, color="#efe8da", z=16, keep=False) for i in range(7)]
toast_track = [{"transform": "translateY(0) rotate(0deg) scale(1,1)", "offset": 0},
               {"transform": "translateY(-560px) rotate(9deg) scale(.92,1.1)", "offset": 0.18},
               {"transform": "translateY(-560px) rotate(14deg) scale(1.1,.88)", "offset": 0.24},
               {"transform": "translateY(-560px) rotate(7deg) scale(1,1)", "offset": 0.34},
               {"transform": "translateY(-560px) rotate(10deg) scale(1,1)", "offset": 1}]
shake_small = kf_track(lambda t: {"transform": f"translate({random.randint(-7, 7)}px,{random.randint(-4, 4)}px) rotate({random.uniform(-2, 2):.1f}deg)"}, 500, 40)
shake_small[-1]["transform"] = "translate(0,0)"
sc["toaster"] = {"bg": "mint", "cast": ["leo", "jonas"], "enter": False, "pos": {"leo": [-40, 560, 560], "jonas": [520, 520, 560]},
                 "els": [SERIES] + bench() + [
    plain(0, 0, 1080, 400, f"background:linear-gradient(#e9e2d3,#f4efe4);border-bottom:10px solid {INK}", z=13),
    rect(400, 890, 240, 150, TOASTER, z=13, show=["s", "c1-200"],
         a=[[[{"transform": "translate(-470px,40px)"}, {"transform": "translate(0,0)"}], "e0+80", 420, "cubic-bezier(.2,1.2,.5,1)"]]),
    rect(400, 890, 240, 150, TOASTER_TURBO, z=13, show=["c1-200", "s+60000"], a=[[shake_small, "e1+700", 500, "linear"]]),
    rect(450, 870, 140, 140, TOAST, z=12, show=["e1+1150", "s+60000"], a=[[toast_track, "e1+1200", 1400, "linear"]]),
    rect(330, 250, 380, 170, crack, z=14, a=[[[{"transform": "scale(.2)", "opacity": 0}, {"transform": "scale(1)", "opacity": 1}], f"e1+{impact}", 120, "ease-out"]]),
    {"k": "small", "text": "✨", "x": 230, "y": 560, "w": 140, "fs": 100, "z": 33, "a": [["pop", "c2-100", 300], ["wiggle", "c2+200", 900, "ease-in-out", 2]]},
] + debris + dust + fight("c1-1900", "c1-200")}

# ---------------------------------------------------------------- 2 pen: writes faster and faster, paper chars and burns
w0 = 600  # the pen starts after a beat
row_durs = [320, 250, 190, 140, 110]
starts = [w0 + sum(row_durs[:i]) for i in range(5)]
write_end = starts[-1] + row_durs[-1]
rows = [rect(335, 880 + i * 46, 350, 30, scribble(i), z=15,
             a=[[[{"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0 0 0)"}], f"e4+{starts[i]}", row_durs[i], "linear"]]) for i in range(5)]


def pen_at(t):
    for i in range(5):
        if t <= starts[i] - w0 + row_durs[i]:
            p = max(0, (t - (starts[i] - w0)) / row_durs[i])
            return {"transform": f"translate({p * 330:.0f}px,{i * 46 + 10 * math.sin(p * 40):.0f}px) rotate(-30deg)"}
    return {"transform": "translate(330px,190px) rotate(-30deg)"}


ignite = write_end + 350
flames = []
for i, (fx, fh) in enumerate(((330, 200), (410, 260), (490, 300), (575, 250), (650, 190))):
    def fl(t, i=i):
        if t < 1:
            return {"transform": "scale(0)", "opacity": 0}
        grow = min(1, t / 500)
        s_ = grow * (1 + 0.12 * math.sin(t / 55 + i * 1.7) + 0.06 * math.sin(t / 23 + i))
        return {"transform": f"scale({0.9 + 0.08 * math.sin(t / 70 + i):.3f},{s_:.3f}) rotate({4 * math.sin(t / 90 + i * 2):.1f}deg)", "opacity": 1}
    flames.append(rect(fx, 1060 - fh, 110, fh, flame_svg(i), z=18, o="50% 100%", a=[[kf_track(fl, 3500, 40), f"e4+{ignite + i * 110}", 3500, "linear"]]))
embers = []
for i in range(10):
    ex = 350 + random.randint(0, 330)
    embers.append(plain(ex, 960, 16, 16, "border-radius:50%;background:#ffb02e;box-shadow:0 0 14px #ff7a2a", z=19,
                        a=[[[{"transform": "translate(0,0)", "opacity": 0, "offset": 0}, {"transform": "translate(0,-40px)", "opacity": 1, "offset": .1},
                             {"transform": f"translate({random.randint(-120, 120)}px,{-random.randint(380, 620)}px)", "opacity": 0, "offset": 1}],
                            f"e4+{ignite + 200 + i * 140}", 1300, "ease-out", 2]]))
smoke = [puff(400 + random.randint(0, 220), 760, 110, f"e4+{write_end - 300 + i * 220}", random.randint(-160, 160), -random.randint(380, 560), random.uniform(2, 3), 2200,
              color="#9a958c", z=17, keep=False) for i in range(8)]
sc["kuli"] = {"bg": "sky", "cast": ["mila", "jonas"], "enter": False, "pos": {"mila": [-40, 560, 560], "jonas": [520, 520, 560]},
              "els": [SERIES] + bench() + [
    rect(390, 960, 260, 40, PEN, z=13, show=["s", "c4-200"],
         a=[[[{"transform": "translate(-470px,-60px) rotate(-20deg)"}, {"transform": "translate(0,0) rotate(0deg)"}], "e3+80", 420, "cubic-bezier(.2,1.2,.5,1)"]]),
    plain(300, 760, 440, 360, "border-radius:40%;background:radial-gradient(#ffb347 0%,rgba(255,122,42,.55) 45%,transparent 70%)", z=12,
          a=[[kf_track(lambda t: {"opacity": 0 if t < 1 else min(1, t / 400) * (0.75 + 0.25 * math.sin(t / 60))}, 3500, 50), f"e4+{ignite}", 3500, "linear"]]),
    rect(310, 790, 420, 320, PAPER, z=13, show=["c4-200", "s+60000"]),
    plain(310, 790, 420, 320, "border-radius:10px;background:linear-gradient(transparent 0%,rgba(90,50,20,.55) 40%,#2b1a0e 100%)", z=16,
          a=[[[{"clipPath": "inset(100% 0 0 0)"}, {"clipPath": "inset(18% 0 0 0)"}], f"e4+{ignite}", 1600, "ease-out"]]),
    rect(350, 860, 260, 40, PEN_TURBO, z=20, show=["c4-200", "s+60000"], a=[[kf_track(pen_at, write_end - w0, 25), f"e4+{w0}", write_end - w0, "linear"]]),
] + rows + smoke + flames + embers + fight("c4-1800", "c4-200")}

# ---------------------------------------------------------------- 3 piggy bank: countdown, ignition, SpaceX lift-off, coin rain
T0 = 1750          # after the cloud: the rocket piggy stands there (ms after e7)
CD = T0 + 600      # countdown 3-2-1
IGN = CD + 1200    # ignition: smoke, plume, shake
LIFT = IGN + 800   # lift-off
OUT = LIFT + 1500  # gone at the top
COINS = OUT - 200


def lift_y(t):  # t: ms after T0
    if t < LIFT - T0:
        return 0
    u = (t - (LIFT - T0)) / (OUT - LIFT)
    return -1500 * (u ** 2.3)


def pig_track(t):
    shake = (IGN - T0) <= t <= (LIFT - T0 + 600)
    jx = random.uniform(-6, 6) if shake else 0
    jy = random.uniform(-3, 3) if shake else 0
    return {"transform": f"translate({jx:.1f}px,{lift_y(t) + jy:.1f}px)"}


def plume_track(t):
    if t < IGN - T0:
        return {"transform": "translateY(0) scale(0.2,0)", "opacity": 0}
    grow = min(1, (t - (IGN - T0)) / 300)
    fl = 1 + 0.14 * math.sin(t / 30) + 0.07 * math.sin(t / 11)
    stretch = 1 + (0.6 if t > LIFT - T0 else 0) * min(1, (t - (LIFT - T0)) / 500)
    return {"transform": f"translateY({lift_y(t):.1f}px) scale({0.9 + 0.1 * math.sin(t / 17):.3f},{grow * fl * stretch:.3f})", "opacity": 1}


track_len = OUT - T0 + 400
pig_x, pig_y, pig_w = 390, 800, 320
pig_h = pig_w * 210 / 260
nozzles_y = pig_y + pig_h * 206 / 210
plume_x = pig_x + pig_w * 125 / 260 - 90
billow = []
for i in range(14):  # big billows rolling out sideways behind the figures
    side = -1 if i % 2 else 1
    billow.append(puff(plume_x + 40 + random.randint(-30, 30), 1040 + random.randint(-10, 30), 150, f"e7+{IGN + 150 + i * 80}",
                       side * random.randint(200, 560), random.randint(40, 140), random.uniform(2.0, 3.0), 3800, z=11, keep=False, cam=True))
for i in range(8):   # small ones at the nozzles, in front
    side = -1 if i % 2 else 1
    billow.append(puff(plume_x + 50 + random.randint(-20, 20), 1010, 110, f"e7+{IGN + 100 + i * 90}",
                       side * random.randint(60, 220), random.randint(-20, 40), random.uniform(1.0, 1.5), 2200, z=36, keep=False, cam=True))
coins = []
for i in range(18):
    x = random.randint(-20, 980)
    coins.append(rect(x, -120, 90, 90, COIN, z=38,
                      a=[[[{"transform": "translateY(0) rotate(0deg)"}, {"transform": f"translateY({random.randint(1350, 1550)}px) rotate({random.choice([-540, -360, 360, 540])}deg)"}],
                          f"e7+{COINS + i * 70}", 1000, "cubic-bezier(.4,0,1,1)"]]))
countdown = [{"k": "big", "text": n, "x": 340, "y": 420, "w": 400, "fs": 260, "align": "center", "tc": "#fff6e6", "z": 46,
              "show": [f"e7+{CD + i * 400}", f"e7+{CD + i * 400 + 380}"], "a": [["slam", f"e7+{CD + i * 400}", 220]]} for i, n in enumerate(("3", "2", "1"))]
cam_shake = kf_track(lambda t: {"transform": f"translate({random.uniform(-14, 14) * max(0, 1 - t / 2400):.1f}px,{random.uniform(-10, 10) * max(0, 1 - t / 2400):.1f}px)"}, 2400, 40)
cam_shake[-1]["transform"] = "translate(0,0)"
sc["schwein"] = {"bg": "pink", "cast": ["aysha", "jonas"], "enter": False, "pos": {"aysha": [-40, 560, 560], "jonas": [520, 520, 560]},
                 "cam": {"kf": cam_shake, "delay": f"e7+{IGN}", "dur": 2400},
                 "els": [SERIES] + bench(cam=True) + [
    plain(0, 0, 1080, 1920, "background:radial-gradient(circle at 50% 62%,rgba(255,176,46,.85) 0%,rgba(255,122,42,.45) 30%,transparent 60%)", z=9, cam=True,
          a=[[kf_track(lambda t: {"opacity": 0 if t < 1 else min(1, t / 250) * max(0, 1 - max(0, t - 1900) / 900) * (0.8 + 0.2 * math.sin(t / 40))}, 2800, 40),
              f"e7+{IGN}", 2800, "linear"]]),
    rect(pig_x, pig_y + 20, pig_w, pig_h, pig(False), z=13, cam=True, show=["s", f"e7+{T0}"],
         a=[[[{"transform": "translate(-470px,30px)"}, {"transform": "translate(0,0)"}], "c6-500", 420, "cubic-bezier(.2,1.2,.5,1)"]]),
    plain(plume_x + 35, -300, 110, 1400, "background:linear-gradient(transparent,rgba(240,236,228,.95) 30%,#ece7dc)", z=33, cam=True, o="50% 100%",
          a=[[[{"transform": "scaleY(0)", "opacity": 0}, {"transform": "scaleY(1)", "opacity": 1}], f"e7+{LIFT + 300}", 1100, "ease-out"]]),
    rect(plume_x, nozzles_y - 10, 180, 520, PLUME, z=34, cam=True, o="50% 0%", a=[[kf_track(plume_track, track_len, 30), f"e7+{T0}", track_len, "linear"]]),
    rect(pig_x, pig_y, pig_w, pig_h, pig(True), z=35, cam=True, show=[f"e7+{T0}", "s+60000"], a=[[kf_track(pig_track, track_len, 30), f"e7+{T0}", track_len, "linear"]]),
] + billow + countdown + coins + fight("e7+100", f"e7+{T0}")}

# ---------------------------------------------------------------- 4 brakes: Leo films live, the piggy is a dot in the sky
sc["bremsen"] = {"bg": "sky", "cast": ["leo", "jonas"], "enter": False, "pos": {"leo": [-40, 560, 560], "jonas": [520, 520, 560]},
                 "els": [SERIES] + bench() + [
    rect(40, 270, 520, 100, '<div style="display:inline-block;background:#e0322c;color:#fff;border:6px solid #1d1d1b;border-radius:16px;padding:10px 24px 4px;'
         'font:400 46px var(--display);box-shadow:6px 6px 0 #1d1d1b">● LIVE · 1\'997 👥</div>', z=40),
    plain(845, 420, 26, 700, "background:linear-gradient(rgba(240,236,228,0),rgba(240,236,228,.9))", z=4,
          a=[[[{"transform": "translate(0,0)"}, {"transform": "translate(180px,-160px)"}], "s+0", 4000, "linear"]]),
    rect(790, 300, 140, 115, pig(True), z=5, a=[[[{"transform": "translate(0,0) rotate(0deg)"}, {"transform": "translate(180px,-160px) rotate(4deg)"}], "s+0", 4000, "linear"]]),
]}

d["scenes"] = sc
fight_sfx = lambda base, off=0: [{"at": f"{base}{off + 200:+d}", "fx": "klonk", "gain": 0.6}, {"at": f"{base}{off + 620:+d}", "fx": "impact", "gain": 0.4},
                                  {"at": f"{base}{off + 1040:+d}", "fx": "klonk", "gain": 0.6}, {"at": f"{base}{off + 1300:+d}", "fx": "scribble", "gain": 0.3, "dur": 0.35}]
d["sfx"] = (fight_sfx("c1", -1900) +
            [{"at": "e1+700", "fx": "riser", "gain": 0.45, "dur": 0.5}, {"at": "e1+1200", "fx": "whoosh", "gain": 0.55, "dur": 0.25},
             {"at": f"e1+{impact}", "fx": "impact", "gain": 0.8}, {"at": f"e1+{impact}", "fx": "scratch", "gain": 0.4},
             {"at": f"e1+{impact + 500}", "fx": "scribble", "gain": 0.35, "dur": 0.4}] +
            fight_sfx("c4", -1800) +
            [{"at": f"e4+{w0}", "fx": "scribble", "gain": 0.55, "dur": (write_end - w0) / 1000},
             {"at": f"e4+{ignite}", "fx": "wind", "gain": 0.7, "dur": 2.6}, {"at": f"e4+{ignite}", "fx": "whoosh", "gain": 0.5, "dur": 0.5}] +
            fight_sfx("e7", 100) +
            [{"at": f"e7+{CD + i * 400}", "fx": "bloop", "gain": 0.45} for i in range(3)] +
            [{"at": f"e7+{IGN - 300}", "fx": "riser", "gain": 0.5, "dur": 0.4}, {"at": f"e7+{IGN}", "fx": "impact", "gain": 0.9},
             {"at": f"e7+{IGN}", "fx": "roar", "gain": 1.0, "dur": (OUT - IGN) / 1000 + 0.8},
             {"at": f"e7+{COINS + 100}", "fx": "kaching", "gain": 0.5}, {"at": f"e7+{COINS + 450}", "fx": "kaching", "gain": 0.4}, {"at": f"e7+{COINS + 750}", "fx": "kaching", "gain": 0.35}] +
            [{"at": "end-2750", "fx": "whoosh", "gain": 0.4, "dur": 0.3}, {"at": "end-2150", "fx": "impact", "gain": 0.5}])
d["music_mute"] = [["e1+500", "c2+800"], ["e4+300", "c5+1200"], ["e6+0", f"e7+{COINS}"], ["c9-600", "e9+700"], ["e11+0", "end-2800"]]
d["cover"] = f"e7+{LIFT + 300}"
print("pre needed for 'Mein Geld!':", (COINS + 700) / 1000 - 0.2, "s  | pre now", d["cues"][8]["pre"])
d["cues"][8]["pre"] = round((COINS + 700) / 1000 - 0.2, 2)
d["cues"][5]["pre"] = round((ignite + 900) / 1000 - 0.2, 2)
d["cues"][2]["pre"] = round((impact + 1000) / 1000 - 0.2, 2)
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("ok", {k: len(v["els"]) for k, v in sc.items()})
