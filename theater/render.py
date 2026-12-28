"""Draw the workshop stage from config.json (roles) and data.json (commits).  python render.py [output]"""
import json
import math
import random
import struct
import sys
from functools import lru_cache
from pathlib import Path

from PIL import GifImagePlugin, Image, ImageChops, ImageDraw, ImageFont

import people

HERE = Path(__file__).parent
INK, WH, GR, GL = (18, 18, 26), (240, 246, 248), (84, 96, 112), (146, 160, 176)
TE, TL = (45, 212, 191), (160, 255, 240)
W, H, SCALE, N, MS = 512, 290, 2, 240, 80
BG, SLAB, SLABL, SLABD = (9, 14, 21), (36, 50, 64), (62, 82, 100), (22, 33, 44)
DIM, TEXT, TD = (112, 136, 154), (230, 240, 243), (18, 118, 112)
AMBER, RED, GREEN, BLUE = (255, 184, 92), (255, 92, 92), (112, 240, 150), (104, 160, 246)
M, ML, MD = (62, 78, 96), (104, 124, 144), (36, 47, 60)
ROOM_H, FLOOR = 112, 99                # room height, floor level inside a room
ROOMS = {                              # x, y, width
    "network": (3, 36, 166), "windows": (173, 36, 166), "security": (343, 36, 166),
    "linux": (3, 158, 120), "aws": (127, 158, 120), "dev": (251, 158, 258),
}
WALL = {"network": (22, 42, 52), "windows": (24, 38, 60), "security": (40, 32, 46), "linux": (16, 28, 50), "aws": (16, 28, 50), "dev": (42, 40, 48)}
OFFSET = {"network": 0, "windows": 31, "security": 57, "linux": 20, "aws": 74, "dev": 44}
POSE = {("network", "a"): "plug", ("network", "b"): "point", ("windows", "a"): "type", ("windows", "b"): "plug",
        ("security", "a"): "check", ("security", "b"): "type"}
CONDUIT = 153

F7 = ImageFont.truetype(str(HERE / "fonts/Galmuri7.ttf"), 8)
F11 = ImageFont.truetype(str(HERE / "fonts/Galmuri11-Bold.ttf"), 12)


def pen(im):
    d = ImageDraw.Draw(im, "RGBA" if im.mode == "RGB" else None)
    d.fontmode = "1"
    return d


def wide(s, f=F7):
    return round(f.getlength(s))


def wrap(text, width, lines=2):
    out, words = [], text.split()
    while words and len(out) < lines:
        line = words.pop(0)
        while words and wide(line + " " + words[0]) <= width:
            line += " " + words.pop(0)
        out.append(line)
    if words or any(wide(x) > width for x in out):
        tail = out[-1] + ("…" if words else "")
        while wide(tail) > width:
            tail = tail[:-2].rstrip() + "…"
        out[-1] = tail
    return out


