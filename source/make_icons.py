# -*- coding: utf-8 -*-
"""make_icons.py — repaint the PWA icons onto the app's own --teal.

Why this exists (owner 2026-12-30)
----------------------------------
The icons and the social card were drawn early, from the first-draft palette,
whose teal was a BLUE-teal: #0F4C5C, hue 192°. The app's teal is #1A5648, hue
166°. They are 20 ΔE apart — not a shade, a different colour — and the icon is
the one piece of the design a reader sees before opening anything: the home
screen, the install prompt, the task switcher. Meanwhile the header they land
on is #123829. So the app looked like it was wearing somebody else's badge.

This script is not art. It reads the target from source/palette.py (i.e. from
00-foundation.css), finds each file's dominant ground colour, and shifts every
pixel of that ground family by the difference — keeping each pixel's own
position inside its anti-aliased edge. Pure accent pixels (the saffron ॐ) are
held exactly, so the mark keeps its brand colour.

It is IDEMPOTENT: once a file's ground already equals --teal the offset is zero
and the file is rewritten byte-identically (or skipped). So it is safe to run
after any future change to --teal, and safe to run twice.

Usage:  python3 source/make_icons.py [--check] [--rewrite]
        --check     exit non-zero if any icon is off-palette (used by the build)
        --rewrite   re-encode at the current compression without touching a
                    single pixel — for when the writer itself improves
"""
import os
import struct
import sys
import zlib
from colorsys import rgb_to_hls

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palette

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The ground of the icon is the brand teal.
TARGET = palette.value("--teal")

# A flat icon must land ON --teal. The OG card is a gradient of the same family,
# so its modal pixel is somewhere inside #123829..#1A5648 and can never equal one
# value; it is judged against the nearest ground in that family instead.
ACCEPT_OG = (palette.value("--teal"), palette.value("--hdr-a"), palette.value("--hdr-b"))

# Above this, the ground is a different colour, not a rounding of this one. The
# blue-teal this replaces measured 25. Every acceptance below sits under 5.
TOLERANCE = 6.0

# A pixel is "saffron" — the ॐ — when it is warm and saturated. Those are held
# exactly. Anything else (ground, cream text, white Devanagari, the AA between
# them) is shifted by its own distance from the ground.
SAFFRON_HUE = (12.0, 58.0)
SAFFRON_SAT = 0.45


def read_png(path):
    """Minimal PNG reader: 8-bit truecolour/RGBA/grey, non-interlaced."""
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"{path}: not a PNG")
    i, idat, w, h, depth, ctype, plte = 8, b"", 0, 0, 0, 0, None
    while i < len(data):
        length = struct.unpack(">I", data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        chunk = data[i + 8:i + 8 + length]
        i += 12 + length
        if typ == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", chunk[:10])
        elif typ == b"PLTE":
            plte = chunk
        elif typ == b"IDAT":
            idat += chunk
        elif typ == b"IEND":
            break
    if depth != 8 or ctype not in (0, 2, 3, 6):
        raise SystemExit(f"{path}: unsupported PNG (depth {depth}, colour type {ctype})")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = w * channels
    raw = zlib.decompress(idat)
    out = bytearray()
    prev = bytearray(stride)
    pos = 0
    for _ in range(h):
        filt = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if filt == 1:
            for x in range(channels, stride):
                line[x] = (line[x] + line[x - channels]) & 255
        elif filt == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif filt == 3:
            for x in range(stride):
                a = line[x - channels] if x >= channels else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif filt == 4:
            for x in range(stride):
                a = line[x - channels] if x >= channels else 0
                b = prev[x]
                c = prev[x - channels] if x >= channels else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pred) & 255
        out += line
        prev = line
    pixels = []
    for y in range(h):
        row = out[y * stride:(y + 1) * stride]
        for x in range(w):
            o = x * channels
            if ctype == 6:
                pixels.append(tuple(row[o:o + 4]))
            elif ctype == 2:
                pixels.append(tuple(row[o:o + 3]) + (255,))
            elif ctype == 3:
                idx = row[o]
                pixels.append(tuple(plte[idx * 3:idx * 3 + 3]) + (255,))
            else:
                pixels.append((row[o],) * 3 + (255,))
    return w, h, ctype, pixels


