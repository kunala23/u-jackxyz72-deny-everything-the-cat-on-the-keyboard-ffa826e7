#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Pure-stdlib 1024x1024 PNG. A huge orange cat sits on a keyboard,
one paw planted on the keys, the other raised in denial, while the
monitor behind it glows with the gibberish it just sent.
"""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i:i+3] = bytes(c)
        elif a > 0:
            buf[i]   = int(buf[i]   * (1-a) + c[0] * a)
            buf[i+1] = int(buf[i+1] * (1-a) + c[1] * a)
            buf[i+2] = int(buf[i+2] * (1-a) + c[2] * a)

def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v

def ellipse(cx, cy, rx, ry, c, a=1.0):
    x0, x1 = int(cx-rx-2), int(cx+rx+2)
    y0, y1 = int(cy-ry-2), int(cy+ry+2)
    for y in range(max(0, y0), min(H, y1+1)):
        dy = (y - cy) / ry
        for x in range(max(0, x0), min(W, x1+1)):
            dx = (x - cx) / rx
            d = math.sqrt(dx*dx + dy*dy)
            # approx distance in px for AA
            cov = clamp((1.0 - d) * min(rx, ry) + 0.5)
            if cov > 0:
                px(x, y, c, a * cov)

def ring(cx, cy, rx, ry, thick, c, a=1.0, a0=None, a1=None):
    x0, x1 = int(cx-rx-thick-2), int(cx+rx+thick+2)
    y0, y1 = int(cy-ry-thick-2), int(cy+ry+thick+2)
    for y in range(max(0, y0), min(H, y1+1)):
        for x in range(max(0, x0), min(W, x1+1)):
            dx, dy = (x-cx)/rx, (y-cy)/ry
            d = math.sqrt(dx*dx + dy*dy)
            dist = abs(d - 1.0) * min(rx, ry)
            cov = clamp(thick/2 - dist + 0.5)
            if cov <= 0:
                continue
            if a0 is not None:
                ang = math.degrees(math.atan2(y-cy, x-cx))
                lo, hi = a0, a1
                ok = (lo <= ang <= hi) if lo <= hi else (ang >= lo or ang <= hi)
                if not ok:
                    continue
            px(x, y, c, a * cov)

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    cx, cy = (x0+x1)/2, (y0+y1)/2
    hx, hy = (x1-x0)/2 - r, (y1-y0)/2 - r
    for y in range(max(0, int(y0)-2), min(H, int(y1)+3)):
        qy = abs(y-cy) - hy
        for x in range(max(0, int(x0)-2), min(W, int(x1)+3)):
            qx = abs(x-cx) - hx
            ox, oy = max(qx, 0), max(qy, 0)
            d = math.sqrt(ox*ox + oy*oy) + min(max(qx, qy), 0) - r
            cov = clamp(0.5 - d)
            if cov > 0:
                px(x, y, c, a * cov)

def capsule(x0, y0, x1, y1, r, c, a=1.0):
    vx, vy = x1-x0, y1-y0
    L2 = vx*vx + vy*vy or 1
    for y in range(max(0, int(min(y0, y1)-r-2)), min(H, int(max(y0, y1)+r+3))):
        for x in range(max(0, int(min(x0, x1)-r-2)), min(W, int(max(x0, x1)+r+3))):
            t = clamp(((x-x0)*vx + (y-y0)*vy) / L2)
            dx, dy = x-(x0+t*vx), y-(y0+t*vy)
            cov = clamp(r - math.sqrt(dx*dx+dy*dy) + 0.5)
            if cov > 0:
                px(x, y, c, a * cov)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys))+1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y-y0) * (x1-x0) / (y1-y0))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i+1])+1)):
                px(x, y, c, a)

def outline_poly(pts, r, c, a=1.0):
    n = len(pts)
    for i in range(n):
        capsule(*pts[i], *pts[(i+1) % n], r, c, a)

# ---- tiny 5x7 font -------------------------------------------------
def _g(*rows):
    assert len(rows) == 7 and all(len(r) == 5 for r in rows), rows
    return "".join(rows)
F = {
 'A':_g(".###.","#...#","#...#","#####","#...#","#...#","#...#"),
 'B':_g("####.","#...#","#...#","####.","#...#","#...#","####."),
 'C':_g(".####","#....","#....","#....","#....","#....",".####"),
 'D':_g("####.","#...#","#...#","#...#","#...#","#...#","####."),
 'E':_g("#####","#....","#....","####.","#....","#....","#####"),
 'F':_g("#####","#....","#....","####.","#....","#....","#...."),
 'G':_g(".####","#....","#....","#.###","#...#","#...#",".###."),
 'H':_g("#...#","#...#","#...#","#####","#...#","#...#","#...#"),
 'I':_g("#####","..#..","..#..","..#..","..#..","..#..","#####"),
 'J':_g("..###","...#.","...#.","...#.","...#.","#..#.",".##.."),
 'K':_g("#...#","#..#.","#.#..","##...","#.#..","#..#.","#...#"),
 'L':_g("#....","#....","#....","#....","#....","#....","#####"),
 'M':_g("#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"),
 'N':_g("#...#","##..#","#.#.#","#..##","#...#","#...#","#...#"),
 'O':_g(".###.","#...#","#...#","#...#","#...#","#...#",".###."),
 'P':_g("####.","#...#","#...#","####.","#....","#....","#...."),
 'Q':_g(".###.","#...#","#...#","#...#","#.#.#","#..#.",".##.#"),
 'R':_g("####.","#...#","#...#","####.","#.#..","#..#.","#...#"),
 'S':_g(".####","#....","#....",".###.","....#","....#","####."),
 'T':_g("#####","..#..","..#..","..#..","..#..","..#..","..#.."),
 'U':_g("#...#","#...#","#...#","#...#","#...#","#...#",".###."),
 'V':_g("#...#","#...#","#...#","#...#","#...#",".#.#.","..#.."),
 'W':_g("#...#","#...#","#...#","#.#.#","#.#.#","##.##","#...#"),
 'X':_g("#...#",".#.#.","..#..","..#..","..#..",".#.#.","#...#"),
 'Y':_g("#...#","#...#",".#.#.","..#..","..#..","..#..","..#.."),
 'Z':_g("#####","....#","...#.","..#..",".#...","#....","#####"),
 '!':_g("..#..","..#..","..#..","..#..","..#..",".....","..#.."),
 ':':_g(".....",".##..",".##..",".....",".##..",".##..","....."),
 '?':_g(".###.","#...#","....#","...#.","..#..",".....","..#.."),
 '.':_g(".....",".....",".....",".....",".....",".##..",".##.."),
 '-':_g(".....",".....",".....","#####",".....",".....","....."),
 ';':_g(".....",".##..",".##..",".....",".##..",".##..",".#..."),
 "'":_g("..#..","..#..",".#...",".....",".....",".....","....."),
 ',':_g(".....",".....",".....",".....",".##..",".##..",".#..."),
 ' ':_g(".....",".....",".....",".....",".....",".....","....."),
}
def text(x, y, s, scale, c, a=1.0):
    cx = x
    for ch in s.upper():
        g = (F.get(ch, F[' ']) + '.' * 35)[:35]
        for row in range(7):
            for col in range(5):
                if g[row*5+col] == '#':
                    rrect(cx+col*scale, y+row*scale,
                          cx+(col+1)*scale, y+(row+1)*scale,
                          1, c, a)
        cx += 6*scale
    return cx

def text_w(s, scale):
    return len(s)*6*scale - scale

# ---- palette -------------------------------------------------------
INK   = (38, 28, 46)
WALL1 = (24, 58, 74); WALL2 = (13, 32, 48)
SCREEN= (168, 240, 205); SCREEN2 = (110, 215, 180)
TERM  = (18, 84, 66)
ORANGE= (247, 145, 44); ORANGE_D = (214, 102, 26); CREAM = (255, 231, 196)
PINK  = (255, 138, 158); RED = (224, 49, 49); YEL = (255, 205, 55)
KEY   = (245, 242, 235); KEY_D = (205, 200, 190); KB = (52, 48, 74)

# ---- background wall + glow ---------------------------------------
for y in range(H):
    t = y / H
    c = tuple(int(WALL1[i]*(1-t) + WALL2[i]*t) for i in range(3))
    row = bytes(c) * W
    buf[y*W*3:(y+1)*W*3] = row
ellipse(512, 300, 520, 340, (90, 200, 170), 0.20)
ellipse(512, 300, 380, 250, (140, 240, 200), 0.16)

# ---- monitor -------------------------------------------------------
rrect(56, 36, 968, 452, 34, INK)
rrect(56, 36, 968, 452, 34, (0, 0, 0), 0.0)
rrect(82, 62, 942, 426, 22, SCREEN)
# screen gradient bands
for i in range(9):
    rrect(82, 62+i*42, 942, 104+i*42, 6, SCREEN2, 0.10 + i*0.012)
# window bar
rrect(82, 62, 942, 118, 20, (28, 110, 88))
rrect(82, 96, 942, 118, 4, (28, 110, 88))
for i, c in enumerate([RED, YEL, (90, 220, 130)]):
    ellipse(122+i*44, 90, 14, 14, c)
text(330, 76, "MAIL TO: BOSS", 4, (235, 255, 245))
# gibberish, big and glowing (drawn twice: halo + core)
lines = [("ASDFGHJKL;';'", 130), ("QWERTYUIOP!!!", 196), ("ZZZZXCVBNM??", 262)]
for s, y in lines:
    x = 512 - text_w(s, 8)//2
    text(x+3, y+3, s, 8, (255, 255, 255), 0.55)
    text(x, y, s, 8, TERM)
text(640, 348, "LKJHGFDSA", 5, TERM, 0.75)
# SENT stamp, lower-left of screen where nothing covers it
rrect(88, 334, 264, 408, 12, (255, 240, 240), 0.92)
ring(176, 371, 84, 35, 7, RED)
text(176-text_w("SENT!", 5)//2, 353, "SENT!", 5, RED)

# ---- desk ----------------------------------------------------------
poly([(0, 760), (1024, 760), (1024, 1024), (0, 1024)], (92, 58, 44))
poly([(0, 760), (1024, 760), (1024, 792), (0, 792)], (122, 80, 56))

# ---- keyboard (foreground, perspective trapezoid) ------------------
kb = [(70, 742), (954, 742), (1000, 1006), (24, 1006)]
poly([(x, y+14) for x, y in kb], (20, 16, 32), 0.45)
poly(kb, KB)
outline_poly(kb, 6, INK)
letters = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,.?", ]
for row in range(3):
    y0 = 762 + row*62
    inset = 96 - row*10
    kw = (1024 - 2*inset) / 10
    for col in range(10):
        x0 = inset + col*kw + 5
        pressed = (row == 1 and col in (1, 2, 3))  # under planted paw
        c = YEL if pressed else KEY
        rrect(x0, y0 + (6 if pressed else 0), x0+kw-10, y0+48, 10, KEY_D)
        rrect(x0, y0 - (0 if pressed else 5), x0+kw-10, y0+43, 10, c)
        ch = letters[row][col]
        if ch in F:
            text(int(x0+kw/2-13), int(y0+8), ch, 4, (90, 84, 110))
# spacebar (tail presses it)
rrect(300, 952, 724, 994, 14, KEY_D)
rrect(300, 946, 724, 988, 14, YEL)
text(512-text_w("SPACE", 4)//2, 955, "SPACE", 4, (120, 84, 20))

# ---- cat tail curling onto the spacebar ----------------------------
for t in range(41):
    u = t/40
    x = 700 + 190*math.sin(u*2.4)
    y = 800 + 150*u - 40*math.sin(u*math.pi)
    ellipse(x, y, 34, 30, ORANGE)
for t in range(6):
    u = 0.55 + t*0.08
    x = 700 + 190*math.sin(u*2.4); y = 800 + 150*u - 40*math.sin(u*math.pi)
    ellipse(x, y, 30, 13, ORANGE_D, 0.8)
ellipse(872, 956, 44, 30, ORANGE)          # tail tip on spacebar end
ellipse(872, 956, 44, 14, CREAM, 0.85)

# ---- cat body sitting on keyboard ----------------------------------
ellipse(512, 716, 238, 168, INK)           # outline halo
ellipse(512, 710, 228, 160, ORANGE)
ellipse(512, 752, 138, 112, CREAM)         # belly
for dx in (-170, -120, 120, 170):          # body stripes
    capsule(512+dx, 620, 512+dx*1.08, 700, 13, ORANGE_D, 0.85)
# haunches
ellipse(318, 806, 96, 74, INK); ellipse(318, 800, 88, 68, ORANGE)
ellipse(706, 806, 96, 74, INK); ellipse(706, 800, 88, 68, ORANGE)

# ---- planted paw (left, on the keys) -------------------------------
capsule(392, 700, 322, 824, 52, INK)
capsule(392, 700, 322, 824, 44, ORANGE)
ellipse(306, 842, 82, 56, INK)
ellipse(306, 836, 76, 51, ORANGE)
for i, dx in enumerate((-48, -16, 16, 48)):   # toes splayed on keys
    ellipse(306+dx, 872, 20, 24, INK)
    ellipse(306+dx, 868, 17, 21, CREAM)
# a keycap popping off from the crime scene
poly([(196, 760), (252, 736), (272, 782), (216, 806)], KEY)
outline_poly([(196, 760), (252, 736), (272, 782), (216, 806)], 5, INK)
text(218, 756, "A", 5, RED)
capsule(180, 730, 150, 700, 5, YEL)        # motion ticks
capsule(262, 712, 268, 678, 5, YEL)

# ---- raised denying paw (right, palm to viewer) --------------------
capsule(640, 680, 764, 586, 54, INK)
capsule(640, 680, 764, 586, 46, ORANGE)
ellipse(796, 548, 86, 96, INK)
ellipse(796, 542, 79, 89, ORANGE)
ellipse(796, 566, 42, 36, PINK)            # main pad
for dx, dy in ((-52, -52), (-18, -72), (20, -72), (54, -50)):
    ellipse(796+dx, 542+dy, 19, 24, PINK)  # toe beans
# denial motion arcs
ring(796, 542, 128, 140, 9, YEL, 0.95, -150, -55)
ring(796, 542, 128, 140, 9, YEL, 0.95, -35, 45)

# ---- head ----------------------------------------------------------
# ears
for sgn in (-1, 1):
    ex = 512 + sgn*168
    ear = [(ex-88, 420), (ex+sgn*30, 238), (ex+96, 408)]
    poly(ear, INK)
    ear2 = [(ex-70, 412), (ex+sgn*26, 268), (ex+78, 400)]
    poly(ear2, ORANGE)
    ear3 = [(ex-38, 398), (ex+sgn*20, 306), (ex+46, 390)]
    poly(ear3, PINK)
ellipse(512, 478, 252, 214, INK)
ellipse(512, 470, 243, 206, ORANGE)
ellipse(512, 566, 150, 104, CREAM)         # muzzle/chin
for dx in (-86, -30, 30, 86):              # forehead stripes
    capsule(512+dx, 292, 512+dx, 348, 12, ORANGE_D, 0.9)
for sgn in (-1, 1):                        # cheek stripes
    capsule(512+sgn*206, 500, 512+sgn*150, 516, 11, ORANGE_D, 0.85)
    capsule(512+sgn*200, 552, 512+sgn*148, 556, 11, ORANGE_D, 0.85)

# tilted halo: totally innocent
ring(512, 238, 104, 30, 15, YEL)
ring(512, 238, 104, 30, 6, (255, 236, 160))

# wide innocent eyes, pupils slid sideways toward the screen edge
for sgn in (-1, 1):
    ex = 512 + sgn*104
    ellipse(ex, 462, 66, 76, INK)
    ellipse(ex, 458, 60, 70, (255, 255, 255))
    ellipse(ex-30, 440, 26, 32, INK)       # pupil looking away (left)
    ellipse(ex-40, 426, 9, 11, (255, 255, 255))
    # raised worried brows: short, high, inner ends lifted (innocent)
    capsule(ex-sgn*46, 362, ex, 344, 10, INK)
    capsule(ex, 344, ex+sgn*44, 356, 10, INK)
# nose + tiny denying "o" mouth
poly([(488, 540), (536, 540), (512, 568)], PINK)
outline_poly([(488, 540), (536, 540), (512, 568)], 4, INK)
ellipse(512, 606, 24, 28, INK)
ellipse(512, 606, 17, 21, (120, 44, 54))
ellipse(512, 618, 10, 8, PINK)
# whiskers
for sgn in (-1, 1):
    for dy, tilt in ((-16, -22), (6, 0), (28, 22)):
        capsule(512+sgn*92, 556+dy, 512+sgn*238, 556+dy+tilt, 5, (255, 250, 240), 0.95)
# blush + sweat drops (caught!)
ellipse(352, 548, 40, 22, PINK, 0.55)
ellipse(672, 548, 40, 22, PINK, 0.55)
for x, y, s in ((826, 322, 0.85), (700, 300, 0.62)):
    poly([(x, y-44*s), (x-24*s, y+16*s), (x+24*s, y+16*s)], (110, 205, 255))
    ellipse(x, y+14*s, 24*s, 22*s, (110, 205, 255))
    ellipse(x-8*s, y+6*s, 7*s, 10*s, (225, 248, 255))

# ---- speech bubble: the denial -------------------------------------
poly([(196, 462), (286, 512), (210, 516)], INK)
poly([(198, 464), (272, 506), (212, 508)], (255, 255, 255))
rrect(24, 416, 252, 540, 42, INK)
rrect(32, 424, 244, 532, 36, (255, 255, 255))
text(138-text_w("NOT", 6)//2, 434, "NOT", 6, INK)
text(138-text_w("ME!", 6)//2, 484, "ME!", 6, RED)

# vignette corners
for cx, cy in ((0, 0), (W, 0), (0, H), (W, H)):
    ellipse(cx, cy, 300, 300, (0, 0, 0), 0.16)

def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y*W*3:(y+1)*W*3]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

if __name__ == "__main__":
    try:
        n = write_png("/output/entry.png")
        print(f"wrote /output/entry.png {n} bytes {W}x{H}")
    except OSError:
        n = write_png("output/entry.png")
        print(f"wrote output/entry.png {n} bytes {W}x{H}")
