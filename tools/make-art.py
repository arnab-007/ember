#!/usr/bin/env python3
"""Generate Ember's raster artwork from code (reproducible, no external assets).

Outputs into config/includes.chroot:
  usr/share/wallpapers/Ember/contents/images/3840x2160.jpg   desktop/login/lock wallpaper
  usr/share/wallpapers/Ember/contents/screenshot.png          wallpaper picker preview
  usr/share/plymouth/themes/ember/...                         boot splash images
  usr/share/icons/hicolor/scalable/apps/ember-logo.svg        logo (copied from branding/)
  etc/calamares/branding/ember/{ember-logo.png,welcome.png}   installer images
Needs: python3 with Pillow + numpy, rsvg-convert.
"""
import pathlib, shutil, subprocess
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
INC = ROOT / "config/includes.chroot"
LOGO = ROOT / "branding/ember-logo.svg"
rng = np.random.default_rng(7)


def wallpaper(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x /= h; y /= h                                   # aspect-correct units
    img = np.zeros((h, w, 3), np.float32)
    img[:] = (17, 12, 12)                            # warm near-black
    def glow(cx, cy, r, col, k):
        d2 = ((x - cx) ** 2 + (y - cy) ** 2) / r ** 2
        img[:] += np.exp(-d2)[..., None] * np.array(col, np.float32) * k
    W = w / h
    glow(W * 0.78, 1.08, 0.75, (235, 92, 28), 0.62)  # main ember glow, bottom right
    glow(W * 0.60, 1.25, 0.55, (255, 150, 60), 0.28) # hot core
    glow(W * 0.12, -0.15, 0.70, (120, 24, 30), 0.55) # deep red, top left
    img += rng.normal(0, 1.2, img.shape)              # dither: no banding
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def svg_png(out, width):
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["rsvg-convert", "-w", str(width), str(LOGO), "-o", str(out)], check=True)


wp = INC / "usr/share/wallpapers/Ember/contents/images/3840x2160.jpg"
wp.parent.mkdir(parents=True, exist_ok=True)
big = wallpaper(3840, 2160)
big.save(wp, quality=88, optimize=True, progressive=True)
big.resize((400, 225), Image.LANCZOS).save(wp.parent.parent / "screenshot.png", optimize=True)

icon = INC / "usr/share/icons/hicolor/scalable/apps/ember-logo.svg"
icon.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(LOGO, icon)

cal = INC / "etc/calamares/branding/ember"
svg_png(cal / "ember-logo.png", 256)
logo = Image.open(cal / "ember-logo.png").convert("RGBA")
for name, (w, h), size in (("welcome.png", (1200, 600), 300), ("slide1.png", (934, 560), 260)):
    img = wallpaper(w, h).convert("RGBA")
    l = logo.resize((size, size), Image.LANCZOS)
    img.alpha_composite(l, ((w - size) // 2, (h - size) // 2))
    img.convert("RGB").save(cal / name, optimize=True)

ply = INC / "usr/share/plymouth/themes/ember"
svg_png(ply / "logo.png", 160)
print("artwork written")
