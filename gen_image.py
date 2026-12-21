#!/usr/bin/env python3
"""Draw "One Image: Rain Starts the Second the Laundry Goes Out" (1024x1024).

Original single-panel cartoon, drawn entirely in code with PIL: a sky split
in two — bright blue with a smug sun on the left, one small dark cloud on
the right raining ONLY over the clothesline. A big white shirt hangs centre
on the line; one giant raindrop hangs in the air right above it, one small
splash already landed on its shoulder. Bottom right, under the dry porch
roof, the owner sprints out of the door, one hand on her head, an empty
basket tipped in her other hand, one sock still in it, a peg in her mouth.
A dry cat watches from the porch. Wordless: no text at all.

Run:  python3 gen_image.py   -> writes entry.png next to this script.
Deterministic: fixed geometry, no randomness, no timestamps, no network.
"""
import math

from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersampling factor
W, H = 1024, 1024
SW, SH = W * SS, H * SS
OUT = "entry.png"

# ---- palette -------------------------------------------------------------
SKY_L = (86, 178, 235)      # bright blue, left half
SKY_L_HOR = (170, 222, 248)
SKY_R = (148, 168, 186)     # dull grey-blue under the cloud, right half
SKY_R_HOR = (196, 205, 212)
SUN = (255, 214, 64)
SUN_DK = (240, 170, 30)
CLOUD = (64, 70, 84)        # dark storm cloud
CLOUD_DK = (46, 50, 64)
CLOUD_LT = (96, 102, 118)
RAIN = (140, 190, 230)
DROP = (110, 180, 235)
DROP_HI = (210, 238, 252)
LINE = (90, 62, 40)         # clothesline + poles
SHIRT = (250, 250, 248)
SHIRT_SH = (214, 222, 230)
TOWEL = (240, 248, 250)
TOWEL_STRIPE = (96, 170, 220)
SOCK = (255, 246, 220)
GRASS = (110, 190, 90)      # dry sunny grass, left
GRASS_DK = (84, 158, 70)
GRASS_WET = (62, 110, 66)   # wet grass, right
PUDDLE = (150, 190, 215)
PUDDLE_LT = (190, 215, 235)
WALL = (246, 226, 196)      # house wall
WALL_SH = (222, 198, 166)
ROOF = (178, 84, 60)
ROOF_DK = (140, 62, 44)
DOOR = (120, 74, 44)
PORCH = (196, 168, 128)
SKIN = (244, 196, 158)
SKIN_SH = (226, 168, 128)
HAIR = (74, 48, 32)
DRESS = (214, 74, 92)
DRESS_DK = (176, 54, 72)
BASKET = (196, 146, 84)
BASKET_DK = (158, 112, 58)
CAT = (232, 138, 60)
CAT_DK = (200, 108, 44)
INK = (32, 32, 40)
WHITE = (255, 255, 255)


def s(v):
    return v * SS


def E(d, box, fill=None, outline=None, width=1):
    d.ellipse([s(box[0]), s(box[1]), s(box[2]), s(box[3])],
              fill=fill, outline=outline, width=s(width))


def R(d, box, fill=None, outline=None, width=1):
    d.rectangle([s(box[0]), s(box[1]), s(box[2]), s(box[3])],
                fill=fill, outline=outline, width=s(width))


def P(d, pts, fill=None, outline=None, width=1):
    d.polygon([(s(x), s(y)) for x, y in pts], fill=fill, outline=outline)
    if outline:
        d.line([(s(x), s(y)) for x, y in pts] + [(s(pts[0][0]), s(pts[0][1]))],
               fill=outline, width=s(width))


def L(d, pts, fill, width=1):
    d.line([(s(x), s(y)) for x, y in pts], fill=fill, width=s(width),
           joint="curve")


def cloud(d, cx, cy, scale, dark=True):
    """Puffy cloud of overlapping ellipses."""
    if dark:
        base, dk = CLOUD, CLOUD_DK
    else:
        base, dk = (252, 252, 250), (228, 234, 240)
    blobs = [(-70, 8, 62), (-30, -22, 78), (25, -28, 82), (72, 0, 66),
             (95, 18, 44), (-95, 20, 44), (0, 18, 88)]
    for dx, dy, r in blobs:
        E(d, (cx + dx * scale - r * scale, cy + dy * scale - r * scale * 0.75,
              cx + dx * scale + r * scale, cy + dy * scale + r * scale * 0.75),
          fill=base)
    E(d, (cx - 95 * scale, cy + 18 * scale, cx + 95 * scale, cy + 52 * scale),
      fill=dk)