def write_png(path, w, h, pixels):
    """Encode the pixels the way that actually comes out smallest.

    Two decisions, both measured rather than assumed (2026-12-30):

    * Drop the alpha channel when nothing is transparent. The OG card is fully
      opaque, and carrying 255 in a fourth channel was ~90% of its file size:
      145 KB as RGBA versus 75 KB as RGB, same picture.
    * Try the row filters and keep the smaller stream. "Up" is a big win on the
      flat icons, where each row repeats the one above; on the card's diagonal
      gradient it actually loses to storing the rows plainly, because deflate's
      back-references already exploit the repetition.

    Left unfiltered and RGBA, the card grew 20% over what was committed. This
    keeps a palette change from costing the reader bytes.
    """
    channels = 4 if any(p[3] != 255 for p in pixels) else 3

    def candidate(use_up):
        raw = bytearray()
        prev = bytearray(w * channels)
        for y in range(h):
            line = bytearray()
            for x in range(w):
                line += bytes(pixels[y * w + x][:channels])
            if use_up and y:
                raw.append(2)
                raw += bytes((line[i] - prev[i]) & 255 for i in range(len(line)))
            else:
                raw.append(0)
                raw += line
            prev = line
        return zlib.compress(bytes(raw), 9)

    plain, up = candidate(False), candidate(True)
    body = up if len(up) < len(plain) else plain

    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data
                + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8,
                                        6 if channels == 4 else 2, 0, 0, 0))
           + chunk(b"IDAT", body)
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def is_saffron(r, g, b):
    """The ॐ and the OG card's orange wordmark — held at their exact value."""
    h, l, s = rgb_to_hls(r / 255, g / 255, b / 255)
    hue = h * 360
    return SAFFRON_HUE[0] <= hue <= SAFFRON_HUE[1] and s >= SAFFRON_SAT and l >= 0.30


def dominant_ground(pixels):
    """The most common opaque colour: the icon's fill."""
    counts = {}
    for r, g, b, a in pixels:
        if a < 200:
            continue
        key = (r >> 2, g >> 2, b >> 2)   # bucket to survive gradient noise
        counts[key] = counts.get(key, 0) + 1
    bucket = max(counts, key=counts.get)
    # average the real pixels inside the winning bucket
    tot = [0, 0, 0]
    n = 0
    for r, g, b, a in pixels:
        if a >= 200 and (r >> 2, g >> 2, b >> 2) == bucket:
            tot[0] += r
            tot[1] += g
            tot[2] += b
            n += 1
    return tuple(v // max(n, 1) for v in tot)


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def recolour(path, check_only=False, rewrite=False):
    w, h, _ctype, pixels = read_png(path)
    ground = dominant_ground(pixels)
    target = tuple(int(TARGET.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    offset = tuple(t - s for t, s in zip(target, ground))
    off_len = dist(ground, target)
    out = []
    # The distance over which a pixel counts as "part of the ground family":
    # measured to white, so cream text and white Devanagari are untouched while
    # every anti-aliased step between ground and paper is shifted in proportion.
    reach = max(dist(ground, (255, 255, 255)), 1.0)
    for r, g, b, a in pixels:
        if a < 8:
            out.append((r, g, b, a))
            continue
        if is_saffron(r, g, b):
            out.append((r, g, b, a))
            continue
        weight = 1.0 - min(1.0, dist((r, g, b), ground) / reach)
        nr = max(0, min(255, round(r + offset[0] * weight)))
        ng = max(0, min(255, round(g + offset[1] * weight)))
        nb = max(0, min(255, round(b + offset[2] * weight)))
        out.append((nr, ng, nb, a))
    accepted = ACCEPT_OG if os.path.basename(path) == "og-card.png" else (TARGET,)
    nearest = min(dist(ground, tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)))
                  for h in accepted)
    status = (f"{os.path.relpath(path, ROOT):38s} ground "
              f"#{ground[0]:02X}{ground[1]:02X}{ground[2]:02X} -> {TARGET} "
              f"(off nearest accepted ground by {nearest:4.1f})")
    if nearest > TOLERANCE:
        if check_only:
            return False, status
        write_png(path, w, h, out)
        return True, status + "  REPAINTED"
    if rewrite and not check_only:
        # Re-encode the pixels exactly as read: no recolour, just the current
        # compression. Safe because nothing about the colour changes.
        write_png(path, w, h, [(r, g, b, a) for r, g, b, a in pixels])
        return True, status + "  re-encoded"
    return True, status + "  on palette"


def main():
    check_only = "--check" in sys.argv
    rewrite = "--rewrite" in sys.argv
    files = [os.path.join(ROOT, "icons", n) for n in
             ("icon-192.png", "icon-512.png", "icon-maskable-512.png",
              "apple-touch-icon.png", "og-card.png", "fav32.png", "fav48.png", "fav16.png")]
    bad = 0
    for path in files:
        if not os.path.exists(path):
            continue
        on_palette, status = recolour(path, check_only=check_only, rewrite=rewrite)
        print(status)
        if not on_palette:
            bad += 1
    if check_only:
        if bad:
            raise SystemExit(f"\n{bad} icon(s) are off the palette — run: python3 source/make_icons.py")
        print("\nOK: every icon sits on --teal")
    else:
        print(f"\nDone. Target was --teal = {TARGET}, read from 00-foundation.css.")


if __name__ == "__main__":
    main()
