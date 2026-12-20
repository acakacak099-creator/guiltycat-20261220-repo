import os, struct, zlib
try:
    from PIL import Image, ImageDraw
except Exception:
    Image = ImageDraw = None
if os.environ.get("GUILTYCAT_NO_PIL"):
    Image = ImageDraw = None

W = 1024
BG = (245, 222, 190)
img = d = None
if Image is not None:
    try:
        img = Image.new("RGB", (W, W), BG)
        d = ImageDraw.Draw(img)
    except Exception:
        img = d = None
OPS = []

def ell(box, fill, outline=None, width=1):
    box = [int(x) for x in box]
    OPS.append(("ell", box, fill, outline, int(width)))
    if d is not None:
        try:
            d.ellipse(box, fill=fill, outline=outline, width=int(width))
        except Exception:
            pass

def rect(box, fill, outline=None, width=1):
    box = [int(x) for x in box]
    OPS.append(("rect", box, fill, outline, int(width)))
    if d is not None:
        try:
            d.rectangle(box, fill=fill, outline=outline, width=int(width))
        except Exception:
            pass

def poly(pts, fill, outline=None):
    pts = [(int(x), int(y)) for x, y in pts]
    OPS.append(("poly", pts, fill, outline, 1))
    if d is not None:
        try:
            d.polygon(pts, fill=fill, outline=outline)
        except Exception:
            pass

def line(pts, fill, width=4):
    pts = [(int(x), int(y)) for x, y in pts]
    OPS.append(("line", pts, fill, None, int(width)))
    if d is not None:
        try:
            d.line(pts, fill=fill, width=int(width), joint="curve")
        except Exception:
            pass

def _fallback_png(path):
    px = bytearray(bytes(BG) * (W * W))
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < W:
            i = (y * W + x) * 3
            px[i:i + 3] = bytes(c[:3])
    def span(y, x0, x1, c):
        x0, x1 = max(0, x0), min(W - 1, x1)
        if 0 <= y < W and x1 >= x0:
            i = (y * W + x0) * 3
            px[i:i + (x1 - x0 + 1) * 3] = bytes(c[:3]) * (x1 - x0 + 1)
    for kind, shape, fill, outline, width in OPS:
        try:
            if kind == "rect":
                x0, y0, x1, y1 = shape
                for y in range(max(0, y0), min(W, y1 + 1)):
                    span(y, x0, x1, fill)
                if outline:
                    for t in range(width):
                        for y in (y0 + t, y1 - t):
                            span(y, x0, x1, outline)
                        for y in range(max(0, y0), min(W, y1 + 1)):
                            put(x0 + t, y, outline); put(x1 - t, y, outline)
            elif kind == "ell":
                x0, y0, x1, y1 = shape
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
                for y in range(max(0, y0), min(W, y1 + 1)):
                    t = 1 - ((y - cy) / ry) ** 2
                    if t >= 0:
                        dx = int(rx * t ** 0.5)
                        span(y, int(cx - dx), int(cx + dx), fill)
            elif kind == "poly":
                ys = [p[1] for p in shape]
                for y in range(max(0, min(ys)), min(W, max(ys) + 1)):
                    xs = []
                    for (ax, ay), (bx, by) in zip(shape, shape[1:] + shape[:1]):
                        if ay != by and min(ay, by) <= y < max(ay, by):
                            xs.append(int(ax + (y - ay) * (bx - ax) / (by - ay)))
                    xs.sort()
                    for i in range(0, len(xs) - 1, 2):
                        span(y, xs[i], xs[i + 1], fill)
            elif kind == "line":
                r = max(1, width // 2)
                for (ax, ay), (bx, by) in zip(shape, shape[1:]):
                    steps = max(abs(bx - ax), abs(by - ay), 1)
                    for s in range(steps + 1):
                        cx, cy = ax + (bx - ax) * s // steps, ay + (by - ay) * s // steps
                        for y in range(cy - r, cy + r + 1):
                            span(y, cx - r, cx + r, fill)
        except Exception:
            pass
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(W))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

# wall + floor
rect([0, 0, 1024, 700], (250, 231, 199))
rect([0, 700, 1024, 1024], (176, 124, 82))
for i in range(6):
    line([(0, 740 + i * 48), (1024, 740 + i * 48)], (150, 102, 64), 3)
# window with morning light
rect([60, 60, 330, 380], (255, 248, 220), (150, 105, 70), 10)
line([(195, 60), (195, 380)], (150, 105, 70), 8)
line([(60, 220), (330, 220)], (150, 105, 70), 8)
ell([90, 90, 170, 170], (255, 205, 90))
# rug
ell([120, 720, 920, 990], (196, 84, 72))
ell([180, 750, 860, 960], (222, 120, 96))

