"""Procedural 'homemade' background for the Mini Micro perceptron (960x640):
a wooden board with masking-tape labels and marker (sharpie) writing.

usage: python make_background.py OUT.png [PREVIEW.png]
PREVIEW also composites the real sprites on top, at the positions used in perceptron.ms.
"""
import sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H = 960, 640
OUT = sys.argv[1]
PREVIEW = sys.argv[2] if len(sys.argv) > 2 else None
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "disk", "images") + "/"
rng = np.random.default_rng(11)
HAND = "C:/Windows/Fonts/Inkfree.ttf"      # marker-style handwriting

def hand(size):
    return ImageFont.truetype(HAND, size)

def mm(y):  # Mini Micro y (bottom origin) -> image y
    return H - y

def noise(h, w, sy, sx, sigma=0):
    """value noise, cell size sy x sx (stretch sx >> sy for grain along x)"""
    n = rng.random((h // sy + 3, w // sx + 3)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8)).resize(((w // sx + 3) * sx, (h // sy + 3) * sy), Image.BICUBIC)
    im = im.crop((sx, sy, sx + w, sy + h))
    if sigma: im = im.filter(ImageFilter.GaussianBlur(sigma))
    return np.asarray(im, np.float32) / 255.0

# ---------------- wood ----------------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
warp = (noise(H, W, 90, 260) - 0.5) * 70 + (noise(H, W, 30, 120) - 0.5) * 18
t = (yy + warp) / 17.0 + 0.15 * np.sin(xx / 210.0) + (noise(H, W, 8, 60) - 0.5) * 0.35
ring = t - np.floor(t)
ring = np.clip((ring - 0.6) / 0.4, 0, 1) ** 2.0               # sharp latewood lines, soft earlywood
fibers = noise(H, W, 1, 30) * 0.5 + noise(H, W, 1, 12) * 0.3 + noise(H, W, 2, 90) * 0.2
blot = noise(H, W, 120, 200, 8)
light = np.array([178, 136, 92], np.float32)    # oak, lightly varnished
dark = np.array([112, 74, 44], np.float32)
mix = np.clip(0.38 * ring + 0.55 * (fibers - 0.5) + 0.35 * (blot - 0.5) + 0.22, 0, 1)
wood = light[None, None] * (1 - mix[..., None]) + dark[None, None] * mix[..., None]
pores = (rng.random((H, W)) < 0.012) * noise(H, W, 1, 6)        # small dark pores along grain
wood -= (pores * 45)[..., None]
lightg = 1.06 - 0.10 * (yy / H) - 0.04 * (xx / W)
vign = 1 - 0.22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.6
wood *= (lightg * vign)[..., None]
wood += ((rng.random((H, W)) - 0.5) * 5)[..., None]
img = Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

# board edge: slightly worn darker rim + thin highlight
d = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(d)
for i, a in enumerate((90, 55, 30, 15)):
    dd.rectangle((i, i, W - 1 - i, H - 1 - i), outline=(40, 20, 5, a))
dd.line([(5, 5), (W - 6, 5)], fill=(255, 230, 190, 40))
img = Image.alpha_composite(img, d)

def overlay(layer):
    global img
    img = Image.alpha_composite(img, layer)

def ink_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))

INK = (30, 30, 36, 215)

def soak(layer, a=0.5):
    """marker ink bleeds a little into the surface"""
    return Image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.6)), layer)

def wobbly_line(dd, p0, p1, width=2, jitter=0.8, fill=INK, S=1):
    n = max(2, int(math.dist(p0, p1) / 6))
    pts = []
    for i in range(n + 1):
        f = i / n
        j = rng.normal(0, jitter) if 0 < i < n else 0
        x = p0[0] + (p1[0] - p0[0]) * f; y = p0[1] + (p1[1] - p0[1]) * f
        nx, ny = -(p1[1] - p0[1]), (p1[0] - p0[0]); L = math.hypot(nx, ny) or 1
        pts.append(((x + nx / L * j) * S, (y + ny / L * j) * S))
    dd.line(pts, fill=fill, width=int(width * S), joint="curve")

def marker_arrow(p0, p1, width=2.6):
    S = 3
    big = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
    wobbly_line(bd, p0, p1, width, 0.45, S=S)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for da in (2.6, -2.6):
        q = (p1[0] + 13 * math.cos(ang + da), p1[1] + 13 * math.sin(ang + da))
        wobbly_line(bd, p1, q, width, 0.4, S=S)
    overlay(soak(big.resize((W, H), Image.LANCZOS)))

