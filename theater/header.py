"""Draw the two link buttons and the small character strip.  python theater/header.py

Only needed after changing a label, a colour or a character.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import people

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
SMALL = ImageFont.truetype(str(HERE / "fonts/Galmuri7.ttf"), 8)
BIG = ImageFont.truetype(str(HERE / "fonts/Galmuri11-Bold.ttf"), 24)

HOUSE = """
......##......
.....####..##.
....######.##.
...##########.
..##########..
.############.
##############
..##########..
..####..####..
..####..####..
..####..####..
..####..####.."""
FOLDER = """
..............
.#####........
#######.......
##############
##############
..............
##############
##############
##############
##############
##############
.############."""
BUTTONS = {
    # name: title, subtitle, icon, face, light edge, dark edge, text, side of the gap
    "home": ("홈페이지", "UNSEEN 포트폴리오 보기", HOUSE, (255, 200, 48), (255, 232, 140), (196, 124, 12), (44, 28, 8), "left"),
    "repos": ("저장소", "공개 프로젝트 모두 보기", FOLDER, (255, 92, 92), (255, 168, 156), (170, 36, 62), (255, 255, 255), "right"),
}


def button(name):
    title, sub, icon, face, light, dark, ink, side = BUTTONS[name]
    w, h = 256, 48
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    x0, x1 = (0, w - 4) if side == "left" else (3, w - 1)          # both halves leave the gap in the middle
    d.rounded_rectangle((x0, 0, x1, h - 1), 4, fill=dark)
    d.rounded_rectangle((x0, 0, x1, h - 6), 4, fill=face)
    d.line((x0 + 4, 1, x1 - 4, 1), fill=light)
    d.line((x0 + 1, 4, x0 + 1, h - 11), fill=light)
    for y, row in enumerate(icon.strip("\n").split("\n")):
        for x, c in enumerate(row):
            if c == "#":
                d.rectangle((x0 + 16 + x * 2, 9 + y * 2, x0 + 17 + x * 2, 10 + y * 2), fill=ink)
    d.text((x0 + 56, 4), title, font=BIG, fill=ink)
    d.text((x0 + 57, 31), sub, font=SMALL, fill=ink)
    for i in range(6):                                             # arrow
        for y in (15 + i, 26 - i):
            d.rectangle((x1 - 24 + i * 2, y, x1 - 21 + i * 2, y), fill=ink)
    im.resize((w * 2, h * 2), Image.NEAREST).save(OUT / f"button-{name}.png")


CREW = (("network", "point", "Network"), ("windows", "type", "Windows"), ("security", "check", "Security"),
        ("linux", "plan", "Linux"), ("aws", "plan", "AWS"), ("dev", "idle", "Dev"))


def strip():
    """Six small characters in a bar as wide as the stage."""
    w, h, floor, scale = 1024, 124, 92, .66
    im = Image.new("RGB", (w, h), (9, 14, 21))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    cell = (w - 12) / 6
    for i, (role, pose, name) in enumerate(CREW):
        a, b = round(6 + i * cell) + (2 if i else 0), round(6 + (i + 1) * cell) - (3 if i < 5 else 1)
        d.rectangle((a, 6, b, h - 7), fill=(22, 33, 44))
        d.rectangle((a + 2, 8, b - 2, floor), fill=(24, 40, 54))
        d.rectangle((a + 2, floor, b - 2, h - 9), fill=(36, 50, 64))
        d.rectangle((a + 2, floor, b - 2, floor + 1), fill=(62, 82, 100))
        sp = people.draw(role, pose, 12)
        size = round(sp.width * scale), round(sp.height * scale)
        # shrink colour and outline together, then keep the edge hard
        sp = sp.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
        sp.putalpha(sp.getchannel("A").point(lambda v: 255 if v > 110 else 0))
        box = sp.getbbox()
        sp = sp.crop(box)
        mid = (a + b) // 2
        im.paste(sp, (mid - sp.width // 2, floor - sp.height + 1), sp)
        text = Image.new("L", (round(SMALL.getlength(name)) + 2, 16), 0)
        t = ImageDraw.Draw(text)
        t.fontmode = "1"
        t.text((0, 0), name, font=SMALL, fill=255)
        text = text.crop(text.getbbox())
        text = text.resize((text.width * 2, text.height * 2), Image.NEAREST)
        im.paste((230, 240, 243), (mid - text.width // 2, floor + 6), text)
    im.save(OUT / "crew-strip.png")


if __name__ == "__main__":
    for n in BUTTONS:
        button(n)
    strip()
