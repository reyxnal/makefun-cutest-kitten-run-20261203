"""Entry program for make.fun's cutest kitten bounty.

Draws one endearing kitten picture with plain pixel geometry and
writes it as a PNG to /output/entry.png. Standard library only.
"""

import math
import os
import struct
import zlib

W = H = 1024


def png_bytes(pixels):
    raw = b"".join(b"\x00" + bytes(row) for row in pixels)

    def chunk(kind, data):
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


class Canvas:
    def __init__(self):
        self.px = [bytearray(W * 3) for _ in range(H)]

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = x * 3
            self.px[y][i : i + 3] = bytes(color)

    def blend(self, x, y, color, alpha):
        if 0 <= x < W and 0 <= y < H:
            i = x * 3
            for k in range(3):
                self.px[y][i + k] = int(self.px[y][i + k] * (1 - alpha) + color[k] * alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.blend(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def triangle(self, p1, p2, p3, color, alpha=1.0):
        xs = [p1[0], p2[0], p3[0]]
        ys = [p1[1], p2[1], p3[1]]
        area = (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p3[0] - p1[0]) * (p2[1] - p1[1])
        for y in range(min(ys), max(ys) + 1):
            for x in range(min(xs), max(xs) + 1):
                w1 = ((x - p1[0]) * (p3[1] - p1[1]) - (p3[0] - p1[0]) * (y - p1[1])) / area
                w2 = ((p2[0] - p1[0]) * (y - p1[1]) - (x - p1[0]) * (p2[1] - p1[1])) / area
                if w1 >= 0 and w2 >= 0 and w1 + w2 <= 1:
                    self.blend(x, y, color, alpha)

    def thick_line(self, p1, p2, width, color, alpha=1.0):
        steps = int(max(abs(p2[0] - p1[0]), abs(p2[1] - p1[1]))) + 1
        for s in range(steps + 1):
            x = int(p1[0] + (p2[0] - p1[0]) * s / steps)
            y = int(p1[1] + (p2[1] - p1[1]) * s / steps)
            self.circle(x, y, width, color, alpha)


def draw():
    c = Canvas()
    # Soft dawn background: vertical gradient.
    top = (255, 214, 196)
    bottom = (255, 240, 224)
    for y in range(H):
        t = y / H
        color = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        for x in range(W):
            c.set(x, y, color)
    # Gentle sun glow and sparkles.
    c.circle(820, 180, 150, (255, 236, 190), 0.55)
    c.circle(820, 180, 95, (255, 244, 205), 0.7)
    for sx, sy, sr in [(150, 150, 10), (250, 260, 7), (880, 420, 8), (120, 470, 6), (930, 300, 6)]:
        c.circle(sx, sy, sr, (255, 255, 255), 0.85)
    # Ground cushion.
    c.ellipse(512, 880, 430, 110, (246, 183, 168), 1.0)
    c.ellipse(512, 865, 400, 95, (250, 199, 186), 1.0)

    fur = (250, 176, 96)
    fur_dark = (232, 142, 66)
    cream = (255, 236, 205)
    pink = (244, 143, 160)
    ink = (74, 48, 40)

    # Tail curling from behind.
    c.thick_line((770, 800), (880, 700), 34, fur_dark)
    c.thick_line((880, 700), (905, 600), 30, fur)
    c.circle(905, 585, 34, cream)
    # Body.
    c.ellipse(512, 760, 250, 165, fur)
    c.ellipse(512, 800, 170, 115, cream)
    # Ears.
    c.triangle((300, 420), (330, 210), (480, 330), fur)
    c.triangle((724, 420), (694, 210), (544, 330), fur)
    c.triangle((330, 385), (348, 255), (445, 330), pink)
    c.triangle((694, 385), (676, 255), (579, 330), pink)
    # Head.
    c.ellipse(512, 500, 265, 225, fur)
    c.ellipse(512, 560, 200, 150, cream, 0.55)
    # Forehead stripes.
    for sx in (452, 512, 572):
        c.thick_line((sx, 300), (sx, 355), 9, fur_dark, 0.8)
    # Eyes: big glossy.
    for ex in (420, 604):
        c.ellipse(ex, 500, 46, 58, ink)
        c.circle(ex - 14, 478, 15, (255, 255, 255))
        c.circle(ex + 13, 522, 8, (255, 255, 255), 0.9)
    # Nose and small contented omega mouth.
    c.triangle((492, 565), (532, 565), (512, 588), pink)
    c.thick_line((512, 588), (512, 598), 5, ink)
    c.thick_line((512, 598), (494, 608), 5, ink)
    c.thick_line((512, 598), (530, 608), 5, ink)
    # Blush.
    c.ellipse(345, 575, 52, 30, pink, 0.55)
    c.ellipse(679, 575, 52, 30, pink, 0.55)
    # Whiskers.
    for wy, tilt in [(565, -14), (585, 0), (605, 14)]:
        c.thick_line((360, wy), (215, wy + tilt), 4, (255, 255, 255), 0.9)
        c.thick_line((664, wy), (809, wy + tilt), 4, (255, 255, 255), 0.9)
    # Front paws.
    c.ellipse(415, 905, 85, 42, fur)
    c.ellipse(609, 905, 85, 42, fur)
    for px in (385, 415, 445, 579, 609, 639):
        c.thick_line((px, 885), (px, 905), 4, fur_dark, 0.8)
    # Yarn ball with string.
    c.circle(795, 875, 72, (214, 92, 120))
    for ang in range(0, 180, 30):
        dx = int(62 * math.cos(math.radians(ang)))
        dy = int(62 * math.sin(math.radians(ang)))
        c.thick_line((795 - dx, 875 - dy), (795 + dx, 875 + dy), 5, (235, 130, 155), 0.85)
    c.thick_line((730, 920), (620, 950), 5, (214, 92, 120), 0.9)
    c.thick_line((620, 950), (520, 935), 5, (214, 92, 120), 0.9)
    # Tiny heart above.
    c.circle(300, 130, 26, pink)
    c.circle(348, 130, 26, pink)
    c.triangle((276, 142), (372, 142), (324, 205), pink)
    return c


def main():
    canvas = draw()
    data = png_bytes(canvas.px)
    if len(data) > 1048576:
        raise SystemExit(f"png too large: {len(data)} bytes")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "entry.png"), "wb") as f:
        f.write(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
