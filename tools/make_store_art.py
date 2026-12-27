#!/usr/bin/env python3
"""Build the supplied 3DS-style icon into the Store and embedded logo files.

    tools/make_store_art.py

Source: assets/logo/source/gizlet-handheld-icon.jpg (supplied by the project
owner for this app). Writes store/icon.png, store/cover.png, the logo atlases
embedded in the engine, and the desktop icon copies.
"""
from pathlib import Path
import struct

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "assets" / "logo" / "source" / "gizlet-handheld-icon.jpg"
FONT = ROOT / "assets" / "fonts" / "NotoSansSC.ttf"
ACCENT = (242, 180, 62)
INK = (7, 23, 38)


def gradient(size, top, bottom):
    image = Image.new("RGB", size)
    pixels = image.load()
    for y in range(size[1]):
        at = y / max(1, size[1] - 1)
        color = tuple(round(top[i] + (bottom[i] - top[i]) * at) for i in range(3))
        for x in range(size[0]):
            pixels[x, y] = color
    return image


def font(size, weight):
    face = ImageFont.truetype(str(FONT), size)
    try:
        face.set_variation_by_axes([weight])
    except (AttributeError, OSError):
        pass
    return face


def rounded_mask(size, radius):
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def store_icon(source):
    icon = source.resize((512, 512), Image.Resampling.LANCZOS).convert("RGB")
    icon.save(ROOT / "store" / "icon.png", optimize=True)
    icon.save(ROOT / "assets" / "logo" / "pocket-native.png", optimize=True)
    icon.save(ROOT / "assets" / "logo" / "pocket-native.ico", sizes=[
        (size, size) for size in (16, 24, 32, 48, 64, 128, 256)
    ])


def logo_atlases(source):
    # The 34-pixel manager header uses the coloured logo. Give its white
    # square rounded corners so it reads as an icon beside the tabs.
    colour = source.resize((128, 128), Image.Resampling.LANCZOS).convert("RGBA")
    colour.putalpha(rounded_mask(128, 22))
    (ROOT / "assets" / "logo" / "colour.rgba").write_bytes(
        struct.pack("<HH", *colour.size) + colour.tobytes()
    )

    # The loading screen draws a one-colour mark. Alpha is the inverted
    # luminance of the photo-like icon: white paper disappears while the
    # body, screens and controls keep a readable tonal shape.
    grey = ImageOps.grayscale(source)
    alpha = ImageOps.invert(grey).resize((112, 112), Image.Resampling.LANCZOS)
    (ROOT / "assets" / "logo" / "mono.alpha").write_bytes(
        struct.pack("<HH", *alpha.size) + alpha.tobytes()
    )


def store_cover(source):
    width, height = 1920, 1080
    cover = gradient((width, height), (7, 27, 41), (13, 95, 95)).convert("RGBA")
    glow = Image.new("RGBA", cover.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((60, -120, 1020, 1150), fill=(68, 199, 190, 45))
    cover = Image.alpha_composite(cover, glow.filter(ImageFilter.GaussianBlur(90)))

    side = 800
    icon = source.resize((side, side), Image.Resampling.LANCZOS).convert("RGBA")
    mask = rounded_mask(side, 132)
    shadow = Image.new("RGBA", cover.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((99, 165, 99 + side, 165 + side), radius=132, fill=(0, 0, 0, 150))
    cover = Image.alpha_composite(cover, shadow.filter(ImageFilter.GaussianBlur(30)))
    cover.paste(icon, (99, 165), mask)

    draw = ImageDraw.Draw(cover)
    title = font(162, 650)
    subtitle = font(63, 550)
    body = font(50, 400)
    small = font(37, 400)
    badge = font(46, 650)

    draw.rectangle((1012, 169, 1848, 174), fill=ACCENT)
    draw.rounded_rectangle((1012, 221, 1294, 301), radius=40, fill=ACCENT)
    draw.text((1042, 227), "v0.7.5", font=badge, fill=INK)

    draw.text((1004, 330), "Pocket", font=title, fill=(250, 247, 232))
    draw.text((1004, 496), "Native", font=title, fill=(250, 247, 232))
    draw.text((1012, 688), "3DS 游戏 · 中文界面", font=subtitle, fill=(246, 193, 81))
    draw.text((1012, 793), "在 Gizlet OS 掌机上本地运行", font=body, fill=(211, 232, 229))
    draw.text((1012, 866), "支持本地构建与中文管理界面", font=body, fill=(211, 232, 229))
    draw.rectangle((1012, 967, 1848, 969), fill=(45, 101, 109))
    draw.text((1012, 988), "非官方社区移植 · 不含游戏数据", font=small, fill=(143, 190, 190))
    cover.convert("RGB").save(ROOT / "store" / "cover.png", optimize=True)


def main():
    source = Image.open(SOURCE).convert("RGB")
    store_icon(source)
    logo_atlases(source)
    store_cover(source)


if __name__ == "__main__":
    main()
