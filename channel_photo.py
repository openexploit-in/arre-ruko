"""Draws docs/channel.png, the WhatsApp Channel photo: the site's red hand on yellow. Run: python3 channel_photo.py"""
import math, pathlib, struct, zlib

N, SCALE = 800, 13.6  # pixels; pixels per unit of the 48-unit hand drawing (p-hand in template.html)
YELLOW, WHITE, RED = (255, 191, 63), (255, 255, 255), (192, 25, 32)
FINGERS = [(13, 15, 4.6, 17, 2.3), (18.4, 11, 4.6, 20, 2.3), (23.8, 10, 4.6, 20, 2.3), (29.2, 13, 4.6, 18, 2.3), (13, 25, 20.8, 14, 6)]


def octagon(x, y):
    x, y = abs(x - 24), abs(y - 24)
    return max(x - 22, y - 22, (x + y - 31) / math.sqrt(2))


def box(x, y, bx, by, w, h, r):
    qx, qy = abs(x - bx - w / 2) - w / 2 + r, abs(y - by - h / 2) - h / 2 + r
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r


def thumb(x, y):
    ax, ay, dx, dy = 31.5, 34, 6.5, -7.5
    t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy) - 2.3


def mix(under, over, distance):
    a = max(0, min(1, .5 - distance * SCALE))
    return tuple(u + (o - u) * a for u, o in zip(under, over))


rows = bytearray()
for j in range(N):
    rows.append(0)
    for i in range(N):
        x, y = (i + .5 - N / 2) / SCALE + 24, (j + .5 - N / 2) / SCALE + 24
        edge = octagon(x, y)
        colour = mix(mix(YELLOW, WHITE, edge - 1.5), RED, edge)
        if edge < 0:
            colour = mix(colour, WHITE, min(thumb(x, y), *(box(x, y, *f) for f in FINGERS)))
        rows += bytes(round(c) for c in colour)
chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
out = pathlib.Path(__file__).resolve().parent / "docs" / "channel.png"
out.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))
print(out, out.stat().st_size)
