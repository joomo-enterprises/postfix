#!/usr/bin/env python3
"""Generate hero/infographic JPGs for the 10-part Postfix OwlMan disclosure."""
import os
import math
from PIL import Image, ImageDraw, ImageFont

DIR = "/mnt/d/k/internetworking/owlman/Postfix/images"
os.makedirs(DIR, exist_ok=True)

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
VIOLET = (139, 124, 246)
WHITE = (240, 242, 248)
GREY = (150, 158, 178)
DARKGREY = (100, 108, 130)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def F(size, bold=True, mono=False):
    p = FDIR + ("DejaVuSansMono-Bold.ttf" if bold and mono else "DejaVuSansMono.ttf" if mono else "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    if not os.path.exists(p):
        p = FDIR + "DejaVuSans.ttf"
    return ImageFont.truetype(p, size)


def new():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.rectangle([0, 0, W, 10], fill=(20, 22, 30))
    d.rectangle([0, H - 10, W, H], fill=(20, 22, 30))
    return img, d


def draw_header(d, title_text, sub_text, y=28, title_size=38, title_color=BLUE,
                sub_color=GREY, sub_size=17, maxw=1080):
    f = F(title_size, bold=True)
    words, lines, cur = title_text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y0 = y
    for ln in lines:
        d.text((60, y0), ln, font=f, fill=title_color)
        y0 += title_size + 8
    d.text((60, y0 + 2), sub_text, font=F(sub_size, bold=False), fill=sub_color)
    return y0 + sub_size + 18


def panel(d, x, y, w, h, fill=PANEL, outline=(52, 60, 84), width=2, radius=14):
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill,
                        outline=outline, width=width)


def center_text(d, cx, y, text, size, color, bold=True, mono=False):
    f = F(size, bold, mono)
    d.text((cx - d.textlength(text, font=f) / 2, y), text, font=f, fill=color)


def arrow(d, x1, y1, x2, y2, col=BLUE, w=3, arrow_size=10):
    d.line([(x1, y1), (x2, y2)], fill=col, width=w)
    angle = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - arrow_size * math.cos(angle - math.pi / 6),
          y2 - arrow_size * math.sin(angle - math.pi / 6))
    p2 = (x2 - arrow_size * math.cos(angle + math.pi / 6),
          y2 - arrow_size * math.sin(angle + math.pi / 6))
    d.polygon([p1, (x2, y2), p2], fill=col)


def wrap(d, text, f, maxw):
    words, cur_l, wlines = text.split(), "", []
    for w in words:
        tl = (cur_l + " " + w).strip()
        if d.textlength(tl, font=f) <= maxw:
            cur_l = tl
        else:
            wlines.append(cur_l)
            cur_l = w
    if cur_l:
        wlines.append(cur_l)
    return wlines


