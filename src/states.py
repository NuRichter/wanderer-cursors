"""Sixteen performances.

Each method draws one moment t of its loop, with t running from 0 to 1. Every
oscillator completes a whole number of turns, which is why no loop has a seam.
Layers: B is behind the figure, F is the figure, T is in front.
"""

import math

import cv2
import numpy as np

from engine import (
    C,
    INK,
    M,
    PERI,
    R,
    TAU,
    TEAL,
    TEAL_D,
    WHITE,
    Char,
    Sym,
    back,
    blink,
    breath,
    bump,
    ease,
    glow,
    new,
    over,
    poly_mask,
    pt,
    ribbon,
    ribbon_poly,
    seg,
    sm,
    solid,
    star,
    tint,
    wrap,
)


def eyes(l1, s1, l2, s2, th=4.2):
    return [(l1, s1, th), (l2, s2, th)]


RIG = {
    "normal": dict(
        org=(116, 13),
        neck=(265, 167),
        feet=289,
        hair=(256, 48, 80),
        cut=-3,
        cloth=[(236, 238, 16, 26, -1), (303, 238, 16, 26, 1)],
        hot=(126.5, 23),
        eyes=eyes(
            ((223, 140.3), (235.7, 139.3), (248, 139.3)),
            ((224, 146), (236, 150.5), (248, 145.5)),
            ((271.4, 135), (283, 130.7), (296.4, 125.7)),
            ((271.5, 138), (284, 141.5), (297, 134.5)),
        ),
    ),
    "help": dict(
        org=(118, 13),
        neck=(267, 164),
        feet=289,
        hair=(256, 48, 82),
        cut=-3,
        cloth=[(228, 234, 16, 26, -1), (302, 234, 16, 26, 1)],
        hot=(133, 26),
        eyes=eyes(
            ((224, 137.3), (236, 137), (248, 137.5)),
            ((225, 144), (237, 147.8), (249, 143)),
            ((269.6, 135.7), (282.4, 131.4), (295.3, 127.9)),
            ((270, 139.5), (284, 142.3), (296, 134.8)),
        ),
    ),
    "working": dict(
        org=(105, 13),
        neck=(258, 168),
        feet=289,
        hair=(266, 48, 82),
        cut=6,
        cloth=[(218, 236, 16, 26, -1), (290, 236, 16, 26, 1)],
        hot=(148.2, 56.2),
        eyes=eyes(
            ((221.4, 125.7), (232.9, 128.6), (242.9, 132.9)),
            ((220.5, 136.5), (231, 142.6), (241, 141)),
            ((267.5, 139), (281, 140.5), (296, 145)),
            ((267.5, 147.5), (280, 153.3), (294, 152.5)),
        ),
    ),
    "busy": dict(
        org=(113, 13),
        neck=(252, 166),
        feet=289,
        hair=(262, 46, 82),
        cut=4,
        cloth=[(218, 240, 14, 24, -1), (326, 226, 14, 30, 1)],
        hot=(146.6, 56.3),
        gem=(272.5, 189),
    ),
    "precision": dict(
        org=(110, 13),
        neck=(270, 163),
        feet=288,
        hair=(264, 48, 82),
        cut=-3,
        cloth=[(236, 226, 14, 24, -1), (306, 232, 12, 26, 1)],
        hot=(152.7, 57.2),
        gem=(297.5, 191),
        eyes=[
            (((277, 129), (289.3, 123.6), (302, 120)), ((277, 134), (290, 137.5), (303, 130)), 4.4)
        ],
    ),
    "text": dict(
        org=(109, 13),
        neck=(264, 181),
        feet=288,
        hair=(256, 50, 88),
        cut=0,
        cloth=[(336, 264, 22, 24, 1), (318, 232, 18, 24, 1)],
        hot=(138.1, 59.3),
        gem=(281.5, 212.5),
        eyes=eyes(
            ((207.4, 145.7), (220.3, 148), (234.6, 150.7)),
            ((209, 156), (222, 162), (234.5, 159)),
            ((260.3, 150), (273.1, 145.7), (290.3, 142.9)),
            ((261, 157), (275, 160.5), (290, 154)),
        ),
    ),
    "handwriting": dict(
        org=(107, 13),
        neck=(262, 166),
        feet=289,
        hair=(266, 48, 82),
        cut=0,
        cloth=[(226, 240, 14, 24, -1), (308, 238, 14, 24, 1)],
        hot=(117.5, 24.5),
        gem=(285, 193),
        eyes=eyes(
            ((227.1, 136.4), (238.6, 135.7), (250, 136.4)),
            ((229, 144), (240, 148), (250.5, 144)),
            ((273.6, 135), (287.1, 130), (301, 125)),
            ((274, 139), (288, 142.5), (301, 135)),
        ),
    ),
    "unavailable": dict(
        org=(109, 13),
        neck=(267, 169),
        feet=290,
        hair=(262, 48, 84),
        cut=-3,
        cloth=[(238, 240, 14, 24, -1), (312, 238, 14, 24, 1)],
        hot=(149.9, 54.5),
        gem=(291, 195),
    ),
    "vertical": dict(
        org=(90.8, 11.8),
        neck=(252, 174),
        feet=240,
        hair=(268, 76, 68),
        cut=10,
        cloth=[(290, 226, 22, 18, 1)],
        hot=(234.8, 155.8),
        gem=(266.5, 197.5),
        eyes=eyes(
            ((229.3, 140), (237.9, 142.1), (247.9, 146.1)),
            ((229.5, 150), (239, 154.3), (247.5, 152)),
            ((265.7, 150.7), (276.4, 151.4), (289.3, 154.3)),
            ((266, 158), (277, 163), (288, 161)),
        ),
    ),
    "horizontal": dict(
        org=(92, 19.2),
        neck=(250, 156),
        feet=280,
        hair=(236, 42, 84),
        cut=-13,
        cloth=[(238, 222, 14, 26, -1), (284, 222, 14, 26, 1)],
        hot=(236, 163.1),
        gem=(273.5, 187.5),
        eyes=eyes(
            ((201.7, 144.3), (214.6, 140), (228.1, 139.3)),
            ((203, 150), (217, 153.8), (229, 147.5)),
            ((249.6, 128.6), (261.7, 122.1), (276, 116.4)),
            ((250, 133), (264, 136), (275.5, 127.5)),
        ),
    ),
    "diagonal1": dict(
        org=(90.8, 11.5),
        neck=(249, 148),
        feet=272,
        hair=(238, 50, 78),
        cut=-6,
        cloth=[(300, 190, 16, 20, 1)],
        hot=(234.8, 155.5),
        gem=(278, 181.5),
        fx=250,
        eyes=eyes(
            ((204.3, 132.1), (218.6, 128.6), (232.9, 127.1)),
            ((206, 139.5), (221, 143.4), (233, 136.5)),
            ((254.3, 119.3), (265.7, 114.3), (275.7, 110.7)),
            ((255.5, 125), (265, 128.7), (275.5, 121.5)),
        ),
    ),
    "diagonal2": dict(
        org=(90.7, 11.5),
        neck=(245, 140),
        feet=263,
        hair=(234, 42, 78),
        cut=-6,
        cloth=[(296, 181, 16, 20, 1)],
        hot=(234.7, 155.5),
        gem=(274, 172.5),
        fx=246,
        eyes=eyes(
            ((200.3, 123.6), (214.6, 120), (229.1, 118.6)),
            ((202, 131.5), (217, 135.3), (229.5, 128)),
            ((250, 110.7), (260.3, 106.4), (271.7, 102.1)),
            ((251, 117), (260.5, 121), (271.5, 113.5)),
        ),
    ),
    "move": dict(
        org=(89.7, 14),
        neck=(240, 174),
        feet=249,
        hair=(228, 76, 66),
        cut=-6,
        cloth=[(190, 240, 14, 14, -1), (300, 238, 14, 14, 1)],
        hot=(233.7, 158),
        gem=(262, 194.5),
        eyes=eyes(
            ((200, 157.9), (211.4, 153.6), (224.3, 152.4)),
            ((202, 162), (215, 165), (224.5, 159.5)),
            ((244.3, 145.7), (254.3, 140.7), (265.7, 137.1)),
            ((245, 150.5), (255, 152.8), (265.5, 146.5)),
        ),
    ),
    "alternate": dict(
        org=(113, 13),
        neck=(276, 167),
        feet=290,
        hair=(260, 48, 84),
        cut=-8,
        cloth=[(240, 240, 14, 24, -1), (318, 240, 14, 24, 1)],
        hot=(123.5, 24.5),
        gem=(300, 192.5),
        eyes=eyes(
            ((241.7, 129.3), (256, 125), (271.7, 125.7)),
            ((244, 140), (259, 144.6), (272, 137.5)),
            ((296, 118.6), (304.6, 112.1), (317, 110.9)),
            ((297, 128), (307, 132), (317, 124)),
        ),
    ),
    "link": dict(
        org=(107, 13),
        neck=(266, 170),
        feet=290,
        hair=(256, 50, 90),
        cut=4,
        cloth=[(330, 240, 18, 22, 1), (266, 250, 14, 20, -1)],
        hot=(118, 24),
        gem=(296, 194),
        eyes=eyes(
            ((203.5, 138.8), (215.7, 143.6), (228.6, 150)),
            ((208, 154), (219, 159), (228.5, 157)),
            ((250.7, 149.3), (265.7, 145.7), (281.4, 145)),
            ((251.5, 156), (267, 160.3), (280, 155)),
        ),
    ),
    "extra": dict(
        org=(117, 13),
        neck=(262, 167),
        feet=290,
        hair=(258, 48, 80),
        cut=-3,
        cloth=[(238, 240, 16, 26, -1), (304, 240, 16, 26, 1)],
        hot=(127.5, 24),
        eyes=eyes(
            ((225.3, 141.4), (236.7, 140.7), (250.3, 140.7)),
            ((227, 148), (238.5, 152.8), (250.5, 147.5)),
            ((272.1, 135), (283.9, 130), (298.1, 127.9)),
            ((273, 139.5), (285, 142.8), (298, 136)),
        ),
    ),
}
# frames in one loop, every frame lasts 50 ms
FRAMES = dict(
    normal=64,
    help=56,
    working=48,
    busy=64,
    precision=56,
    text=48,
    handwriting=60,
    unavailable=56,
    vertical=48,
    horizontal=48,
    diagonal1=48,
    diagonal2=48,
    move=60,
    alternate=52,
    link=48,
    extra=72,
)