# ── equipment ─────────────────────────────────────────────────
def rack(d, x, f, t, on, cables=None):
    d.rectangle((x, f - 62, x + 31, f - 1), fill=MD, outline=ML)
    d.line((x + 1, f - 61, x + 30, f - 61), fill=SLABL)
    for i in range(9):
        y = f - 58 + i * 6
        d.rectangle((x + 3, y, x + 28, y + 4), fill=M)
        d.line((x + 3, y, x + 28, y), fill=(80, 98, 118))
        for j in range(3):
            lit = (t // 6 + i * 5 + j * 3) % 7 < 4 if on else (i + j) % 3 == 0
            d.point((x + 6 + j * 2, y + 2), fill=(GREEN if j else TE) if lit else (30, 62, 66))
        for j in range(5):
            d.point((x + 16 + j * 2, y + 2), fill=MD)
    if cables:
        for i, c in enumerate(cables):
            y = f - 53 + i * 6
            d.arc((x - 5 - i % 2 * 2, y, x + 8, y + 14), 80, 280, fill=c)
        if on:
            d.rectangle((x + 1, f - 27, x + 5, f - 24), fill=TL if (t // 4) % 2 else TE)


def screen(d, x, f, t, on, kind):
    """A large standing display. Each role shows its own content."""
    d.rectangle((x + 17, f - 22, x + 22, f - 3), fill=M)
    d.rectangle((x + 9, f - 3, x + 30, f - 1), fill=ML)
    d.rectangle((x, f - 60, x + 39, f - 22), fill=INK, outline=ML)
    d.rectangle((x + 2, f - 58, x + 37, f - 24), fill=(10, 34, 42))
    ox, oy = x + 2, f - 58
    if kind == "topology":
        nodes = [(18, 5), (8, 15), (28, 15), (4, 27), (13, 27), (24, 27), (32, 27)]
        links = [(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
        for a, b in links:
            d.line((ox + nodes[a][0], oy + nodes[a][1], ox + nodes[b][0], oy + nodes[b][1]), fill=(40, 122, 128))
        for i, (nx, ny) in enumerate(nodes):
            r = 3 if i < 3 else 2
            d.rectangle((ox + nx - r, oy + ny - r + 1, ox + nx + r, oy + ny + r - 1), fill=BLUE if i == 0 else TE if i < 3 else GL)
        if on:
            a, b = [(3, 1), (1, 0), (0, 2), (2, 6)][t // 6 % 4]
            q = (t % 6) / 6
            px, py = (nodes[a][k] + (nodes[b][k] - nodes[a][k]) * q for k in (0, 1))
            d.rectangle((ox + round(px) - 1, oy + round(py) - 1, ox + round(px) + 1, oy + round(py) + 1), fill=AMBER)
    elif kind == "shield":
        d.polygon([(ox + 5, oy + 5), (ox + 11, oy + 3), (ox + 17, oy + 5), (ox + 17, oy + 14), (ox + 11, oy + 21), (ox + 5, oy + 14)], fill=(158, 46, 62), outline=AMBER)
        d.line((ox + 8, oy + 11, ox + 10, oy + 14), fill=WH)
        d.line((ox + 10, oy + 14, ox + 14, oy + 8), fill=WH)
        k = (t // 10) % 6 if on else 5
        for i in range(5):
            d.rectangle((ox + 21, oy + 3 + i * 5, ox + 23, oy + 5 + i * 5), fill=GREEN if i < k else (50, 66, 74))
            d.line((ox + 26, oy + 4 + i * 5, ox + 33, oy + 4 + i * 5), fill=GL if i < k else (50, 66, 74))
        d.rectangle((ox + 3, oy + 29, ox + 32, oy + 31), fill=(34, 54, 62))
        d.rectangle((ox + 3, oy + 29, ox + 3 + round(29 * min(1, k / 5)), oy + 31), fill=TE)
    elif kind == "terminal":
        for i, n in enumerate((14, 22, 9, 26, 17)):
            d.line((ox + 3, oy + 4 + i * 5, ox + 5, oy + 4 + i * 5), fill=GREEN)
            d.line((ox + 7, oy + 4 + i * 5, ox + 7 + n, oy + 4 + i * 5), fill=GL)
        d.rectangle((ox + 3, oy + 28, ox + 5, oy + 31), fill=GREEN)
    elif kind == "cloud":
        d.ellipse((ox + 8, oy + 5, ox + 20, oy + 17), fill=GL)
        d.ellipse((ox + 15, oy + 3, ox + 27, oy + 17), fill=GL)
        d.rectangle((ox + 6, oy + 12, ox + 30, oy + 18), fill=GL)
        for nx in (8, 18, 28):
            d.line((ox + nx, oy + 19, ox + nx, oy + 25), fill=BLUE)
            d.rectangle((ox + nx - 3, oy + 25, ox + nx + 3, oy + 31), fill=BLUE)


def desk(d, x, f, t, on, kind):
    d.rectangle((x, f - 21, x + 35, f - 19), fill=(166, 118, 74))
    d.line((x, f - 21, x + 35, f - 21), fill=(204, 154, 104))
    d.rectangle((x + 2, f - 18, x + 4, f - 1), fill=M)
    d.rectangle((x + 22, f - 18, x + 33, f - 1), fill=M, outline=MD)
    d.line((x + 24, f - 12, x + 31, f - 12), fill=ML)
    d.rectangle((x + 1, f - 23, x + 9, f - 22), fill=GL)
    d.rectangle((x + 19, f - 24, x + 24, f - 22), fill=M)
    d.rectangle((x + 8, f - 47, x + 35, f - 25), fill=INK, outline=ML)
    d.rectangle((x + 10, f - 45, x + 33, f - 27), fill=(14, 40, 66) if kind == "tree" else (48, 20, 32))
    if kind == "tree":                                             # organizational units
        for i, (ind, n) in enumerate(((0, 9), (3, 12), (6, 9), (6, 11), (3, 8))):
            hot = on and (t // 8) % 5 == i
            d.rectangle((x + 12 + ind, f - 43 + i * 3, x + 13 + ind, f - 42 + i * 3), fill=AMBER)
            d.line((x + 15 + ind, f - 42 + i * 3, x + 14 + ind + n, f - 42 + i * 3), fill=TL if hot else (130, 176, 236))
    else:                                                          # policy switches
        for i in range(4):
            y, lit = f - 43 + i * 4, not on or (t // 12) % 5 > i
            d.line((x + 12, y + 1, x + 22, y + 1), fill=GL)
            d.rectangle((x + 25, y, x + 31, y + 2), fill=(70, 76, 90))
            d.rectangle((x + 29 if lit else x + 25, y, x + 31 if lit else x + 27, y + 2), fill=GREEN if lit else RED)


def props(d, role, x, f, t, on):
    """Two spots per room, a and b. on is the one in use."""
    if role == "network":
        rack(d, x + 46, f, t, on == "a", ((74, 142, 255), AMBER, (74, 142, 255), TE, (74, 142, 255)))
        screen(d, x + 123, f, t, on == "b", "topology")
    elif role == "windows":
        desk(d, x + 46, f, t, on == "a", "tree")
        rack(d, x + 126, f, t, on == "b")
    elif role == "security":
        screen(d, x + 54, f, t, on == "a", "shield")
        desk(d, x + 124, f, t, on == "b", "policy")
    elif role == "linux":
        screen(d, x + 52, f, 0, False, "terminal")
        d.rectangle((x + 97, f - 40, x + 114, f - 1), fill=MD, outline=ML)
        for i in range(5):
            d.rectangle((x + 100, f - 36 + i * 7, x + 111, f - 32 + i * 7), fill=M)
    elif role == "aws":
        screen(d, x + 52, f, 0, False, "cloud")
        for i in range(3):
            d.rectangle((x + 97, f - 13 - i * 13, x + 114, f - 3 - i * 13), fill=M, outline=ML)


def blueprint(layer, x0, y0):
    """Equipment that is not built yet appears only as a blueprint outline."""
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    src, dst = layer.load(), out.load()
    for y in range(1, layer.height):
        for x in range(1, layer.width):
            p = src[x, y]
            if p != src[x - 1, y] or p != src[x, y - 1]:
                edge = (p[3] == 0) != (src[x - 1, y][3] == 0) or (p[3] == 0) != (src[x, y - 1][3] == 0)
                if edge or (x + y) % 4 < 3:
                    dst[x, y] = (140, 186, 255, 255) if edge else (98, 146, 226, 255)
    return out


# ── rooms ──────────────────────────────────────────────────
class Room:
    def __init__(self, role, cfg):
        self.role, self.cfg = role, cfg
        self.x, self.y, self.w = ROOMS[role]
        self.f = self.y + FLOOR
        self.built = cfg.get("status") != "planned"
        self.tasks = cfg["tasks"][:3]
        self.slot = N // len(self.tasks)

    def foot(self, at):
        return self.x + (26 if at == "a" else 103)

    def at(self, frame):
        g = (frame + OFFSET[self.role]) % N
        s = g // self.slot
        u = g - s * self.slot
        task, prev = self.tasks[s], self.tasks[s - 1]
        x0, x1 = self.foot(prev["at"]), self.foot(task["at"])
        walk = 22 if x0 != x1 else 0
        if u < walk:
            return dict(x=round(x0 + (x1 - x0) * u / walk), pose="walk", t=u, flip=x1 < x0, on=None, task=None, u=0, p=0)
        end = self.slot - 20
        done = task.get("done", self.built)
        if u >= end and done:
            pose = "done"
        elif not self.built:
            pose = "plan"
        else:
            pose = POSE.get((self.role, task["at"]), "type" if s % 2 else "point")
        return dict(x=x1, pose=pose, t=g, flip=False, on=task["at"], task=task, u=u - walk, p=min(1, (u - walk) / (end - walk)))


@lru_cache(maxsize=None)
def sprite(role, pose, t, flip):
    return people.draw(role, pose, t, flip)


def place(im, role, s, f):
    sp = sprite(role, s["pose"], s["t"], s["flip"])
    fx = people.CELL[0] - 1 - people.FOOT[0] if s["flip"] else people.FOOT[0]
    im.paste(sp, (s["x"] * SCALE - fx, f * SCALE - people.FOOT[1]), sp)


def bubble(d, x, y, lines, chars, x0, x1, tone=TE):
    w, h = max(wide(s) for s in lines) + 9, 10 * len(lines) + 3
    left, top = max(x0 + 2, min(x1 - 3 - w, x - w // 2)), y - h
    d.rectangle((left + 1, top, left + w - 1, top + h), fill=(238, 246, 245))
    d.rectangle((left, top + 1, left + w, top + h - 1), fill=(238, 246, 245))
    d.line((left + 1, top + h, left + w - 1, top + h), fill=tone)
    tip = max(left + 5, min(left + w - 5, x))
    d.polygon([(tip - 2, top + h), (tip + 2, top + h), (tip, top + h + 2)], fill=tone)
    for i, s in enumerate(lines):
        if chars <= 0:
            break
        d.text((left + 5, top + 3 + i * 10), s[:chars], font=F7, fill=(18, 34, 44))
        chars -= len(s)


def shell(d, role, name, note, built):
    x, y, w = ROOMS[role]
    f, r = y + FLOOR, x + w - 1
    d.rectangle((x, y, r, y + ROOM_H - 1), fill=SLABD)
    d.rectangle((x + 1, y + 1, r - 1, f), fill=WALL[role])
    if built:
        c = tuple(v + 7 for v in WALL[role])
        for px in range(x + 10, r - 4, 26):                        # wall panels
            d.line((px, y + 8, px, f), fill=c)
        d.line((x + 1, y + 52, r - 1, y + 52), fill=c)
        d.rectangle((x + 1, y + 4, r - 1, y + 5), fill=tuple(v + 18 for v in WALL[role]))
    else:
        for gx in range(x + 7, r, 8):
            d.line((gx, y + 1, gx, f), fill=(24, 40, 68))
        for gy in range(y + 7, f, 8):
            d.line((x + 1, gy, r - 1, gy), fill=(24, 40, 68))
    d.rectangle((x + 1, f, r - 1, y + ROOM_H - 2), fill=SLAB)
    d.line((x + 1, f, r - 1, f), fill=SLABL)
    col = TE if built else BLUE
    d.rectangle((x + 4, f + 4, x + 6, f + 8), fill=col)
    d.text((x + 10, f + 3), name, font=F7, fill=TEXT)
    d.text((r - 4 - wide(note), f + 3), note, font=F7, fill=col)


def office(d, x, f):
    """Fixed parts of the dev room: window, chair, desk, plant."""
    d.rectangle((x + 8, f - 88, x + 40, f - 52), fill=(18, 28, 54), outline=(150, 140, 128))
    for i, (sx, sy) in enumerate(((13, 80), (22, 84), (33, 76), (29, 70))):
        d.point((x + sx, f - sy), fill=WH if i % 2 else GL)
    for bx, bh in ((10, 10), (17, 16), (25, 8), (32, 13)):
        d.rectangle((x + bx, f - 53 - bh, x + bx + 5, f - 53), fill=(32, 44, 74))
        d.point([(x + bx + 1, f - 50 - bh), (x + bx + 3, f - 56)], fill=AMBER)
    d.line((x + 24, f - 88, x + 24, f - 52), fill=(150, 140, 128))
    # chair
    d.rectangle((x + 34, f - 34, x + 37, f - 13), fill=(46, 50, 62), outline=INK)
    d.rectangle((x + 34, f - 13, x + 52, f - 10), fill=(46, 50, 62), outline=INK)
    d.line((x + 43, f - 9, x + 43, f - 4), fill=GR, width=2)
    d.line((x + 35, f - 3, x + 51, f - 3), fill=GR, width=2)
    # desk, monitors, coffee
    d.rectangle((x + 62, f - 21, x + 141, f - 18), fill=(166, 118, 74))
    d.line((x + 62, f - 21, x + 141, f - 21), fill=(208, 158, 108))
    d.rectangle((x + 74, f - 17, x + 76, f - 1), fill=(120, 82, 52))
    d.rectangle((x + 120, f - 17, x + 139, f - 1), fill=(140, 98, 62), outline=(104, 70, 44))
    d.line((x + 123, f - 9, x + 136, f - 9), fill=(104, 70, 44))
    d.point([(x + 129, f - 13), (x + 129, f - 5)], fill=(232, 200, 150))
    d.rectangle((x + 134, f - 29, x + 139, f - 22), fill=WH)
    d.rectangle((x + 134, f - 30, x + 139, f - 29), fill=INK)
    d.rectangle((x + 134, f - 26, x + 139, f - 24), fill=(176, 126, 82))
    for mx, mw in ((79, 25), (106, 25)):
        d.rectangle((x + mx + 10, f - 25, x + mx + 14, f - 22), fill=M)
        d.rectangle((x + mx, f - 47, x + mx + mw, f - 26), fill=INK, outline=ML)
    # plant
    d.rectangle((x + 246, f - 11, x + 254, f - 1), fill=(206, 196, 182), outline=INK)
    for lx, ly in ((243, 24), (248, 30), (253, 26), (246, 20), (251, 18)):
        d.line((x + 250, f - 12, x + lx, f - ly), fill=(52, 150, 92), width=2)
        d.ellipse((x + lx - 2, f - ly - 3, x + lx + 2, f - ly + 1), fill=(84, 190, 116))


def mascot(d, x, f, t):
    """The red panda from the profile picture keeps watch by the desk."""
    o, b, c = (206, 116, 58), (104, 46, 28), (250, 238, 220)
    w = 1 if (t // 10) % 2 else 0
    for i, col in enumerate((o, b, o, b, c)):
        d.rectangle((x - 5 - i * 2, f - 4 - i * 2 - (w if i > 1 else 0), x - 2 - i * 2, f - 1 - i * 2 - (w if i > 1 else 0)), fill=col)
    d.rectangle((x - 2, f - 9, x + 7, f - 1), fill=(44, 50, 62))
    d.rectangle((x - 2, f - 2, x + 7, f - 1), fill=b)
    d.rectangle((x - 3, f - 19, x + 9, f - 9), fill=o)
    for ex in (x - 4, x + 7):
        d.rectangle((ex, f - 22, ex + 3, f - 18), fill=c)
        d.rectangle((ex + 1, f - 21, ex + 2, f - 18), fill=b)
    d.rectangle((x - 3, f - 13, x + 9, f - 10), fill=c)
    for ex in (x, x + 6):
        d.rectangle((ex - 1, f - 16, ex + 1, f - 12), fill=b)
        if t % 60 < 56:
            d.rectangle((ex, f - 15, ex, f - 14), fill=INK)
        d.point((ex, f - 17), fill=c)
    d.point((x + 3, f - 13), fill=INK)
    d.line((x - 1, f - 9, x + 6, f - 9), fill=TE)


def dev_live(d, x, f, t, s, feed, cfg, data):
    """Code on the monitors and the wall board."""
    rnd = random.Random(3)
    rows = [(rnd.choice((0, 2, 4)), rnd.randint(5, 15), rnd.choice((TL, GL, AMBER, BLUE))) for _ in range(12)]
    for i in range(6):
        ind, n, c = rows[(i + t // 8) % 12]
        d.line((x + 82 + ind, f - 44 + i * 3, x + 82 + ind + n, f - 44 + i * 3), fill=c)
    ox, oy = x + 108, f - 45
    for a, b in (((11, 3), (5, 9)), ((11, 3), (17, 9)), ((5, 9), (17, 9)), ((5, 9), (3, 15)), ((17, 9), (19, 15)), ((5, 9), (9, 15))):
        d.line((ox + a[0], oy + a[1], ox + b[0], oy + b[1]), fill=(40, 122, 128))
    for nx, ny in ((11, 3), (5, 9), (17, 9), (3, 15), (19, 15), (9, 15)):
        d.rectangle((ox + nx - 1, oy + ny - 1, ox + nx + 1, oy + ny + 1), fill=TE)
    bx, by = x + 160, f - 90
    d.rectangle((bx, by, bx + 90, by + 54), fill=(12, 22, 30), outline=ML)
    d.text((bx + 5, by + 4), "Recent commits", font=F7, fill=TE)
    for i, r in enumerate(feed):
        yy, hot = by + 16 + i * 12, s["i"] == i
        if hot:
            d.rectangle((bx + 2, yy - 2, bx + 88, yy + 9), fill=(22, 62, 68))
        name = cfg["labels"].get(r["repo"], r["repo"])
        while wide(name) > 50:
            name = name[:-2] + "…"
        d.text((bx + 5, yy), name, font=F7, fill=TEXT if hot else DIM)
        d.text((bx + 86 - wide(r["date"]), yy), r["date"], font=F7, fill=TE if hot else DIM)


def dev_at(frame, feed):
    g = (frame + OFFSET["dev"]) % N
    if not feed:
        return dict(i=-1, u=0, pose="sit", t=g, flip=False)
    n = N // len(feed)
    i, u = divmod(g, n)
    return dict(i=i, u=u, pose="sitdone" if u >= n - 18 else "sit", t=g, flip=False)


# ── scene ─────────────────────────────────────────────────
def backdrop(cfg, data, rooms):
    im = Image.new("RGB", (W, H), BG)
    d = pen(im)
    title = Image.new("L", (wide(cfg["title"], F11) + 2, 16), 0)
    td = ImageDraw.Draw(title)
    td.fontmode = "1"
    td.text((0, 0), cfg["title"], font=F11, fill=255)
    title = title.crop(title.getbbox())
    title = title.resize((title.width * 2, title.height * 2), Image.NEAREST)
    im.paste((24, 84, 86), (5, 8), title)
    im.paste(TEXT, (4, 6), title)
    tx = title.width + 14
    d.text((tx, 9), cfg["tagline"], font=F7, fill=TE)
    d.text((tx, 20), cfg["focus"], font=F7, fill=DIM)
    for i, (c, s) in enumerate(((TE, "Completed lab"), (BLUE, "Planned"))):
        y = 9 + i * 11
        lx = W - 6 - max(wide("Completed lab"), wide("Planned"))
        d.rectangle((lx - 7, y + 2, lx - 5, y + 6), fill=c)
        d.text((lx, y), s, font=F7, fill=GL)
    d.line((8, CONDUIT, W - 9, CONDUIT), fill=(28, 78, 82))
    for r in rooms:
        shell(d, r.role, r.cfg["name"], r.cfg["note"], r.built)
        d.line((r.x + r.w // 2, CONDUIT - 4, r.x + r.w // 2, CONDUIT + 4), fill=(28, 78, 82))
        if not r.built:
            layer = Image.new("RGBA", (r.w, FLOOR), (0, 0, 0, 0))
            props(ImageDraw.Draw(layer), r.role, 0, FLOOR, 0, None)
            layer = blueprint(layer, r.x, r.y)
            im.paste(layer, (r.x, r.y), layer)
    shell(d, "dev", "Dev", "Public repo commits", True)
    x, y, w = ROOMS["dev"]
    office(d, x, y + FLOOR)
    k = data["recent30"]
    left = f"{data['repos']} public repos · {data['commits']} commits · Last 30 days: {k['build']} build, {k['fix']} fix, {k['docs']} docs, {k['ship']} ship"
    d.text((4, H - 13), left, font=F7, fill=DIM)
    s = "Updated " + data["updated"]
    d.text((W - 4 - wide(s), H - 13), s, font=F7, fill=DIM)
    return im


def frame(t, base, rooms, feed, cfg, data):
    im = base.copy()
    d = pen(im)
    talk, cast = [], []
    for r in rooms:
        s = r.at(t)
        if r.built:
            for at in ("a", "b") if r.w > 140 else ("a",):                                  # ceiling lamps
                lx, on = r.foot(at) + 18, s["on"] == at
                if on:
                    d.polygon([(lx - 9, r.y + 7), (lx + 9, r.y + 7), (lx + 38, r.f - 1), (lx - 38, r.f - 1)], fill=(190, 240, 236, 20))
                d.rectangle((lx - 10, r.y + 5, lx + 10, r.y + 6), fill=TL if on else SLABL)
            props(d, r.role, r.x, r.f, t, s["on"])
        d.line((s["x"] - 12, r.f, s["x"] + 10, r.f), fill=SLABD)
        cast.append((r.role, s, r.f))
        if s["task"]:
            talk.append((s["x"] + 1, r.f - 69, wrap(s["task"]["text"], r.w - 16), s["u"], r.x, r.x + r.w, TE if r.built else BLUE))
        # finished work travels along the conduit to the dev room
        g = (t + OFFSET[r.role]) % N
        for i, task in enumerate(r.tasks):
            age = (g - (i + 1) * r.slot) % N
            if task.get("done", r.built) and age < 60:
                x0, x1 = r.x + r.w // 2, ROOMS["dev"][0] + 129
                q, n = age * 8, abs(x1 - x0) + 5
                for j in range(4):
                    v = q - j * 5
                    if 0 <= v <= n:
                        px = x0 + (1 if x1 > x0 else -1) * min(v, abs(x1 - x0))
                        py = CONDUIT + max(0, v - abs(x1 - x0))
                        c = (235, 255, 252) if j == 0 else TE if j < 3 else TD
                        d.rectangle((px - 1, py - 1, px + (1 if j < 2 else 0), py + (1 if j < 2 else 0)), fill=c)
    x, y, w = ROOMS["dev"]
    f, s = y + FLOOR, dev_at(t, feed)
    s["x"] = x + 47
    dev_live(d, x, f, t, s, feed, cfg, data)
    mascot(d, x + 157, f, t)
    cast.append(("dev", s, f))
    if s["i"] >= 0:
        talk.append((x + 50, f - 68, wrap(clean(feed[s["i"]]["message"]), 140), s["u"], x, x + 158, TE))
    # people keep twice the detail of the stage, speech bubbles go on top of them
    im = im.resize((W * SCALE, H * SCALE), Image.NEAREST)
    for role, s, f in cast:
        place(im, role, s, f)
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = pen(top)
    for tx, ty, lines, u, x0, x1, tone in talk:
        bubble(d, tx, ty, lines, u * 2 + 2, x0, x1, tone)
    top = top.resize(im.size, Image.NEAREST)
    im.paste(top, (0, 0), top)
    return im


CREW = (("network", "point", "Network"), ("windows", "type", "Windows"), ("security", "check", "Security"),
        ("linux", "plan", "Linux"), ("aws", "plan", "AWS"), ("dev", "idle", "Dev"))


def crew_bar():
    """Six small characters in a bar that closes the stage at the bottom."""
    w, h, floor, scale = W * SCALE, 120, 88, .66
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    cell = (w - 12) / 6
    for i, (role, pose, name) in enumerate(CREW):
        a, b = round(6 + i * cell) + (2 if i else 0), round(6 + (i + 1) * cell) - (3 if i < 5 else 1)
        d.rectangle((a, 2, b, h - 7), fill=(22, 33, 44))
        d.rectangle((a + 2, 4, b - 2, floor), fill=(24, 40, 54))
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
        text = Image.new("L", (round(F7.getlength(name)) + 2, 16), 0)
        t = ImageDraw.Draw(text)
        t.fontmode = "1"
        t.text((0, 0), name, font=F7, fill=255)
        text = text.crop(text.getbbox())
        text = text.resize((text.width * 2, text.height * 2), Image.NEAREST)
        im.paste((230, 240, 243), (mid - text.width // 2, floor + 6), text)
    return im


def write_gif(out, seq):
    """Store only the pixels that changed. Colour 255 means transparent."""
    colors = (seq[0].getpalette() + [0] * 768)[:768]
    with open(out, "wb") as fp:
        fp.write(b"GIF89a" + struct.pack("<HH", *seq[0].size) + b"\xf7\xff\x00" + bytes(colors))
        fp.write(b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00")
        prev = None
        for im in seq:
            im = Image.frombytes("L", im.size, im.tobytes())
            box, cut = (0, 0) + im.size, im
            if prev is not None:
                same = ImageChops.difference(im, prev).point(lambda v: 0 if v else 255)
                box = ImageChops.invert(same).getbbox() or (0, 0, 1, 1)
                cut = im.copy()
                cut.paste(255, (0, 0), same)
                cut = cut.crop(box)
            cut = cut.convert("P")
            for block in GifImagePlugin.getdata(cut, box[:2], duration=MS, disposal=1, transparency=255):
                fp.write(block)
            prev = im
        fp.write(b";")


def clean(message):
    """Drop a prefix such as 'docs: '."""
    head, sep, rest = message.partition(": ")
    return rest if sep and " " not in head and rest else message


def main():
    cfg = json.loads((HERE / "config.json").read_text("utf-8"))
    data = json.loads((HERE / "data.json").read_text("utf-8"))
    out = Path(sys.argv[1] if len(sys.argv) > 1 else HERE.parent / "assets" / "theater.gif")
    rooms = [Room(r, cfg["roles"][r]) for r in ROOMS if r != "dev"]
    feed = [dict(repo=x["repo"], **x["replay"][-1]) for x in data["lanes"] if x["replay"]]
    base = backdrop(cfg, data, rooms)
    bar = crew_bar()
    shots = []
    for t in range(N):
        shot = Image.new("RGB", (W * SCALE, H * SCALE + bar.height))
        shot.paste(frame(t, base, rooms, feed, cfg, data), (0, 0))
        shot.paste(bar, (0, H * SCALE))
        shots.append(shot)
    w, h = shots[0].size
    atlas = Image.new("RGB", (w * 3, h * 2))                       # one palette for every frame keeps colours steady
    for i in range(6):
        atlas.paste(shots[i * 40 + 12], (i % 3 * w, i // 3 * h))
    pal = atlas.quantize(255, method=Image.Quantize.MAXCOVERAGE, kmeans=2, dither=Image.Dither.NONE)
    seq = [s.quantize(palette=pal, dither=Image.Dither.NONE) for s in shots]
    out.parent.mkdir(parents=True, exist_ok=True)
    write_gif(out, seq)
    print(out, f"{out.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
