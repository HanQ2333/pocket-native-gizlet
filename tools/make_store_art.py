#!/usr/bin/env python3
"""Draw the original 3DS-style handheld icon and the Store cover.

    tools/make_store_art.py

This is original vector-like artwork made with Pillow: a generic clamshell
dual-screen handheld, without a Nintendo logo, product photograph or game
art. It writes store/icon.png (512 square) and store/cover.png (1920x1080).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets" / "fonts" / "NotoSansSC.ttf"
BODY = (241, 234, 215)
BODY_SHADE = (199, 192, 172)
INK = (7, 23, 38)
ACCENT = (242, 180, 62)
PANEL = (10, 35, 54)
SKY = (51, 185, 208)


def gradient(size, top, bottom):
    image = Image.new("RGB", size)
    pixels = image.load()
    for y in range(size[1]):
        at = y / max(1, size[1] - 1)
        color = tuple(round(top[i] + (bottom[i] - top[i]) * at) for i in range(3))
        for x in range(size[0]):
            pixels[x, y] = color
    return image


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def font(size, weight):
    face = ImageFont.truetype(str(FONT), size)
    try:
        face.set_variation_by_axes([weight])
    except (AttributeError, OSError):
        pass
    return face


def draw_top_screen(draw, box):
    left, top, right, bottom = box
    draw.rounded_rectangle(box, radius=18, fill=(20, 78, 116))
    # A small original game scene: teal sky, sun, snowy mountains.
    draw.rectangle((left + 3, top + 3, right - 3, bottom - 3), fill=(74, 184, 213))
    draw.ellipse((right - 100, top + 24, right - 38, top + 86), fill=(250, 217, 123))
    draw.polygon([(left, bottom), (left + 134, top + 101), (left + 276, bottom)], fill=(32, 101, 144))
    draw.polygon([(left + 90, bottom), (left + 250, top + 77), (right, bottom)], fill=(28, 81, 123))
    draw.polygon([(left + 186, top + 133), (left + 250, top + 77), (left + 314, top + 133), (left + 251, top + 117)], fill=(245, 241, 227))
    draw.polygon([(left + 134, top + 101), (left + 81, top + 139), (left + 134, top + 130), (left + 167, top + 143)], fill=(245, 241, 227))
    draw.ellipse((left + 46, top + 36, left + 98, top + 50), fill=(220, 245, 248))
    draw.ellipse((left + 92, top + 28, left + 152, top + 42), fill=(220, 245, 248))
    # glass reflection
    draw.polygon([(left, top + 2), (left + 128, top + 2), (left + 70, bottom - 3), (left, bottom - 3)], fill=(138, 221, 232))
    draw.line((left + 16, top + 20, left + 65, bottom - 20), fill=(208, 245, 247), width=4)


def device_image():
    """A 1024 px square, opaque illustration with a deep teal background."""
    size = 1024
    image = gradient((size, size), (8, 27, 42), (13, 103, 103)).convert("RGBA")
    draw = ImageDraw.Draw(image)

    # soft glow behind the device
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((130, 90, 895, 950), fill=(80, 213, 204, 36))
    glow = glow.filter(ImageFilter.GaussianBlur(50))
    image = Image.alpha_composite(image, glow)
    draw = ImageDraw.Draw(image)

    # contact shadow
    shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((165, 126, 860, 974), radius=95, fill=(0, 0, 0, 105))
    image = Image.alpha_composite(image, shadow.filter(ImageFilter.GaussianBlur(28)))
    draw = ImageDraw.Draw(image)

    # Lid and its screen.
    rounded(draw, (176, 72, 848, 448), 70, BODY, INK, 24)
    rounded(draw, (232, 118, 792, 402), 38, INK)
    draw_top_screen(draw, (254, 136, 770, 383))
    draw.ellipse((492, 88, 532, 108), fill=INK)
    draw.ellipse((500, 93, 508, 101), fill=SKY)
    draw.arc((229, 124, 795, 425), 18, 162, fill=(255, 252, 239), width=4)

    # Hinge.
    rounded(draw, (280, 424, 744, 493), 22, BODY_SHADE, INK, 20)
    draw.line((304, 441, 720, 441), fill=(245, 238, 220), width=8)

    # Lower half.
    rounded(draw, (154, 474, 870, 946), 76, BODY, INK, 24)
    rounded(draw, (173, 495, 851, 929), 62, (247, 240, 222))
    # little shade at the top edge of the lower shell
    draw.rectangle((222, 497, 801, 522), fill=(223, 215, 195))

    # Bottom screen.
    rounded(draw, (326, 536, 708, 772), 28, INK, INK, 18)
    rounded(draw, (330, 540, 704, 768), 22, (14, 49, 70))
    rounded(draw, (351, 559, 683, 750), 16, (22, 86, 107))
    draw.ellipse((529, 583, 625, 679), outline=(83, 208, 211), width=9)
    draw.ellipse((553, 607, 601, 655), outline=(242, 180, 62), width=8)
    draw.line((528, 582, 627, 679), fill=(92, 192, 201), width=3)
    rounded(draw, (382, 696, 495, 730), 16, (75, 180, 190))
    rounded(draw, (537, 696, 651, 730), 16, (242, 180, 62))

    # D-pad.
    rounded(draw, (245, 790, 357, 918), 16, INK)
    rounded(draw, (281, 804, 321, 904), 9, (40, 66, 83))
    rounded(draw, (258, 827, 344, 881), 9, (40, 66, 83))
    draw.ellipse((296, 846, 306, 856), fill=INK)

    # Face buttons: a small colored cross rather than a logo.
    for x, y, color in ((757, 817, (111, 192, 211)), (795, 855, (100, 181, 126)),
                        (757, 893, (235, 189, 82)), (719, 855, (209, 109, 108))):
        draw.ellipse((x - 24, y - 24, x + 24, y + 24), fill=INK)
        draw.ellipse((x - 17, y - 17, x + 17, y + 17), fill=color)
        draw.arc((x - 14, y - 14, x + 14, y + 14), 200, 330, fill=(250, 249, 238), width=3)

    # Start/select and tiny speaker slots.
    rounded(draw, (474, 860, 526, 878), 9, (219, 209, 185), INK, 4)
    rounded(draw, (542, 860, 594, 878), 9, (219, 209, 185), INK, 4)
    for at in range(3):
        draw.line((423 + at * 9, 854, 420 + at * 9, 868), fill=INK, width=4)
    draw.arc((620, 810, 760, 910), 20, 160, fill=(252, 248, 233), width=3)

    # A touch of rim lighting.
    draw.arc((154, 474, 870, 946), 200, 338, fill=(255, 252, 239), width=5)
    return image


def store_icon():
    art = device_image().resize((512, 512), Image.Resampling.LANCZOS)
    art.convert("RGB").save(ROOT / "store" / "icon.png", optimize=True)


def store_cover():
    width, height = 1920, 1080
    cover = gradient((width, height), (7, 27, 41), (13, 95, 95)).convert("RGBA")
    glow = Image.new("RGBA", cover.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((60, -120, 980, 1150), fill=(68, 199, 190, 45))
    cover = Image.alpha_composite(cover, glow.filter(ImageFilter.GaussianBlur(90)))

    # Icon card on the left.
    icon = device_image().resize((830, 830), Image.Resampling.LANCZOS)
    mask = Image.new("L", icon.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 829, 829), radius=132, fill=255)
    shadow = Image.new("RGBA", cover.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((98, 161, 940, 1000), radius=132, fill=(0, 0, 0, 150))
    cover = Image.alpha_composite(cover, shadow.filter(ImageFilter.GaussianBlur(30)))
    cover.paste(icon, (96, 125), mask)

    draw = ImageDraw.Draw(cover)
    title = font(162, 650)
    subtitle = font(63, 550)
    body = font(50, 400)
    small = font(37, 400)
    badge = font(46, 650)

    # Warm rule and version badge.
    draw.rectangle((1012, 169, 1848, 174), fill=ACCENT)
    rounded(draw, (1012, 221, 1294, 301), 40, ACCENT)
    draw.text((1042, 227), "v0.7.5", font=badge, fill=INK)

    draw.text((1004, 330), "Pocket", font=title, fill=(250, 247, 232))
    draw.text((1004, 496), "Native", font=title, fill=(250, 247, 232))
    draw.text((1012, 688), "3DS 游戏 · 中文界面", font=subtitle, fill=(246, 193, 81))
    draw.text((1012, 793), "在 Gizlet OS 掌机上本地运行", font=body, fill=(211, 232, 229))
    draw.text((1012, 866), "支持本地构建与中文管理界面", font=body, fill=(211, 232, 229))
    draw.rectangle((1012, 967, 1848, 969), fill=(45, 101, 109))
    draw.text((1012, 988), "非官方社区移植 · 不含游戏数据", font=small, fill=(143, 190, 190))
    cover.convert("RGB").save(ROOT / "store" / "cover.png", optimize=True)


if __name__ == "__main__":
    store_icon()
    store_cover()