def wave(t, k=1, o=0.0):
    return math.sin(TAU * (k * t + o))


def orbit(back, front, cx, cy, rx, ry, head, span, w, a=1.0, tilt=0.0, n=60):
    """comet of wind circling the body: far half goes behind the figure, near half in front"""
    u = np.linspace(0, 1, n)
    an = TAU * (head - span * (1 - u))
    W = w * np.sin(np.pi * np.clip(u * 0.94 + 0.03, 0, 1) ** 1.6) ** 0.9 * (1 + 0.35 * np.sin(an))
    x = rx * np.cos(an)
    y = ry * np.sin(an)
    c, k = math.cos(tilt), math.sin(tilt)
    Pn = np.c_[cx + x * c - y * k, cy + x * k + y * c]
    near = np.sin(an) >= 0
    i = 0
    while i < n:
        j = i
        while j < n and near[j] == near[i]:
            j += 1
        q0, q1 = max(i - 1, 0), min(j + 1, n)
        if q1 - q0 > 2:
            ribbon(front if near[i] else back, Pn[q0:q1], W[q0:q1], a)
        i = j


def twinkle(L, x, y, t, c, w, r, rot=0.0):
    b = bump(t, c, w)
    star(L, x, y, r * b, 1.0, rot=rot + 0.5 * (wrap(t - c)))


