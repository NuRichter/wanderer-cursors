"""Puppet rig, wind effects and compositing.

Every pose is one flat drawing. The rig bends it with a displacement field, so
breath, hair, cloth and joints move without redrawing a line. Coordinates are in
pixels of the original 468x311 cell. The master canvas is C x C, drawn at M times
that size and scaled down per cursor size.
"""

import math
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as nd

ART = Path(__file__).resolve().parent.parent / "art"
M = 4
C = 288
R = C * M
TAU = 2 * math.pi
TEAL = (0.49, 0.93, 0.86)
TEAL_D = (0.10, 0.60, 0.62)
PERI = (0.68, 0.73, 0.91)
INK = (0.03, 0.03, 0.06)
WHITE = (1, 1, 1)


# ---------- easing ----------
def sm(x, a=0.0, b=1.0):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def wrap(d):
    return (d + 0.5) % 1 - 0.5


def bump(t, c, w):
    d = abs(wrap(t - c)) / w
    return 0.0 if d >= 1 else (math.cos(math.pi * d) + 1) / 2


def seg(t, a, b):
    return min(max((t - a) / (b - a), 0.0), 1.0)


def ease(x):
    return x * x * x * (x * (6 * x - 15) + 10)


def back(x, s=1.9):
    x = x - 1
    return 1 + (s + 1) * x**3 + s * x * x


def breath(t):  # slow inhale, quicker exhale
    t %= 1
    return (
        math.sin(math.pi * (t / 0.56 - 0.5))
        if t < 0.56
        else math.sin(math.pi * (0.5 - (t - 0.56) / 0.44))
    )


def blink(t, *cs, w=0.036):
    v = 0.0
    for c in cs:
        d = wrap(t - c)
        v = max(v, 1 - sm(-d, w * 0.35, w * 1.0) if d < 0 else 1 - sm(d, w * 0.55, w * 2.0))
    return float(v)


# ---------- layers (premultiplied float RGBA) ----------
def new():
    return np.zeros((R, R, 4), np.float32)


def over(dst, src):
    if isinstance(src, tuple):  # flat colour through a uint8 mask, only inside its bbox
        m, col, a = src
        x, y, w, h = cv2.boundingRect(m)
        if w == 0:
            return dst
        k = (m[y : y + h, x : x + w].astype(np.float32) * (a / 255))[..., None]
        d = dst[y : y + h, x : x + w]
        d *= 1 - k
        d += k * np.array((*col, 1.0), np.float32)
        return dst
    dst *= 1 - src[..., 3:]
    dst += src
    return dst


def solid(mask, col, a=1.0):
    return (mask, col, float(a))


def pt(P):
    return np.round(np.asarray(P, np.float32) * M * 16).astype(np.int32)


def poly_mask(polys):
    m = np.zeros((R, R), np.uint8)
    for p in polys:
        cv2.fillPoly(m, [pt(p).reshape(-1, 1, 2)], 255, cv2.LINE_AA, 4)
    return m


def ribbon_poly(P, W):
    P = np.asarray(P, float)
    W = np.asarray(W, float)
    d = np.gradient(P, axis=0)
    n = np.c_[-d[:, 1], d[:, 0]]
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
    return np.r_[P + n * W[:, None] / 2, (P - n * W[:, None] / 2)[::-1]]


def ribbon(L, P, W, a=1.0, core=TEAL, edge=TEAL_D, ew=1.6, hi=True):
    """tapered wind stroke: dark edge so it reads on white, bright core so it reads on black"""
    if a <= 0.01 or len(P) < 3:
        return L
    W = np.asarray(W, float)
    over(
        L,
        solid(
            poly_mask([ribbon_poly(P, np.maximum(W + 2 * ew * np.clip(W / 3, 0, 1), 0.05))]),
            edge,
            a,
        ),
    )
    over(L, solid(poly_mask([ribbon_poly(P, np.maximum(W, 0.05))]), core, a))
    if hi:
        over(L, solid(poly_mask([ribbon_poly(P, np.maximum(W * 0.38, 0.03))]), WHITE, a * 0.85))
    return L


