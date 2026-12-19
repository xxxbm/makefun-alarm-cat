"""World's Worst Alarm Clock: one 1024x1024 image, no text at all.

A frantic little alarm clock rings, shakes and waves its bells at a
huge orange cat that sleeps through all of it, one paw draped over
the clock. The joke is scale and effort versus total indifference.
Pure standard library rasteriser plus zlib PNG, deterministic.
"""
import math
import struct
import zlib
from pathlib import Path

S = 1024
WALL = (250, 232, 204)
BED = (120, 150, 190)
BLANKET = (90, 120, 170)
ORANGE = (238, 150, 64)
ORANGE_D = (204, 112, 38)
CREAM = (252, 240, 218)
INK = (44, 36, 28)
RED = (210, 72, 60)
FACE = (255, 252, 240)
PINK = (240, 150, 150)


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bg * (S * S))

    def block(self, x0, y0, x1, y1, c):
        row = bytes(c) * max(0, x1 - x0)
        for y in range(max(0, y0), min(S, y1)):
            i = (y * S + max(0, x0)) * 3
            self.px[i:i + len(row)] = row

    def disc(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = max(0.0, 1 - ((y - cy) / ry) ** 2) if ry else 0
            span = rx * math.sqrt(t)
            self.block(int(cx - span), y, int(cx + span) + 1, y + 1, c)

    def stroke(self, x0, y0, x1, y1, c, thick=7):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            self.disc(x0 + (x1 - x0) * s / steps,
                      y0 + (y1 - y0) * s / steps, thick, thick, c)

    def png(self):
        raw = b"".join(b"\x00" + bytes(self.px[y * S * 3:(y + 1) * S * 3])
                       for y in range(S))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6))
                + chunk(b"IEND", b""))


def draw():
    p = Canvas(WALL)
    # bed and blanket
    p.block(0, 700, S, S, BED)
    p.block(0, 760, S, S, BLANKET)
    p.disc(235, 725, 205, 78, CREAM)  # pillow
    # huge sleeping orange cat, curled
    p.disc(600, 720, 360, 215, ORANGE)
    p.disc(600, 780, 270, 150, CREAM)
    for x in (420, 540, 660, 780):  # back stripes
        p.stroke(x, 540, x - 30, 640, ORANGE_D, 16)
    # head on pillow, eyes shut
    p.disc(300, 620, 185, 165, ORANGE)
    for sx in (-1, 1):
        for i in range(80):
            p.block(300 + sx * 120 - 48 + i // 3, 490 - i,
                    300 + sx * 120 + 48 - i // 3, 491 - i, ORANGE)
        p.disc(300 + sx * 120, 500, 28, 36, PINK)
        p.stroke(300 + sx * 70 - 42, 625, 300 + sx * 70 + 42, 625, INK, 9)
    p.disc(300, 685, 17, 11, PINK)
    p.stroke(300, 696, 300, 712, INK, 6)
    # sleep bubbles rising
    for x, y, r in ((180, 380, 26), (130, 300, 36), (90, 205, 48)):
        p.disc(x, y, r, r, (190, 215, 240))
        p.disc(x - r // 3, y - r // 3, r // 4, r // 4, (255, 255, 255))
    # frantic alarm clock at right, bells ringing
    cx, cy = 830, 430
    for sx in (-1, 1):
        p.disc(cx + sx * 105, cy - 105, 58, 58, RED)
        p.stroke(cx + sx * 60, cy - 60, cx + sx * 100, cy - 100, INK, 12)
        for k in range(3):  # ring arcs
            r = 150 + k * 42
            for t in range(-50, 55, 5):
                a = math.radians(t + (0 if sx > 0 else 180))
                p.disc(cx + r * math.cos(a), cy + r * math.sin(a), 7, 7, RED)
    p.disc(cx, cy, 135, 135, RED)
    p.disc(cx, cy, 112, 112, FACE)
    for t in range(0, 360, 30):  # hour ticks, no numerals
        a = math.radians(t)
        p.disc(cx + 92 * math.cos(a), cy + 92 * math.sin(a), 7, 7, INK)
    p.stroke(cx, cy, cx, cy - 78, INK, 11)       # minute hand up
    p.stroke(cx, cy, cx + 58, cy + 30, INK, 13)  # hour hand
    p.disc(cx, cy, 13, 13, RED)
    for sx in (-1, 1):  # splayed legs
        p.stroke(cx + sx * 70, cy + 120, cx + sx * 115, cy + 185, INK, 14)
    # cat paw draped over the clock, silencing nothing
    p.stroke(700, 640, 800, 520, ORANGE, 46)
    p.disc(812, 505, 62, 50, ORANGE)
    for dx in (-36, 0, 36):
        p.disc(812 + dx, 540, 18, 16, CREAM)
    # tail tip flicking, unimpressed
    for t in range(0, 150, 4):
        a = math.radians(t)
        p.disc(880 + 105 * math.cos(a), 860 + 48 * math.sin(a), 28, 28,
               ORANGE_D)
    return p.png()


def deliver(data: bytes) -> Path:
    for folder in (Path("/output"), Path("output")):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / "entry.png"
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable folder for the alarm cat picture")


if __name__ == "__main__":
    print(deliver(draw()))