def write(xy, s, size, angle=0, fill=INK, anchor="mm"):
    """handwritten marker text directly on the wood"""
    S = 2
    big = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    tmp = Image.new("RGBA", (size * S * (len(s) + 2), size * S * 3), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((tmp.width // 2, tmp.height // 2), s, font=hand(size * S), fill=fill, anchor="mm",
                             stroke_width=0)
    tmp = tmp.rotate(angle, Image.BICUBIC, expand=True)
    big.alpha_composite(tmp, (int(xy[0] * S - tmp.width / 2), int(xy[1] * S - tmp.height / 2)))
    overlay(soak(big.resize((W, H), Image.LANCZOS)))

def tape(cx, cy, w, h, angle, label=None, size=26, label_dx=0):
    """strip of cream masking tape with torn ends, optional marker label"""
    S = 2
    pad = 12
    tw, th = (w + 2 * pad) * S, (h + 2 * pad) * S
    m = Image.new("L", (tw, th), 0); md = ImageDraw.Draw(m)
    x0, y0, x1, y1 = pad * S, pad * S, (pad + w) * S, (pad + h) * S
    left = [(x0 + rng.uniform(-2.5, 2.5) * S, y) for y in np.linspace(y0, y1, max(4, h // 3))]
    right = [(x1 + rng.uniform(-2.5, 2.5) * S, y) for y in np.linspace(y1, y0, max(4, h // 3))]
    md.polygon(left + right, fill=255)
    # paper texture: crepe crinkles across the strip + fine fibers
    crepe = noise(th, tw, 2 * S, 1, 0.6) * 0.5 + noise(th, tw, 1, 3 * S) * 0.5
    base = np.array([229, 218, 182], np.float32)
    shade = 0.93 + 0.10 * crepe + np.linspace(0.04, -0.05, th)[:, None]
    arr = np.clip(base[None, None] * shade[..., None], 0, 255).astype(np.uint8)
    t_img = Image.fromarray(arr, "RGB").convert("RGBA")
    alpha = np.asarray(m, np.float32) * (0.90 + 0.06 * crepe)
    t_img.putalpha(Image.fromarray(alpha.astype(np.uint8)))
    # slightly darker, more translucent edges
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(5)))
    e = Image.new("RGBA", (tw, th), (150, 130, 90, 0)); e.putalpha(edge.point(lambda v: v // 4))
    t_img = Image.alpha_composite(t_img, e)
    if label:
        txt = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(txt).text((tw // 2 + label_dx * S, th // 2 + S), label, font=hand(size * S), fill=INK,
                                 anchor="mm")
        txt = Image.alpha_composite(txt.filter(ImageFilter.GaussianBlur(0.8 * S)), txt)
        txt.putalpha(ImageChops.multiply(txt.getchannel("A"), m))
        t_img = Image.alpha_composite(t_img, txt)
    t_img = t_img.rotate(angle, Image.BICUBIC, expand=True)
    t_img = t_img.resize((t_img.width // S, t_img.height // S), Image.LANCZOS)
    # shadow
    sh = Image.new("RGBA", t_img.size, (30, 15, 0, 0))
    sh.putalpha(t_img.getchannel("A").filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: int(v * 0.35)))
    layer = ink_layer()
    px, py = int(cx - t_img.width / 2), int(cy - t_img.height / 2)
    layer.alpha_composite(sh, (px + 1, py + 2))
    layer.alpha_composite(t_img, (px, py))
    overlay(layer)

def screw(cx, cy, r=6):
    S = 4; R = r * S; size = 2 * R + 8 * S; c = size // 2
    s = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.ellipse((c - R - S, c - R, c + R + 2 * S, c + R + 3 * S), fill=(40, 20, 0, 110))
    yy_, xx_ = np.mgrid[0:size, 0:size].astype(np.float32)
    shade = 1.0 - 0.45 * ((xx_ - c + yy_ - c) / (2 * R))
    head = np.clip(np.array([175, 170, 160])[None, None] * shade[..., None], 0, 255).astype(np.uint8)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse((c - R, c - R, c + R, c + R), fill=255)
    s.paste(Image.fromarray(head, "RGB").convert("RGBA"), (0, 0), m)
    d = ImageDraw.Draw(s)
    d.ellipse((c - R, c - R, c + R, c + R), outline=(70, 60, 50, 255), width=S)
    a = rng.uniform(0, math.pi)
    for tt in (a, a + math.pi / 2):
        dx, dy = math.cos(tt) * R * 0.6, math.sin(tt) * R * 0.6
        d.line([(c - dx, c - dy), (c + dx, c + dy)], fill=(45, 40, 35, 255), width=int(1.5 * S))
    s = s.resize((size // S, size // S), Image.LANCZOS)
    layer = ink_layer(); layer.paste(s, (cx - s.width // 2, cy - s.height // 2), s); overlay(layer)

# ---------------- layout (from perceptron.ms) ----------------
cols_t = [64, 128, 192, 256]
cols_k = [360, 424, 488, 552]
rows = [mm(64), mm(128), mm(192), mm(256)]       # image y: 576, 512, 448, 384
MX, MY = 780, mm(140)                              # meter centre

# soft contact shadow for the meter case, so it sits on the board
case = Image.open(IMG + "meter_1_case_face.png").convert("RGBA")
case = case.resize((case.width // 2, case.height // 2), Image.LANCZOS)
sh = Image.new("RGBA", (W, H), (25, 10, 0, 0))
a = Image.new("L", (W, H), 0); a.paste(case.getchannel("A"), (MX - case.width // 2 + 3, MY - case.height // 2 + 6))
sh.putalpha(a.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.55)))
overlay(sh)

# title
tape(480, 66, 330, 50, 0.8, "PERCEPTRON", 40)

# section labels on tape
# section outlines, ruler-drawn in marker: each side its own stroke, overshooting the corners a bit
TOP, BOT = 332, 618
boxes = [(24, TOP, 296, BOT), (320, TOP, 592, BOT), (612, TOP, 942, BOT)]
S = 3
big = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
for (x0, y0, x1, y1) in boxes:
    o = lambda: rng.uniform(1, 5)
    wobbly_line(bd, (x0 - o(), y0 + rng.uniform(-.6, .6)), (x1 + o(), y0 + rng.uniform(-.6, .6)), 1.7, 0.25, S=S)
    wobbly_line(bd, (x0 - o(), y1 + rng.uniform(-.6, .6)), (x1 + o(), y1 + rng.uniform(-.6, .6)), 1.7, 0.25, S=S)
    wobbly_line(bd, (x0 + rng.uniform(-.6, .6), y0 - o()), (x0 + rng.uniform(-.6, .6), y1 + o()), 1.7, 0.25, S=S)
    wobbly_line(bd, (x1 + rng.uniform(-.6, .6), y0 - o()), (x1 + rng.uniform(-.6, .6), y1 + o()), 1.7, 0.25, S=S)
overlay(soak(big.resize((W, H), Image.LANCZOS)))

# section labels: tape stuck over the top edge of each outline
tape(160, TOP, 120, 28, -1.5, "INPUTS", 21)
tape(456, TOP + 1, 130, 28, 1.0, "WEIGHTS", 21)
tape(777, TOP - 1, 130, 28, -0.8, "OUTPUT", 21)

# toggle numbers, written next to each switch
for r_i, y in enumerate(rows):
    for c_i, x in enumerate(cols_t):
        idx = r_i * 4 + c_i + 1
        write((x - 22 + rng.uniform(-1, 1), y + 22 + rng.uniform(-1, 1)), str(idx), 13, rng.uniform(-6, 6))

# knob scales, hand-drawn: ticks every 2 units over +-10 (13 deg per unit, 0 = up)
S = 3
big = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); bd = ImageDraw.Draw(big)
for y in rows:
    for x in cols_k:
        for k in range(-10, 11, 2):
            ang = math.radians(90 + k * 13 + rng.normal(0, 1.2))
            major = k in (-10, 0, 10)
            r0, r1 = (25.5, 31) if major else (26.5, 29.5)
            ca, sa = math.cos(ang), -math.sin(ang)
            wobbly_line(bd, (x + ca * r0, y + sa * r0), (x + ca * r1, y + sa * r1),
                        1.5 if major else 1.0, 0.12, S=S)
overlay(soak(big.resize((W, H), Image.LANCZOS)))
for y in rows:
    for x in cols_k:
        write((x - 26, y + 24), "+", 13, rng.uniform(-6, 6))
        write((x + 26, y + 23), "-", 14, rng.uniform(-6, 6))

# corner screws
for (sx, sy) in [(11, 11), (W - 11, 11), (11, H - 11), (W - 11, H - 11)]:
    screw(sx, sy, 5)

img.convert("RGB").save(OUT)
print("saved", OUT)

if PREVIEW:
    pv = img.copy()
    def put(path, x, y, crop=None, scale=0.5):
        im = Image.open(IMG + path).convert("RGBA")
        if crop: im = im.crop(crop)
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        pv.alpha_composite(im, (int(x - im.width / 2), int(mm(y) - im.height / 2)))
    for r in range(4):
        for c in range(4):
            x, y = c * 64 + 64, r * 64 + 64
            put("led_red.png", x + 14, y + 20, (0, 0, 23, 23), 1)
            put("SWITCH_on_off.png", x, y, (0, 128, 128, 256))
            x2 = c * 64 + 360
            for p in ("base.png", "knob.png", "indicator.png"):
                put(p, x2, y)
    for p, yy_ in (("meter_1_case_face.png", 140), ("meter_2_needle.png", 104),
                   ("meter_3_front_cover.png", 140), ("meter_4_glass.png", 140)):
        put(p, 780, yy_)
    pv.convert("RGB").save(PREVIEW)
    print("preview", PREVIEW)