def star(L, x, y, r, a=1.0, col=WHITE, edge=TEAL_D, rot=0.0, k=0.17, ew=1.7):
    if r <= 0.4 or a <= 0.01:
        return L

    def S(r):
        return [
            (
                x + math.cos(rot + i * TAU / 8 - TAU / 4) * (r if i % 2 == 0 else r * k),
                y + math.sin(rot + i * TAU / 8 - TAU / 4) * (r if i % 2 == 0 else r * k),
            )
            for i in range(8)
        ]

    m = poly_mask([S(r)])
    k2 = int(ew * M) * 2 + 1
    bx, by, bw, bh = cv2.boundingRect(m)
    if bw == 0:
        return L
    e = np.zeros_like(m)
    q = k2 + 2
    Y0, X0 = max(by - q, 0), max(bx - q, 0)
    Y1, X1 = min(by + bh + q, R), min(bx + bw + q, R)
    e[Y0:Y1, X0:X1] = cv2.dilate(
        m[Y0:Y1, X0:X1], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k2, k2))
    )
    over(L, solid(e, edge, a))
    return over(L, solid(m, col, a))


def glow(L, x, y, r, col, a):
    if a <= 0.01:
        return L
    x, y, r = x * M, y * M, r * M
    x0, x1, y0, y1 = int(max(x - r, 0)), int(min(x + r, R)), int(max(y - r, 0)), int(min(y + r, R))
    if x1 <= x0 or y1 <= y0:
        return L
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1) ** 2 * a
    s = L[y0:y1, x0:x1]
    s *= 1 - m[..., None]
    for i in range(3):
        s[..., i] += m * col[i]
    s[..., 3] += m
    return L


# ---------- character ----------
def load(n):
    c = cv2.imread(str(n), -1).astype(np.float32) / 255
    c = c[..., [2, 1, 0, 3]].copy()
    return c


def quad(P, u):
    P = np.asarray(P, float)
    u = u[:, None]
    return P[0] * (1 - u) * (1 - 2 * u) + P[1] * 4 * u * (1 - u) + P[2] * u * (2 * u - 1)


