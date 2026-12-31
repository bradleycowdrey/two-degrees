"""Draws the Two Above app icon and writes every size the apps use.

The mark: the Cowdrey family's white C (open on the right, round caps) with two clouds drifting out of its opening: a
big cream one, and a small peach one over the big one's lower right corner (40% of the small cloud overlaps it). The
sky is a late Colorado sunset, dark blue at the top through a dusty rose to orange. Each cloud has a thin
grey outline, and each shape a soft shadow. All
geometry is in fractions of the icon width; the same shapes are drawn in Swift (AppMark in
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

# The sky, top to bottom.
SKY = ((0.0, (0x12, 0x30, 0x6F)), (0.36, (0x2F, 0x5F, 0xA8)), (0.60, (0xB9, 0x70, 0x7F)),
       (0.78, (0xFF, 0x7F, 0x36)), (1.0, (0xFF, 0xA2, 0x3F)))
# The C, in the family's proportions: its centre, outer radius and stroke, and the angle either side of 3 o'clock
# where it ends, with round caps.
C = (0.495, 0.500, 0.395, 0.108)
C_END = 39.0
C_COLOR = (0xFF, 0xFF, 0xFF)
# The clouds: left edge, flat base and width, mirrored or not, and colour. The small one is in front.
BIG = (0.344, 0.572, 0.408, False, (0xFF, 0xF3, 0xE4))
SMALL = (0.603, 0.612, 0.228, True, (0xFF, 0xBE, 0x88))
# A cloud, in fractions of its width, up from its base: a bar with round ends, and three puffs (x, y, radius).
BAR = 0.31
PUFFS = ((0.24, 0.27, 0.17), (0.51, 0.33, 0.24), (0.78, 0.24, 0.165))
OUTLINE = ((0xAE, 0xA1, 0xA6), 0.008)   # round each cloud: colour, width
SHADOW = ((0x1E, 0x0F, 0x38), 0.36, 0.009, 0.013)   # colour, opacity, y offset, blur (fractions of the width)


def sky(w, h, scale=1.0):
    """The sunset, top to bottom, with a little noise so it does not band. Scaled about the middle, as the mark is."""
    y = 0.5 + (np.linspace(0, 1, h) - 0.5) / scale
    rgb = np.stack([np.interp(y, [s for s, _ in SKY], [c[i] for _, c in SKY]) for i in range(3)], -1)
    rgb = np.repeat(rgb[:, None, :], w, 1) + np.random.default_rng(2).uniform(-0.5, 0.5, (h, w))[..., None]
    return Image.fromarray(np.clip(np.round(rgb), 0, 255).astype(np.uint8), "RGB")


def cloud_parts(cloud):
    """A cloud's bar (left, top, right, bottom) and its puffs (x, y, radius), in fractions of the icon."""
    x, base, w, flip = cloud[:4]
    puffs = [(x + w * (1 - px if flip else px), base - w * py, w * r) for px, py, r in PUFFS]
    return (x, base - BAR * w, x + w, base), puffs


