"""Engineer sprites, cut from the character sheet in sprites.png.

Each row is a role and each column a pose. Small shifts of a few pixels
(breathing, typing hands, a mirrored stride, blinking) bring the poses to life.
Sprites are drawn at twice the stage resolution to keep the face detail.
"""
from pathlib import Path

from PIL import Image, ImageDraw

CELL = (148, 136)
FOOT = (60, 132)
ROWS = {
    "dev": ("idle", "walk", "sit", "sitdone"),
    "network": ("idle", "walk", "plug", "point"),
    "windows": ("idle", "walk", "type", "done"),
    "security": ("idle", "walk", "check", "type"),
    "linux": ("idle", "walk", "plan", "done"),
    "aws": ("idle", "walk", "plan", "done"),
}
# A pose a role was not drawn in falls back to its closest one.
CLOSEST = {"plug": ("type",), "type": ("plug", "plan"), "point": ("check", "plan", "type"), "done": ("idle",), "plan": ("idle",)}
INK = (24, 20, 28, 255)
EYES = {"dev": (40, 0), "network": (39, 1), "linux": (40, 0), "aws": (39, 1)}   # top and x offset, bare-eyed roles only
WAIST = 84
HIP = {"network": 110, "linux": 110, "aws": 110}                  # below the tool pouch, 100 without one

_sheet = Image.open(Path(__file__).parent / "sprites.png").convert("RGBA")


def _cell(role, pose):
    names = ROWS[role]
    if pose not in names:
        pose = next((p for p in CLOSEST.get(pose, ()) if p in names), "idle")
    x, y = names.index(pose) * CELL[0], list(ROWS).index(role) * CELL[1]
    return _sheet.crop((x, y, x + CELL[0], y + CELL[1])), pose


def _shift(im, box, dx, dy):
    """Move a region over itself, so no gap opens behind it."""
    part = im.crop(box)
    im.alpha_composite(part, (box[0] + dx, box[1] + dy))


def _mirror_legs(im, hip):
    """The other half of the stride: swap the legs under the same body."""
    legs = im.crop((0, hip, CELL[0], CELL[1]))
    row = legs.crop((0, 0, CELL[0], 6)).getbbox() or (40, 0, 80, 6)
    mid = row[0] + row[2]
    flipped = Image.new("RGBA", legs.size, (0, 0, 0, 0))
    turned = legs.transpose(Image.FLIP_LEFT_RIGHT)
    flipped.paste(turned, (mid - CELL[0], 0))
    im.paste(Image.new("RGBA", legs.size, (0, 0, 0, 0)), (0, hip))
    im.paste(flipped, (0, hip))


def draw(role, pose, t, flip=False):
    if pose == "walk":
        step = t % 12 // 3
        im, _ = _cell(role, "walk" if step % 2 == 0 else "idle")
        if step == 2:
            _mirror_legs(im, HIP.get(role, 100))
    else:
        im, pose = _cell(role, pose)
        if role in EYES and pose in ("idle", "sit", "plug", "point", "plan") and t % 60 in (40, 41):
            _blink(im, *EYES[role])
        if pose in ("sit", "type") and t % 4 < 2:
            _shift(im, (92, 70, CELL[0], 90), 0, -1)
        elif pose == "plug" and t % 16 < 8:
            _shift(im, (92, 66, CELL[0], 90), 2, 0)
        elif pose == "point" and t % 12 < 6:
            _shift(im, (92, 50, CELL[0], 84), 0, -2)
        elif pose == "check" and t % 20 < 10:
            _shift(im, (94, 40, CELL[0], 82), 0, -1)
        elif pose in ("idle", "plan", "done", "sitdone") and t % 24 < 12:
            top = im.crop((0, 0, CELL[0], WAIST))
            im.paste((0, 0, 0, 0), (0, 0, CELL[0], 1))
            im.paste(top, (0, 1))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def _blink(im, y, dx):
    d = ImageDraw.Draw(im)
    for x0, x1 in ((55 + dx, 64 + dx), (73 + dx, 81 + dx)):
        skin = im.getpixel((x0 + 4, y + 11))
        d.rectangle((x0, y, x1, y + 8), fill=skin)
        d.rectangle((x0 + 1, y + 5, x1 - 1, y + 6), fill=INK)