class Scene:
    def __init__(self, n):
        self.n = n
        self.r = RIG[n]
        self.ch = Char(n, self.r)
        self.org = self.r["org"]
        self.sym = Sym(n, self.org)
        h = self.r["hot"]
        self.hot0 = self.hot = (h[0] - self.org[0], h[1] - self.org[1])
        self.centred = n in ("vertical", "horizontal", "diagonal1", "diagonal2", "move")
        self.memo = (None, None)

    def gem(self, fr, fig, p, k):
        if "gem" in self.r:
            x, y = self.ch.fwd(*self.r["gem"], p)
            tint(fig, x, y, 17, 17, (0.45, 1, 0.95), 0.75 * k)
            star(fr, x, y, 11 * sm(k, 0.55, 1.0), 1.0, edge=TEAL_D)

    def frame(self, t, opt=1.0):
        sh = (
            (0.0, 0.0) if self.centred else tuple((opt - 1) * max(v - 8, 0) for v in self.hot0)
        )  # grow away from the corner, never off-canvas
        self.sym.shift = sh
        self.hot = (self.hot0[0] + sh[0], self.hot0[1] + sh[1])
        self.t = t
        B, F, T = new(), new(), new()
        getattr(self, self.n)(t, B, F, T, opt)
        return B, F, T

    def fig(self, F, p):
        if self.memo[0] != self.t:
            self.memo = (self.t, self.ch.render(p))
        return over(F, self.memo[1])

    def base(self, t, br=1.8, head=1.5, hair=2.4, cloth=2.2, ph=0.0, **k):
        p = dict(
            br=br * breath(t),
            chest=0.012 * breath(t - 0.03),
            head=head * wave(t, 1, -0.14 + ph),
            hx=0,
            hy=0,
            hair=hair,
            cloth=cloth,
            hph=t + ph,
            eyes=(0, 0),
        )
        p.update(k)
        return p

    # 1. calm, arms crossed: breath, slow blink, a passing breeze, one glint on the arrow
    def normal(self, t, B, F, T, o):
        g = bump(t, 0.40, 0.26)
        p = self.base(
            t, gust=3.2 * g * (0.7 + 0.3 * wave(t, 4)), eyes=(blink(t, 0.70),) * 2, head=1.7
        )
        self.fig(F, p)
        e = seg(t, 0.18, 0.66)
        if 0 < e < 1:
            for k, (y0, w, am, dl) in enumerate([(206, 5.4, 13, 0.0), (236, 4.2, -9, 0.20)]):
                hd = np.clip((e - dl) / (1 - 0.20), 0, 1) * 1.45
                u = np.linspace(max(hd - 0.45, 0), min(hd, 1), 60)
                if u[-1] - u[0] > 0.05:
                    q = (u - hd + 0.45) / 0.45
                    W = (
                        w
                        * np.sin(np.pi * np.clip(q, 0, 1) ** 1.5) ** 0.9
                        * np.sin(np.pi * np.clip(u * 0.96 + 0.02, 0, 1)) ** 0.5
                    )
                    ribbon(
                        T if k == 0 else B,
                        np.c_[34 + 224 * u, y0 + am * np.sin(u * 5.4 + k * 2) - 12 * u],
                        W,
                        1.0,
                    )
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1 + 0.03 * bump(t, 0.9, 0.09),
            shine=seg(t, 0.84, 1.0),
            opt=o,
        )

    # 2. pondering: chin taps, the ? wobbles like a thought, two small ones drift off
    def help(self, t, B, F, T, o):
        tap = max(bump(t, c, 0.045) for c in (0.12, 0.22, 0.32))
        p = self.base(
            t,
            head=2.6,
            bones=[(263, 166, 20, 17, 250, 190, 0, 0, -2.6 * tap)],
            eyes=(blink(t, 0.55, 0.63),) * 2,
            hy=-0.8 * tap,
        )
        self.fig(F, p)
        for k in (0, 1):
            u = (t + 0.5 * k) % 1
            a = sm(u, 0, 0.12) * sm(1 - u, 0, 0.3)
            x = 231 - self.org[0] + (96 if k == 0 else 125) + 5 * math.sin(u * 6 + k)
            y = 76 - 48 * u
            if a > 0.02:
                self.sym.draw(
                    T,
                    0,
                    piv=None,
                    sx=0.40 * back(seg(u, 0, 0.2)),
                    dx=x + self.org[0] - self.sym.parts[0]["cx"],
                    dy=y + self.org[1] - self.sym.parts[0]["cy"],
                    rot=16 * math.sin(u * 8 + k * 2),
                    alpha=a,
                    tcol=TEAL,
                    ta=0.55,
                    free=True,
                )
        h = bump(t, 0.85, 0.12)
        self.sym.draw(
            F,
            0,
            piv=(154.5, 91),
            rot=7 * wave(t, 2) * (1 - h),
            sy=1 + 0.09 * h,
            sx=1 - 0.05 * h,
            shine=seg(t, 0.78, 0.97),
            opt=o,
        )

    # 3. flustered fidget, blush swells, 12-bead spinner with a comet tail
    def working(self, t, B, F, T, o):
        w = wave(t, 2)
        b = 0.5 + 0.5 * wave(t, 1, -0.2)
        p = self.base(
            t,
            br=1.4,
            head=0,
            hair=3.2,
            cloth=3,
            lean=2.6 * w,
            eyes=(max(blink(t, 0.30, 0.38), 0.25 * b),) * 2,
        )
        p["head"] = -2.6 * wave(t, 2, -0.10)
        p["hph"] = 2 * t
        p["hy"] = 0.9 * abs(w)
        self.fig(F, p)
        for x, y in ((222, 146), (281, 158)):
            X, Y = self.ch.fwd(x, y, p)
            tint(F, X, Y, 17, 10, (1.0, 0.42, 0.42), 0.30 + 0.30 * b)
        for k in range(3):  # tiny puffs of embarrassment
            u = (t + k / 3) % 1
            x, y = (232 + k * 7, 24)
            a = sm(u, 0, 0.15) * sm(1 - u, 0, 0.4)
            star(
                T,
                x + 4 * math.sin(u * 9 + k) + k * 4,
                58 - 34 * u + k * 6,
                (5.5 - 1.2 * k) * a,
                a,
                col=(1, 0.72, 0.76),
                edge=(0.86, 0.30, 0.42),
                k=0.42,
            )
        cx, cy = self.hot
        for k in range(12):
            an = TAU * k / 12 - TAU / 4
            d = ((2 * t * 12 - k) % 12) / 12
            v = (1 - d) ** 1.8
            r = 27.6 * o
            L = (7.4 + 1.6 * v) * o
            W = (4.9 + 1.5 * v) * o
            col = (
                np.array(WHITE) * (1 - v) + np.array(PERI) * v
                if v < 0.55
                else np.array(PERI) * (1 - (v - 0.55) / 0.45)
                + np.array((0.25, 0.86, 0.86)) * ((v - 0.55) / 0.45)
            )

            def cap(L, W):
                q = np.linspace(-math.pi / 2, math.pi / 2, 9)
                a = [(math.sin(i) * W, -L + W - math.cos(i) * W) for i in q] + [
                    (math.sin(i) * W, L - W + math.cos(i) * W) for i in q[::-1]
                ]
                c, k2 = math.cos(an + TAU / 4), math.sin(an + TAU / 4)
                return [
                    (cx + r * math.cos(an) + x * c - y * k2, cy + r * math.sin(an) + x * k2 + y * c)
                    for x, y in a
                ]

            over(F, solid(poly_mask([cap(L, W)]), INK))
            over(F, solid(poly_mask([cap(L - 2.5 * o, max(W - 2.5 * o, 0.9))]), col))

    # 4. covering his ears while real sand runs, then the glass flips and he flinches
    def busy(self, t, B, F, T, o):
        f = seg(t, 0.80, 0.97)
        env = 0.45 + 0.55 * bump(t, 0.35, 0.3)
        fl = bump(t, 0.90, 0.09)
        p = self.base(t, br=1.6, head=0, hair=3.4, cloth=2.6)
        p["head"] = 2.6 * env * wave(t, 4) * (1 - fl)
        p["hph"] = 4 * t
        p["hair"] = 2.6 * env
        p["sq"] = -0.035 * fl + 0.02 * bump(t, 0.99, 0.06)
        p["gy"] = 0
        self.fig(F, p)
        self.gem(T, F, p, 0.55 * bump(t, 0.5, 0.25))
        pop = back(seg(t, 0.12, 0.20)) * (1 - sm(t, 0.66, 0.74))
        pul = 1 + 0.12 * wave(t, 8)  # anger mark
        if pop > 0.02:
            x0, y0, z = 232, 34, 15 * pop * pul
            for wd, col in ((6.4, (0.42, 0.02, 0.07)), (3.2, (0.97, 0.24, 0.30))):
                for k in range(4):
                    a = TAU * k / 4 + 0.35
                    q = np.linspace(-1, 1, 22) * (1.0 if wd > 4 else 0.93)
                    PX = np.c_[z * (0.30 + 0.78 * q**2), z * q * 0.62]
                    c, kk = math.cos(a), math.sin(a)
                    over(
                        T,
                        solid(
                            poly_mask(
                                [
                                    ribbon_poly(
                                        np.c_[
                                            x0 + PX[:, 0] * c - PX[:, 1] * kk,
                                            y0 + PX[:, 0] * kk + PX[:, 1] * c,
                                        ],
                                        np.full(22, wd * pop),
                                    )
                                ]
                            ),
                            col,
                        ),
                    )
        self.glass(
            F,
            *self.hot,
            sand=seg(t, 0, 0.80),
            rot=180 * ease(f) if f < 1 else 180,
            flow=t * 9,
            o=o * (1 - 0.31 * math.sin(math.pi * f)),
        )

    def glass(self, L, cx, cy, sand, rot, flow, o):
        """hourglass drawn from scratch: bulb profile w(y), sand volume solved by integration"""
        if rot >= 180:
            rot = 0
            sand = 0.0
        a = math.radians(rot)
        c, k = math.cos(a), math.sin(a)

        def X(Q):
            return [(cx + (x * c - y * k) * o, cy + (x * k + y * c) * o) for x, y in Q]

        H = 26.0
        y = np.linspace(0, H, 60)
        # half width of the glass, from the neck (0) to the cap (H)
        w = 2.2 + 15.2 * sm(y / H, 0.06, 0.80) * (1 - 0.10 * sm(y / H, 0.8, 1))

        def prof(e):
            upper = [(-(ww + e), -yy) for yy, ww in zip(y[::-1], w[::-1])]
            return upper + [(-(ww + e), yy) for yy, ww in zip(y, w)]

        def body(e):
            l = prof(e)
            return l + [(-x, yy) for x, yy in l[::-1]]

        over(L, solid(poly_mask([X(body(2.8))]), INK))
        over(L, solid(poly_mask([X(body(0))]), PERI))
        cum = np.cumsum(w)
        cum /= cum[-1]
        full = 0.60
        top = np.interp(full * (1 - sand), cum, y)
        bot = np.interp(1 - full * sand, cum, y)
        i = y <= top
        W2 = w - 1.3
        if i.sum() > 2:
            dip = 3.2 * min(1, sand * 4) * min(1, top / 8)
            q = [(-ww, -yy) for yy, ww in zip(y[i], W2[i])]
            e = W2[i][-1]
            q += [(xx, -top + dip * (1 - abs(xx / e))) for xx in np.linspace(-e, e, 9)]
            q += [(ww, -yy) for yy, ww in zip(y[i][::-1], W2[i][::-1])]
            over(L, solid(poly_mask([X(q)]), INK))
        j = y >= bot
        if j.sum() > 1 and sand > 0.01:
            e = W2[j][0]
            pk = min(6.5, 14 * sand) * (1 - 0.25 * sand)
            q = (
                [
                    (xx, bot - pk * (1 - abs(xx / e)) ** 1.0 + pk * 0.45)
                    for xx in np.linspace(-e, e, 13)
                ]
                + [(ww, yy) for yy, ww in zip(y[j], W2[j])]
                + [(-ww, yy) for yy, ww in zip(y[j][::-1], W2[j][::-1])]
            )
            over(L, solid(poly_mask([X([(xx, min(yy, H)) for xx, yy in q])]), INK))
        if 0 < sand < 1 and rot == 0:
            over(
                L,
                solid(
                    poly_mask([X([(-1.1, -2), (1.1, -2), (1.0, bot - 1), (-1.0, bot - 1)])]), INK
                ),
            )
            for g in range(3):
                v = (flow + g / 3) % 1
                yy = 2 + (bot - 5) * v
                over(
                    L,
                    solid(
                        poly_mask([X([(-1.0, yy), (0, yy - 1.6), (1.0, yy), (0, yy + 1.6)])]),
                        PERI,
                        0.9,
                    ),
                )
        Q = [(-(ww - 3.6), -yy) for yy, ww in zip(y[30:54], w[30:54])]
        over(L, solid(poly_mask([X(ribbon_poly(Q, np.linspace(0.6, 2.4, len(Q))))]), WHITE, 0.85))
        for sg in (-1, 1):
            q = np.linspace(-math.pi / 2, math.pi / 2, 9)
            hw, hh, yy = 25.2, 4.4, sg * (H + 4.2)
            cap = [(hw - hh + math.cos(i) * hh, yy + math.sin(i) * hh) for i in q] + [
                (-hw + hh - math.cos(i) * hh, yy - math.sin(i) * hh) for i in q
            ]
            over(L, solid(poly_mask([X(cap)]), INK))
            over(
                L,
                solid(
                    poly_mask(
                        [
                            X(
                                [
                                    (-hw + 6, yy - 1.2 * sg - 0.6),
                                    (hw - 14, yy - 1.2 * sg - 0.6),
                                    (hw - 14, yy - 1.2 * sg + 0.6),
                                    (-hw + 6, yy - 1.2 * sg + 0.6),
                                ]
                            )
                        ]
                    ),
                    PERI,
                    0.55,
                ),
            )

    # 5. lock-on: brackets close, cross spins 90 deg about the exact centre, wink sparkles
    def precision(self, t, B, F, T, o):
        k = ease(seg(t, 0.30, 0.52))
        hit = bump(t, 0.54, 0.10)
        aim = sm(t, 0.18, 0.42) * (1 - sm(t, 0.78, 0.96))
        p = self.base(t, head=1.2, eyes=(0.30 * aim,))
        p["head"] -= 2.4 * aim
        p["lean"] = -2.2 * aim
        p["bones"] = [
            (
                212,
                176,
                34,
                22,
                238,
                182,
                7 * aim + 1.5 * wave(t, 2),
                -3.0 * aim - 1.5 * hit,
                -1.5 * aim,
            )
        ]
        self.fig(F, p)
        self.gem(T, F, p, hit)
        cx, cy = self.hot
        r = 41 - 15 * k + 18 * sm(t, 0.80, 0.96)
        a = sm(t, 0.10, 0.24) * (1 - sm(t, 0.80, 0.93))
        if a > 0.02:
            for q in range(4):
                an = TAU * (q / 4 + 0.125)
                ux, uy = math.cos(an), math.sin(an)
                z = 6.2
                X0, Y0 = cx + ux * r * 0.82, cy + uy * r * 0.82
                e1 = (math.cos(an + TAU * 0.375), math.sin(an + TAU * 0.375))
                e2 = (math.cos(an - TAU * 0.375), math.sin(an - TAU * 0.375))
                Q = [(X0 + e1[0] * z, Y0 + e1[1] * z), (X0, Y0), (X0 + e2[0] * z, Y0 + e2[1] * z)]
                for wd, col in ((5.0, INK), (2.3, (0.25, 0.86, 0.86))):
                    m = np.zeros((R, R), np.uint8)
                    cv2.polylines(
                        m, [pt(Q).reshape(-1, 1, 2)], False, 255, int(wd * M), cv2.LINE_AA, 4
                    )
                    over(T, solid(m, col, a))
        x, y = self.ch.fwd(241, 139, p)
        star(T, x - 20, y - 3, 15 * bump(t, 0.60, 0.13), 1.0, edge=TEAL_D, rot=0.6 * wrap(t - 0.6))
        star(T, x - 31, y - 17, 7 * bump(t, 0.68, 0.10), 1.0)
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            rot=90 * k if k < 1 else 0,
            sx=1 + 0.10 * hit,
            tcol=(0.45, 0.95, 0.92),
            ta=0.8 * hit,
            opt=o,
        )

    # 6. typing in bursts, wind emblem breathing on the lid, caret pulse
    def text(self, t, B, F, T, o):
        ty = sm(t, 0.02, 0.08) * (1 - sm(t, 0.40, 0.46)) + sm(t, 0.54, 0.60) * (
            1 - sm(t, 0.86, 0.92)
        )
        k = abs(wave(t, 8))
        p = self.base(t, br=1.5, head=1.1, hair=2.2, cloth=3.6, eyes=(blink(t, 0.48),) * 2)
        p["bones"] = [
            (266, 235, 17, 14, 290, 235, 0, -1.2 * ty * wave(t, 4), -3.4 * ty * k),
            (214, 221, 60, 44, 214, 250, 0, 0, 0.5 * ty * k),
        ]
        p["hy"] = 0.6 * ty * wave(t, 8)
        self.fig(F, p)
        g = 0.5 + 0.5 * wave(t, 2, -0.25)
        x, y = self.ch.fwd(225, 166, p)
        tint(F, x + 14, y, 62, 22, (0.55, 0.90, 1.0), 0.10 + 0.16 * g)
        self.gem(T, F, p, 0.45 * g)
        ex, ey = (
            214 - self.org[0],
            221 - self.org[1] + 0.5 * ty * k,
        )  # three-blade wind emblem in lid perspective
        glow(F, ex, ey, 24, (0.35, 0.95, 0.90), 0.30 + 0.30 * g)
        for q in range(3):
            u = np.linspace(0, 1, 16)
            an = TAU * (q / 3 + 0.75 * u) + TAU * t
            r = 2.2 + 9.2 * u
            Q = np.c_[
                ex + r * np.cos(an) * 0.98 + r * np.sin(an) * 0.10,
                ey + r * np.sin(an) * 0.88 + r * np.cos(an) * 0.03,
            ]
            over(
                F,
                solid(
                    poly_mask(
                        [ribbon_poly(Q, 3.6 * np.sin(np.pi * np.clip(u * 0.9 + 0.08, 0, 1)))]
                    ),
                    (0.62, 1, 0.95),
                    0.65 + 0.35 * g,
                ),
            )
        for q in range(4):
            u = (2 * t + q / 4) % 1
            a = sm(u, 0, 0.15) * sm(1 - u, 0, 0.5) * ty
            star(
                T,
                ex - 46 - 7 * (q % 2) - 10 * u + 3 * math.sin(6 * u + q),
                ey - 22 - 9 * (q // 2) - 46 * u,
                (6.2 - 1.2 * (q % 2)) * a,
                a,
                rot=u,
            )
        c = 0.5 + 0.5 * math.cos(TAU * 2 * t)
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1.0,
            sy=1 + 0.035 * c,
            tcol=(0.42, 0.90, 0.90),
            ta=0.55 * sm(c, 0.3, 1),
            opt=o,
        )

    # 7. the nib rocks on its own tip and signs a flourish that glows, then fades
    def handwriting(self, t, B, F, T, o):
        wr = sm(t, 0.02, 0.10) * (1 - sm(t, 0.60, 0.68))
        p = self.base(
            t,
            head=1.8,
            eyes=(blink(t, 0.80),) * 2,
            bones=[(238, 177, 17, 16, 232, 205, 0, 0.8 * wave(t, 3), 1.2 * wave(t, 6) * wr)],
        )
        self.fig(F, p)
        self.gem(T, F, p, bump(t, 0.74, 0.12))
        u = np.linspace(0, 1, 150)
        hx, hy = self.hot  # flourish: stroke, loop, tail
        th = TAU * 3.25 * np.clip((u - 0.10) / 0.74, 0, 1)
        rr = 16.5 * sm(u, 0.06, 0.26) * (1 - 0.45 * sm(u, 0.55, 0.86))
        tail = sm(u, 0.80, 1.0)
        X = hx + 22 * sm(u, 0, 0.16) + 4 * u + rr * np.sin(th) + 46 * tail
        Y = hy + 6 * u + 178 * u**0.92 + rr * (1 - np.cos(th)) * 0.95 + 7 * np.sin(np.pi * tail)
        hd = ease(seg(t, 0.04, 0.64))
        tl = ease(seg(t, 0.70, 0.98))
        i = (u <= hd) & (u >= tl)
        a = 1.0
        if i.sum() > 4:
            q = np.c_[X, Y][i]
            v = u[i]
            W = (
                (3.0 + 2.6 * np.abs(np.sin(TAU * 1.62 * v + 0.6)))
                * np.clip((v - v[0]) / 0.03 + 0.25, 0, 1)
                * np.clip((v[-1] - v) / 0.05 + 0.15, 0, 1)
            )
            over(F, solid(poly_mask([ribbon_poly(q, W + 2.2)]), (0.04, 0.08, 0.30), a))
            over(F, solid(poly_mask([ribbon_poly(q, W)]), (0.20, 0.42, 0.92), a))
            over(F, solid(poly_mask([ribbon_poly(q, W * 0.4)]), (0.62, 0.96, 0.95), a))
            if hd < 1:
                star(T, q[-1][0], q[-1][1], 7, 1.0)
        twinkle(T, X[-1] + 2, Y[-1] - 2, t, 0.68, 0.10, 14)
        twinkle(T, X[95] - 4, Y[95] - 12, t, 0.74, 0.08, 8)
        self.sym.draw(
            F, 0, piv=self.r["hot"], rot=5.5 * wave(t, 5) * wr, shine=seg(t, 0.72, 0.92), opt=o
        )

    # 8. refusal: slow head shake, cold aura, eyes flare, sign flashes crimson
    def unavailable(self, t, B, F, T, o):
        al = max(bump(t, 0.30, 0.09), bump(t, 0.48, 0.09))
        sh = bump(t, 0.40, 0.30)
        p = self.base(t, br=1.2, head=0, hair=2.0, cloth=1.8)
        p["hx"] = 2.6 * sh * wave(t, 5)
        p["head"] = 1.5 * sh * wave(t, 5, -0.08) - 0.6
        p["hy"] = 1.2 * sh
        for k in range(6):  # aura tongues rise behind him
            u = (t + k / 6) % 1
            x = 150 + (k - 2.5) * 24 + 5 * math.sin(TAU * u + k)
            a = 0.62 * sm(u, 0, 0.2) * sm(1 - u, 0, 0.55)
            y = 262 - 150 * u
            q = np.linspace(0, 1, 24)
            ribbon(
                B,
                np.c_[x + 7 * np.sin(q * 5 + TAU * t + k) * q, y + 30 - 62 * q],
                24 * np.sin(np.pi * q) ** 1.2,
                a,
                core=(0.27, 0.17, 0.44),
                edge=(0.16, 0.09, 0.28),
                hi=False,
            )
        B[:] = cv2.resize(
            cv2.GaussianBlur(cv2.resize(B, (C, C), interpolation=cv2.INTER_AREA), (0, 0), 4.2),
            (R, R),
            interpolation=cv2.INTER_LINEAR,
        )
        glow(B, 152, 190, 96, (0.24, 0.14, 0.42), 0.42 + 0.25 * sh)
        self.fig(F, p)
        hx, hy = self.ch.fwd(262, 118, p)
        tint(F, hx, hy, 60, 44, (0.13, 0.08, 0.24), 0.18 + 0.22 * sh)
        for x, y in ((241, 146), (287, 139)):
            X, Y = self.ch.fwd(x, y, p)
            tint(F, X, Y, 11, 9, (0.55, 0.70, 1.0), 0.75 * sh)
            star(T, X, Y, 10 * al, 1.0, edge=(0.20, 0.25, 0.75))
        self.gem(T, F, p, 0.35 * sh)
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1 + 0.11 * al,
            rot=0,
            tcol=(0.96, 0.25, 0.32),
            ta=0.92 * al,
            shine=seg(t, 0.70, 0.92),
            opt=o,
        )

    # Resize family: arrows thrust along their axis with speed lines and the pose rides the same beat
    def push(self, F, T, t, o, n=2, am=6.5, phase=None):
        for i, q in enumerate(self.sym.parts):
            vx, vy = q["cx"] - self.r["hot"][0], q["cy"] - self.r["hot"][1]
            L = math.hypot(vx, vy)
            vx /= L
            vy /= L
            u = (n * t + (phase(vx, vy) if phase else 0)) % 1
            k = ease(seg(u, 0, 0.30)) * (1 - ease(seg(u, 0.42, 0.95)))
            d = am * (k - 0.80)
            x, y = q["cx"] - self.org[0] + vx * d, q["cy"] - self.org[1] + vy * d
            a = ease(seg(u, 0.02, 0.2)) * (1 - sm(u, 0.28, 0.6))
            for m, ln in ((-9, 13), (0, 19), (9, 13)):
                tl = 22 + 4 * (1 - a)
                P0 = np.array([x - vx * tl - vy * m, y - vy * tl + vx * m])
                P1 = P0 - np.array([vx, vy]) * ln * a
                g = np.linspace(0, 1, 10)[:, None]
                ribbon(
                    T,
                    P0 * (1 - g) + P1 * g,
                    3.0 * np.sin(np.pi * np.linspace(0.06, 0.94, 10)),
                    a,
                    hi=False,
                    ew=1.2,
                )
            self.sym.draw(
                F,
                i,
                sx=1 + 0.07 * k,
                dx=vx * d,
                dy=vy * d,
                tcol=(0.45, 0.95, 0.92),
                ta=0.70 * k,
                opt=1 + (o - 1) * 0.7,
            )

    def vertical(self, t, B, F, T, o):
        p = self.base(t, br=1.0, head=1.8, hair=3, cloth=3, eyes=(blink(t, 0.62),) * 2)
        p["gy"] = -3.6 * wave(t, 1, -0.05) - 0.6
        p["hair"] = 3.2
        p["bones"] = [(155, 222, 28, 24, 196, 216, 4.0 * wave(t, 1, -0.2), 0, 0)]
        self.fig(F, p)
        self.gem(T, F, p, bump(t, 0.25, 0.2))
        self.push(F, T, t, o)

    def horizontal(self, t, B, F, T, o):
        p = self.base(t, br=1.2, head=0, hair=3.6, cloth=3.4, eyes=(blink(t, 0.62),) * 2)
        p["lean"] = 4.2 * wave(t)
        p["head"] = 2.0 * wave(t, 1, -0.12)
        p["hph"] = t - 0.1
        self.fig(F, p)
        self.gem(T, F, p, bump(t, 0.25, 0.2))
        self.push(F, T, t, o)

    def diag(self, t, B, F, T, o, foot, knee, ph):
        p = self.base(t, br=1.6, head=1.4, hair=2.8, cloth=2.6, eyes=(blink(t, 0.60),) * 2)
        p["bones"] = [(*foot, 34, 26, *knee, 7.0 * wave(t, 2, ph), 0, 0)]
        p["hy"] = 0.7 * wave(t, 2, 0.2)
        self.fig(F, p)
        self.gem(T, F, p, bump(t, 0.3, 0.2))
        self.push(F, T, t, o)

    def diagonal1(self, t, B, F, T, o):
        self.diag(t, B, F, T, o, (176, 240), (206, 220), 0)

    def diagonal2(self, t, B, F, T, o):
        self.diag(t, B, F, T, o, (172, 231), (202, 211), 0.25)

    # 13. he levitates on an anemo ring while the four arrows fire clockwise
    def move(self, t, B, F, T, o):
        p = self.base(t, br=1.0, head=1.6, hair=3.2, cloth=3.2, eyes=(blink(t, 0.55),) * 2)
        p["gy"] = -1.2 - 2.2 * wave(t)
        p["rot"] = 1.3 * wave(t, 1, 0.2)
        p["gust"] = 1.6 * wave(t, 2)
        cx, cy = 234 - self.org[0], 236 - self.org[1] + 2
        for h, w in ((0, 7.2), (0.5, 5.4)):
            orbit(B, T, cx, cy - 1.5 * wave(t), 78, 17, t * 2 + h, 0.36, w, 0.95)
        self.fig(F, p)
        self.gem(T, F, p, 0.55 + 0.45 * wave(t, 2))
        self.push(F, T, t, o, n=1, am=7, phase=lambda x, y: -((math.atan2(y, x) / TAU + 0.25) % 1))

    # 14. startled: anticipation, hop, squash, and the hair arrives late
    def alternate(self, t, B, F, T, o):
        a = sm(t, 0.10, 0.20) * (1 - sm(t, 0.20, 0.25))
        h = seg(t, 0.22, 0.46)
        j = 4 * h * (1 - h)
        l = bump(t, 0.49, 0.07)
        p = self.base(t, head=1.2, eyes=(blink(t, 0.60, 0.69, w=0.03),) * 2)
        p["sq"] = -0.055 * a + 0.028 * sm(j, 0, 0.7) - 0.050 * l
        p["gy"] = -9.5 * j
        p["head"] += -2.2 * j + 1.6 * l
        p["gust"] = 0
        p["hy"] = -1.0 * l
        p["hair"] = 2.6 + 3.5 * bump(t, 0.5, 0.22)
        p["cloth"] = 2.2 + 4 * bump(t, 0.46, 0.2)
        self.fig(F, p)
        self.gem(T, F, p, bump(t, 0.36, 0.14))
        z = back(seg(t, 0.22, 0.30)) * (1 - sm(t, 0.44, 0.52))
        if z > 0.02:
            x, y = self.ch.fwd(326, 66, p)
            for q, ln in ((-1.35, 15), (-0.70, 20), (-0.05, 15)):
                r = np.linspace(12, 12 + ln * z, 10)
                ribbon(
                    T,
                    np.c_[x + r * math.cos(q), y + r * math.sin(q)],
                    5.4 * np.sin(np.pi * np.linspace(0.12, 0.9, 10)) * z,
                    1.0,
                    core=(1, 0.86, 0.35),
                    edge=(0.55, 0.32, 0.02),
                    hi=False,
                )
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1 + 0.10 * bump(t, 0.34, 0.13),
            rot=-4 * wave(t, 3) * bump(t, 0.42, 0.24),
            shine=seg(t, 0.74, 0.94),
            opt=o,
        )

    # 15. tease: bouncy lean, tongue waggle, wink with a star, arrow "clicks" on its tip
    def link(self, t, B, F, T, o):
        b = abs(wave(t, 1))
        w = sm(t, 0.44, 0.50) * (1 - sm(t, 0.70, 0.77))
        p = self.base(t, br=0, head=0, hair=3.4, cloth=3.6)
        p["sq"] = 0.022 * b - 0.018 * (1 - b) ** 4
        p["gy"] = -4.0 * b
        p["lean"] = -2.4 * wave(t, 1, -0.1)
        p["head"] = 2.6 * wave(t, 1, -0.16)
        p["hph"] = 2 * t
        p["eyes"] = (w, 0.0)
        p["bones"] = [
            (240, 176, 8.5, 8.5, 240, 170, 7 * wave(t, 3), 0, 1.3 * wave(t, 3, 0.2)),
            (338, 192, 16, 16, 322, 200, 8 * wave(t, 2), 0, 0),
        ]
        self.fig(F, p)
        self.gem(T, F, p, bump(t, 0.2, 0.14))
        x, y = self.ch.fwd(206, 160, p)
        star(
            T,
            x - 14,
            y + 10,
            15 * bump(t, 0.57, 0.14),
            1.0,
            edge=(0.80, 0.45, 0.02),
            col=(1, 0.90, 0.42),
            rot=0.8 * wrap(t - 0.57),
        )
        star(
            T,
            x - 27,
            y - 4,
            7.5 * bump(t, 0.65, 0.11),
            1.0,
            edge=(0.80, 0.45, 0.02),
            col=(1, 0.90, 0.42),
        )
        ck = max(bump(t, 0.10, 0.055), bump(t, 0.24, 0.055))
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1 - 0.12 * ck,
            tcol=(0.45, 0.95, 0.92),
            ta=0.85 * ck,
            shine=seg(t, 0.36, 0.56),
            opt=o,
        )

    # 16. signature: eyes shut, wind gathers and wraps him, eyes open on the burst
    def extra(self, t, B, F, T, o):
        g = sm(t, 0.10, 0.42) * (1 - sm(t, 0.66, 0.92))
        cl = sm(t, 0.14, 0.20) * (1 - sm(t, 0.50, 0.535))
        hit = bump(t, 0.55, 0.09)
        p = self.base(t, br=1.8, head=1.4, eyes=(cl, cl))
        p["gust"] = (3.4 + 1.6 * wave(t, 6)) * g
        p["hair"] = 2.4 + 3.2 * g
        p["hph"] = 2 * t
        p["cloth"] = 2.4 + 3.4 * g
        p["gy"] = -5.0 * g
        p["head"] += -1.8 * hit
        cx = 258 - self.org[0]
        glow(B, cx, 150, 112, (0.45, 0.93, 0.88), 0.50 * g)
        for k, (cy, rx, ry, w, sp) in enumerate(
            [(236, 70, 17, 8.0, 2), (196, 84, 21, 8.8, 2), (150, 96, 22, 6.6, 2)]
        ):
            orbit(
                B,
                T,
                cx,
                cy - 6 * g,
                rx * (0.80 + 0.20 * g),
                ry,
                sp * t * 1.0 + k * 0.36,
                0.40,
                w * g,
                min(1, 1.6 * g),
                tilt=-0.10 + 0.10 * k,
            )
        self.fig(F, p)
        tint(F, cx, 170, 80, 100, (0.55, 1, 0.95), 0.09 * g + 0.12 * hit)
        for k in range(9):
            u = (2 * t + k / 9) % 1
            an = TAU * (k * 0.38 + u * 0.7)
            a = sm(u, 0, 0.2) * sm(1 - u, 0, 0.4) * g
            star(
                T if math.sin(an) > 0 else B,
                cx + (66 + 14 * math.sin(k)) * math.cos(an),
                262 - 205 * u,
                (6.4 if k % 3 == 0 else 4.0) * a,
                a,
                rot=u * 3,
            )
        for x, y in ((238, 146), (284, 137)):
            X, Y = self.ch.fwd(x, y, p)
            tint(F, X, Y, 11, 9, (0.40, 1, 0.95), 0.8 * bump(t, 0.58, 0.14))
            star(T, X, Y, 13 * hit, 1.0)
        self.sym.draw(
            F,
            0,
            piv=self.r["hot"],
            sx=1 + 0.07 * hit,
            tcol=(0.42, 0.94, 0.88),
            ta=0.85 * sm(g, 0.1, 1),
            shine=seg(t, 0.54, 0.74),
            opt=o,
        )
