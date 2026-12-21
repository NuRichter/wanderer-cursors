"""Draw the ten second story in the README, where he regrets sending a letter.

    python src/story.py path/to/DelaGothicOne-Regular.ttf

The typeface is Dela Gothic One, from Google Fonts.
"""

import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

from engine import C, finish
from states import FRAMES, Scene

ROOT = Path(__file__).resolve().parent.parent
W, H, BAR, K = 960, 520, 48, 2
POINTER = 160
INK, PERIWINKLE, SKY = (8, 8, 15), (174, 187, 232), (139, 154, 214)
TEAL, PAPER, GREY = (115, 236, 220), (240, 243, 252), (206, 210, 222)
LETTER = "I am not cute."

# The window, relative to its top left corner.
WIN = (560, 330)
FIELD = (32, 118, 496, 70)
SEND, UNSEND = (32, 232, 150, 58), (200, 232, 180, 58)
HOME = (120, 44)

# pose, first frame, where the pointer is by the end of it, frames it needs to get there
SHOTS = [
    ("normal", 0, (430, 204), 28),
    ("text", 28, (430, 204), 1),
    ("normal", 76, (284, 318), 13),
    ("link", 89, (284, 318), 1),
    ("busy", 104, (284, 318), 1),
    ("normal", 138, (474, 320), 12),
    ("unavailable", 150, (474, 320), 1),
    ("normal", 180, (330, 74), 12),
    ("move", 192, (560, 104), 13),
    ("normal", 212, (742, 290), 14),
]
START, END = (742, 290), 228
CLICK, SENT, THROW = 98, 138, 205
OPENING = 24  # the file starts here, so a paused picture shows an open window


