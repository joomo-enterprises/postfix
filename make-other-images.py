#!/usr/bin/env python3
"""Generate 10 pure-graphic (no writings) companion JPGs for the Postfix OwlMan disclosure."""
import os
import math
from PIL import Image, ImageDraw

OUT = "/mnt/d/k/internetworking/owlman/Postfix/other_images"
os.makedirs(OUT, exist_ok=True)

W, H = 1200, 675
BG = (13, 15, 20)
PANEL = (24, 28, 40)
PANEL2 = (32, 37, 54)
GRID = (28, 33, 47)
BLUE = (96, 165, 250)
CYAN = (80, 200, 230)
RED = (240, 72, 62)
AMBER = (245, 184, 61)
GREEN = (74, 222, 128)
WHITE = (240, 242, 248)
GREY = (150, 158, 178)


def new():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 40):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 40):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.rectangle([0, 0, W, 12], fill=(20, 22, 30))
    d.rectangle([0, H - 12, W, H], fill=(20, 22, 30))
    return img, d


def panel(d, x, y, w, h, fill=PANEL, outline=(52, 60, 84), width=2, radius=16):
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill,
                        outline=outline, width=width)


def env(d, cx, cy, w=110, h=74, col=BLUE, seal=False):
    x, y = cx - w // 2, cy - h // 2
    d.rectangle([x, y, x + w, y + h], fill=PANEL2, outline=col, width=3)
    d.line([(x, y), (cx, y + h // 2), (x + w, y)], fill=col, width=3)
    if seal:
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=AMBER, width=2)


def srv(d, cx, cy, w=110, h=92, col=BLUE, slots=3):
    x, y = cx - w // 2, cy - h // 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=PANEL2, outline=col, width=3)
    d.rectangle([x + 8, y + 8, x + w - 8, y + 18], fill=col)
    for i in range(slots):
        d.rectangle([x + 10, y + 28 + i * 18, x + w - 10, y + 38 + i * 18],
                    fill=(18, 20, 28), outline=GREY, width=1)


def arrow(d, x1, y1, x2, y2, col=BLUE, w=4, arrow_size=12):
    d.line([(x1, y1), (x2, y2)], fill=col, width=w)
    ang = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - arrow_size * math.cos(ang - math.pi / 6),
          y2 - arrow_size * math.sin(ang - math.pi / 6))
    p2 = (x2 - arrow_size * math.cos(ang + math.pi / 6),
          y2 - arrow_size * math.sin(ang + math.pi / 6))
    d.polygon([p1, (x2, y2), p2], fill=col)


def save(img, name):
    img.save(os.path.join(OUT, name), quality=92)


# P1 — open port, envelopes queueing
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
d.rounded_rectangle([200, 180, 480, 480], radius=14, fill=PANEL2, outline=AMBER, width=5)
d.rectangle([250, 260, 430, 420], fill=(18, 20, 28), outline=AMBER, width=3)
env(d, 700, 220, col=CYAN)
env(d, 800, 300, col=CYAN)
env(d, 690, 390, col=CYAN)
arrow(d, 480, 330, 640, 330, GREY, 5)
arrow(d, 490, 220, 640, 300, GREY, 4)
arrow(d, 490, 440, 640, 390, GREY, 4)
panel(d, 380, 60, 440, 40, PANEL2, outline=AMBER, width=2)
save(img, "part1.jpg")

# P2 — relay chain
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
for i, col in enumerate([CYAN, GREEN, RED, AMBER, BLUE, GREEN]):
    x = 120 + i * 180
    srv(d, x, 330, w=110, h=92, col=col)
    if i < 5:
        arrow(d, x + 62, 330, x + 118, 330, GREY, 4, 10)
env(d, 150, 190, w=90, h=60, col=WHITE)
panel(d, 380, 60, 440, 40, PANEL2, outline=RED, width=2)
save(img, "part2.jpg")

# P3 — fleet into one queue
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
for i, col in enumerate([BLUE, CYAN, AMBER, GREEN, VIOLET := (139, 124, 246), RED]):
    y = 160 + (i % 3) * 100
    x = 110 + (i // 3) * 220
    srv(d, x, y, w=90, h=80, col=col)
    arrow(d, x + 48, y + 42, x + 150, 430, GREY, 3, 8)
d.rounded_rectangle([500, 400, 760, 470], radius=16, fill=(18, 20, 28), outline=WHITE, width=4)
d.rectangle([560, 420, 700, 450], fill=RED, width=0)
panel(d, 380, 60, 440, 40, PANEL2, outline=CYAN, width=2)
save(img, "part3.jpg")

# P4 — 1998 to now
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
panel(d, 140, 210, 260, 220, PANEL2, outline=AMBER, width=3)
panel(d, 170, 240, 200, 40, PANEL2, outline=GREY)
panel(d, 170, 300, 200, 40, PANEL2, outline=GREY)
panel(d, 170, 360, 200, 40, PANEL2, outline=GREY)
arrow(d, 460, 320, 620, 320, AMBER, 6)
for i in range(3):
    y = 210 + i * 74
    panel(d, 700, y, 300, 56, PANEL2, outline=[BLUE, GREEN, AMBER][i])
    d.line([(640, y + 28), (695, y + 28)], fill=GREY, width=4)
panel(d, 380, 60, 440, 40, PANEL2, outline=AMBER, width=2)
save(img, "part4.jpg")

# P5 — engine room queues
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
for i, col in enumerate([CYAN, GREEN, RED]):
    x = 150 + i * 300
    panel(d, x, 180, 240, 220, PANEL2, outline=col, width=3)
    for j in range(4):
        d.rectangle([x + 30, 210 + j * 44, x + 210, 240 + j * 44],
                    fill=(18, 20, 28), outline=GREY, width=1)
    if i < 2:
        arrow(d, x + 245, 290, x + 295, 290, GREY, 4, 10)
srv(d, 1050, 400, w=90, h=80, col=WHITE)
panel(d, 380, 60, 440, 40, PANEL2, outline=AMBER, width=2)
save(img, "part5.jpg")

# P6 — the code walk
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
d.text((150, 170), "5 . 1 . 1", font=__import__("PIL.ImageFont", fromlist=["truetype"]).truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 44), fill=WHITE)
d.rectangle([150, 260, 300, 264], fill=GREY, width=0)
d.rectangle([310, 256, 318, 268], fill=RED, width=0)
d.rectangle([330, 262, 700, 266], fill=RED, width=0)
d.ellipse([690, 250, 710, 270], fill=RED)
for i in range(7):
    d.rectangle([740 + i * 36, 300 - i * 12, 760 + i * 36, 300], fill=RED, width=0)
d.line([(330, 330), (740, 330)], fill=GREY, width=5)
d.rectangle([730, 316, 760, 344], fill=RED, width=0)
panel(d, 380, 60, 440, 40, PANEL2, outline=CYAN, width=2)
save(img, "part6.jpg")

# P7 — crash + respawn loop
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
srv(d, 300, 330, w=140, h=120, col=RED)
d.line([(380, 270), (380, 210)], fill=RED, width=5)
d.ellipse([368, 190, 392, 214], fill=RED)
arrow(d, 380, 330, 540, 330, AMBER, 5)
srv(d, 700, 330, w=140, h=120, col=GREEN)
d.line([(770, 330), (770, 210)], fill=GREEN, width=5)
d.line([(380, 210), (770, 210)], fill=GREY, width=4)
arrow(d, 770, 214, 380, 214, GREY, 4, 10)
d.rectangle([540, 180, 600, 200], fill=AMBER, width=0)
panel(d, 380, 60, 440, 40, PANEL2, outline=RED, width=2)
save(img, "part7.jpg")

# P8 — three fixed rows
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
for i in range(3):
    y = 180 + i * 80
    panel(d, 220, y, 520, 60, PANEL2, outline=RED, width=3)
    d.ellipse([260, y + 16, 300, y + 44], fill=RED)
    panel(d, 760, y, 240, 60, PANEL2, outline=GREEN, width=3)
    d.rectangle([790, y + 18, 850, y + 42], fill=GREEN, width=0)
    d.line([(880, y + 30), (960, y + 30)], fill=GREEN, width=4)
panel(d, 380, 60, 440, 40, PANEL2, outline=GREEN, width=2)
save(img, "part8.jpg")

# P9 — crash loop with count
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
d.rounded_rectangle([150, 220, 330, 400], radius=12, fill=PANEL2, outline=CYAN, width=3)
arrow(d, 332, 310, 420, 310, RED, 5)
d.rounded_rectangle([420, 200, 640, 420], radius=12, fill=(18, 20, 28), outline=RED, width=4)
d.line([(450, 240), (610, 240)], fill=RED, width=6)
d.line([(450, 280), (610, 280)], fill=RED, width=6)
d.line([(450, 320), (610, 320)], fill=RED, width=6)
d.line([(450, 360), (610, 360)], fill=RED, width=6)
arrow(d, 640, 310, 730, 310, GREEN, 5)
srv(d, 880, 310, w=140, h=120, col=GREEN)
d.ellipse([160, 180, 200, 220], fill=GREY)
d.line([(205, 200), (330, 200)], fill=GREY, width=5)
d.rectangle([335, 186, 355, 214], fill=RED, width=0)
panel(d, 380, 60, 440, 40, PANEL2, outline=AMBER, width=2)
save(img, "part9.jpg")

# P10 — ladder, green at top
img, d = new()
panel(d, 60, 120, 1080, 420, PANEL)
cols = [GREEN, GREEN, AMBER, AMBER, BLUE]
for i, col in enumerate(cols):
    y = 150 + i * 62
    panel(d, 200, y, 700, 44, PANEL2, outline=col, width=3)
    if i < 4:
        arrow(d, 550, y + 44, 550, y + 56, GREY, 3, 8)
d.ellipse([120, 140, 160, 180], fill=GREEN)
d.line([(260, 60), (260, 140)], fill=RED, width=5)
panel(d, 380, 60, 440, 40, PANEL2, outline=GREEN, width=2)
save(img, "part10.jpg")

print("Generated:", len(os.listdir(OUT)), "images in", OUT)