#!/usr/bin/env python3
"""A tiny earnest robot proudly presenting a hilariously lopsided loaf.
Pure stdlib rasterizer: SDF shapes with distance-based anti-aliasing,
gradients, soft shadows, and a hand-rolled PNG encoder (zlib/struct).
Writes /output/entry.png (1024x1024).
"""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v

def lerp(a, b, t):
    return a + (b - a) * t

def mix(c1, c2, t):
    return (lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t))

def blend(x, y, col, a):
    if a <= 0 or x < 0 or x >= W or y < 0 or y >= H:
        return
    i = (y * W + x) * 3
    ia = 1.0 - a
    buf[i]     = int(buf[i] * ia + col[0] * a)
    buf[i + 1] = int(buf[i + 1] * ia + col[1] * a)
    buf[i + 2] = int(buf[i + 2] * ia + col[2] * a)

def resolve(col, x, y):
    return col(x, y) if callable(col) else col

def draw_sdf(bbox, sdf, col, alpha=1.0):
    x0, y0, x1, y1 = bbox
    x0 = max(0, int(math.floor(x0))); y0 = max(0, int(math.floor(y0)))
    x1 = min(W - 1, int(math.ceil(x1))); y1 = min(H - 1, int(math.ceil(y1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = sdf(x + 0.5, y + 0.5)
            a = clamp(0.5 - d) * alpha
            if a > 0:
                blend(x, y, resolve(col, x, y), a)

def ellipse(cx, cy, rx, ry, col, alpha=1.0, angle=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    R = max(rx, ry) + 2
    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        k = math.sqrt((u / rx) ** 2 + (v / ry) ** 2)
        return (k - 1.0) * min(rx, ry)
    draw_sdf((cx - R, cy - R, cx + R, cy + R), sdf, col, alpha)

def circle(cx, cy, r, col, alpha=1.0):
    ellipse(cx, cy, r, r, col, alpha)

def rrect(cx, cy, hw, hh, r, col, alpha=1.0, angle=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    R = math.hypot(hw, hh) + 2
    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = abs(dx * ca + dy * sa) - (hw - r)
        v = abs(-dx * sa + dy * ca) - (hh - r)
        ax, ay = max(u, 0.0), max(v, 0.0)
        return math.hypot(ax, ay) + min(max(u, v), 0.0) - r
    draw_sdf((cx - R, cy - R, cx + R, cy + R), sdf, col, alpha)

def capsule(x1, y1, x2, y2, r, col, alpha=1.0):
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1.0
    def sdf(x, y):
        t = clamp(((x - x1) * dx + (y - y1) * dy) / L2)
        return math.hypot(x - (x1 + dx * t), y - (y1 + dy * t)) - r
    draw_sdf((min(x1, x2) - r - 2, min(y1, y2) - r - 2,
              max(x1, x2) + r + 2, max(y1, y2) + r + 2), sdf, col, alpha)

def ring(cx, cy, rx, ry, thick, col, alpha=1.0, angle=0.0):
    """Ellipse outline: draw outer, caller overpaints inner if needed;
    here use SDF band."""
    ca, sa = math.cos(angle), math.sin(angle)
    R = max(rx, ry) + thick + 2
    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        k = math.sqrt((u / rx) ** 2 + (v / ry) ** 2)
        return abs((k - 1.0) * min(rx, ry)) - thick / 2
    draw_sdf((cx - R, cy - R, cx + R, cy + R), sdf, col, alpha)

def grad_y(y0, y1, c_top, c_bot):
    def f(x, y):
        return mix(c_top, c_bot, clamp((y - y0) / max(1.0, y1 - y0)))
    return f

def grad_radial(cx, cy, r, c_in, c_out):
    def f(x, y):
        return mix(c_in, c_out, clamp(math.hypot(x - cx, y - cy) / r))
    return f

# ---------------- palette ----------------
CREAM   = (255, 243, 214)
PEACH   = (255, 214, 165)
WOOD    = (176, 116, 72)
WOOD_D  = (138, 84, 50)
MINT    = (168, 225, 205)
MINT_D  = (105, 180, 158)
MINT_L  = (214, 246, 232)
METAL   = (196, 222, 218)
DARK    = (52, 48, 64)
PINK    = (255, 150, 160)
WHITE   = (255, 255, 255)
CRUST_L = (244, 183, 96)
CRUST   = (214, 132, 52)
CRUST_D = (160, 88, 34)
DOUGH   = (252, 230, 184)
RED     = (232, 92, 92)
GOLD    = (255, 205, 80)

# ---------------- background ----------------
for y in range(H):
    c = mix((255, 246, 222), (255, 205, 152), y / H)
    row = bytes((int(c[0]), int(c[1]), int(c[2]))) * W
    buf[y * W * 3:(y + 1) * W * 3] = row

# soft sun-glow behind the loaf
ellipse(512, 330, 470, 400, grad_radial(512, 330, 470, (255, 252, 232), (255, 226, 178)), alpha=0.85)
# arched window / alcove
rrect(512, 470, 400, 430, 200, (255, 238, 205), alpha=0.55)
ring(512, 470, 400, 430, 10, (240, 190, 130), alpha=0.5)

# faint wall tiles
for gx in range(96, W, 128):
    capsule(gx, 40, gx, 820, 2, (242, 200, 150), alpha=0.35)
for gy in range(96, 840, 128):
    capsule(30, gy, 994, gy, 2, (242, 200, 150), alpha=0.35)

# hanging utensils, kept tiny and at the edges
def utensil(x, kind):
    capsule(x, 60, x, 150, 5, (150, 110, 80), alpha=0.8)
    if kind == "spoon":
        ellipse(x, 185, 26, 38, (190, 200, 205))
        ellipse(x, 185, 17, 28, (215, 226, 230))
    elif kind == "whisk":
        for off in (-22, 0, 22):
            capsule(x, 150, x + off, 235, 4, (170, 182, 190))
        ellipse(x, 205, 30, 42, (200, 212, 218), alpha=0.35)
    else:  # rolling pin
        rrect(x, 190, 20, 62, 18, (205, 150, 95))
        capsule(x, 118, x, 132, 8, (160, 105, 60))
utensil(92, "spoon")
utensil(932, "whisk")

# counter
rrect(512, 930, 560, 110, 26, grad_y(830, 1024, (198, 138, 86), WOOD_D))
rrect(512, 845, 560, 26, 20, (222, 164, 104))
capsule(40, 905, 984, 905, 3, (150, 95, 55), alpha=0.6)
capsule(40, 960, 984, 960, 3, (150, 95, 55), alpha=0.45)

# little props on the counter: flour sack + mixing bowl
ellipse(150, 845, 78, 16, (120, 70, 40), alpha=0.25)          # shadow
rrect(150, 782, 62, 66, 26, grad_y(716, 848, (250, 240, 218), (226, 205, 172)))
rrect(150, 726, 66, 18, 14, (214, 190, 152))
ellipse(150, 716, 52, 16, WHITE)                               # flour heap
circle(150, 782, 30, (232, 150, 90), alpha=0.9)
ellipse(150, 782, 30, 12, DOUGH, alpha=0.9)                    # mini loaf stamp
ellipse(878, 848, 86, 16, (120, 70, 40), alpha=0.25)
ellipse(878, 812, 84, 40, grad_y(772, 852, (120, 190, 200), (72, 140, 160)))
ellipse(878, 782, 84, 24, (90, 160, 178))
ellipse(878, 780, 70, 17, (252, 238, 205))                      # batter
circle(852, 772, 16, WHITE, alpha=0.9)
circle(898, 776, 12, WHITE, alpha=0.9)

# ---------------- robot shadow ----------------
ellipse(512, 892, 210, 30, (110, 62, 34), alpha=0.35)
ellipse(512, 890, 150, 22, (110, 62, 34), alpha=0.30)

# ---------------- arms (behind tray, raised high) ----------------
# left arm: shoulder -> elbow out -> hand up to tray
capsule(408, 742, 300, 610, 34, MINT_D)
capsule(408, 742, 300, 610, 26, MINT)
capsule(300, 610, 252, 432, 30, MINT_D)
capsule(300, 610, 252, 432, 22, MINT)
# right arm
capsule(616, 742, 724, 610, 34, MINT_D)
capsule(616, 742, 724, 610, 26, MINT)
capsule(724, 610, 772, 432, 30, MINT_D)
capsule(724, 610, 772, 432, 22, MINT)
# elbow joints
circle(300, 610, 30, METAL); circle(300, 610, 13, MINT_D)
circle(724, 610, 30, METAL); circle(724, 610, 13, MINT_D)

# ---------------- body ----------------
ellipse(512, 772, 138, 118, grad_y(654, 890, MINT_L, MINT_D))
ring(512, 772, 138, 118, 7, MINT_D, alpha=0.55)
# belly panel / apron
ellipse(512, 792, 96, 88, grad_y(704, 880, WHITE, (244, 228, 210)))
ring(512, 792, 96, 88, 5, (226, 196, 168), alpha=0.8)
capsule(452, 716, 512, 756, 7, PINK)   # apron straps
capsule(572, 716, 512, 756, 7, PINK)
circle(512, 756, 11, RED)
# apron pocket + heart
rrect(512, 828, 44, 30, 12, (255, 240, 226))
ring(512, 828, 44, 30, 4, (226, 196, 168), alpha=0.7)

def heart(cx, cy, s, col, alpha=1.0):
    circle(cx - s * 0.42, cy - s * 0.25, s * 0.48, col, alpha)
    circle(cx + s * 0.42, cy - s * 0.25, s * 0.48, col, alpha)
    rrect(cx, cy + s * 0.18, s * 0.62, s * 0.62, s * 0.18, col, alpha, angle=math.pi / 4)

heart(512, 826, 26, PINK)
# chest light
circle(512, 700, 13, GOLD)
circle(508, 696, 5, WHITE, alpha=0.9)

# feet (proud little stance, one toe up)
ellipse(438, 884, 58, 24, grad_y(860, 908, (120, 130, 145), (74, 82, 98)))
ellipse(592, 878, 58, 24, grad_y(854, 902, (120, 130, 145), (74, 82, 98)), angle=-0.16)

# neck
rrect(512, 668, 44, 26, 12, METAL)
capsule(480, 668, 544, 668, 4, MINT_D, alpha=0.6)

# ---------------- head ----------------
# ear knobs
circle(356, 586, 34, METAL); circle(356, 586, 18, RED)
circle(668, 586, 34, METAL); circle(668, 586, 18, RED)
ellipse(512, 576, 158, 142, grad_radial(462, 500, 300, (240, 252, 246), MINT))
ring(512, 576, 158, 142, 8, MINT_D, alpha=0.6)
# face screen
ellipse(512, 592, 126, 108, grad_y(484, 700, (70, 78, 104), (44, 46, 66)))
ellipse(468, 522, 62, 30, WHITE, alpha=0.14, angle=-0.5)  # screen sheen

# big glossy eyes looking UP proudly at the loaf
for ex in (462, 562):
    ellipse(ex, 578, 34, 44, WHITE)
    ellipse(ex, 560, 21, 27, (40, 38, 58))       # pupil high = looking up
    circle(ex - 7, 548, 8, WHITE)                 # sparkle
    circle(ex + 8, 570, 4, WHITE, alpha=0.9)
# raised happy brows
capsule(430, 512, 462, 496, 8, MINT_L)
capsule(462, 496, 494, 510, 8, MINT_L)
capsule(530, 510, 562, 496, 8, MINT_L)
capsule(562, 496, 594, 512, 8, MINT_L)
# rosy cheeks (on the screen, glowing)
ellipse(420, 632, 30, 18, PINK, alpha=0.85)
ellipse(604, 632, 30, 18, PINK, alpha=0.85)
ellipse(420, 630, 18, 10, (255, 190, 195), alpha=0.8)
ellipse(604, 630, 18, 10, (255, 190, 195), alpha=0.8)
# proud open smile
ellipse(512, 642, 36, 28, (255, 244, 230))
ellipse(512, 640, 30, 22, (120, 52, 62))
ellipse(512, 653, 18, 11, (255, 130, 145))       # tongue
ellipse(512, 622, 34, 14, (52, 56, 80))          # clip top into a D-shaped grin

# ---------------- tray ----------------
ellipse(512, 428, 330, 44, (110, 62, 34), alpha=0.22)   # loaf shadow on tray area
ellipse(512, 420, 336, 46, grad_y(374, 466, (206, 216, 222), (138, 152, 164)))
ellipse(512, 408, 336, 42, grad_y(366, 450, (232, 240, 244), (176, 190, 200)))
ellipse(512, 404, 300, 34, (198, 212, 220))

# hands gripping tray ends (over tray edge)
for hx in (252, 772):
    circle(hx, 428, 34, MINT)
    ring(hx, 428, 34, 34, 6, MINT_D, alpha=0.6)
    for fx in (-18, 0, 18):  # stubby fingers curled over the rim
        capsule(hx + fx, 404, hx + fx, 430, 9, MINT_L)

# ---------------- THE LOPSIDED LOAF ----------------
# One huge bulging side (left, rearing up), one flat sagging side (right,
# drooping over the tray edge). Same crust gradient so the union reads as
# a single loaf; shading sells the sag.
def crust(x, y):
    t = clamp((y - 92) / 330.0)
    c = mix(CRUST_L, CRUST, clamp(t * 1.5))
    c = mix(c, CRUST_D, clamp((t - 0.62) * 2.2))
    # warm blush on the big bulge, paler on the sad flat side
    c = mix(c, (232, 120, 52), clamp(0.45 - math.hypot(x - 372, y - 220) / 520.0))
    c = mix(c, (238, 196, 138), clamp((x - 600) / 420.0) * 0.55)
    return c

# sagging droop first (behind tray lip visually via overlap order below)
ellipse(648, 332, 190, 88, crust, angle=0.10)         # flat sad right side, sits low
ellipse(512, 300, 268, 130, crust, angle=-0.04)       # middle body
ellipse(374, 222, 222, 170, crust, angle=-0.20)       # HUGE bulging left dome
ellipse(322, 164, 132, 100, crust, angle=-0.28)       # extra rearing crown
ellipse(762, 392, 62, 84, crust, angle=0.22)          # droop spilling over tray edge
ellipse(782, 452, 34, 44, crust, angle=0.15)          # sagging drip tip

# crust outline hints: darker rim along the bottom, light rim on the crown
ellipse(512, 408, 300, 34, CRUST_D, alpha=0.28)       # toasted base shading
ellipse(330, 150, 120, 52, (255, 214, 140), alpha=0.55, angle=-0.28)  # crown sheen
ellipse(500, 210, 150, 44, (255, 220, 155), alpha=0.35, angle=-0.12)

# scored slashes: pale dough bursting through, on the proud bulge
def slash(cx, cy, length, angle):
    ellipse(cx, cy + 4, length / 2, 19, CRUST_D, alpha=0.55, angle=angle)
    ellipse(cx, cy, length / 2, 15, DOUGH, angle=angle)
    ellipse(cx - 6, cy - 4, length / 3.2, 6, WHITE, alpha=0.85, angle=angle)

slash(300, 162, 128, -0.55)
slash(392, 214, 142, -0.55)
slash(476, 272, 118, -0.55)
slash(620, 316, 82, -0.30)   # one small, apologetic score on the flat side

# flour dusting on the loaf
for (fx, fy, fr, fa) in [(280, 130, 34, .5), (430, 150, 26, .45), (560, 230, 22, .4),
                         (680, 280, 26, .45), (360, 300, 20, .35), (730, 350, 18, .4)]:
    ellipse(fx, fy, fr, fr * 0.55, WHITE, alpha=fa)

# chef hat, tilted jauntily to one side
hat_c = grad_y(430, 540, WHITE, (232, 226, 216))
circle(348, 484, 46, hat_c)
circle(400, 456, 56, hat_c)
circle(450, 478, 42, hat_c)
rrect(402, 512, 76, 24, 14, grad_y(496, 544, WHITE, (224, 216, 204)), angle=-0.22)
capsule(336, 524, 468, 494, 5, (210, 200, 186), alpha=0.8)


# ---------------- flour everywhere ----------------
# dust spots on head / body / arms
for (fx, fy, fr, fa) in [(606, 500, 14, .55), (386, 640, 18, .65),
                         (640, 656, 14, .6), (452, 760, 20, .55), (586, 806, 16, .5),
                         (300, 560, 15, .6), (724, 560, 15, .6), (262, 470, 13, .65),
                         (762, 470, 13, .65), (512, 452, 12, .5), (470, 856, 18, .45)]:
    ellipse(fx, fy, fr, fr * 0.7, WHITE, alpha=fa)
# flour handprint on apron
circle(462, 812, 13, WHITE, alpha=0.55)
for a in (-0.7, -0.25, 0.2, 0.65):
    capsule(462, 806, 462 + math.sin(a) * 26, 806 - math.cos(a) * 26, 5, WHITE, alpha=0.55)

# puff clouds bursting around the tray
def puff(cx, cy, s, alpha=0.85):
    for (ox, oy, r) in [(0, 0, 1.0), (-0.8, 0.25, 0.7), (0.8, 0.25, 0.72),
                        (-0.4, -0.45, 0.62), (0.45, -0.4, 0.58)]:
        circle(cx + ox * s, cy + oy * s, r * s, WHITE, alpha=alpha)
    ellipse(cx, cy + s * 0.45, s * 1.15, s * 0.4, (240, 224, 200), alpha=alpha * 0.6)

puff(168, 356, 36)
puff(862, 348, 38)
puff(512, 96, 38, alpha=0.7)
puff(150, 700, 34, alpha=0.55)
puff(884, 692, 36, alpha=0.55)

# drifting flour motes
for (mx, my, mr) in [(240, 240, 7), (800, 210, 8), (700, 120, 6), (300, 90, 6),
                     (880, 470, 7), (140, 500, 6), (620, 60, 5), (410, 60, 5)]:
    circle(mx, my, mr, WHITE, alpha=0.75)

# ---------------- sparkles & hearts ----------------
def sparkle(cx, cy, s, col=GOLD):
    ellipse(cx, cy, s * 0.20, s, col)
    ellipse(cx, cy, s, s * 0.20, col)
    circle(cx, cy, s * 0.20, WHITE)

sparkle(196, 150, 30)
sparkle(856, 128, 36)
sparkle(902, 560, 24)
sparkle(118, 600, 22)
sparkle(512, 44, 22)
heart(268, 96, 24, PINK, alpha=0.95)
heart(764, 84, 20, PINK, alpha=0.9)
heart(884, 300, 18, (255, 175, 185), alpha=0.9)

# soft vignette to finish
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x - 512, y - 500) / 760.0
        if d > 0.72:
            a = clamp((d - 0.72) * 0.55) * 0.35
            for xx in range(x, min(x + 4, W)):
                blend(xx, y, (150, 84, 44), a)

# ---------------- PNG encode ----------------
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

raw = bytearray()
stride = W * 3
for y in range(H):
    raw.append(0)
    raw += buf[y * stride:(y + 1) * stride]

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
os.chmod("/output/entry.png", 0o644)
print(f"wrote /output/entry.png {len(png)} bytes {W}x{H}")
