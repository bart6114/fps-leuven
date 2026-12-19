"""The skyline on Leuven's loading screen: the Grote Markt seen from the corner of the Naamsestraat.

Writes ../boot.svg, which web/vite.config.ts puts on the loading screen. The engine draws the
.ink path on as the city loads, over the faint .ghost copy of the same path.

All line art is original and drawn in code; no photograph or other artwork was traced.
The Stadhuis follows the measurements in stadhuis.py (heights above the square, which lies at
about 27.35 m TAW): eaves 25 m, ridge about 36.5 m, gable 12.4 m wide, hall about 37 m long,
corner turrets from the eaves to 41-44 m and gable turrets from the ridge to 44-48 m, each with
the two open lanterns, cornices and tapering spire of crown() there. The turrets are drawn 35%
taller than measured so that they read at loading-screen size, and their tips rise a little above
the 150-unit frame, which the loading screen's overflow: visible allows. The Tafelronde and the
houses on the east side of the square are drawn by eye.

Run: python3 cities/leuven/bake/boot_skyline.py
"""
from pathlib import Path

BASE = 128.0


def fmt(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


class Shape:
    """Polylines in local units; ('Q', cx, ch, x, h) is a quadratic curve."""

    def __init__(self):
        self.subs = []

    def line(self, *pts):
        self.subs.append(list(pts))
        return self

    def render(self, x0, k):
        X = lambda u: x0 + u * k
        Y = lambda h: BASE - h * k
        out = []
        for sub in self.subs:
            first = sub[0]
            cmd = [f"M{fmt(X(first[0]))} {fmt(Y(first[1]))}"]
            for p in sub[1:]:
                if p[0] == "Q":
                    _, cx, ch, x, h = p
                    cmd.append(f"Q{fmt(X(cx))} {fmt(Y(ch))} {fmt(X(x))} {fmt(Y(h))}")
                else:
                    cmd.append(f"L{fmt(X(p[0]))} {fmt(Y(p[1]))}")
            out.append("".join(cmd))
        return " ".join(out)


def houses(widths):
    """A row of narrow town houses with stepped and pointed gables."""
    s = Shape()
    pts, x = [(0, 0)], 0.0
    for i, w in enumerate(widths):
        h = 9 + (i * 7 % 5)
        if i % 3 == 0:                       # stepped gable
            st = w / 6
            pts += [(x, h), (x + st, h), (x + st, h + 2), (x + 2 * st, h + 2), (x + 2 * st, h + 4),
                    (x + 4 * st, h + 4), (x + 4 * st, h + 2), (x + 5 * st, h + 2), (x + 5 * st, h),
                    (x + w, h)]
        elif i % 3 == 1:                     # pointed gable
            pts += [(x, h), (x + w / 2, h + w * 0.55), (x + w, h)]
        else:                                # eaves roof
            pts += [(x, h - 1), (x + w, h - 1)]
        x += w
    pts.append((x, 0))
    s.line(*pts)
    return s, x


# Turret profile from stadhuis.py crown(): (fraction of the height, radius factor).
CROWN = [(0, 1), (.045, 1), (.065, .89), (.32, .89), (.345, 1.04), (.38, 1.04), (.41, .77), (.62, .77),
         (.65, .94), (.69, .94), (.715, .65), (.90, .19), (.915, .23), (1, 0)]


T = 1.35   # turrets drawn 35% taller than measured, so they read at loading-screen size


def crown(s, x, sill, tip, r):
    H = (tip - sill) * T
    left = [(x - r * f, sill + H * t) for t, f in CROWN]
    right = [(x + r * f, sill + H * t) for t, f in reversed(CROWN)]
    s.line(*(left + right[1:]))
    s.line((x, sill + H * .10), (x, sill + H * .28))            # openings in the lanterns
    s.line((x, sill + H * .45), (x, sill + H * .58))
    s.line((x - r * .45, sill + H * .955), (x + r * .45, sill + H * .955))   # small cross


def stadhuis_corner():
    """Gable end facing us, the long market front receding to the left (oblique view)."""
    s = Shape()
    f = .7                       # how much of the length shows
    L, W, EAVE, RIDGE = 37, 6.2, 25, 36.5
    R = 1.5 * 1.25               # turret radius, a little wider so it reads at 560 px
    P = lambda u, v: v - u * f   # screen x of a point u along the hall, v across it
    xs = {"far": P(L, -W), "near": P(0, -W), "right": P(0, W)}
    # outline: far corner shaft, long eave, near gable, right corner shaft
    s.line((xs["far"] - R, 0), (xs["far"] - R, EAVE))
    s.line((xs["far"], EAVE), (P(L, .2), RIDGE), (P(0, .2), RIDGE))         # far gable edge + ridge
    s.line((xs["far"] + R, EAVE), (xs["near"] - R, EAVE))                    # long eave
    s.line((xs["near"] + R, EAVE), (P(0, .2), RIDGE), (xs["right"] - R, EAVE))   # front gable
    s.line((xs["right"] + R, 0), (xs["right"] + R, EAVE))
    for x in (xs["near"],):
        s.line((x - R, 0), (x - R, EAVE))
        s.line((x + R, 0), (x + R, EAVE))
    s.line((xs["right"] - R, 0), (xs["right"] - R, EAVE))
    s.line((xs["far"] + R, 0), (xs["far"] + R, EAVE))
    # turrets: three corners at the eaves, two gables at the ridge (heights from the model)
    crown(s, xs["far"], EAVE, 41.5, R)
    crown(s, P(L, .2), RIDGE, 44.3, R * .95)
    crown(s, xs["near"], EAVE, 44.4, R)
    crown(s, P(0, .2), RIDGE, 48.1, R * .95)
    crown(s, xs["right"], EAVE, 42.5, R)
    # dormers on the market roof: four rows, nine and eight, as in the model
    for row, v in enumerate([-4.6, -2.6, -.9]):
        h = EAVE + (v + W) * (RIDGE - EAVE) / (W + .2)
        us = [L * (i + .5) / 9 for i in range(9)] if row % 2 == 0 else [L * (i + 1) / 9 for i in range(8)]
        size = .95 - row * .15
        for u in us:
            x = P(u, v)
            s.line((x - size, h), (x, h + 1.7 * size), (x + size, h))
    # three storeys of tall pointed windows on the gable, and on the long front
    for sill in (4.1, 10.7, 17.4):
        for v in (-3, 0, 3):
            x = P(0, v)
            s.line((x - .8, sill), (x - .8, sill + 4), (x, sill + 5.2), (x + .8, sill + 4), (x + .8, sill))
        for i in range(7):
            x = P(L * (i + .5) / 7, -W) + .25
            s.line((x, sill), (x, sill + 4.2))
    s.line((P(0, -W) + R, 2.4), (P(0, W) - R, 2.4))
    return s, xs["far"], xs["right"]


def tafelronde():
    """The long neo-Gothic block across the square: steep roof with dormers, slender pinnacles."""
    s = Shape()
    w, eave, ridge = 56, 13, 21
    s.line((0, 0), (0, eave), (0, eave + 4), (.6, eave + 6), (1.2, eave + 4), (1.2, eave), (4, ridge),
           (w - 4, ridge), (w - 1.2, eave), (w - 1.2, eave + 4), (w - .6, eave + 6), (w, eave + 4), (w, eave), (w, 0))
    for x in range(6, w - 4, 5):
        s.line((x - .9, eave + 2), (x, eave + 4), (x + .9, eave + 2))
    for x in range(9, w - 6, 8):
        s.line((x - .6, eave + 6), (x, eave + 7.4), (x + .6, eave + 6))
    s.line((0, 6.5), (w, 6.5))
    return s, w


def market_houses():
    """The houses on the east side, nearest on the right: neo-gothic, stepped, baroque, renaissance."""
    s = Shape()
    pts = [(0, 0)]
    # 1: pale neo-gothic house with a pointed gable and pinnacles
    pts += [(0, 17), (.8, 19), (1.6, 17), (5, 23), (8.4, 17), (9.2, 19), (10, 17)]
    # 2: red brick stepped gable with two chimney stacks
    x = 10
    pts += [(x, 18)]
    for i in range(5):
        pts += [(x + 1 + i * 1.2, 18 + i * 2), (x + 1 + i * 1.2, 20 + i * 2)]
    pts += [(x + 6.6, 28), (x + 6.6, 30), (x + 7.6, 30), (x + 7.6, 28)]
    for i in range(4, -1, -1):
        pts += [(x + 8.4 + (4 - i) * 1.2, 20 + i * 2), (x + 8.4 + (4 - i) * 1.2, 18 + i * 2)]
    pts += [(x + 15, 18)]
    # 3: white baroque gable with scrolls and a round window
    x = 25
    pts += [(x, 20), (x + 2, 20), ("Q", x + 4, 20, x + 4, 24), (x + 4, 27), ("Q", x + 7.5, 33, x + 11, 27),
            (x + 11, 24), ("Q", x + 11, 20, x + 13, 20), (x + 15, 20)]
    # 4: tall neo-renaissance house, flat top with a balustrade and corner finials
    x = 40
    pts += [(x, 25), (x, 27), (x + .6, 28.6), (x + 1.2, 27), (x + 1.2, 25.6), (x + 14.8, 25.6), (x + 14.8, 27),
            (x + 15.4, 28.6), (x + 16, 27), (x + 16, 25), (x + 16, 0)]
    s.line(*pts)
    s.line((32, 24.5), ("Q", 33.5, 26.5, 35, 24.5), ("Q", 33.5, 22.5, 32, 24.5))     # oculus
    for x0, x1, rows in [(0, 10, (4, 9, 13)), (10, 25, (4, 9, 14)), (25, 40, (4, 9, 14)), (40, 56, (4, 10, 16, 21))]:
        for h in rows:
            for i in range(2 if x1 - x0 < 12 else 3):
                wx = x0 + (x1 - x0) * (i + .5) / (2 if x1 - x0 < 12 else 3)
                s.line((wx - .7, h), (wx - .7, h + 2.6), (wx + .7, h + 2.6), (wx + .7, h))
    for x in (10, 25, 40):
        s.line((x, 0), (x, 18 if x == 10 else 20 if x == 25 else 25))
    s.line((0, 2.8), (56, 2.8))                                                      # café awning
    return s, 56


def layout():
    hall, x_far, x_right = stadhuis_corner()
    k_hall = 2.75
    hall_x0 = 262                       # screen x of the hall's local origin
    right = hall_x0 + x_right * k_hall + 6
    items = [
        (0, 1.25, houses([7, 6, 8, 6, 7, 6, 8])),
        (58, 1.9, tafelronde()),
        (hall_x0, k_hall, (hall, 0)),
        (right, 2.35, market_houses()),
        (right + 56 * 2.35, 1.5, houses([7, 6, 8, 6, 7, 6, 8, 7, 6, 8, 7, 6, 7, 2])),
    ]
    parts = [f"M0 {fmt(BASE)}H560"] + [sh.render(x0, k) for x0, k, (sh, *_) in items]
    d = " ".join(parts)
    return (f'<svg viewBox="0 0 560 150" aria-hidden="true"><path class="ghost" pathLength="1" d="{d}"/>'
            f'<path class="ink" pathLength="1" d="{d}"/></svg>')


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "boot.svg"
    out.write_text(layout() + "\n")
    print("wrote", out)