class Char:
    def __init__(self, name, rig):
        self.im = load(ART / f"{name}_char.png")
        self.r = rig
        self.cache = {}
        self.ox, self.oy = rig["org"]
        yy, xx = np.mgrid[0:C, 0:C].astype(np.float32)
        self.X = xx + 0.5
        self.Y = yy + 0.5  # canvas px

    def lids(self, cs):
        """cs: closure per eye"""
        key = tuple(round(c * 8) / 8 for c in cs)
        if key in self.cache:
            return self.cache[key]
        im = self.im.copy()
        H, W = im.shape[:2]
        for (lash, shut, th), c, inner in zip(self.r.get("eyes", []), key, ("R", "L")):
            if c <= 0:
                continue
            ue = np.linspace(-0.10 if inner == "L" else 0.0, 1.0 if inner == "L" else 1.10, 44)
            u = np.linspace(0, 1, 44)
            A = quad(lash, ue)
            B = quad(shut, ue)
            K0 = A * (1 - c) + B * c
            K = quad(lash, u) * (1 - c) + quad(shut, u) * c
            mid = quad(shut, np.array([0.5]))[0]
            src = self.im[..., :3]

            def skin(x, y, ry):
                x, y = int(x * 4), int(y * 4)
                p = src[y - ry : y + ry, x - 26 : x + 26].reshape(-1, 3)
                p = p[(p[:, 0] > 0.86) & (p.min(1) > 0.60)]
                return np.median(p, 0) if len(p) > 30 else None

            lo = skin(mid[0], mid[1] + 7.0, 10)
            hi = skin(
                quad(lash, np.array([0.5]))[0][0],
                quad(lash, np.array([0.5]))[0][1] - th * 0.62 - 3.5,
                9,
            )
            lo = np.array([0.995, 0.90, 0.845]) if lo is None else lo
            hi = lo if hi is None else hi * 0.6 + lo * 0.4
            top = A.copy()
            top[:, 1] -= th * 0.70
            bot = K0.copy()
            bot[:, 1] += 3.8 * sm(u, 0, 0.2) * sm(1 - u, 0, 0.2) if c >= 0.95 else 0
            m = np.zeros((H, W), np.uint8)

            def q(P):
                return np.round(P * 4 * 16).astype(np.int32).reshape(-1, 1, 2)

            cv2.fillPoly(m, [q(np.r_[top, bot[::-1]])], 255, cv2.LINE_AA, 4)
            a = cv2.GaussianBlur(m, (0, 0), 2.2).astype(np.float32)[..., None] / 255
            y0, y1 = top[:, 1].min() * 4, bot[:, 1].max() * 4
            v = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1)[:, None, None].astype(np.float32)
            im[..., :3] = im[..., :3] * (1 - a) + (hi * (1 - v) + lo * v) * a
            prof = sm(u, -0.15, 0.35) if inner == "L" else sm(1 - u, -0.15, 0.35)
            wd = th * (0.30 + 0.62 * prof) * (1 - 0.12 * c)
            big = np.zeros((H * 2, W * 2), np.uint8)
            cv2.fillPoly(
                big,
                [np.round(ribbon_poly(K, wd) * 8 * 16).astype(np.int32).reshape(-1, 1, 2)],
                255,
                cv2.LINE_AA,
                4,
            )
            for e in (0, -1):
                cv2.circle(
                    big,
                    tuple(np.round(K[e] * 8 * 16).astype(int).tolist()),
                    int(wd[e] * 4 * 16),
                    255,
                    -1,
                    cv2.LINE_AA,
                    4,
                )
            a = (
                cv2.GaussianBlur(
                    cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA), (0, 0), 0.9
                ).astype(np.float32)[..., None]
                / 255
            )
            im[..., :3] = im[..., :3] * (1 - a) + np.array(INK) * a
        self.cache[key] = im
        return im

    def disp(self, x, y, p):
        """displacement (crop px) of the local rig at crop coords"""
        r = self.r
        nx, ny = r["neck"]
        fy = r["feet"]
        u = np.clip((fy - y) / (fy - ny), 0, 1)
        dx = (
            p.get("chest", 0) * (x - nx) * np.exp(-(((u - 0.72) / 0.3) ** 2))
            + p.get("lean", 0) * u**1.6
        )
        dy = -p.get("br", 0) * u
        # head: rigid about the neck, cut along a tilted line, soft blend
        a = math.radians(r.get("cut", 0))
        sd = -(x - nx) * (-math.sin(a)) - (y - ny) * math.cos(a)
        wh = sm(sd, -9, 8)
        th = math.radians(p.get("head", 0))
        cx, cy = x - nx, y - ny
        c, sn = math.cos(th), math.sin(th)
        dx = dx + wh * (cx * (c - 1) - cy * sn + p.get("hx", 0))
        dy = dy + wh * (cx * sn + cy * (c - 1) + p.get("hy", 0))
        # hair: outer locks lag behind and whip more toward the tips
        hc, hy, hr = r["hair"]
        lat = (x - hc) / hr
        s2 = np.clip((y - hy) / (ny - hy), 0, 1.25)
        wl = wh * sm(np.abs(lat), 0.42, 1.0) * s2**1.5
        A = p.get("hair", 0)
        ph = p.get("hph", 0.0)
        dx = dx + wl * A * np.sin(TAU * ph - 1.1 * s2 - 0.5 * lat) + wl * p.get("gust", 0)
        dy = dy + wl * (
            0.30 * A * np.cos(TAU * ph - 1.1 * s2) * np.sign(lat)
            - 0.35 * abs(p.get("gust", 0)) * sm(s2, 0.4, 1.1)
        )
        # cloth hems
        for hx0, hy0, rx, ry, side in r.get("cloth", []):
            w = np.exp(-(((x - hx0) / rx) ** 2) - ((y - hy0) / ry) ** 2)
            q = (
                p.get("cloth", 0) * math.sin(TAU * p.get("hph", 0) - 1.7 - side * 0.5)
                + p.get("gust", 0) * 0.8
            )
            dx = dx + w * q
            dy = dy - w * abs(q) * 0.35
        for bx, by, rx, ry, px, py, ang, tx, ty in p.get("bones", []):
            w = 1 - sm(np.hypot((x - bx) / rx, (y - by) / ry), 0.55, 1.0)
            an = math.radians(ang)
            qx, qy = x - px, y - py
            dx = dx + w * (qx * (math.cos(an) - 1) - qy * math.sin(an) + tx)
            dy = dy + w * (qx * math.sin(an) + qy * (math.cos(an) - 1) + ty)
        return dx, dy

    def G(self, p):
        sq = p.get("sq", 0)
        return p.get("gx", 0), p.get("gy", 0), 1 - sq * 0.65, 1 + sq, math.radians(p.get("rot", 0))

    def fwd(self, x, y, p):
        dx, dy = self.disp(np.float32(x), np.float32(y), p)
        x = x + float(dx)
        y = y + float(dy)
        gx, gy, sx, sy, ro = self.G(p)
        fx, fy = self.r.get("fx", self.r["neck"][0]), self.r["feet"]
        X, Y = (x - fx) * sx, (y - fy) * sy
        c, k = math.cos(ro), math.sin(ro)
        return X * c - Y * k + fx + gx - self.ox, X * k + Y * c + fy + gy - self.oy

    def render(self, p):
        im = self.lids(p.get("eyes", (0, 0))) if self.r.get("eyes") else self.im
        gx, gy, sx, sy, ro = self.G(p)
        fx, fy = self.r.get("fx", self.r["neck"][0]), self.r["feet"]
        x = self.X + self.ox - fx - gx
        y = self.Y + self.oy - fy - gy
        c, k = math.cos(-ro), math.sin(-ro)
        x, y = (x * c - y * k) / sx + fx, (x * k + y * c) / sy + fy
        dx, dy = self.disp(x, y, p)
        dx2, dy2 = self.disp(x - dx, y - dy, p)  # one fixed-point step -> true inverse warp
        mx = (
            cv2.resize((x - dx2).astype(np.float32), (R, R), interpolation=cv2.INTER_LINEAR) * 4
            - 0.5
        )
        my = (
            cv2.resize((y - dy2).astype(np.float32), (R, R), interpolation=cv2.INTER_LINEAR) * 4
            - 0.5
        )
        o = cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        o[..., :3] *= o[..., 3:]
        return o