def raindrop(d, cx, cy, r, fill=DROP, hi=DROP_HI):
    """Teardrop: circle + triangle tip on top, with a highlight."""
    d.polygon([(s(cx - r * 0.82), s(cy + r * 0.1)),
               (s(cx + r * 0.82), s(cy + r * 0.1)),
               (s(cx), s(cy - r * 1.7))], fill=fill)
    E(d, (cx - r, cy - r * 0.55, cx + r, cy + r * 1.05), fill=fill)
    E(d, (cx - r * 0.45, cy - r * 0.15, cx - r * 0.05, cy + r * 0.55), fill=hi)


def splash(d, cx, cy, r, fill=DROP):
    """Small splash crown where a drop landed."""
    E(d, (cx - r, cy - r * 0.3, cx + r, cy + r * 0.3), fill=fill)
    for dx, dy in [(-r, -r * 0.9), (-r * 0.4, -r * 1.3), (r * 0.3, -r * 1.2),
                   (r * 0.9, -r * 0.8)]:
        E(d, (cx + dx - r * 0.22, cy + dy - r * 0.22,
              cx + dx + r * 0.22, cy + dy + r * 0.22), fill=fill)


img = Image.new("RGB", (SW, SH), SKY_L)
d = ImageDraw.Draw(img, "RGBA")

# ---- sky: split in two ---------------------------------------------------
# Left half bright blue gradient, right half dull grey-blue.
for y in range(0, 560, 4):
    t = y / 560.0
    lc = tuple(int(SKY_L[i] + (SKY_L_HOR[i] - SKY_L[i]) * t) for i in range(3))
    rc = tuple(int(SKY_R[i] + (SKY_R_HOR[i] - SKY_R[i]) * t) for i in range(3))
    R(d, (0, y, 512, y + 4), fill=lc)
    R(d, (512, y, 1024, y + 4), fill=rc)
# Soft vertical seam between the two skies (a narrow blended band, not a bar).
for i, x in enumerate(range(496, 532, 4)):
    t = (x - 496) / 36.0
    c = tuple(int(SKY_L_HOR[j] + (SKY_R_HOR[j] - SKY_L_HOR[j]) * t)
              for j in range(3))
    R(d, (x, 0, x + 4, 560), fill=c)

# ---- sun (top left), smug -------------------------------------------------
E(d, (72, 62, 238, 228), fill=SUN, outline=SUN_DK, width=6)
for ang in range(0, 360, 30):
    a = math.radians(ang)
    x0, y0 = 155 + 100 * math.cos(a), 145 + 100 * math.sin(a)
    x1, y1 = 155 + 122 * math.cos(a), 145 + 122 * math.sin(a)
    L(d, [(x0, y0), (x1, y1)], SUN_DK, 7)
# smug face: half-lidded eyes, sideways smirk
L(d, [(112, 138), (128, 130), (144, 138)], INK, 6)
L(d, [(168, 138), (184, 130), (200, 138)], INK, 6)
L(d, [(140, 172), (162, 180), (186, 166)], INK, 6)
# small white clouds drifting on the sunny side
cloud(d, 330, 120, 0.55, dark=False)
cloud(d, 120, 320, 0.42, dark=False)

# ---- storm cloud (top right), hanging right over the line -----------------
cloud(d, 770, 150, 1.0)
cloud(d, 905, 185, 0.55)

# ---- rain: only in a narrow column under the cloud -----------------------
# Streaks x 640..830, y 250..820, slanted slightly.
for i, x in enumerate(range(648, 836, 26)):
    for j, y in enumerate(range(258, 800, 74)):
        off = (i * 7 + j * 13) % 18
        L(d, [(x + off, y), (x + off - 7, y + 34)], RAIN, 7)
# a few drops already hitting the wet grass
for x, y in [(700, 838), (760, 856), (800, 838), (668, 862)]:
    splash(d, x, y, 9, fill=PUDDLE_LT)

