import os
from PIL import Image, ImageDraw

W = 1024
img = Image.new("RGB", (W, W), (245, 222, 190))
d = ImageDraw.Draw(img)

def ell(box, fill, outline=None, width=1):
    try:
        d.ellipse([int(x) for x in box], fill=fill, outline=outline, width=int(width))
    except Exception:
        pass

def rect(box, fill, outline=None, width=1):
    try:
        d.rectangle([int(x) for x in box], fill=fill, outline=outline, width=int(width))
    except Exception:
        pass

def poly(pts, fill, outline=None):
    try:
        d.polygon([(int(x), int(y)) for x, y in pts], fill=fill, outline=outline)
    except Exception:
        pass

def line(pts, fill, width=4):
    try:
        d.line([(int(x), int(y)) for x, y in pts], fill=fill, width=int(width), joint="curve")
    except Exception:
        pass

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
    img.save(path)
except Exception:
    Image.new("RGB", (W, W), (245, 222, 190)).save(path)
try:
    os.chmod(path, 0o644)
except Exception:
    pass