def tint(L, x, y, rx, ry, col, a):
    """soft colour wash clipped to a layer's alpha (blush, screen light, vision glow)"""
    if a <= 0.005:
        return L
    x0, x1 = int(max((x - rx) * M, 0)), int(min((x + rx) * M, R))
    y0, y1 = int(max((y - ry) * M, 0)), int(min((y + ry) * M, R))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = np.clip(1 - np.hypot((xx / M - x) / rx, (yy / M - y) / ry), 0, 1)
    m = (m * m * (3 - 2 * m) * a)[..., None]
    s = L[y0:y1, x0:x1]
    s[..., :3] = s[..., :3] * (1 - m) + np.array(col, np.float32) * s[..., 3:] * m
    return L


# ---------- symbols ----------
class Sym:
    def __init__(self, name, org):
        im = load(ART / f"{name}_sym.png")
        self.org = org
        self.shift = (0.0, 0.0)
        lab, k = nd.label(im[..., 3] > 0.4, np.ones((3, 3)))
        self.parts = []
        for i, o in enumerate(nd.find_objects(lab), 1):
            if (lab[o] == i).sum() < 800:
                continue
            y0, y1, x0, x1 = (
                max(o[0].start - 10, 0),
                o[0].stop + 10,
                max(o[1].start - 10, 0),
                o[1].stop + 10,
            )
            c = im[y0:y1, x0:x1].copy()
            c[..., 3] *= nd.binary_dilation(lab[y0:y1, x0:x1] == i, iterations=5)
            f = (
                np.clip((c[..., 2] - 0.55) / 0.2, 0, 1)
                * np.clip((c[..., 0] - 0.35) / 0.2, 0, 1)
                * c[..., 3]
            )
            self.parts.append(
                dict(
                    im=c,
                    fill=cv2.GaussianBlur(f, (0, 0), 0.8),
                    x0=x0 / 4,
                    y0=y0 / 4,
                    cx=(o[1].start + o[1].stop) / 8,
                    cy=(o[0].start + o[0].stop) / 8,
                )
            )

    def draw(
        self,
        L,
        i=0,
        piv=None,
        rot=0.0,
        sx=1.0,
        sy=None,
        dx=0.0,
        dy=0.0,
        tcol=None,
        ta=0.0,
        shine=None,
        alpha=1.0,
        opt=1.0,
        free=False,
    ):
        if not free:
            dx += self.shift[0]
            dy += self.shift[1]
        q = self.parts[i]
        sy = sx if sy is None else sy
        px, py = piv or (q["cx"], q["cy"])
        sx *= opt
        sy *= opt
        im = q["im"].copy()
        f = q["fill"][..., None]
        if ta > 0:
            im[..., :3] = im[..., :3] * (1 - f * ta) + np.array(tcol, np.float32) * f * ta
        if shine is not None and 0 < shine < 1:
            h, w = im.shape[:2]
            yy, xx = np.mgrid[0:h, 0:w]
            d = (xx + yy * 0.55) / (w + h * 0.55)
            b = np.exp(-(((d - (shine * 1.5 - 0.25)) / 0.085) ** 2))[..., None] * f * 0.95
            im[..., :3] = im[..., :3] * (1 - b) + b
        im[..., :3] *= im[..., 3:]
        a = math.radians(rot)
        c, k = math.cos(a), math.sin(a)
        A = np.array([[c * sx, -k * sy], [k * sx, c * sy]])
        o = np.array([q["x0"] - px, q["y0"] - py])
        t = (A @ o + np.array([px + dx - self.org[0], py + dy - self.org[1]])) * M
        h, w = im.shape[:2]
        co = (A * M / 4) @ np.array([[0, w, 0, w], [0, 0, h, h]], float) + t[:, None]
        x0, y0 = np.maximum(np.floor(co.min(1)).astype(int) - 2, 0)
        x1, y1 = np.minimum(np.ceil(co.max(1)).astype(int) + 2, R)
        if x1 <= x0 or y1 <= y0:
            return L
        A2 = np.c_[A * M / 4, t - np.array([x0, y0])].astype(np.float32)
        big = (
            cv2.warpAffine(
                im,
                A2,
                (int(x1 - x0), int(y1 - y0)),
                flags=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_CONSTANT,
            )
            * alpha
        )
        d = L[y0:y1, x0:x1]
        d *= 1 - big[..., 3:]
        d += big
        return L


