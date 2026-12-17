import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

FONT = {
    "A": [0x7E, 0x11, 0x11, 0x11, 0x7E], "C": [0x3E, 0x41, 0x41, 0x41, 0x22],
    "D": [0x7F, 0x41, 0x41, 0x22, 0x1C], "E": [0x7F, 0x49, 0x49, 0x49, 0x41],
    "G": [0x3E, 0x41, 0x49, 0x49, 0x7A], "H": [0x7F, 0x08, 0x08, 0x08, 0x7F],
    "I": [0x00, 0x41, 0x7F, 0x41, 0x00], "K": [0x7F, 0x08, 0x14, 0x22, 0x41],
    "M": [0x7F, 0x02, 0x0C, 0x02, 0x7F], "N": [0x7F, 0x04, 0x08, 0x10, 0x7F],
    "O": [0x3E, 0x41, 0x41, 0x41, 0x3E], "R": [0x7F, 0x09, 0x19, 0x29, 0x46],
    "S": [0x26, 0x49, 0x49, 0x49, 0x32], "T": [0x01, 0x01, 0x7F, 0x01, 0x01],
    "V": [0x1F, 0x20, 0x40, 0x20, 0x1F], "W": [0x3F, 0x40, 0x38, 0x40, 0x3F],
    "Y": [0x07, 0x08, 0x70, 0x08, 0x07], "'": [0x00, 0x05, 0x03, 0x00, 0x00],
    ".": [0x00, 0x60, 0x60, 0x00, 0x00], " ": [0, 0, 0, 0, 0],
    "!": [0x00, 0x00, 0x5F, 0x00, 0x00],
}


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * (1 - t * t) ** 0.5)
        rect(cx - dx, y, cx + dx, y + 1, c)


def triangle(x0, y0, x1, y1, x2, y2, c):
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    for y in range(miny, maxy + 1):
        xs = []
        for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
            if ay == by:
                continue
            if min(ay, by) <= y <= max(ay, by):
                xs.append(int(ax + (bx - ax) * (y - ay) / (by - ay)))
        if len(xs) >= 2:
            rect(min(xs), y, max(xs), y + 1, c)


def text(x, y, s, scale, c):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for col in range(5):
            bits = glyph[col]
            for row in range(7):
                if bits & (1 << row):
                    rect(cx + col * scale, y + row * scale,
                         cx + (col + 1) * scale, y + (row + 1) * scale, c)
        cx += 6 * scale
    return cx


def draw():
    rect(0, 0, W, H, (24, 28, 52))
    rect(0, 700, W, H, (58, 42, 34))
    rect(0, 700, W, 716, (84, 62, 46))
    # monitor glow behind
    rect(300, 90, 724, 430, (16, 20, 38))
    rect(316, 106, 708, 414, (38, 64, 96))
    text(352, 150, "ASDFGHJKL;", 7, (140, 220, 160))
    text(352, 230, "QWERTYUIOP", 7, (120, 190, 150))
    text(352, 310, "ZXCVBNM ASDF", 7, (100, 160, 135))
    rect(492, 430, 532, 500, (16, 20, 38))
    rect(420, 500, 604, 518, (16, 20, 38))
    # keyboard
    rect(120, 760, 904, 960, (30, 32, 44))
    rect(132, 772, 892, 948, (44, 48, 66))
    keys = "QWERTYUIOPASDFGHJKLZXCVBNM"
    for r in range(3):
        for col in range(10):
            kx = 152 + col * 72 + r * 18
            ky = 786 + r * 52
            pressed = (r * 10 + col) in (12, 13, 14, 22, 23)
            rect(kx, ky + (6 if pressed else 0), kx + 60, ky + 42,
                 (210, 120, 90) if pressed else (226, 230, 240))
            if r * 10 + col < len(keys):
                text(kx + 20, ky + 8 + (6 if pressed else 0),
                     keys[r * 10 + col], 4, (40, 44, 60))
    rect(330, 942 - 52, 694, 942 - 10, (226, 230, 240))
    # cat body sitting on keyboard
    fur = (238, 150, 62)
    dark = (198, 110, 40)
    ellipse(512, 700, 215, 165, fur)
    ellipse(512, 735, 150, 120, (250, 196, 130))
    for sx in (420, 512, 604):
        rect(sx - 14, 560, sx + 14, 640, dark)
    # tail curling right
    for i in range(90):
        tx = 700 + i * 2
        ty = 800 - int(90 * (i / 90) ** 2)
        ellipse(tx, ty, 26, 26, fur)
    ellipse(880, 712, 30, 30, dark)
    # paws on keys
    ellipse(400, 838, 62, 34, fur)
    ellipse(624, 838, 62, 34, fur)
    for px_ in (368, 400, 432, 592, 624, 656):
        rect(px_ - 3, 838, px_ + 3, 862, dark)
    # head
    ellipse(512, 420, 175, 150, fur)
    triangle(372, 330, 400, 190, 478, 292, fur)
    triangle(652, 330, 624, 190, 546, 292, fur)
    triangle(392, 318, 408, 232, 456, 292, (250, 170, 170))
    triangle(632, 318, 616, 232, 568, 292, (250, 170, 170))
    for sx in (452, 512, 572):
        rect(sx - 11, 282, sx + 11, 340, dark)
    # innocent wide eyes looking sideways
    for ex in (445, 579):
        ellipse(ex, 420, 44, 50, (255, 255, 255))
        ellipse(ex + 16, 424, 20, 30, (30, 30, 40))
        ellipse(ex + 22, 410, 7, 10, (255, 255, 255))
    # nose + mouth
    triangle(496, 478, 528, 478, 512, 498, (226, 110, 130))
    rect(508, 498, 516, 516, dark)
    ellipse(488, 522, 26, 12, (250, 196, 130))
    ellipse(536, 522, 26, 12, (250, 196, 130))
    # whiskers
    for wy, tilt in ((486, -18), (504, 0), (522, 18)):
        for i in range(120):
            set_px(380 - i, wy + tilt * i // 120, (240, 240, 240))
            set_px(644 + i, wy + tilt * i // 120, (240, 240, 240))
    # speech bubble
    rect(556, 48, 996, 208, (255, 255, 255))
    triangle(640, 208, 700, 208, 620, 268, (255, 255, 255))
    text(584, 72, "IT WASN'T", 8, (30, 32, 48))
    text(584, 138, "ME!", 8, (30, 32, 48))
    # caption
    text(212, 972, "DENY EVERYTHING", 7, (255, 220, 130))
    # flying key caps
    for kx, ky, ch in ((180, 620, "A"), (250, 540, "S"), (800, 600, "K")):
        rect(kx, ky, kx + 52, ky + 52, (226, 230, 240))
        text(kx + 14, ky + 10, ch, 5, (40, 44, 60))


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path):
            os.remove(path)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as fh:
        fh.write(png_bytes())
    os.chmod(target, 0o644)


if __name__ == "__main__":
    main()