def mark(n, scale=1.0):
    """The C and the two clouds, each over its own shadow, on transparency, scaled about the centre."""
    at = lambda x, y: (n * (0.5 + (x - 0.5) * scale), n * (0.5 + (y - 0.5) * scale))
    layer = Image.new("RGBA", (n, n), SHADOW[0] + (0,))

    def add(ink, colour, shadow=True):
        _, alpha, dy, blur = SHADOW
        soft = ink.filter(ImageFilter.GaussianBlur(blur * n * scale)).point(lambda v: round(v * alpha))
        for mask, tint, down in ((soft, SHADOW[0], round(dy * n * scale)), (ink, colour, 0))[0 if shadow else 1:]:
            moved = Image.new("L", (n, n), 0)
            moved.paste(mask, (0, down))
            part = Image.new("RGBA", (n, n), tint + (0,))
            part.putalpha(moved)
            layer.alpha_composite(part)

    ink = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(ink)
    (cx, cy), (left, top), (right, bottom) = at(*C[:2]), at(C[0] - C[2], C[1] - C[2]), at(C[0] + C[2], C[1] + C[2])
    stroke = n * C[3] * scale
    d.arc([left, top, right, bottom], C_END, 360 - C_END, fill=255, width=max(1, round(stroke)))
    middle = (right - left - stroke) / 2
    for a in (math.radians(C_END), -math.radians(C_END)):
        x, y = cx + middle * math.cos(a), cy + middle * math.sin(a)
        d.ellipse([x - stroke / 2, y - stroke / 2, x + stroke / 2, y + stroke / 2], fill=255)
    add(ink, C_COLOR)
    for cloud in (BIG, SMALL):
        (l, t, r, b), puffs = cloud_parts(cloud)
        for grow, colour in ((OUTLINE[1], OUTLINE[0]), (0, cloud[4])):   # the outline, then the cloud on it
            ink = Image.new("L", (n, n), 0)
            d = ImageDraw.Draw(ink)
            d.rounded_rectangle([*at(l - grow, t - grow), *at(r + grow, b + grow)],
                                radius=n * scale * ((b - t) / 2 + grow), fill=255)
            for x, y, q in puffs:
                q += grow
                d.ellipse([*at(x - q, y - q), *at(x + q, y + q)], fill=255)
            add(ink, colour, shadow=grow > 0)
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
    the big cloud is fainter than the small one in front of it."""
    u = 108
    f = lambda v: ("%.2f" % v).rstrip("0").rstrip(".")
    at = lambda x, y: "%s,%s" % (f(u * (0.5 + (x - 0.5) * scale)), f(u * (0.5 + (y - 0.5) * scale)))

    def outline(cloud):
        # Every piece runs the same way round, so where they overlap the fill stays solid.
        (l, t, r, b), puffs = cloud_parts(cloud)
        q = (b - t) / 2
        arc = lambda radius, to: "A%s,%s 0 0 1 %s" % (f(u * radius * scale), f(u * radius * scale), to)
        path = "M%s L%s %s L%s %sz" % (at(l + q, t), at(r - q, t), arc(q, at(r - q, b)), at(l + q, b), arc(q, at(l + q, t)))
        for x, y, p in puffs:
            path += " M%s %s %sz" % (at(x - p, y), arc(p, at(x + p, y)), arc(p, at(x - p, y)))
        return path

    r = C[2] - C[3] / 2
    ends = [(C[0] + r * math.cos(a), C[1] + r * math.sin(a)) for a in (math.radians(C_END), -math.radians(C_END))]
    arc = ('    <path android:strokeColor="#FFFFFFFF" android:strokeWidth="%s" android:strokeLineCap="round"\n'
           '        android:pathData="M%s A%s,%s 0 1 1 %s" />\n') % (f(u * C[3] * scale), at(*ends[0]), f(u * r * scale), f(u * r * scale), at(*ends[1]))
    path = '    <path android:fillColor="#FFFFFFFF" android:fillAlpha="%s"\n        android:pathData="%s" />\n'
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<!-- Written by scripts/make-icon.py: the C and its two clouds, for Android 13 themed icons. -->\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
            + arc + path % ("0.5", outline(BIG)) + path % ("1", outline(SMALL)) + '</vector>\n')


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
    # Adaptive icon (Android 8+): the launcher shows the middle 72 of 108 dp, so the mark and the sky are
    # drawn at 68%, a touch larger than that window; past it the sky keeps its end colours.
    scale = 0.68
    save(mark(432 * S, scale).resize((432, 432), Image.LANCZOS), *res, "drawable-nodpi", "ic_launcher_foreground.png")
    save(sky(432 * S, 432 * S, scale).resize((432, 432), Image.LANCZOS), *res, "drawable-nodpi", "ic_launcher_background.png")
    save(masked(256, "square", 0.26), *res, "drawable-nodpi", "app_mark.png")
    p = os.path.join(ROOT, *res, "drawable", "ic_launcher_monochrome.xml")
    with open(p, "w") as fh:
        fh.write(monochrome_xml(scale))
    print("wrote", os.path.relpath(p, ROOT))


if __name__ == "__main__":
    main()