# ---------- output ----------
def finish(back, fig, front, size, rim=1.0):
    """fig gets a hairline white rim: invisible on white, keeps the black ink readable on dark UIs"""
    k = 4
    S = size * k
    a = cv2.resize(fig[..., 3], (S, S), interpolation=cv2.INTER_AREA)
    r = max(int(round(rim * k)), 1)
    d = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    d = cv2.GaussianBlur(d, (0, 0), 0.8)

    def ds(L):
        return cv2.resize(L, (size, size), interpolation=cv2.INTER_AREA)

    B, Fg, Fr = ds(back), ds(fig), ds(front)
    d = cv2.resize(d, (size, size), interpolation=cv2.INTER_AREA) * 0.94
    o = B
    o *= 1 - d[..., None]
    o += d[..., None]
    o *= 1 - Fg[..., 3:]
    o += Fg
    o *= 1 - Fr[..., 3:]
    o += Fr
    if size <= 96:
        amt = {32: 0.55, 40: 0.5, 48: 0.45, 64: 0.38, 80: 0.3, 96: 0.22}.get(size, 0.2)
        bl = cv2.GaussianBlur(o, (0, 0), 0.8)
        o[..., :3] += amt * (o[..., :3] - bl[..., :3]) * (o[..., 3:] > 0.5)
    A = np.clip(o[..., 3:], 0, 1)
    rgb = np.where(A > 1 / 255, o[..., :3] / np.maximum(A, 1 / 255), 0)
    return (np.dstack([np.clip(rgb, 0, 1), A]) * 255 + 0.5).astype(np.uint8)
