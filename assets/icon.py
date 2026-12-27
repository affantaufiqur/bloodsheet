"""Draws assets/Bloodsheet.icns with the tools that macOS has. Run it only to change the icon."""
import os, subprocess, tempfile, zlib, struct
S = 1024
SS = 1

def png(path, n, px):
    rows = b"".join(b"\0" + bytes(px[y * n * 4:(y + 1) * n * 4]) for y in range(n))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))

def cover(x, y, x0, y0, x1, y1, r):
    """How much of a pixel a rounded box covers."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = abs(x - cx) - (x1 - x0) / 2 + r, abs(y - cy) - (y1 - y0) / 2 + r
    d = (max(dx, 0) ** 2 + max(dy, 0) ** 2) ** .5 + min(max(dx, dy), 0) - r
    return min(max(.5 - d, 0), 1)

def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

px = bytearray(S * S * 4)
L, T, R, B = 212, 212, 812, 812
for y in range(S):
    for x in range(S):
        a = cover(x + .5, y + .5, 100, 100, 924, 924, 186)
        if a <= 0: continue
        c = mix((226, 58, 62), (140, 16, 32), (y - 100) / 824)
        s = cover(x + .5, y + .5, L, T, R, B, 56)
        if s > 0:
            paper = (255, 252, 250)
            u, v = (x - L) / 200, (y - T) / 150
            if y - T < 150: paper = (250, 222, 220)
            if 1 <= u < 2 and 2 <= v < 3: paper = (222, 62, 64)
            for k in (1, 2):
                if abs(x + .5 - (L + 200 * k)) < 6: paper = (232, 196, 194)
            for k in (1, 2, 3):
                if abs(y + .5 - (T + 150 * k)) < 6: paper = (232, 196, 194)
            c = mix(c, paper, s)
        i = (y * S + x) * 4
        px[i:i + 4] = bytes((int(c[0]), int(c[1]), int(c[2]), int(a * 255)))
with tempfile.TemporaryDirectory() as d:
    big = d + "/big.png"; png(big, S, px)
    s = d + "/B.iconset"; os.mkdir(s)
    for n in (16, 32, 128, 256, 512):
        for k in (1, 2):
            subprocess.run(["sips", "-z", str(n * k), str(n * k), big, "--out", f"{s}/icon_{n}x{n}{'@2x' if k == 2 else ''}.png"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["iconutil", "-c", "icns", s, "-o", os.path.join(os.path.dirname(os.path.abspath(__file__)), "Bloodsheet.icns")], check=True)