def ease(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


def pop(t):
    """Grow from nothing, go a little too far, settle."""
    if t <= 0:
        return 0
    return 1 - math.exp(-6 * t) * math.cos(9 * t) if t < 1 else 1


def acting(pose):
    cv2.setNumThreads(1)
    scene, out = Scene(pose), []
    for i in range(FRAMES[pose]):
        layers = scene.frame(i / FRAMES[pose], 1.12)
        spot = (scene.hot[0] * POINTER / C, scene.hot[1] * POINTER / C)
        out.append((Image.fromarray(finish(*layers, POINTER)), spot))
    return pose, out


def pointer_at(f):
    """Which pose is on, how long it has been on, and where the pointer is."""
    here, now = START, None
    for pose, first, to, need in SHOTS:
        if f < first:
            break
        t = ease((f - first) / need)
        bend = math.sin(math.pi * t) * 0.08
        x = here[0] + (to[0] - here[0]) * t + (to[1] - here[1]) * bend
        y = here[1] + (to[1] - here[1]) * t - (to[0] - here[0]) * bend
        now, here = (pose, f - first, (x, y)), to
    return now


class Pen:
    def __init__(self, size, font_path):
        self.image = Image.new("RGBA", (size[0] * K, size[1] * K))
        self.draw = ImageDraw.Draw(self.image)
        self.font_path = font_path

    def box(self, x, y, w, h, fill, r=14, line=4, ink=INK):
        self.draw.rounded_rectangle(
            [v * K for v in (x, y, x + w, y + h)], r * K, fill, ink, line * K
        )

    def text(self, x, y, words, size, fill=INK, anchor="lm"):
        font = ImageFont.truetype(self.font_path, size * K)
        self.draw.text((x * K, y * K), words, font=font, fill=fill, anchor=anchor)
        return font.getlength(words) / K


def window(f, font_path):
    pen = Pen((WIN[0] + 8, WIN[1] + 8), font_path)
    pen.box(4, 4, *WIN, "white", r=20, line=5)
    pen.box(4, 4, WIN[0], 56, PERIWINKLE, r=20, line=5)
    pen.draw.rectangle([v * K for v in (9, 36, WIN[0] - 1, 56)], PERIWINKLE)
    pen.draw.rectangle([v * K for v in (6, 55, WIN[0] + 2, 60)], INK)
    pen.text(32, 32, "New letter", 21)
    pen.text(32, 90, "To", 17, (120, 128, 155))
    pen.text(66, 90, "Traveler", 17)

    x, y, w, h = FIELD
    writing = 28 <= f < 76
    pen.box(x, y, w, h, "white" if writing else PAPER)
    typed = LETTER[: max(0, int((f - 34) / 2.5))]
    end = x + 22 + pen.text(x + 22, y + h / 2, typed, 25)
    if writing and (f // 7) % 2 == 0:
        pen.draw.rectangle([v * K for v in (end + 4, y + 18, end + 8, y + h - 18)], INK)

    x, y, w, h = SEND
    pressed = 5 if CLICK <= f < CLICK + 4 else 0
    busy, sent = CLICK + 4 <= f < SENT, f >= SENT
    pen.box(x, y + 6, w, h, INK, line=1)
    pen.box(x, y + pressed, w, h, PAPER if busy or sent else TEAL)
    if busy:
        share = ease((f - CLICK - 4) / (SENT - CLICK - 8))
        if share * (w - 20) > 14:
            pen.box(x + 10, y + 21, share * (w - 20), h - 42, TEAL, r=7, line=1, ink=TEAL)
    else:
        pen.text(x + w / 2, y + h / 2 + pressed, "Sent" if sent else "Send", 21, anchor="mm")

    if sent:
        x, y, w, h = UNSEND
        shake = f - 156
        x += 7 * math.sin(shake * 1.7) * math.exp(-shake / 7) if shake >= 0 else 0
        grow = pop((f - SENT) / 14)
        cx, cy = x + w / 2, y + h / 2
        if grow > 0.2:
            pen.box(
                cx - w * grow / 2, cy - h * grow / 2, w * grow, h * grow, GREY, ink=(120, 126, 145)
            )
            pen.text(cx, cy, "Unsend", max(1, round(21 * grow)), (120, 126, 145), "mm")
    return pen.image


def frame(job):
    f, font_path, sprites = job
    stage = Image.new("RGBA", (W * K, H * K), SKY)
    grow = pop((f - 2) / 16)
    x, y, turn = HOME[0], HOME[1], 0
    if f >= SHOTS[8][1]:
        grab, now = pointer_at(SHOTS[8][1])[2], pointer_at(min(f, THROW))[2]
        x, y = x + now[0] - grab[0], y + now[1] - grab[1]
        turn = -4 * ease((f - SHOTS[8][1]) / 8)
        late = max(0, f - THROW)
        x, y, turn = x + 26 * late + 3.2 * late**2, y - 5 * late, turn - 1.2 * late
    if grow > 0.03 and x < W:
        page = window(f, font_path)
        size = (round(page.width * grow), round(page.height * (2 * grow - grow * grow)))
        page = page.resize(size, Image.LANCZOS) if grow != 1 else page
        cx, cy = (x + WIN[0] / 2) * K, (y + WIN[1] / 2) * K
        page = page.rotate(turn, Image.BICUBIC, expand=True) if turn else page
        layer = Image.new("RGBA", stage.size)
        layer.paste(page, (round(cx - page.width / 2), round(cy - page.height / 2)))
        stage = Image.alpha_composite(stage, layer)

    pen = Pen((W, BAR), font_path)
    pen.draw.rectangle([0, 0, W * K, BAR * K], INK)
    pose, age, spot = pointer_at(f)
    at = 40
    for name in ("Normal", "Text", "Link", "Busy", "Unavailable", "Move"):
        on = name.lower() == pose
        at += pen.text(at, BAR / 2, name, 18, "white" if on else (74, 82, 122)) + 34
    stage.paste(pen.image, (0, (H - BAR) * K))

    stage = stage.resize((W, H), Image.LANCZOS)
    pointer, hot = sprites
    layer = Image.new("RGBA", stage.size)
    layer.paste(pointer, (round(spot[0] - hot[0]), round(spot[1] - hot[1])))
    return Image.alpha_composite(stage, layer).convert("RGB")


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as pool:
        cast = dict(pool.map(acting, dict.fromkeys(s[0] for s in SHOTS)))
        jobs = []
        for f in range(END):
            pose, age, _ = pointer_at(f)
            jobs.append((f, sys.argv[1], cast[pose][age % len(cast[pose])]))
        frames = list(pool.map(frame, jobs, chunksize=6))
    frames = frames[OPENING:] + frames[:OPENING]
    path = ROOT / "media" / "story.webp"
    frames[0].save(
        path, save_all=True, append_images=frames[1:], duration=50, loop=0, quality=82, method=4
    )
    print(path.name, len(frames), "frames", f"{path.stat().st_size / 1e6:.2f} MB")
