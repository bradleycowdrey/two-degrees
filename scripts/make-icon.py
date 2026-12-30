"""Draws the Two Above app icon and writes every size the apps use.

The mark: the Cowdrey family's white C (open on the right, round caps) behind two plum peaks (a far, tall one and a
near, lower one, each with a lit side) that rise from a cream bank of cloud running off both sides and the bottom, on
a sunset sky (#FFB84D at the top through #FF7A45 to #E8436B). One faint shadow under the C. All geometry is in fractions of the icon width; the same shapes are drawn in Swift (AppMark in
Sources/TwoDegrees/Views/PanelParts.swift) and in the web app's header (web/app.html), so change them together.
Run from the repository root: python3 scripts/make-icon.py  (needs Pillow and numpy). Writes:
  Resources/iOS/Assets.xcassets/AppIcon.appiconset/AppIcon.png  1024, full-bleed, opaque RGB, square corners
                                                                 (iPhone, iPad; the OS masks the corners)
  Resources/AppIcon.png, docs/icon.png                           1024, macOS tile: 824 body, 185 radius, shadow
  docs/play/icon.png                                             512, full-bleed (Google rounds the corners)
  Resources/Assets.xcassets/AppIcon.appiconset/icon_*.png        the macOS tile at all 10 Mac sizes, 16 to 1024
  android/app/src/main/res/mipmap-*/ic_launcher(_round).png      legacy launcher sizes
  android/app/src/main/res/drawable-nodpi/ic_launcher_foreground.png  the mark for the adaptive icon, on transparency
  android/app/src/main/res/drawable-nodpi/ic_launcher_background.png, app_mark.png
  android/app/src/main/res/drawable/ic_launcher_monochrome.xml   the same shapes as a one-colour vector, for
                                                                 Android 13 themed icons
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(__file__), "..")
S = 4  # supersampling

SKY = ((0.0, (0xFF, 0xB8, 0x4D)), (0.5, (0xFF, 0x7A, 0x45)), (1.0, (0xE8, 0x43, 0x6B)))   # top to bottom
CLOUD = (0xFF, 0xF3, 0xE4)
# A peak: its tip before rounding (x, y), half its width at BASE, the tip's radius, its shaded and lit colours.
BASE = 0.90
FAR = (0.565, 0.405, 0.251, 0.0187, (0x7A, 0x2E, 0x5E), (0x9C, 0x3F, 0x6C))
NEAR = (0.414, 0.488, 0.216, 0.0187, (0x45, 0x1C, 0x4B), (0x5E, 0x2A, 0x5C))
# The C, in the family's proportions: its centre, outer radius and stroke, and the angle either side of 3 o'clock
# where it ends, with round caps.
C = (0.485, 0.420, 0.335, 0.103)
C_END = 39.0
C_COLOR = (255, 255, 255)
C_SHADOW = ((60, 16, 50), 0.30, 0.008, 0.014)   # colour, opacity, y offset, blur (fractions of the width)
# The top edge of the clouds: a start point, then cubic curves (two control points and an end). It runs past
# both sides so the Android launcher can shift and crop it.
CLOUD_START = (-0.560, 0.835)
CLOUD_TOP = [((-0.500, 0.760), (-0.370, 0.750), (-0.300, 0.830)),
             ((-0.250, 0.770), (-0.090, 0.760), (-0.020, 0.842)),
             ((0.059, 0.744), (0.186, 0.744), (0.244, 0.822)),
             ((0.303, 0.715), (0.488, 0.696), (0.566, 0.813)),
             ((0.625, 0.744), (0.762, 0.744), (0.811, 0.832)),
             ((0.879, 0.774), (0.977, 0.784), (1.040, 0.842)),
             ((1.100, 0.760), (1.260, 0.760), (1.310, 0.835)),
             ((1.370, 0.770), (1.500, 0.770), (1.560, 0.835))]
CLOUD_BOTTOM = 1.560


def sky(w, h):
    """The sunset, top to bottom, with a little noise so it does not band."""
    y = np.linspace(0, 1, h)
    rgb = np.stack([np.interp(y, [s for s, _ in SKY], [c[i] for _, c in SKY]) for i in range(3)], -1)
    rgb = np.repeat(rgb[:, None, :], w, 1) + np.random.default_rng(2).uniform(-0.5, 0.5, (h, w))[..., None]
    return Image.fromarray(np.clip(np.round(rgb), 0, 255).astype(np.uint8), "RGB")


def peak_points(peak, steps=24):
    """The peak's outline, left foot to right foot over a rounded tip, and the index of the tip's top."""
    x, y, half, r = peak[:4]
    a = math.atan2(half, BASE - y)              # half the angle at the tip
    cy = y + r / math.sin(a)
    arc = [(x + r * math.sin(t), cy - r * math.cos(t))
           for t in (-(math.pi / 2 - a) + (math.pi - 2 * a) * i / steps for i in range(steps + 1))]
    return [(x - half, BASE)] + arc + [(x + half, BASE)], 1 + steps // 2


def cloud_points(steps=40):
    pts, p0 = [CLOUD_START], CLOUD_START
    for c1, c2, p1 in CLOUD_TOP:
        for i in range(1, steps + 1):
            t = i / steps
            u = 1 - t
            pts.append(tuple(u ** 3 * p0[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t ** 3 * p1[k] for k in (0, 1)))
        p0 = p1
    return pts + [(CLOUD_TOP[-1][2][0], CLOUD_BOTTOM), (CLOUD_START[0], CLOUD_BOTTOM)]


def mark(n, scale=1.0):
    """The C and its shadow, the peaks and the clouds on transparency, scaled about the centre."""
    at = lambda pts: [(n * (0.5 + (x - 0.5) * scale), n * (0.5 + (y - 0.5) * scale)) for x, y in pts]
    ink = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(ink)
    (cx, cy), (left, top), (right, bottom) = at([C[:2], (C[0] - C[2], C[1] - C[2]), (C[0] + C[2], C[1] + C[2])])
    stroke = n * C[3] * scale
    d.arc([left, top, right, bottom], C_END, 360 - C_END, fill=255, width=max(1, round(stroke)))
    middle = (right - left - stroke) / 2
    for a in (math.radians(C_END), -math.radians(C_END)):
        x, y = cx + middle * math.cos(a), cy + middle * math.sin(a)
        d.ellipse([x - stroke / 2, y - stroke / 2, x + stroke / 2, y + stroke / 2], fill=255)
    colour, alpha, dy, blur = C_SHADOW
    soft = ink.filter(ImageFilter.GaussianBlur(blur * n * scale)).point(lambda v: round(v * alpha))
    shadow = Image.new("L", (n, n), 0)
    shadow.paste(soft, (0, round(dy * n * scale)))
    layer = Image.new("RGBA", (n, n), colour + (0,))
    layer.putalpha(shadow)
    white = Image.new("RGBA", (n, n), C_COLOR + (0,))
    white.putalpha(ink)
    layer.alpha_composite(white)
    d = ImageDraw.Draw(layer)
    for peak in (FAR, NEAR):
        pts, top = peak_points(peak)
        d.polygon(at(pts), fill=peak[4] + (255,))
        # The lit side: right of a ridge that falls from the tip.
        ridge = [(peak[0] + 0.026, peak[1] + 0.156), (peak[0] - 0.005, BASE)]
        d.polygon(at(pts[top:] + ridge[::-1]), fill=peak[5] + (255,))
    d.polygon(at(cloud_points()), fill=CLOUD + (255,))
    return layer


def art(n):
    img = sky(n, n).convert("RGBA")
    img.alpha_composite(mark(n))
    return img


def full_bleed(size):
    return art(size * S).resize((size, size), Image.LANCZOS).convert("RGB")


def squircle_mask(n, size_frac=1.0, radius_frac=0.2237):
    """Continuous-corner rounded square (superellipse corners), centred."""
    s = size_frac * n
    x0 = y0 = (n - s) / 2
    r = radius_frac * s
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    dx = np.maximum(np.maximum(x0 + r - xx, xx - (x0 + s - r)), 0) / r
    dy = np.maximum(np.maximum(y0 + r - yy, yy - (y0 + s - r)), 0) / r
    inside = (xx >= x0) & (xx <= x0 + s) & (yy >= y0) & (yy <= y0 + s) & (dx ** 4 + dy ** 4 <= 1.0)
    return Image.fromarray((inside * 255).astype(np.uint8))


def mac_tile(size):
    """The macOS tile: 824 body in 1024, radius 185, soft drop shadow."""
    n = max(size * S, 512)
    body = 824 / 1024
    bm = squircle_mask(n, body, 185 / 824)
    sh = bm.filter(ImageFilter.GaussianBlur(0.014 * n))
    sh = Image.fromarray((np.asarray(sh, np.float32) * 0.45).astype(np.uint8))
    shl = Image.new("L", (n, n), 0)
    shl.paste(sh, (0, int(0.010 * n)))
    tile = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    tile.putalpha(shl)
    sb = int(round(body * n))
    o = (n - sb) // 2
    layer = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    layer.paste(art(sb), (o, o))
    layer.putalpha(bm)
    tile = Image.alpha_composite(tile, layer)
    return tile.resize((size, size), Image.LANCZOS)


def masked(size, shape, radius=0.0):
    """The full-bleed art cut to a circle or a plain rounded square (Android)."""
    big = size * S
    m = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(m)
    if shape == "circle":
        d.ellipse([0, 0, big - 1, big - 1], fill=255)
    else:
        d.rounded_rectangle([0, 0, big - 1, big - 1], radius=int(round(big * radius)), fill=255)
    out = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    out.paste(art(big), (0, 0), m)
    return out.resize((size, size), Image.LANCZOS)


def monochrome_xml(scale):
    """The mark as a 108 dp vector, placed exactly like the adaptive foreground (themed icons). One colour, so
    the C is fainter than the peaks in front of it."""
    u = 108
    f = lambda v: ("%.2f" % v).rstrip("0").rstrip(".")
    at = lambda p: "%s,%s" % tuple(f(u * (0.5 + (v - 0.5) * scale)) for v in p)
    line = lambda pts: "M" + " L".join(at(p) for p in pts) + "z"
    cloud = "M" + at(CLOUD_START) + "".join(" C%s %s %s" % tuple(at(p) for p in c) for c in CLOUD_TOP)
    cloud += " L%s L%sz" % (at((CLOUD_TOP[-1][2][0], CLOUD_BOTTOM)), at((CLOUD_START[0], CLOUD_BOTTOM)))
    path = '    <path android:fillColor="#FFFFFFFF" android:fillAlpha="%s"\n        android:pathData="%s" />\n'
    r = C[2] - C[3] / 2
    ends = [(C[0] + r * math.cos(a), C[1] + r * math.sin(a)) for a in (math.radians(C_END), -math.radians(C_END))]
    arc = ('    <path android:strokeColor="#FFFFFFFF" android:strokeAlpha="0.55" android:strokeWidth="%s" android:strokeLineCap="round"\n'
           '        android:pathData="M%s A%s,%s 0 1 1 %s" />\n') % (f(u * C[3] * scale), at(ends[0]), f(u * r * scale), f(u * r * scale), at(ends[1]))
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<!-- Written by scripts/make-icon.py: the C and two peaks above the clouds, for Android 13 themed icons. -->\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
            + arc + path % ("0.6", line(peak_points(FAR, 8)[0])) + path % ("0.8", line(peak_points(NEAR, 8)[0]))
            + path % ("1", cloud) + '</vector>\n')


def save(img, *path):
    p = os.path.join(ROOT, *path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p, optimize=True)
    print("wrote", os.path.relpath(p, ROOT), img.size, img.mode)


def main():
    save(full_bleed(1024), "Resources", "iOS", "Assets.xcassets", "AppIcon.appiconset", "AppIcon.png")
    mac = mac_tile(1024)
    save(mac, "Resources", "AppIcon.png")
    save(mac, "docs", "icon.png")
    save(full_bleed(512).convert("RGBA"), "docs", "play", "icon.png")
    # Mac asset catalog: each size drawn at its own size, so small ones stay sharp.
    for pt in (16, 32, 128, 256, 512):
        save(mac_tile(pt), "Resources", "Assets.xcassets", "AppIcon.appiconset", "icon_%dx%d.png" % (pt, pt))
        save(mac if pt == 512 else mac_tile(pt * 2), "Resources", "Assets.xcassets", "AppIcon.appiconset",
             "icon_%dx%d@2x.png" % (pt, pt))
    res = ("android", "app", "src", "main", "res")
    for folder, px in (("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96), ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)):
        save(masked(px, "square", 0.2), *res, folder, "ic_launcher.png")
        save(masked(px, "circle"), *res, folder, "ic_launcher_round.png")
    # Adaptive icon (Android 8+): the launcher shows the middle 72 of 108 dp, so the mark is drawn at 68%, a
    # touch larger than that window, and the clouds run past every edge of it.
    scale = 0.68
    save(mark(432 * S, scale).resize((432, 432), Image.LANCZOS), *res, "drawable-nodpi", "ic_launcher_foreground.png")
    save(sky(432 * S, 432 * S).resize((432, 432), Image.LANCZOS), *res, "drawable-nodpi", "ic_launcher_background.png")
    save(masked(256, "square", 0.26), *res, "drawable-nodpi", "app_mark.png")
    p = os.path.join(ROOT, *res, "drawable", "ic_launcher_monochrome.xml")
    with open(p, "w") as fh:
        fh.write(monochrome_xml(scale))
    print("wrote", os.path.relpath(p, ROOT))


if __name__ == "__main__":
    main()