# ---- ground ----------------------------------------------------------------
# Horizon at y=830. Dry sunny grass left, wet darker grass right.
R(d, (0, 830, 1024, 1024), fill=GRASS)
R(d, (512, 830, 1024, 1024), fill=GRASS_WET)
# dry grass tufts on the sunny side
for x, y in [(90, 880), (180, 930), (300, 890), (380, 960), (150, 990),
             (440, 900), (60, 950), (260, 980)]:
    L(d, [(x, y), (x - 6, y - 18), (x, y)], GRASS_DK, 4)
    L(d, [(x, y), (x + 7, y - 16), (x, y)], GRASS_DK, 4)
# puddle forming under the rain column
E(d, (640, 872, 850, 922), fill=PUDDLE)
E(d, (672, 884, 800, 908), fill=PUDDLE_LT)
E(d, (700, 928, 830, 956), fill=PUDDLE)
# one fallen peg on the wet grass
L(d, [(880, 905), (906, 918)], (232, 120, 90), 10)

# ---- house + porch (right edge, dry) --------------------------------------
# Wall from x=836 to 1024, roof overhang above the door.
R(d, (836, 560, 1024, 1024), fill=WALL)
R(d, (836, 560, 852, 1024), fill=WALL_SH)
# roof overhang: keeps the porch dry
P(d, [(800, 560), (1024, 560), (1024, 606), (800, 606)], fill=ROOF)
P(d, [(800, 606), (1024, 606), (1024, 618), (800, 618)], fill=ROOF_DK)
# open door (dark inside) with a warm light strip
R(d, (884, 640, 1000, 1024), fill=DOOR)
R(d, (900, 656, 984, 1024), fill=(52, 34, 24))
R(d, (900, 656, 984, 700), fill=(255, 214, 130))
# porch floor
R(d, (836, 968, 1024, 1024), fill=PORCH)
L(d, [(836, 968), (1024, 968)], (160, 132, 96), 4)

# ---- clothesline -----------------------------------------------------------
# Poles at x=70 and x=820, line at y=470. The line crosses the rain column.
R(d, (64, 470, 76, 830), fill=LINE)
R(d, (814, 470, 826, 830), fill=LINE)
E(d, (58, 452, 82, 476), fill=LINE)
E(d, (808, 452, 832, 476), fill=LINE)
L(d, [(70, 470), (820, 470)], LINE, 7)
# slight sag
L(d, [(70, 470), (445, 482), (820, 470)], LINE, 5)

# ---- laundry on the line ---------------------------------------------------
# Towel (left), big white shirt (centre, hero), socks (right, in the rain).
# Towel
P(d, [(150, 474), (300, 474), (300, 640), (150, 640)], fill=TOWEL,
  outline=SHIRT_SH, width=3)
R(d, (150, 560, 300, 576), fill=TOWEL_STRIPE)
R(d, (150, 596, 300, 612), fill=TOWEL_STRIPE)
# pegs on towel
R(d, (168, 462, 180, 482), fill=(232, 120, 90))
R(d, (272, 462, 284, 482), fill=(232, 120, 90))

# Big white shirt — the focal point. Body + sleeves.
P(d, [(400, 478), (640, 478), (640, 700), (400, 700)], fill=SHIRT,
  outline=SHIRT_SH, width=4)
# collar
P(d, [(492, 478), (520, 506), (548, 478)], fill=SHIRT_SH)
P(d, [(492, 478), (520, 492), (548, 478)], fill=WHITE)
# left sleeve
P(d, [(400, 486), (330, 520), (352, 596), (400, 566)], fill=SHIRT,
  outline=SHIRT_SH, width=4)
# right sleeve
P(d, [(640, 486), (710, 520), (688, 596), (640, 566)], fill=SHIRT,
  outline=SHIRT_SH, width=4)
# soft folds
L(d, [(450, 500), (445, 680)], SHIRT_SH, 4)
L(d, [(590, 500), (596, 680)], SHIRT_SH, 4)
L(d, [(470, 640), (570, 640)], SHIRT_SH, 3)
# pegs on shirt
R(d, (430, 466, 444, 488), fill=(96, 170, 220))
R(d, (596, 466, 610, 488), fill=(96, 170, 220))
# splash already landed on the shirt's left shoulder
splash(d, 448, 512, 18)
E(d, (428, 530, 472, 544), fill=DROP)
E(d, (438, 544, 458, 552), fill=DROP)