# coffee spill puddle (big, glossy, paw prints leading away)
ell([560, 800, 980, 960], (92, 52, 28))
ell([600, 820, 900, 930], (120, 70, 36))
ell([640, 835, 760, 875], (170, 115, 70))
for (x, y) in [(540, 880), (490, 910), (445, 880), (400, 915)]:
    ell([x, y, x + 34, y + 24], (92, 52, 28))
    for dx in (-8, 6, 20):
        ell([x + dx, y - 16, x + dx + 12, y - 2], (92, 52, 28))

# knocked-over mug on its side, mouth toward spill
poly([(760, 720), (930, 760), (915, 855), (745, 815)], (58, 120, 180))
poly([(760, 720), (930, 760), (925, 790), (752, 750)], (84, 150, 205))
ell([900, 745, 960, 860], (40, 36, 34))          # dark opening
ell([912, 762, 946, 842], (92, 52, 28))          # coffee inside rim
# handle arc as polyline
pts = []
for i in range(25):
    import math
    a = math.pi * (0.1 + 0.8 * i / 24)
    pts.append((845 + 62 * math.cos(a), 725 - 48 * math.sin(a)))
line(pts, (58, 120, 180), 20)
# steam wisps from spill, gentle S-curves
for cx in (700, 810):
    pts = [(cx + int(20 * math.sin(i * 1.1)), 775 - i * 30) for i in range(6)]
    line(pts, (215, 200, 180), 8)

# CAT sitting left of spill, body
ORANGE = (238, 145, 60)
DARK = (196, 104, 36)
CREAM = (255, 238, 214)
ell([210, 520, 560, 900], ORANGE)                # body
ell([290, 620, 480, 890], CREAM)                 # belly
# stripes on body
for y in (580, 640, 700):
    line([(235, y), (320, y + 18)], DARK, 13)
    line([(535, y), (450, y + 18)], DARK, 13)
# front legs straight, paws together (too innocent)
rect([320, 760, 385, 905], ORANGE)
rect([395, 760, 460, 905], ORANGE)
ell([305, 880, 400, 930], CREAM)
ell([385, 880, 480, 930], CREAM)
# one paw still raised toward mug, dripping coffee
line([(520, 640), (640, 600)], ORANGE, 52)
ell([615, 560, 700, 640], CREAM)
for (x, y) in [(650, 650), (668, 695), (640, 730)]:
    ell([x, y, x + 16, y + 26], (92, 52, 28))
# tail wrapped around, tip twitching up
pts = [(230, 850), (150, 880), (120, 800), (150, 720)]
line(pts, ORANGE, 44)
ell([122, 680, 182, 740], DARK)

# head, ears flattened sideways (guilty)
poly([(255, 330), (150, 300), (240, 430)], ORANGE)
poly([(515, 330), (620, 300), (530, 430)], ORANGE)
poly([(250, 345), (190, 325), (245, 405)], (245, 170, 165))
poly([(520, 345), (580, 325), (525, 405)], (245, 170, 165))
ell([225, 290, 545, 620], ORANGE)
# forehead stripes
for x in (330, 385, 440):
    line([(x, 305), (x, 360)], DARK, 12)
# muzzle
ell([300, 470, 470, 590], CREAM)
# huge side-glance eyes looking AWAY from mug (to the left)
for cx in (315, 455):
    ell([cx - 52, 385, cx + 52, 485], (255, 255, 255))
    ell([cx - 48, 405, cx - 2, 465], (40, 90, 55))   # iris pushed left
    ell([cx - 38, 418, cx - 14, 452], (20, 20, 20))  # pupil
    ell([cx - 34, 420, cx - 22, 434], (255, 255, 255))
# raised guilty brows
line([(262, 372), (330, 352)], DARK, 11)
line([(508, 372), (440, 352)], DARK, 11)
# nose + wobbly mouth (whistling innocence)
poly([(368, 500), (402, 500), (385, 522)], (230, 110, 120))
pts = [(385 + 30 * ((i % 2) * 2 - 1), 540 + (i % 2) * 8) for i in range(5)]
line([(330, 545)] + pts + [(445, 545)], (120, 70, 50), 7)
# whiskers, one bent
for i, dy in enumerate((-18, 0, 18)):
    line([(300, 515 + dy), (185, 500 + dy * 2)], (140, 110, 90), 5)
    line([(470, 515 + dy), (585, 500 + dy * 2)], (140, 110, 90), 5)
# sweat drop of guilt
poly([(575, 360), (545, 430), (605, 430)], (130, 190, 235))
ell([545, 415, 605, 465], (130, 190, 235))
# coffee splash on cheek (evidence!)
ell([480, 470, 525, 510], (92, 52, 28))
ell([520, 500, 545, 525], (92, 52, 28))

out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
try:
    os.makedirs(out, exist_ok=True)
except Exception:
    pass
path = os.path.join(out, "entry.png")
try:
    if img is not None:
        img.save(path)
    else:
        _fallback_png(path)
except Exception:
    try:
        _fallback_png(path)
    except Exception:
        pass
try:
    os.chmod(path, 0o644)
except Exception:
    pass
