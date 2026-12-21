"""Draw the two moving pictures in the README: the title and the size chart.

    python src/media.py path/to/DelaGothicOne-Regular.ttf

The typeface is Dela Gothic One, from Google Fonts.
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine import C, bump, ease, finish, over, seg
from states import RIG, Scene

ROOT = Path(__file__).resolve().parent.parent
FRAMES = 60
INK, PERIWINKLE, TEAL = (8, 8, 15), (174, 187, 232), (115, 236, 220)

# ---------- title ----------
W, H, GROUND = 1440, 470, 408
CAP, LEFT, OUTLINE = 126, 84, 7
# pose, letter it belongs to, shift from that letter's centre, scale, order (0 behind letters)
CAST = [
    ("diagonal1", 0, 10, 0.80, 1),
    ("alternate", 2, 0, 0.80, 1),
    ("text", 3, 4, 0.80, 1),
    ("move", 5, 0, 0.86, 1),
    ("vertical", 6, 40, 0.86, 1),
]


def actor(job):
    """One pose without its pointer symbol, as premultiplied frames cropped to C x C."""
    pose, scale = job
    cv2.setNumThreads(1)
    scene = Scene(pose)
    scene.sym.draw = lambda layer, *a, **k: layer
    scene.push = lambda *a, **k: None
    size, out = round(C * scale), []
    for i in range(FRAMES):
        back, figure, front = scene.frame(i / FRAMES)
        flat = over(over(back, figure), front)
        out.append(cv2.resize(flat, (size, size), interpolation=cv2.INTER_AREA))
    return pose, out


def lay(canvas, picture, x, y):
    h, w = picture.shape[:2]
    x, y = round(x), round(y)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    part = picture[y0 - y : y1 - y, x0 - x : x1 - x]
    view = canvas[y0:y1, x0:x1]
    view *= 1 - part[..., 3:]
    view += part[..., :3]


def premultiplied(image):
    a = np.asarray(image.convert("RGBA")).astype(np.float32) / 255
    a = a.copy()
    a[..., :3] *= a[..., 3:]
    return a


def letters(font_path):
    """Every letter as its own picture, so each one can give under a landing."""
    k = 3
    font = ImageFont.truetype(font_path, 1000)
    box = font.getbbox("E")
    font = ImageFont.truetype(font_path, round(1000 * CAP * k / (box[3] - box[1])))
    stroke, pad, x, out = OUTLINE * k, 14 * k, LEFT, []
    for ch in "WANDERER":
        b = font.getbbox(ch)
        w, h = b[2] - b[0], b[3] - b[1]
        im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad))
        d = ImageDraw.Draw(im)
        d.text(
            (pad - b[0], pad - b[1]),
            ch,
            font=font,
            fill="white",
            stroke_width=stroke,
            stroke_fill=INK,
        )
        if ch == "A":  # the up arrow from the set stands in for the A
            im = arrow_letter(w, h, pad, stroke)
        out.append((im, x, w / k, pad / k))
        x += w / k
    spare = W - LEFT - x
    step = spare / (len(out) - 1)
    return [(im, x + i * step, w, p) for i, (im, x, w, p) in enumerate(out)], k


def arrow_letter(w, h, pad, stroke):
    im = Image.new("L", ((w + 2 * pad), (h + 2 * pad)))
    cx, top, bottom = pad + w / 2, pad, pad + h
    r = h * 0.09
    outline = []
    points = [
        (cx, top + r),
        (pad + w - r, bottom - r),
        (cx, bottom - r - h * 0.15),
        (pad + r, bottom - r),
    ]
    for i, (x, y) in enumerate(points):
        nx, ny = points[(i + 1) % 4]
        outline += [
            (x + (nx - x) * t, y + (ny - y) * t) for t in np.linspace(0, 1, 60, endpoint=False)
        ]
    d = ImageDraw.Draw(im)
    d.polygon(points, fill=255)
    for x, y in outline:
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    fill = np.asarray(im)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * stroke + 1, 2 * stroke + 1))
    edge = cv2.dilate(fill, kernel)
    rgba = np.zeros((*fill.shape, 4), np.uint8)
    a = (fill / 255)[..., None]
    rgba[..., :3] = np.array(PERIWINKLE) * a + np.array(INK) * (1 - a)
    rgba[..., 3] = edge
    return Image.fromarray(rgba)


def title(font_path, cast):
    glyphs, k = letters(font_path)
    small = ImageFont.truetype(font_path, 26)
    frames = []
    for i in range(FRAMES):
        t = i / FRAMES
        canvas = np.empty((H, W, 3), np.float32)
        canvas[:] = np.array((139, 154, 214), np.float32) / 255
        canvas[GROUND:] = np.array(INK, np.float32) / 255
        tops = []
        for n, (im, x, w, pad) in enumerate(glyphs):
            give = 0.10 * bump(t, 0.50, 0.075) if n == 2 else 0
            lift = 0.0
            picture = im
            if n == 1:  # the arrow fires twice per loop, like it does in the real cursor
                u = (2 * t) % 1
                beat = ease(seg(u, 0, 0.30)) * (1 - ease(seg(u, 0.42, 0.95)))
                lift = 12 * beat
                rgba = np.asarray(im).astype(np.float32)
                light = np.clip((rgba[..., 2:3] - 60) / 170, 0, 1) * 0.8 * beat
                rgba[..., :3] = rgba[..., :3] * (1 - light) + np.array(TEAL) * light
                picture = Image.fromarray(rgba.astype(np.uint8))
            width = round(picture.width / k * (1 + give * 0.5))
            height = round(picture.height / k * (1 - give))
            flat = cv2.resize(premultiplied(picture), (width, height), interpolation=cv2.INTER_AREA)
            y = GROUND - OUTLINE + 1 - (height - pad) - lift
            lay(canvas, flat, x + w / 2 - width / 2, y)
            tops.append(y + pad - OUTLINE)
        for pose, n, dx, scale, _ in CAST:
            rig = RIG[pose]
            x = glyphs[n][1] + glyphs[n][2] / 2 + dx
            foot = (rig["feet"] - rig["org"][1]) * scale
            middle = (rig["neck"][0] - rig["org"][0]) * scale
            hover = 20 if pose == "move" else -3
            lay(canvas, cast[pose][i], x - middle, tops[n] - foot - hover)
        im = Image.fromarray((np.clip(canvas, 0, 1) * 255 + 0.5).astype(np.uint8))
        d = ImageDraw.Draw(im)
        y = (GROUND + H) / 2 + 1
        d.text((LEFT - 8, y), "cursors", font=small, fill="white", anchor="lm")
        d.text((W - LEFT + 8, y), "Windows  Linux  macOS", font=small, fill=PERIWINKLE, anchor="rm")
        frames.append(im)
    return frames


# ---------- size chart ----------
def sizes(font_path):
    label = ImageFont.truetype(font_path, 19)
    scales = {32: 1.35, 48: 1.12, 64: 1.12, 96: 1.0}
    scene, frames = Scene("normal"), []
    cw, ch = 760, 170
    for i in range(FRAMES):
        im = Image.new("RGB", (cw, ch), "white")
        d = ImageDraw.Draw(im)
        d.rectangle((cw // 2, 0, cw, ch), fill=(24, 26, 33))
        x = 28
        for size, scale in scales.items():
            pointer = Image.fromarray(finish(*scene.frame(i / FRAMES, scale), size))
            for half, ink in ((0, (60, 66, 82)), (cw // 2, (190, 199, 220))):
                im.paste(pointer, (x + half, 118 - size), pointer)
                d.text((x + half + size / 2, 143), str(size), font=label, fill=ink, anchor="mm")
            x += size + 28
        frames.append(im)
    return frames


def save(name, frames, quality):
    path = ROOT / "media" / name
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=50,
        loop=0,
        quality=quality,
        method=4,
    )
    print(name, frames[0].size, f"{path.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        chart = pool.submit(sizes, sys.argv[1])
        cast = dict(pool.map(actor, [(p, s) for p, _, _, s, _ in CAST]))
        save("title.webp", title(sys.argv[1], cast), 84)
        save("sizes.webp", chart.result(), 88)