# Socks on the line, inside the rain column (getting wet)
for x0 in (742, 782):
    P(d, [(x0, 476), (x0 + 26, 476), (x0 + 26, 540), (x0 + 34, 560),
          (x0 + 14, 566), (x0, 548)], fill=SOCK, outline=(220, 200, 150),
      width=3)
    R(d, (x0 - 3, 466, x0 + 29, 484), fill=(232, 120, 90))

# ---- THE first drop: giant, right above the shirt --------------------------
raindrop(d, 520, 398, 46, fill=(70, 160, 225))
# a couple of smaller drops trailing it
raindrop(d, 596, 322, 15)
raindrop(d, 446, 340, 13)

# ---- owner mid-sprint out of the door (bottom right, dry) -----------------
# She leans hard left into the sprint, dress flaring, one hand on her head,
# the other stretched back holding a tipped basket + one sock.
# Back leg (trailing, foot still near the door)
L(d, [(946, 836), (972, 906), (996, 962)], SKIN, 16)
L(d, [(996, 962), (1016, 958)], INK, 12)  # shoe
# Front leg (driving forward, foot landing on the grass)
L(d, [(918, 836), (880, 906), (846, 958)], SKIN, 16)
L(d, [(846, 958), (822, 950)], INK, 12)  # shoe
# Dress: flared, mid-run, leaning left
P(d, [(898, 700), (972, 706), (1000, 846), (876, 846)], fill=DRESS)
P(d, [(898, 700), (972, 706), (988, 762), (888, 762)], fill=DRESS_DK)
# Torso / arm reaching back holding the tipped basket
L(d, [(968, 720), (1002, 762), (998, 800)], SKIN, 15)
# Tipped basket, empty, mouth down — fully in frame
P(d, [(968, 794), (1020, 804), (1020, 848), (968, 838)], fill=BASKET,
  outline=BASKET_DK, width=4)
L(d, [(976, 808), (1020, 818)], BASKET_DK, 4)
L(d, [(976, 826), (1020, 836)], BASKET_DK, 4)
# one sock still in her hand, dangling from the basket
P(d, [(996, 848), (1014, 848), (1014, 884), (1020, 898), (1008, 902),
      (996, 884)], fill=SOCK, outline=(220, 200, 150), width=3)
# Head + hair
E(d, (906, 622, 978, 694), fill=SKIN)                    # face
P(d, [(904, 646), (898, 600), (934, 580), (972, 592), (982, 640),
      (968, 606), (924, 604)], fill=HAIR)                # hair swept back
E(d, (898, 600, 924, 634), fill=HAIR)                    # hair bun
# face: wide betrayed eyes, open mouth
E(d, (918, 646, 934, 662), fill=WHITE)
E(d, (950, 646, 966, 662), fill=WHITE)
E(d, (923, 650, 930, 658), fill=INK)
E(d, (955, 650, 962, 658), fill=INK)
L(d, [(916, 634), (934, 628)], INK, 5)                  # raised brows
L(d, [(950, 628), (968, 634)], INK, 5)
E(d, (934, 674, 954, 690), fill=(150, 60, 50))          # open mouth
# peg held in her mouth
R(d, (928, 690, 962, 698), fill=(96, 170, 220))
# Arm up to her head (hand on head, "betrayed by the sky")
L(d, [(904, 714), (880, 672), (892, 630)], SKIN, 15)
E(d, (882, 614, 906, 638), fill=SKIN)

# ---- dry cat watching from the porch ---------------------------------------
# Sitting cat, orange, tail curled, facing the yard, on the dry porch floor.
E(d, (948, 912, 1000, 968), fill=CAT)                    # body
E(d, (954, 878, 986, 912), fill=CAT)                     # head
P(d, [(956, 882), (961, 862), (970, 880)], fill=CAT)     # ear L
P(d, [(976, 880), (982, 862), (986, 882)], fill=CAT)     # ear R
E(d, (960, 892, 968, 900), fill=INK)                     # eye
E(d, (976, 892, 984, 900), fill=INK)
P(d, [(968, 904), (972, 908), (978, 904)], fill=(200, 80, 60))  # nose
L(d, [(996, 948), (1018, 936), (1022, 914)], CAT_DK, 10)  # curled tail

# ---- vignette-free, gentle edge softening ----------------------------------
img = img.resize((W, H), Image.LANCZOS)
img.save(OUT, optimize=True)
print(f"wrote {OUT} {img.size} {len(open(OUT,'rb').read())} bytes")