def envelope(d, cx, cy, w=120, h=80, col=BLUE, seal=False):
    x, y = cx - w // 2, cy - h // 2
    d.rectangle([x, y, x + w, y + h], fill=PANEL2, outline=col, width=3)
    d.line([(x, y), (cx, y + h // 2), (x + w, y)], fill=col, width=3)
    if seal:
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RED, outline=AMBER, width=2)


def server(d, cx, cy, w=110, h=90, col=BLUE, slots=3):
    x, y = cx - w // 2, cy - h // 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=PANEL2, outline=col, width=3)
    d.rectangle([x + 8, y + 8, x + w - 8, y + 18], fill=col)
    for i in range(slots):
        d.rectangle([x + 10, y + 28 + i * 18, x + w - 10, y + 38 + i * 18],
                    fill=(18, 20, 28), outline=GREY, width=1)


def save(img, name):
    img.save(os.path.join(DIR, name), quality=92)


# =====================================================================
# COVER BANNER
# =====================================================================
img, d = new()
y_body = draw_header(d, "POSTFIX — THE DOOR THAT ACCEPTS ANYONE",
                     "A 10-part OwlMan disclosure · data-messaging",
                     y=28, title_size=40, title_color=BLUE)
panel(d, 60, y_body + 10, 1080, 240, PANEL2)
server(d, 190, y_body + 130, w=140, h=110, col=AMBER)
envelope(d, 420, y_body + 130, col=CYAN)
d.text((520, y_body + 60), "CVE-2026-43964", font=F(26, True), fill=RED)
d.text((520, y_body + 98), "BUFFER OVER-READ · PROCESS CRASH", font=F(16, True, mono=True), fill=RED)
d.text((520, y_body + 134), "Enhanced status code with no text", font=F(15, True), fill=WHITE)
d.text((520, y_body + 164), "after the third number", font=F(15, True), fill=WHITE)
d.text((520, y_body + 196), "Remote · pre-auth · no TLS · DoS", font=F(15, False), fill=GREY)
d.text((520, y_body + 226), "Fixed: 3.8.16 / 3.9.10 / 3.10.9", font=F(15, True), fill=GREEN)
cards = [
    ("THE POSITION", "2.09M mail domains · 55% MTA share. The most exposed unauthenticated service on the network.", BLUE),
    ("THE FLAW", "One missing bounds check: the parser treats optional text as required and reads past the buffer.", RED),
    ("THE FIX", "Upgrade — one line, three branches, distros carry it. Everything else is theatre.", GREEN),
]
for i, (tag, desc, col) in enumerate(cards):
    bx = 60 + i * 370
    by = y_body + 265
    panel(d, bx, by, 340, 140, PANEL)
    d.text((bx + 20, by + 18), tag, font=F(14, True), fill=col)
    for j, ln in enumerate(wrap(d, desc, F(14, False), 300)):
        d.text((bx + 20, by + 46 + j * 22), ln, font=F(14, False), fill=GREY)
d.text((60, 615), "10 parts · noob to the core flaw: CVE-2026-43964 · the crash the architecture contains · impact 5.55",
       font=F(18, False), fill=DARKGREY)
save(img, "cover-banner.jpg")

# =====================================================================
# PART 1 — PORT 25 / THE DOOR
# =====================================================================
img, d = new()
y_body = draw_header(d, "THE DOOR THAT ACCEPTS ANYONE",
                     "Port 25 · every mail server must listen before it asks · Part 1 of 10",
                     y=28, title_size=40, title_color=BLUE)
panel(d, 60, y_body + 10, 1080, 230, PANEL2)
d.rounded_rectangle([130, y_body + 45, 340, y_body + 180], radius=12, fill=PANEL,
                    outline=AMBER, width=4)
center_text(d, 235, y_body + 75, "25/tcp", 30, AMBER, mono=True)
center_text(d, 235, y_body + 118, "SMTP", 17, WHITE)
d.text((130, y_body + 150), "'listen first, ask questions later'", font=F(13, False), fill=GREY)
d.text((410, y_body + 45), "ACCEPTS CONNECTIONS FROM ANYONE", font=F(17, True), fill=WHITE)
d.text((410, y_body + 77), "No credential · no TLS · no 'who are you?'", font=F(14, False), fill=GREY)
d.text((410, y_body + 111), "The conversation starts before the decision:", font=F(14, False), fill=GREY)
d.text((410, y_body + 137), "EHLO → MAIL FROM → RCPT TO → DATA", font=F(15, True, mono=True), fill=CYAN)
d.text((410, y_body + 177), "Every host on the internet can knock.", font=F(14, True), fill=RED)
props = [
    ("THE NUMBERS", "2.09M mail domains · 55% MTA share · +Exim = 92% of mail servers", BLUE),
    ("THE DESIGN", "SMTP must greet strangers — the parser is exposed by protocol design", AMBER),
    ("THE DISCLOSURE", "CVE-2026-43964 — remote crash via enhanced status code, no text", RED),
]
for i, (t, desc, col) in enumerate(props):
    bx = 60 + i * 370
    by = y_body + 260
    panel(d, bx, by, 340, 130, PANEL)
    d.text((bx + 20, by + 18), t, font=F(16, True), fill=col)
    for j, ln in enumerate(wrap(d, desc, F(14, False), 300)):
        d.text((bx + 20, by + 48 + j * 22), ln, font=F(14, False), fill=GREY)
d.text((60, 615), "The service that must talk to strangers as its default state — and its parser is the flaw's doorway",
       font=F(18, False), fill=DARKGREY)
save(img, "part1-port25.jpg")

# =====================================================================
# PART 2 — THE QUIET BACKBONE
# =====================================================================
img, d = new()
y_body = draw_header(d, "THE QUIET BACKBONE",
                     "One message, six hops — Postfix occupies the exposed middle · Part 2 of 10",
                     y=28, title_size=40, title_color=RED)
hops = [
    ("MUA", "your client", CYAN),
    ("MSA", "587 auth", GREEN),
    ("MTA", "25 relay", RED),
    ("MX", "DNS route", AMBER),
    ("MTA", "final edge", BLUE),
    ("MDA", "mailbox", GREEN),
]
for i, (name, desc, col) in enumerate(hops):
    x = 60 + i * 185
    y = y_body + 10
    panel(d, x, y, 160, 110, PANEL2, outline=col)
    center_text(d, x + 80, y + 22, name, 19, col, mono=True)
    center_text(d, x + 80, y + 54, desc, 13, GREY, False)
    if i < 5:
        arrow(d, x + 162, y + 55, x + 183, y + 55, GREY, 3, 8)
panel(d, 60, y_body + 140, 1080, 150, PANEL, outline=RED)
d.text((90, y_body + 162), "THE FOUR LINES EVERY CONNECTION SPEAKS", font=F(17, True), fill=RED)
d.text((90, y_body + 194), "EHLO example.net  ·  MAIL FROM:<a@example.net> (+ DSN params)  ·  RCPT TO:<b@other.net> (+ DSN params)  ·  DATA",
       font=F(14, True, mono=True), fill=WHITE)
d.text((90, y_body + 232), "The flaw's trigger rides inside these lines — DSN parameters, malformed multi-line replies — before any auth.",
       font=F(14, False), fill=GREY)
panel(d, 60, y_body + 310, 1080, 100, PANEL)
d.text((90, y_body + 332), "WHY IT CANNOT BE UNPLUGGED", font=F(17, True), fill=AMBER)
d.text((90, y_body + 362), "Mail is the identity channel: resets, notices, legal. A degraded queue retries for days — availability incident with a long tail.",
       font=F(14, False), fill=WHITE)
d.text((60, 615), "A pre-auth crash in the MTA is reachable by every host on the internet — logged as just another connection",
       font=F(18, False), fill=DARKGREY)
save(img, "part2-backbone.jpg")

# =====================================================================
# PART 3 — THE FLEET / PROCESS MODEL
# =====================================================================
img, d = new()
y_body = draw_header(d, "A TOOLBOX, NOT A TOOL",
                     "master(8) supervises a fleet of small daemons — one crash, one casualty · Part 3 of 10",
                     y=28, title_size=40, title_color=CYAN)

# Master Supervisor Panel (Left)
panel(d, 60, y_body + 10, 220, 230, PANEL2, outline=WHITE, width=2)
center_text(d, 170, y_body + 28, "master(8)", 18, WHITE, mono=True)
center_text(d, 170, y_body + 54, "supervisor daemon", 13, GREY, False)
server(d, 170, y_body + 115, w=100, h=65, col=WHITE, slots=2)
center_text(d, 170, y_body + 170, "spawns & watches", 12, CYAN, False)
center_text(d, 170, y_body + 192, "respawns on crash", 12, GREEN, False)

# 6 Supervised Daemons in 2 Columns x 3 Rows (Right)
daemons_c1 = [
    ("smtpd", "per-connection child", BLUE),
    ("cleanup", "canonicalise + inject", CYAN),
    ("trivial-rewrite", "address rewriting", GREEN),
]
daemons_c2 = [
    ("qmgr", "queue manager", AMBER),
    ("pickup", "local injection", VIOLET),
    ("postscreen", "pre-auth barrier", RED),
]

for row, (name, desc, col) in enumerate(daemons_c1):
    y = y_body + 10 + row * 81
    panel(d, 305, y, 395, 68, PANEL2, outline=col)
    d.text((325, y + 12), name, font=F(16, True, mono=True), fill=col)
    d.text((325, y + 40), desc, font=F(12, False), fill=GREY)
    arrow(d, 280, y + 34, 305, y + 34, col, 2, 6)

for row, (name, desc, col) in enumerate(daemons_c2):
    y = y_body + 10 + row * 81
    panel(d, 725, y, 415, 68, PANEL2, outline=col)
    d.text((745, y + 12), name, font=F(16, True, mono=True), fill=col)
    d.text((745, y + 40), desc, font=F(12, False), fill=GREY)
    arrow(d, 700, y + 34, 725, y + 34, col, 2, 6)

panel(d, 60, y_body + 260, 1080, 115, PANEL, outline=RED)
d.text((90, y_body + 282), "FORK-PER-CONNECTION = THE MITIGATION", font=F(18, True), fill=RED)
d.text((90, y_body + 312), "A crash kills one child, not the daemon; master spawns a replacement. The queue is on disk, not in the crashing process.",
       font=F(15, False), fill=WHITE)
d.text((90, y_body + 340), "A monolithic MTA with the same bug would be a remote outage — process isolation bought a severity level.", font=F(15, True), fill=GREEN)

panel(d, 60, y_body + 395, 1080, 55, PANEL)
center_text(d, 600, y_body + 414, "The advisory does not say WHICH process crashes — per-connection child (annoyance) or shared service (queue degradation)", 14, WHITE)
d.text((60, 615), "The 1998 design decision is the 2026 severity — which is exactly why this stays moderate", font=F(18, False), fill=DARKGREY)
save(img, "part3-master.jpg")

# =====================================================================
# PART 4 — THE FREE MAIL SERVER
# =====================================================================
img, d = new()
y_body = draw_header(d, "THE FREE MAIL SERVER",
                     "Wietse Venema · IBM Watson Research · 1998 · designed for containment · Part 4 of 10",
                     y=28, title_size=40, title_color=AMBER)
panel(d, 60, y_body + 10, 520, 240, PANEL2, outline=GREEN)
center_text(d, 320, y_body + 28, "THE DESIGN GOALS", 20, GREEN)
gained = [
    "✓ Every subsystem a separate process",
    "✓ Least privilege per component",
    "✓ No setuid-root after boot",
    "✓ Queue on disk — state survives crashes",
    "✓ Assume attack: contain the damage"
]
for i, t in enumerate(gained):
    d.text((90, y_body + 72 + i * 32), t, font=F(15, False), fill=WHITE)
panel(d, 620, y_body + 10, 520, 240, PANEL2, outline=BLUE)
center_text(d, 880, y_body + 28, "THE RESULT", 20, BLUE)
d.text((650, y_body + 72), "55% of mail domains — 2.09 million", font=F(15, True), fill=WHITE)
d.text((650, y_body + 104), "The internet's mail runs on two 1990s", font=F(14, False), fill=GREY)
d.text((650, y_body + 128), "families, both built on damage minimisation", font=F(14, False), fill=GREY)
d.text((650, y_body + 166), "Architecture outlives the CVE it was", font=F(15, True), fill=AMBER)
d.text((650, y_body + 190), "built to prevent", font=F(15, True), fill=AMBER)
panel(d, 60, y_body + 270, 1080, 115, PANEL)
d.text((90, y_body + 292), "ONE MAN, ONE RESPONSE", font=F(18, True), fill=AMBER)
d.text((90, y_body + 322), "Sendmail: one large process, root, parsing everything. Postfix: a fleet with least privilege — the crash containment",
       font=F(15, False), fill=WHITE)
d.text((90, y_body + 350), "that makes CVE-2026-43964 an annoyance in 2026 was designed in 1998, against the CLASS of failure, not this CVE.", font=F(15, False), fill=GREY)
d.text((60, 615), "Containment philosophy: no mail server is 'secure' — design the one that survives contact with the internet",
       font=F(18, False), fill=DARKGREY)
save(img, "part4-history.jpg")

# =====================================================================
# PART 5 — THE ENGINE ROOM
# =====================================================================
img, d = new()
y_body = draw_header(d, "THE ENGINE ROOM",
                     "The queue manager: incoming · active · deferred — and where the codes live · Part 5 of 10",
                     y=28, title_size=40, title_color=AMBER)
queues = [
    ("incoming", "being processed", CYAN),
    ("active", "worked right now", GREEN),
    ("deferred", "waiting to retry", RED),
]
for i, (name, desc, col) in enumerate(queues):
    x = 60 + i * 365
    y = y_body + 10
    panel(d, x, y, 340, 90, PANEL2, outline=col)
    center_text(d, x + 170, y + 18, name, 19, col, mono=True)
    center_text(d, x + 170, y + 52, desc, 13, GREY, False)
    if i < 2:
        arrow(d, x + 342, y + 45, x + 363, y + 45, GREY, 3, 8)
panel(d, 60, y_body + 120, 1080, 130, PANEL, outline=RED)
center_text(d, 600, y_body + 140, "QMGR: THE SHARED SERVICE EVERY MESSAGE FLOWS THROUGH", 17, RED)
d.text((90, y_body + 172), "A crash here stalls EVERYTHING that depends on the queue — until master respawns it. Mail is safe (disk); throughput is not.",
       font=F(14, False), fill=WHITE)
d.text((90, y_body + 220), "qmgr / cleanup / trivial-rewrite / postscreen — the advisory does not name the component.", font=F(14, True), fill=AMBER)
codes = [
    ("SMTP REPLIES", "5.1.1 User unknown", CYAN),
    ("DSN PARAMS", "MAIL FROM: RET=FULL ENVID", GREEN),
    ("BOUNCES / DSNs", "delivery-status bodies", AMBER),
]
for i, (t, ex, col) in enumerate(codes):
    bx = 60 + i * 370
    by = y_body + 270
    panel(d, bx, by, 340, 120, PANEL2, outline=col)
    d.text((bx + 20, by + 18), t, font=F(15, True), fill=col)
    for j, ln in enumerate(wrap(d, ex, F(13, False), 300)):
        d.text((bx + 20, by + 50 + j * 20), ln, font=F(13, False, mono=True), fill=GREY)
panel(d, 60, y_body + 410, 1080, 60, PANEL)
center_text(d, 600, y_body + 434, "Enhanced status codes appear in all three — and the text after the third number is OPTIONAL in every one of them", 14, WHITE)
d.text((60, 615), "The same parser family reads both the exposed edge and the trusted queue — location decides the blast radius",
       font=F(18, False), fill=DARKGREY)
save(img, "part5-qmgr.jpg")

# =====================================================================
# PART 6 — RFC 3463 / OPTIONAL TEXT
# =====================================================================
img, d = new()
y_body = draw_header(d, "THE SMALL FAILURES FIRST",
                     "RFC 3463: the three-part code whose text is optional · Part 6 of 10",
                     y=28, title_size=40, title_color=CYAN)
panel(d, 60, y_body + 10, 1080, 130, PANEL2)
d.text((90, y_body + 32), "class . subject . detail   +   OPTIONAL text", font=F(24, True, mono=True), fill=WHITE)
d.text((90, y_body + 76), "5.1.1 User unknown        — full form", font=F(18, False, mono=True), fill=GREY)
d.text((90, y_body + 100), "5.1.1                     — valid, bare form (RFC 3463 permits it)", font=F(18, True, mono=True), fill=RED)
panel(d, 60, y_body + 160, 1080, 190, PANEL, outline=RED)
d.text((90, y_body + 182), "HOW THE PARSER WALKS '5.1.1' WITH NOTHING AFTER IT", font=F(17, True), fill=RED)
walk = [
    "1. consume 5 · 1 · 1 — three numbers, two dots",
    "2. expect text — look for the separator position",
    "3. no text exists — the input has ended",
    "4. no terminator found — scan continues past the buffer end",
    "5. unmapped page → SIGSEGV · nearby NUL → garbage string",
]
for i, t in enumerate(walk):
    d.text((120, y_body + 216 + i * 24), t, font=F(14, False, mono=True), fill=WHITE if i < 3 else (GREY if i == 3 else RED))
panel(d, 60, y_body + 370, 1080, 100, PANEL)
d.text((90, y_body + 392), "'ASSUME THE OPTIONAL COMPONENT IS PRESENT'", font=F(18, True), fill=AMBER)
d.text((90, y_body + 422), "Test suites are written from examples — examples always carry the text. The missing check is one comparison against the end pointer.",
       font=F(15, False), fill=WHITE)
d.text((60, 615), "RFC optionality + C strings + no end pointer = the whole bug — a small failure with a wide door", font=F(18, False), fill=DARKGREY)
save(img, "part6-rfc3463.jpg")

# =====================================================================
# PART 7 — THE FLAW
# =====================================================================
img, d = new()
y_body = draw_header(d, "CVE-2026-43964: THE OVER-READ",
                     "Buffer over-read + process crash via an enhanced status code with no text after the third number · Part 7 of 10",
                     y=28, title_size=34, title_color=RED, sub_size=13)
panel(d, 60, y_body + 10, 520, 250, PANEL2, outline=AMBER)
center_text(d, 320, y_body + 30, "THE DISCLOSURE", 18, AMBER)
d.text((90, y_body + 66), "Affected: before 3.8.16 / 3.9.10 / 3.10.9", font=F(14, True), fill=WHITE)
d.text((90, y_body + 94), "Remote · pre-auth · no TLS", font=F(15, True), fill=RED)
d.text((90, y_body + 128), "Effect: process crash (DoS)", font=F(15, False, mono=True), fill=GREEN)
d.text((90, y_body + 158), "NOT: code execution", font=F(13, False), fill=GREY)
d.text((90, y_body + 182), "NOT: memory corruption beyond over-read", font=F(13, False), fill=GREY)
d.text((90, y_body + 206), "NOT: data disclosure (as far as published)", font=F(13, False), fill=GREY)
d.text((90, y_body + 234), "Over-read = no write primitive", font=F(13, True), fill=AMBER)
panel(d, 620, y_body + 10, 520, 250, PANEL2, outline=RED)
center_text(d, 880, y_body + 30, "THE MECHANISM", 18, RED)
d.text((650, y_body + 64), "5 . 1 . 1 [end of buffer]", font=F(18, True, mono=True), fill=WHITE)
d.line([(650, y_body + 92), (1080, y_body + 92)], fill=RED, width=3)
d.text((650, y_body + 104), "scan for the separator…", font=F(13, False, mono=True), fill=GREY)
d.line([(700, y_body + 132), (1100, y_body + 132)], fill=RED, width=3, )
d.rectangle([880, y_body + 122, 940, y_body + 142], fill=RED)
d.text((650, y_body + 158), "past the end → SIGSEGV", font=F(18, True), fill=RED)
d.text((650, y_body + 194), "One missing comparison against", font=F(14, False), fill=WHITE)
d.text((650, y_body + 218), "the end-of-string pointer", font=F(14, True), fill=AMBER)
chain = [
    ("1", "CONNECT", "25/tcp · anyone", CYAN),
    ("2", "SPEAK", "bare enhanced code", RED),
    ("3", "CRASH", "over-read → SIGSEGV", RED),
    ("4", "RESPAWN", "master replaces child", GREEN),
    ("5", "REPEAT", "churn, not outage", AMBER),
]
for i, (n, title, desc, col) in enumerate(chain):
    x = 60 + i * 213
    y = y_body + 280
    panel(d, x, y, 197, 105, PANEL2, outline=col)
    center_text(d, x + 98, y + 14, n, 18, col)
    center_text(d, x + 98, y + 40, title, 14, WHITE)
    for j, ln in enumerate(wrap(d, desc, F(11, False), 180)):
        center_text(d, x + 98, y + 62 + j * 15, ln, 11, GREY, False)
panel(d, 60, y_body + 400, 1080, 70, PANEL)
center_text(d, 600, y_body + 424, "Impact 5.55 · rank 19 of 26 · C=2 · uncovered 1.85 — SEC (DoS) · the architecture contains the crash", 15, AMBER)
d.text((60, 615), "The one material unknown: which service parses it — per-connection child or shared service. Assume shared until fixed.",
       font=F(18, False), fill=DARKGREY)
save(img, "part7-overread.jpg")

# =====================================================================
# PART 8 — VERSION TABLE
# =====================================================================
img, d = new()
y_body = draw_header(d, "ALL PRIOR RELEASED VERSIONS",
                     "Three branches, one fix, released simultaneously · Part 8 of 10",
                     y=28, title_size=40, title_color=RED)
table = [
    ("Postfix 3.8", "before 3.8.16", "FIXED: 3.8.16", GREEN),
    ("Postfix 3.9", "before 3.9.10", "FIXED: 3.9.10", GREEN),
    ("Postfix 3.10", "before 3.10.9", "FIXED: 3.10.9", GREEN),
]
for i, (a, b, c, col) in enumerate(table):
    y = y_body + 10 + i * 58
    panel(d, 60, y, 300, 46, PANEL2)
    d.text((80, y + 12), a, font=F(16, True, mono=True), fill=WHITE)
    panel(d, 380, y, 400, 46, PANEL2)
    d.text((400, y + 12), b, font=F(14, False), fill=GREY)
    panel(d, 800, y, 340, 46, PANEL2, outline=col)
    d.text((820, y + 12), c, font=F(16, True), fill=col)
panel(d, 60, y_body + 190, 1080, 150, PANEL, outline=GREEN)
center_text(d, 600, y_body + 210, "THE FIX IS ONE BOUNDS CHECK — SHIPPED EVERYWHERE AT ONCE", 17, GREEN)
d.text((90, y_body + 242), "Trivial patch, no operational risk: no new defaults, no migration, no compatibility cliff. One comparison against", font=F(15, False), fill=WHITE)
d.text((90, y_body + 268), "the end-of-string pointer. Shipping across 3.8/3.9/3.10 simultaneously is the only correct response.", font=F(15, False), fill=GREY)
d.text((90, y_body + 300), "No 'vulnerable if' — no feature gate, no configuration caveat. The parser is in the default SMTP edge.", font=F(15, True), fill=RED)
panel(d, 60, y_body + 360, 1080, 110, PANEL)
d.text((90, y_body + 382), "THE DISTRO PATH", font=F(18, True), fill=BLUE)
d.text((90, y_body + 412), "Red Hat and Debian security teams carry MTA fixes promptly — check your distro, install the fixed package, done.", font=F(15, False), fill=WHITE)
d.text((90, y_body + 440), "The cheapest remediation in the entire corpus: no patched-build theatre, no compile, no custom anything.", font=F(15, True), fill=GREEN)
d.text((60, 615), "The fixed column exists on every branch — the version story ends the moment you upgrade", font=F(18, False), fill=DARKGREY)
save(img, "part8-versions.jpg")

# =====================================================================
# PART 9 — CHAIN & BLAST RADIUS
# =====================================================================
img, d = new()
y_body = draw_header(d, "FROM HELLO TO CRASH",
                     "Five steps, no credentials, no TLS — and the containment that keeps it from being an outage · Part 9 of 10",
                     y=28, title_size=40, title_color=AMBER)
steps = [
    ("CONNECT", "25/tcp · no creds · no TLS", CYAN),
    ("SPEAK", "DSN param / bare code", RED),
    ("CRASH", "over-read → SIGSEGV", RED),
    ("RESPAWN", "master replaces the child", GREEN),
    ("REPEAT", "each round: a fork + a log line", AMBER),
]
for i, (t, desc, col) in enumerate(steps):
    x = 60 + i * 216
    panel(d, x, y_body + 10, 200, 120, PANEL2, outline=col)
    center_text(d, x + 100, y_body + 30, t, 17, col)
    for j, ln in enumerate(wrap(d, desc, F(12, False), 180)):
        center_text(d, x + 100, y_body + 62 + j * 18, ln, 12, GREY, False)
    if i < 4:
        arrow(d, x + 202, y_body + 70, x + 214, y_body + 70, GREY, 3, 8)
radius = [
    ("PER-CONNECTION", "negligible: one child, one fork, one log line", GREEN),
    ("SUSTAINED ATTACK", "process churn · log volume · spool pressure — resource exhaustion, not outage", AMBER),
    ("SHARED SERVICE", "qmgr / cleanup / trivial-rewrite / postscreen crash → whole queue degrades", RED),
    ("DOWNSTREAM", "mail delay or loss when the queue backs up — retries stretch for days", RED),
]
for i, (t, desc, col) in enumerate(radius):
    bx = 60 + i * 276
    by = y_body + 150
    panel(d, bx, by, 250, 140, PANEL2, outline=col)
    d.text((bx + 18, by + 14), t, font=F(14, True), fill=col)
    for j, ln in enumerate(wrap(d, desc, F(12, False), 215)):
        d.text((bx + 18, by + 44 + j * 17), ln, font=F(12, False), fill=GREY)
det = [
    ("CRASH LOGS", "repeated SIGSEGV from one service = the signature", GREEN),
    ("PROCESS CHURN", "fork spike with no mail volume — the respawn loop", GREEN),
    ("IPS SIGNATURE", "SMTP-aware IPS matches the narrow malformed shape (C=2)", GREEN),
]
for i, (t, desc, col) in enumerate(det):
    bx = 60 + i * 370
    by = y_body + 310
    panel(d, bx, by, 340, 110, PANEL2, outline=col)
    d.text((bx + 20, by + 14), t, font=F(14, True), fill=col)
    for j, ln in enumerate(wrap(d, desc, F(13, False), 300)):
        d.text((bx + 20, by + 44 + j * 20), ln, font=F(13, False), fill=GREY)
panel(d, 60, y_body + 440, 1080, 40, PANEL)
center_text(d, 600, y_body + 458, "The trigger is 'just another connection' — nothing announces itself until the crash logs show the pattern", 13, WHITE)
d.text((60, 615), "Annoyance and outage are one sentence apart — and the advisory never wrote that sentence", font=F(18, False), fill=DARKGREY)
save(img, "part9-chain.jpg")

# =====================================================================
# PART 10 — THE WAY OUT
# =====================================================================
img, d = new()
y_body = draw_header(d, "THE WAY OUT",
                     "Upgrade — and everything else is theatre · Part 10 of 10",
                     y=28, title_size=40, title_color=GREEN)
ladder = [
    ("UPGRADE", "3.8.16 / 3.9.10 / 3.10.9 — one line, released, no operational risk", GREEN),
    ("DISTRO BACKPORT", "Red Hat / Debian carry MTA fixes promptly — install when it lands", GREEN),
    ("EMAIL GATEWAY", "effective inbound-only; a second parser; does not patch the MTA", AMBER),
    ("DISABLE DSN FEATURES", "smtpd_discard_ehlo_keywords — reduces exposure if you cannot upgrade", AMBER),
    ("DETECTION POSTURE", "crash-log, churn and spool alerting while the window is open", BLUE),
]
for i, (title, desc, col) in enumerate(ladder):
    y = y_body + 10 + i * 58
    panel(d, 60, y, 330, 48, PANEL2, outline=col)
    d.text((80, y + 14), title, font=F(15, True), fill=col)
    for j, ln in enumerate(wrap(d, desc, F(13, False), 700)):
        d.text((410, y + 4 + j * 20), ln, font=F(13, False), fill=WHITE)
panel(d, 60, y_body + 310, 1080, 100, PANEL, outline=RED)
d.text((90, y_body + 332), "THE GATEWAY'S BLIND SPOT", font=F(17, True), fill=RED)
d.text((90, y_body + 362), "It only covers inbound from the internet — outbound, internal relay and authenticated submission bypass it entirely.", font=F(14, False), fill=WHITE)
d.text((90, y_body + 388), "You have moved the attack surface, not removed it. The finding stays open in every scan.", font=F(14, False), fill=GREY)
panel(d, 60, y_body + 430, 1080, 50, PANEL, outline=GREEN)
center_text(d, 600, y_body + 452, "RESIDUAL RISK: near zero once upgraded — the corpus's cheapest, cleanest close", 15, GREEN)
d.text((60, 615), "'The vendor fix is the answer, and everything else is theatre' — the clearest example in the corpus", font=F(18, False), fill=DARKGREY)
save(img, "part10-wayout.jpg")

print("Generated:", len(os.listdir(DIR)), "images in", DIR)