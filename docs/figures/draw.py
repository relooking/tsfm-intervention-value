"""Generate paper figures and inline visual displays from aggregate data."""

from pathlib import Path
import math, fitz
from fractions import Fraction
from collect import collect, decision_data, oracle, weights
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

here = Path(__file__).resolve().parent
fig = here.parents[1] / "build" / "figures"
fig.mkdir(parents=True, exist_ok=True)
data = collect()
study = decision_data()
from experiments.history_choice.report import outward_pct
for name, fn in [("R", "400Regular"), ("B", "700Bold")]:
    pdfmetrics.registerFont(TTFont(name, str(here / "fonts" / ("IBMPlexSans_" + fn + ".ttf"))))
INK = "#112F43"
SUB = "#40596A"
TEAL = "#006C68"
ORANGE = "#A64713"
WHT = "#FFFFFF"
VIOLET = "#5C579A"
GRID = "#CEDAE0"
FAINT = "#F2F6F7"
SOFT = "#E5F4F1"
LITE = "#B2C7CF"
SKY = "#336F9C"
PEACH = "#FBEDE2"


def begin(name, h, title, w=960):
    global C, H, W, N, rects
    N = name
    H = h
    W = w
    rects = []
    C = Canvas(str(fig / (N + ".pdf")), pagesize=(W, H), invariant=True, pageCompression=1)
    C.setTitle(title)
    C.setAuthor("Lilian Xu and Bertrand Hassani")
    C.setLineCap(1)
    C.setLineJoin(1)
    rect(0, 0, W, H, WHT)


def finish():
    C.showPage()
    C.save()
    with fitz.open(fig / (N + ".pdf")) as doc:
        page = doc[0]
        page.get_pixmap(matrix=fitz.Matrix(2.4, 2.4)).save(str(fig / (N + ".png")))
        (fig / (N + ".svg")).write_text(page.get_svg_image(text_as_path=1), encoding="utf-8", newline="\n")


def rect(x, y, w, h, c):
    C.setFillColor(HexColor(c))
    C.rect(x, H - y - h, w, h, stroke=0, fill=1)


def line(x, y, a, b, c=GRID, w=1.5, dash=()):
    C.setStrokeColor(HexColor(c))
    C.setLineWidth(w)
    C.setDash(dash)
    C.line(x, H - y, a, H - b)
    C.setDash()


def poly(pts, c, w=2, fill=None):
    p = C.beginPath()
    p.moveTo(pts[0][0], H - pts[0][1])
    for a, b in pts[1:]:
        p.lineTo(a, H - b)
    C.setStrokeColor(HexColor(c))
    C.setLineWidth(w)
    if fill:
        p.close()
        C.setFillColor(HexColor(fill))
    C.drawPath(p, stroke=1, fill=bool(fill))


def mark(x, y, r, c, kind="o", solid=True, width=2):
    C.setLineWidth(width)
    C.setFillColor(HexColor(c if solid else WHT))
    C.setStrokeColor(HexColor(c))
    if kind == "s":
        C.rect(x - r, H - y - r, 2 * r, 2 * r, stroke=1, fill=1)
    elif kind == "t":
        poly(
            [(x, y - r * 1.1), (x + r * 1.05, y + r * 0.82), (x - r * 1.05, y + r * 0.82)],
            c,
            width,
            c if solid else WHT,
        )
    elif kind == "d":
        poly([(x, y - r), (x - r, y), (x, y + r), (x + r, y)], c, width, c if solid else WHT)
    else:
        C.circle(x, H - y, r, stroke=1, fill=1)


def txt(x, y, s, size=17, b=0, c=INK, align="l", mw=None):
    font = "B" if b else "R"
    wid = pdfmetrics.stringWidth(s, font, size)
    left = x - {"l": 0, "r": wid, "c": wid / 2}[align]
    if mw and wid > mw + 0.1:
        raise ValueError(("LENGTH", N, s, round(wid, 1), mw))
    assert left >= -0.1 and left + wid <= W + 0.3 and y > 0 and y <= H + 1, (s, left, wid)
    box = (left, y - size * 0.72, left + wid, y + size * 0.15, s)
    for a, d, e, f, t in rects:
        if min(box[2], e) - max(a, left) > 0.4 and min(f, box[3]) - max(d, box[1]) > 1.3:
            raise ValueError(("TOUCH", N, s, t))
    rects.append(box)
    C.setFont(font, size)
    C.setFillColor(HexColor(c))
    C.drawString(left, H - y, s)


def head(x, y, n, text, size=21):
    mark(x + 12, y - 7, 12, INK, "o", True, 0.5)
    txt(x + 12, y - 1, str(n), 16, 1, WHT, "c")
    txt(x + 34, y, text, size, 1)


def arr(x, y, a, b, c=SUB, w=2, r=7):
    line(x, y, a, b, c, w)
    ang = math.atan2(b - y, a - x)
    poly(
        [(a - r * math.cos(ang - t), b - r * math.sin(ang - t)) for t in [-0.52, 0, 0.52]][:1]
        + [(a, b), (a - r * math.cos(ang - 0.52), b - r * math.sin(ang - 0.52))],
        c,
        w,
    )


def num(x, d=3):
    return f"{x:+.{d}f}".replace("-", "−")


def axisnum(x):
    return str(x).replace("-", "−")


def trace(x, y, w, h, vs, col, lw=2.2):
    pts = [(x + w * i / (len(vs) - 1), y - v * h) for i, v in enumerate(vs)]
    poly(pts, col, lw)


def join(ytop, down=True):
    # symmetric fork. Arrows mark logical motivation only.
    a, b = 233, 727
    m = 480
    if down:
        for x in (a, b):
            line(x, ytop, x, ytop + 10, SUB, 1.8)
        line(a, ytop + 10, b, ytop + 10, SUB, 1.8)
        arr(m, ytop + 10, m, ytop + 26, SUB, 1.9)
    else:
        line(m, ytop, m, ytop + 12, SUB, 1.8)
        line(a, ytop + 12, b, ytop + 12, SUB, 1.8)
        for x in (a, b):
            arr(x, ytop + 12, x, ytop + 27, SUB, 1.9)


def top_left(x, y):
    head(x, y + 21, "1", "Can a new view improve a forecast?")
    v = [
        -0.48,
        -0.10,
        0.60,
        0.29,
        0.04,
        -0.76,
        -0.55,
        -0.15,
        0.84,
        0.64,
        0.26,
        0.68,
        -0.08,
        -0.24,
        0.11,
        -0.50,
        -0.08,
        0.31,
        0.16,
        -0.28,
        0.75,
        0.52,
        0.33,
        0.13,
        -0.39,
        0.14,
        0.67,
        0.95,
        -0.22,
        -0.07,
    ]

    # Schematic only, evaluated on exactly 512 positions with the actual endpoint rule.
    def interp(i):
        pos = i * (len(v) - 1) / 511
        j = min(int(pos), len(v) - 2)
        return v[j] + (pos - j) * (v[j + 1] - v[j])

    signal = [interp(i) for i in range(512)]
    rev = [signal[abs(507 - i)] for i in range(512)]
    for j, (label, vs, col) in enumerate(
        [("Original", signal, SKY), ("Reversed view", rev, TEAL)]
    ):
        yy = y + 54 + 34 * j
        txt(x, yy + 6, label, 17, 0, SUB)
        line(x + 130, yy, x + 438, yy, GRID, 1)
        trace(x + 130, yy, 308, 15, vs, col, 2.7)
        k = vs.index(max(vs))
        mark(x + 130 + 308 * k / (len(vs) - 1), yy - 15 * vs[k], 3.8, col)
    txt(x, y + 124, "Toto’s loss fell in both exploratory samples.", 17, 1)
    txt(x, y + 145, "The second view contains no new information.", 17, 0, SUB)


def top_right(x, y):
    head(x, y + 21, "2", "Does context change the response?")
    past = [
        0,
        0.47,
        0.8,
        0.42,
        -0.19,
        -0.50,
        -0.78,
        -0.31,
        0.04,
        0.5,
        0.75,
        0.5,
        0.03,
        -0.53,
        -0.79,
        -0.30,
        0.07,
        0.61,
        0.8,
        0.42,
        0.08,
        -0.4,
        -0.78,
        -0.36,
        0,
    ]
    suffix = [
        0,
        0.26,
        0.32,
        -0.6,
        -0.75,
        -0.10,
        0.15,
        0.62,
        0.48,
        -0.28,
        -0.04,
        0.67,
        0.87,
        0.09,
        -0.25,
        -0.60,
        -0.12,
        0.15,
    ]
    perm = [
        0,
        5,
        11,
        14,
        1,
        6,
        9,
        16,
        2,
        18,
        4,
        19,
        15,
        7,
        17,
        13,
        22,
        10,
        3,
        8,
        21,
        20,
        12,
        23,
        24,
    ]
    rect(x + 231, y + 33, 125, 71, SOFT)
    for j, (lab, vs) in enumerate([("Shuffled", [past[i] for i in perm]), ("In order", past)]):
        yy = y + 54 + 34 * j
        txt(x, yy + 6, lab, 17, 0, SUB)
        line(x + 88, yy, x + 355, yy, GRID, 1)
        trace(x + 88, yy, 143, 15, vs, SKY, 2.4)
        trace(x + 231, yy, 123, 15, suffix, TEAL, 2.6)
        arr(x + 365, yy, x + 378, yy, SUB, 1.7, 5)
        txt(x + 446, yy + 6, f"{data['loadings'][j]:.3f}", 19, 1, INK, "r")
    txt(x, y + 124, "Chronos-2 loading on the same signal", 17, 1)
    txt(x, y + 145, "The shaded recent history is identical.", 17, 0, SUB)


def reference(x, y):
    # Gaussian residual densities. Each error is centered at its own conditional mean.
    k, full = oracle()
    phi = lambda z: math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
    assert abs(k * (1 - full) - 0.05413231) < 5e-9
    txt(x, y, "Optimal loss in either task", 18, 1)
    left = x + 1
    base = y + 106
    cx = left + 103
    line(left, base, left + 206, base, LITE, 1.3)
    line(cx, base, cx, y + 8, GRID, 1.2, (3, 4))
    for j, (sigma, col, label) in enumerate(
        [(1, SKY, "Target alone"), (full, INK, "With companions")]
    ):
        pts = [
            (left + 206 * i / 200, base - 180 * phi((i - 100) * 0.033 / sigma) / sigma)
            for i in range(201)
        ]
        C.setDash([6, 4] if not j else [])
        poly(pts, col, 3.1)
        C.setDash([])
        yy = y + 40 + 59 * j
        line(x + 223, yy - 5, x + 254, yy - 5, col, 3.1, (6, 4) if j == 0 else ())
        txt(x + 265, yy, label, 16.9, 0, col)
        txt(x + 265, yy + 22, f"{k*sigma:.5f}", 19.6, 1, col)
    txt(cx, y + 130, "Y − conditional mean", 16.5, 0, SUB, "c")
    mark(cx, base, 2.1, INK)


def central(x, y):
    txt(x, y, "Loss saved vs. original forecast", 18, 1)
    txt(x + 494, y, "Chronos-2", 16.4, 0, SUB, "r")
    xx = x + 289
    line(xx, y + 16, xx, y + 115, INK, 1.8)
    for j, (lab, row) in enumerate([("No recurrence", "L"), ("Recurrence", "O")]):
        yy = y + 38 + 53 * j
        txt(x, yy + 6, lab, 16.6, 1)
        for i, v in enumerate(study["matched_rates"][row]):
            a = xx + v * 45
            b = yy - 10 + i * 20
            col = [TEAL, ORANGE][i]
            rect(min(xx, a), b - 5.8, abs(v * 45), 11.6, col)
            txt(
                a + (7 if v > 0 else -7),
                b + 5,
                ["G  ", "C3  "][i] + num(v, 2) + "%",
                16.3,
                1,
                col,
                "l" if v > 0 else "r",
            )
    txt(xx, y + 137, "0", 16, 1, INK, "c")
    txt(xx - 23, y + 137, "Higher loss", 16, 0, SUB, "r")
    txt(xx + 23, y + 137, "Lower loss", 16, 0, SUB)


def foot_left(x, y):
    head(x, y + 21, 4, "Can history guide the choice?", 21)
    txt(x, y + 49, f"Paired ridge   ·   {study['n']:,} separate roots", 17, 0, SUB)
    for j, (label, row) in enumerate(zip(STEP_LABELS[:2], study['windows'])):
        yy = y + 79 + 30*j
        txt(x, yy, label, 18, 1)
        txt(x + 150, yy, "Gain supported" if row['lower'] > 0 else "Gain unresolved",
            18, 1, TEAL if row['lower'] > 0 else SUB)
    txt(x, y + 137, "The oldest rows still help an ideal chooser.", 17, 0, SUB)


def foot_right(x, y):
    head(x, y + 21, 5, "Can adjustment reverse the ranking?")
    txt(x, y + 49, "Loss saved by G at 21 German stations", 17, 0, SUB)
    base = x + 250
    line(base, y + 60, base, y + 114, SUB, 1.6)
    for j, (lbl, value) in enumerate(zip(["As issued", "Adjusted"], data["german_percent"])):
        yy = y + 72 + j * 30
        txt(x, yy + 6, lbl, 17, 1)
        a = base + value * 27
        line(base, yy, a, yy, TEAL, 3.3)
        mark(a, yy, 5, TEAL)
        txt(a + (12 if j else -12), yy + 6, num(value, 2) + "%", 18, 1, TEAL, "l" if j else "r")
    txt(x, y + 137, "At 19 sites, only the adjusted sign is clear.", 17, 0, SUB)


def fig1():
    begin("five-questions", 672, "From predictive information to intervention value")
    top_left(6, 1)
    top_right(501, 1)
    line(478, 0, 478, 149)
    join(156)
    txt(18, 187, "Hold the information fixed", 17, 1, SKY)
    txt(941, 187, "Test the effect on loss", 17, 1, SKY, "r")
    rect(0, 195, 960, 252, FAINT)
    line(0, 195, 960, 195, INK, 2.5)
    head(17, 227, 3, "Should useful series receive more weight?", 23)
    txt(941, 226, "18,432 fresh matched pairs", 18, 1, SUB, "r")
    reference(19, 262)
    line(437, 248, 437, 399, GRID, 1.6)
    central(456, 262)
    rect(0, 415, 960, 40, INK)
    txt(480, 442, takeaway(), 18, 1, WHT, "c", 938)
    join(457, False)
    txt(18, 488, "Choose among forecasts", 17, 1, SKY)
    txt(941, 488, "Adjust each forecast", 17, 1, SKY, "r")
    foot_left(6, 501)
    foot_right(501, 501)
    line(478, 501, 478, 639)
    txt(480, 667, "Arrows motivate questions across studies. They do not imply causation.", 16, 0, SUB, "c")
    finish()


def takeaway():
    k, full = oracle()
    return (f"Equal optimal gain ({k*(1-full):.8f}). Scaling (C3) reproduces "
            f"{100*study['scale_ratio']:.2f}% of the contrast in absolute savings.")


STEP_LABELS = ("512 → 1,024", "1,024 → 2,048", "512 → 2,048")


def history_sketch(x, y):
    # Shared segments are drawn from exactly the same schematic coordinates.
    txt(x, y, "Three histories per root", 18, 1)
    txt(x + 420, y, "Weight", 16, 1, SUB, "r")
    rect(x + 211, y + 9, 75, 58, "#E4ECF6")
    rect(x + 286, y + 9, 75, 88, SOFT)
    for i, label in enumerate(["Twin 1", "Twin 2", "Third"]):
        yy = y + 23 + i*30
        txt(x, yy + 6, label, 17)
        txt(x + 416, yy + 6, ["¼", "¼", "½"][i], 19, 1, INK, "r")
        for j in range(4):
            seed = 0 if j == 3 or (j == 2 and i < 2) else 1 + i
            v = [math.sin(k*math.pi/16)*math.sin((j+2)*k*.39+seed*2) for k in range(17)]
            color = TEAL if j == 3 else SKY if j == 2 and i < 2 else SUB
            trace(x + 61 + j*75, yy, 75, 11, v, color, 2.2)
    txt(x, y + 119, "Twins share 1,024 rows. All share the last 512.", 17, 0, SUB)


def windows(x, y):
    txt(x, y, "Rows visible to paired ridge", 18, 1)
    txt(x + 403, y, "Origin", 16, 1, SUB, "c")
    line(x + 403, y + 9, x + 403, y + 96, INK, 2)
    for i, row in enumerate(study['windows']):
        width = 315 * row["rows"] / 2048
        yy = y + 23 + i*30
        txt(x, yy + 6, f"{row['rows']:,}", 18, 1)
        rect(x + 88, yy - 8, 315, 16, FAINT)
        rect(x + 403 - width, yy - 8, width, 16, [TEAL, SKY, INK][i])
    txt(x, y + 119, "Chronos-2 sees all 2,048 rows in every case.", 17, 0, SUB)


def gain_marks(origin, scale, y, row):
    x = origin + row['gain'] * scale
    a = origin + row['lower'] * scale
    line(a, y, x, y, SKY, 2)
    mark(a, y, 6, SKY, "t", False, 2.5)
    mark(x, y, 6, INK)


def share_marks(origin, scale, y, row):
    for j, key in enumerate(("original", "refined")):
        a, b = [origin + v*100*scale for v in row[key]]
        color = SUB if j == 0 else TEAL
        yy = y + 16*j - 8
        line(a, yy, b, yy, color, 2.6 if not j else 4, () if j else (6, 5))
        for x in (a, b):
            line(x, yy - 5, x, yy + 5, color, 2.1)
        mark(origin + row['share']*100*scale, yy, 4.2, INK, "o", j == 1, 2)


def grid(origin, scale, ticks, top, bottom):
    for t in ticks:
        x = origin + scale*t
        line(x, top, x, bottom, INK if t == 0 else LITE, 1.8 if t == 0 else 1.1)
        txt(x, bottom + 20, axisnum(t), 16, int(t == 0), SUB, "c")


def signed_lower(row):
    return num(math.floor(Fraction(row["lower"])*100)/100, 2)


def interval_text(row, key):
    lo, hi = row[key]
    return "[" + outward_pct(lo)[:-1] + ", " + outward_pct(hi, upper=True)[:-1] + "]"


def memory():
    begin("decision-memory", 648, "How much does seeing more history help paired ridge?")
    head(6, 22, "A", "A fixed forecast origin, three views for the chooser", 22)
    txt(948, 22, f"{study['n']:,} roots   ·   Schematic", 17, 1, SUB, "r")
    history_sketch(12, 55)
    line(476, 38, 476, 178)
    windows(507, 55)
    rect(0, 189, 960, 204, FAINT)
    head(8, 217, "B", "Gain from a longer history", 22)
    txt(947, 217, "Bounded expected pinball loss saved   ·   millionths", 18, 1, SUB, "r")
    txt(14, 248, "Visible rows", 17, 1, SUB)
    for x, symbol, label in [(713, "o", "Gain"), (806, "t", "95% lower limit")]:
        mark(x, 242, 5, INK if symbol == "o" else SKY, symbol, symbol == "o", 2)
        txt(x + 13, 248, label, 17, 1, SUB)
    grid(332, 2.15, [-60, 0, 60, 120, 160], 250, 362)
    for i, row in enumerate(study['windows']):
        y = 267 + i*39
        txt(14, y + 6, STEP_LABELS[i], 18, 1)
        gain_marks(332, 2.15, y, row)
        txt(773, y + 6, num(row["gain"], 2), 18, 1, INK, "r")
        txt(936, y + 6, signed_lower(row), 18, 1, SKY, "r")
    head(8, 424, "C", "Share of full-history opportunity captured over the best fixed choice", 22)
    txt(948, 424, "Percent", 17, 1, SUB, "r")
    txt(14, 456, "Rows", 17, 1, SUB)
    txt(161, 456, "Share", 17, 1, SUB, "r")
    for x, label, c, dash in [(637, "Prespecified", SUB, (6,5)), (811, "Post hoc", TEAL, ())]:
        line(x, 450, x + 26, 450, c, 3, dash)
        txt(x + 34, 456, label, 17, 1, c)
    grid(395, 9.5, [-20, -10, 0, 10, 20], 461, 582)
    for i, row in enumerate(study['windows']):
        y = 479 + i*42
        txt(14, y + 6, f"{row['rows']:,}", 18, 1)
        txt(161, y + 6, num(row['share']*100, 2), 18, 1, INK, "r")
        share_marks(395, 9.5, y, row)
        txt(772, y + 6, interval_text(row, "original"), 17.5, 0, SUB, "r")
        txt(945, y + 6, interval_text(row, "refined"), 17.5, 1, TEAL, "r")
    rect(0, 612, 960, 36, INK)
    txt(480, 636, "Both bands use the same simultaneous 95% guarantee. Neither longer window is established as best.",
        17, 1, WHT, "c")
    finish()


def memory_mobile():
    begin("decision-memory-mobile", 1188, "Choosing with a longer history", 480)
    head(12, 30, "A", "Three views, one origin", 23)
    txt(14, 59, f"{study['n']:,} separate roots   ·   Schematic", 18, 0, SUB)
    history_sketch(21, 100)
    windows(21, 262)
    rect(0, 408, 480, 338, FAINT)
    head(12, 440, "B", "Gain from a longer history", 22)
    txt(16, 470, "Bounded pinball loss saved in millionths", 18)
    mark(24, 492, 5, INK)
    txt(39, 499, "Gain", 18, 1)
    mark(137, 492, 6, SKY, "t", False, 2.5)
    txt(152, 499, "One-sided 95% lower limit", 18, 1, SKY)
    grid(155, 1.8, [-60, 0, 60, 120, 160], 517, 710)
    for i, row in enumerate(study['windows']):
        y = 565 + i*64
        rect(0, y - 40, 480, 23, FAINT)
        txt(15, y - 22, STEP_LABELS[i], 19, 1)
        txt(314, y - 22, num(row["gain"], 2), 19, 1, INK, "r")
        txt(460, y - 22, signed_lower(row), 19, 1, SKY, "r")
        gain_marks(155, 1.8, y, row)
    head(12, 781, "C", "Full-history opportunity captured", 22)
    txt(15, 811, "Share over the best fixed choice in percent", 18)
    for x, label, c, dash in [(16, "Prespecified", SUB, (6,5)), (246, "Post hoc", TEAL, ())]:
        line(x, 838, x + 25, 838, c, 3, dash)
        txt(x + 35, 844, label, 18, 1, c)
    grid(225, 9.5, [-20, -10, 0, 10, 20], 862, 1086)
    for i, row in enumerate(study['windows']):
        y = 911 + i*79
        rect(0, y - 44, 480, 24, WHT)
        txt(12, y - 25, f"{row['rows']:,} rows", 17, 1)
        txt(164, y - 25, num(row["share"]*100, 2), 17, 1, INK, "r")
        txt(319, y - 25, interval_text(row, "original"), 17, 0, SUB, "r")
        txt(468, y - 25, interval_text(row, "refined"), 17, 1, TEAL, "r")
        share_marks(225, 9.5, y, row)
    rect(0, 1127, 480, 61, INK)
    txt(240, 1150, "Both bands use the same 95% guarantee.", 18, 1, WHT, "c")
    txt(240, 1176, "Neither longer window is established as best.", 18, 1, WHT, "c")
    finish()


def whisk(x1, x2, y, col, thick=2.7, caps=5):
    line(x1, y, x2, y, col, thick)
    if x2 - x1 < 8:
        return
    for x in (x1, x2):
        line(x, y - caps, x, y + caps, col, 1.9)


def axis(f, ticks, up, down, label=True):
    for t in ticks:
        x = f(t)
        line(x, up, x, down, INK if t == 0 else GRID, 1.8 if t == 0 else 1)
        if label:
            txt(x, down + 21, axisnum(t), 16, 1 if t == 0 else 0, SUB, "c")


def samplekey(x, y):
    for dx, t, b in [(0, "Initial   512 pairs", False), (165, "New   18,432 pairs", True)]:
        mark(x + dx, y - 5.5, 5, INK, "o", b, 2.4)
        txt(x + dx + 14, y, t, 17, int(b), INK)


def showpair(f, col, y, key, valx):
    for d, tag in enumerate(["initial", "repeat"]):
        v, lo, hi = [a * 1000 for a in data[tag][key]]
        assert lo <= v <= hi
        yy = y - 10 + 20 * d
        whisk(f(lo), f(hi), yy, col, 2.4, 5.3)
        mark(f(v), yy, 4.7, col, "o", bool(d), 2.2)
        txt(valx, yy + 5.4, num(v), 16.7, d, col, "r")


def taskplot(x, y, k):
    txt(x, y + 21, "L    Without recurrence" if k == "L" else "O    With recurrence", 19.7, 1)
    txt(x + 445, y + 21, "Saving", 16, 0, SUB, "r")

    def f(u):
        return x + 125 + (u + 7) * 14.55

    axis(f, [-6, -3, 0, 3, 6, 9], y + 33, y + 206)
    txt(x, y + 226, "vs. original", 16, 0, SUB)
    for j, (name, arm, color) in enumerate(
        [("G  Amplify", "G", TEAL), ("C3  Scale", "C3", ORANGE), ("W  Reweight", "W", VIOLET)]
    ):
        yy = y + 62 + j * 58
        txt(x, yy + 6, name, 17.4, 1, color)
        showpair(f, color, yy, k + arm, x + 445)
        if j < 2:
            line(x, yy + 29, x + 445, yy + 29, "#E1E9EB", 1)


def direct(x, y):
    head(x, y + 21, "B", "Does G beat C3 on average?")
    txt(x, y + 49, "G advantage over C3, averaged over both lengths", 17, 0, SUB)

    def f(v):
        return x + 101 + (v + 1.25) * 105

    axis(f, [-1.2, -0.6, 0, 0.6, 1.2], y + 66, y + 235)
    for j, (lab, key) in enumerate([("L", "Ldirect"), ("O", "Odirect"), ("O − L", "change")]):
        yy = y + 93 + 57 * j
        txt(x, yy + 6, lab, 18.3, 1, INK)
        showpair(f, INK, yy, key, x + 445)
        if j == 1:
            line(x, yy + 29, x + 445, yy + 29, GRID, 1)
    txt(x, y + 284, "Positive values favor G in L or O.", 17, 1, INK)


def lengths(x, y):
    head(x, y + 21, "C", "Where does the ranking flip?")
    txt(x, y + 49, "G advantage over C3 on the 18,432 new pairs", 17, 0, SUB)
    xa = x + 102
    xb = x + 337
    h0 = y + 150

    def py(z):
        return h0 - 42.5 * z

    for v in [2, 1, 0, -1, -2]:
        yy = py(v)
        line(x + 35, yy, x + 445, yy, INK if v == 0 else GRID, 1.8 if v == 0 else 1)
        txt(x + 18, yy + 5.5, axisnum(v), 16, int(v == 0), SUB, "r")
    for j, (task, col, m) in enumerate([("L", SKY, "o"), ("O", INK, "d")]):
        pts = []
        for i, k in enumerate(["512", "2048"]):
            v, lo, hi = [a * 1000 for a in data["context"]["B." + task + "." + k]]
            a = [xa, xb][i]
            b = py(v)
            pts.append((a, b, py(lo), py(hi), v))
        line(*pts[0][:2], *pts[1][:2], col, 3.8, () if j else (10, 6))
        for i, (a, b, lo, hi, v) in enumerate(pts):
            mark(a, b, 5.1, col, m, True, 1.4)
            ax = a - 11 if i == 0 else a + 12
            val = num(v)
            ytxt = b + 5
            if i == 0 and j == 0:
                ytxt = b - 2
            if i == 1:
                ytxt += -3 if j == 0 else 3
            if i:
                val = task + "   " + val
            txt(ax, ytxt, val, 16.6, 1, col, "l" if i else "r")
    for xx, t in [(xa, "512 steps"), (xb, "2,048 steps")]:
        txt(xx, y + 256, t, 16.7, 1, SUB, "c")
    txt(x, y + 284, "With recurrence, the original still beats both.", 17, 1, INK)


def fig2():
    begin("matched-effects", 636, "When do the effects of amplification and scaling diverge?")
    head(6, 23, "A", "How much loss does each intervention save?")
    samplekey(621, 22)
    txt(6, 53, "Expected pinball loss saved × 1,000", 17, 0, SUB)
    txt(949, 53, "Paired marginal 95% intervals in A and B", 17, 0, SUB, "r")
    line(6, 67, 954, 67, INK, 2.2)
    taskplot(8, 78, "L")
    taskplot(504, 78, "O")
    line(480, 83, 480, 306)
    line(6, 323, 954, 323, INK, 2.2)
    direct(8, 338)
    lengths(504, 338)
    line(480, 344, 480, 625)
    finish()


def stations(x, y, pop):
    head(
        x,
        y + 20,
        "A" if pop == "21" else "B",
        "All 21 stations" if pop == "21" else "19 stations, original fits",
    )
    txt(x + 448, y + 20, "3,353 cases" if pop == "21" else "2,687 cases", 16.6, 0, SUB, "r")

    def f(z):
        return x + 127 + (z + 40) * 4.23

    axis(f, [-40, -20, 0, 20], y + 37, y + 197)
    txt(x + 2, y + 218, "Saving", 16, 0, SUB)
    for j, (label, fit) in enumerate([("Issued", "raw"), ("Least", "ols"), ("Smooth", "pin")]):
        ym = y + 60 + j * 57
        if j == 1:
            txt(x, ym - 2, label, 17, 1)
            txt(x, ym + 17, "squares", 17, 1)
        else:
            txt(x, ym + 6, label, 17, 1)
        if j < 2:
            line(x, ym + 28.5, x + 448, ym + 28.5, GRID, 1)
        for i, (arm, col, m) in enumerate([("G", TEAL, "o"), ("C", ORANGE, "s")]):
            yy = ym - 10 + i * 20

            def coords(model):
                return [v * 1000 for v in data["germany"][pop][model + "_" + arm]]

            a = coords(fit)
            vals = [a]
            if j:
                b = coords(fit + "Mean")
                vals.append(b)
                line(f(a[0]), yy, f(b[0]), yy, "#7EB2AB" if not i else "#DBAA8F", 2.1)
            for n, (val, lo, hi) in enumerate(vals):
                assert lo <= val <= hi
                whisk(f(lo), f(hi), yy, col, 2.7, 5)
                mark(f(val), yy, 5 if m == "o" else 4.5, col, m, bool(n), 2.5)
                if i == 0:
                    right = n or (not j and pop == "19")
                    px = f(hi) + 10 if right else f(lo) - 10
                    length = pdfmetrics.stringWidth(num(val), "B", 16.4)
                    rect(px - 1 - (0 if right else length), yy - 8, length + 2, 16, WHT)
                    txt(px, yy + 5.5, num(val), 16.4, 1, TEAL, "l" if right else "r")


def germany():
    begin(
        "german-sensitivity",
        290,
        "What changes when the fitted adjustment uses the history mean?",
    )
    for x, m, c, t in [(14, "o", TEAL, "G   Amplify"), (151, "s", ORANGE, "C3   Scale")]:
        mark(x, 14, 5, c, m, True, 2.3)
        txt(x + 14, 20, t, 17.3, 1, c)
    for x, b, t in [(316, False, "No mean"), (445, True, "With mean")]:
        mark(x, 14, 5, INK, "o", b, 2.2)
        txt(x + 14, 20, t, 17.3, 0)
    txt(950, 20, "Saving vs. matched original × 1,000", 17, 0, SUB, "r")
    line(6, 35, 954, 35, INK, 2.2)
    stations(8, 48, "21")
    stations(504, 48, "19")
    line(480, 48, 480, 274)
    finish()


def operations():
    names = [("Original", INK), ("Reweight", VIOLET), ("Scale all", ORANGE), ("Amplify", TEAL)]
    for (tag, (a, b)), (name, col) in zip(weights(0.6).items(), names):
        yield tag, name, a, b, col


def arms():
    begin("intervention-design", 200, "Two ways to change attention at one fixed head input")
    # Matched conceptual 2x2 with a common input to every cell.
    line(2, 2, 958, 2, INK, 2)
    line(2, 198, 958, 198, INK, 2)
    txt(9, 30, "Total weight", 18, 1)
    txt(234, 30, "Original companion odds", 18.5, 1)
    txt(598, 30, "Doubled companion odds", 18.5, 1)
    line(2, 45, 958, 45)
    line(2, 118, 958, 118)
    line(194, 46, 194, 195)
    line(558, 46, 558, 195)
    txt(10, 78, "Unit total", 18, 1)
    txt(10, 102, "1.00", 17, 0, SUB)
    txt(10, 152, "Increased total", 18, 1)
    txt(10, 176, "1.40", 17, 0, SUB)
    for j, (tag, name, a, b, c) in enumerate(operations()):
        x = 217 + 364 * (j % 2)
        y = 73 + 74 * (j // 2)
        txt(x, y, tag, 20, 1, c)
        txt(x + 39, y, name, 18, 1, c)
        txt(x + 319, y, f"{a:.2f} + {b:.2f}", 17, 0, SUB, "r")
        rect(x, y + 12, 227.8 * a, 17, "#95ABBA")
        rect(x + 227.8 * a + 1, y + 12, 227.8 * b - 1, 17, c)
    finish()


CHANGES = [
    ("S.J", "G    Amplification", TEAL, "o"),
    ("C.J", "C3  Scaling", ORANGE, "s"),
    ("B.J", "G relative to C3", INK, "d"),
]


def contrast():
    begin("paired-changes", 191, "How the paired changes in savings differ between tasks")
    line(2, 2, 958, 2, INK, 2.2)
    txt(9, 29, "Length effect, O − L", 17.6, 1)
    txt(405, 29, "Loss × 1,000", 17.6, 1, INK, "c")
    txt(688, 29, "Estimate", 17.6, 1, INK, "r")
    txt(950, 29, "Paired 95% interval", 17.6, 1, INK, "r")
    line(2, 40, 958, 40)

    def f(t):
        return 406 + 83 * t

    for tick in [-2, -1, 0, 1, 2]:
        xx = f(tick)
        line(xx, 45, xx, 159, INK if not tick else GRID, 1.8 if not tick else 1)
        txt(xx, 181, axisnum(tick), 16, int(tick == 0), SUB, "c")
    for j, (k, title, col, m) in enumerate(CHANGES):
        v, l, h = data["context"][k]
        y = 61 + 39 * j
        whisk(f(l * 1000), f(h * 1000), y, col, 3, 7)
        mark(f(v * 1000), y, 5, col, m)
        txt(9, y + 6, title, 18.3, 1, col)
        txt(688, y + 6, num(v * 1000, 5), 18.3, 1, col, "r")
        txt(950, y + 6, "[" + num(l * 1000, 5) + ", " + num(h * 1000, 5) + "]", 18.3, 0, col, "r")
        if j == 1:
            line(4, 119, 956, 119, GRID, 1.35)
    txt(948, 181, "All values in thousandths of pinball loss", 16, 0, SUB, "r")
    line(2, 189, 958, 189, INK, 1.8)
    finish()


def earlier():
    begin("earlier-history", 156, "Paired changes at fixed recent history")
    line(2, 2, 958, 2, INK, 2)
    line(2, 57, 958, 57, GRID, 1.6)
    line(2, 154, 958, 154, INK, 2)
    txt(8, 45, "Edit", 18, 1)
    txt(115, 45, "p", 18, 1, INK, "r")
    txt(950, 45, "Interaction", 18, 1, INK, "r")
    for x, s, u, v in [(303, "Recent L fixed", "LL", "OL"), (646, "Recent O fixed", "LO", "OO")]:
        txt(x, 24, s, 19, 1, INK, "c")
        txt(x - 118, 48, u, 17, 1, INK, "c")
        txt(x + 118, 48, v, 17, 1, INK, "c")
        txt(x, 48, "Earlier L to O", 15.8, 0, SUB, "c")
        line(x, 59, x, 150, LITE, 1.6)
    for x in [135, 474.5, 814]:
        line(x, 7, x, 150, GRID, 1)
    for j, (k, p, c) in enumerate([("G", "0.6", TEAL), ("C3", "0.6", ORANGE), ("G", "0", TEAL)]):
        row = data["history"][j]
        y = 75 + 31 * j
        txt(8, y + 6, k, 18, 1, c)
        txt(115, y + 6, p, 18, 0, INK, "r")
        for d, x in enumerate((303, 646)):
            v, w = row[2 * d : 2 * d + 2]
            txt(x - 118, y + 6, num(v), 17.8, 0, INK, "c")
            txt(x + 118, y + 6, num(w), 17.8, 0, INK, "c")
            line(x - 71, y, x + 71, y, "#E2EAEE", 1.8)
            start = x + v * 5.25
            end = x + w * 5.25
            arr(start, y, end, y, c, 2.4, 7)
            mark(start, y, 3.6, c, "o", False, 2)
        txt(950, y + 6, num(row[-1]), 18, 1, INK, "r")
    finish()


def mobile():
    begin("five-questions-mobile", 1286, "From predictive information to intervention value", 520)
    top_left(24, 10)
    line(24, 174, 496, 174)
    top_right(24, 186)
    arr(28, 349, 28, 375)
    txt(49, 370, "Hold information fixed and compare losses.", 19, 1, SKY)
    rect(0, 390, 520, 425, FAINT)
    head(14, 424, 3, "Should useful series receive more weight?", 21)
    reference(46, 462)
    line(17, 608, 503, 608)
    central(12, 638)
    txt(260, 804, "18,432 fresh matched pairs across both lengths", 18, 1, SUB, "c")
    rect(0, 816, 520, 92, INK)
    a, b = takeaway().split(". Scaling")
    txt(260, 840, a, 19, 1, WHT, "c")
    mid, end = b.split(" of the ")
    txt(260, 868, "Scaling" + mid, 19, 1, WHT, "c")
    txt(260, 894, "of the " + end, 19, 1, WHT, "c")
    foot_left(24, 925)
    line(24, 1082, 496, 1082)
    foot_right(24, 1094)
    txt(260, 1270, "Arrows indicate motivation across separate studies.", 17, 0, SUB, "c")
    finish()

    begin("intervention-design-mobile", 403, "Illustrative target and companion weights", 426)
    txt(14, 29, "Target + companions at self weight 0.60", 20, 1)
    for j, (tag, name, a, b, c) in enumerate(operations()):
        y = 105 + 77 * j + 35 * (j // 2)
        if j % 2 == 0:
            rect(0, y - 62, 426, 32, FAINT)
            txt(14, y - 39, f"Total weight   {a+b:.2f}", 19, 1)
        txt(14, y, tag, 20, 1, c)
        txt(57, y, name, 19, 1, c)
        txt(411, y, ("3/7 + 4/7" if tag == "W" else f"{a:.2f} + {b:.2f}"), 19, 1, INK, "r")
        rect(14, y + 11, 283 * a, 17, "#95ABBA")
        rect(15 + 283 * a, y + 11, 283 * b - 1, 17, c)
    finish()

    begin("matched-effects-mobile", 1268, "Matched effects at the two observed lengths", 478)
    head(13, 30, "A", "How much loss does each edit save?", 21)
    txt(13, 62, "Expected pinball loss saved × 1,000", 18, 1)
    txt(13, 89, "Paired marginal 95% intervals in A and B", 18, 0, SUB)
    samplekey(62, 120)
    for y, plot in [
        (140, lambda x, y: taskplot(x, y, "L")),
        (394, lambda x, y: taskplot(x, y, "O")),
        (648, direct),
        (960, lengths),
    ]:
        line(12, y - 5, 466, y - 5, INK, 2)
        plot(14, y + 5)
    finish()

    begin("paired-changes-mobile", 412, "Paired changes in saving", 450)
    txt(16, 30, "Length effect, O − L", 21, 1)
    txt(16, 58, "Pinball × 1,000 with paired 95% intervals", 18, 0, SUB)

    def f(t):
        return 225 + 98 * t

    for tick in range(-2, 3):
        for y in [131, 235, 339]:
            line(f(tick), y - 17, f(tick), y + 17, INK if tick == 0 else LITE, 1.8)
        txt(f(tick), 399, axisnum(tick), 18, int(tick == 0), SUB, "c")
    for j, (k, title, col, m) in enumerate(CHANGES):
        v, l, h = [z * 1000 for z in data["context"][k]]
        y = 99 + 104 * j
        txt(16, y, title, 20, 1, col)
        txt(434, y, num(v, 5), 20, 1, col, "r")
        whisk(f(l), f(h), y + 32, col, 3, 7)
        mark(f(v), y + 32, 5, col, m)
        txt(225, y + 72, f"[{num(l,5)}, {num(h,5)}]", 18, 0, INK, "c")
        if j < 2:
            line(16, y + 84, 434, y + 84)
    finish()

    begin("earlier-history-mobile", 492, "Changing earlier history at fixed recent history", 462)
    txt(14, 29, "Savings × 1,000 as older L changes to O", 20, 1)
    for j, (tag, prob, col) in enumerate(
        [("G", "0.6", TEAL), ("C3", "0.6", ORANGE), ("G", "0", TEAL)]
    ):
        row = data["history"][j]
        y = 74 + 142 * j
        rect(0, y - 26, 462, 37, FAINT)
        txt(14, y, f"{tag}     p = {prob}", 20, 1, col)
        txt(448, y, "Interaction   " + num(row[-1]), 19, 1, INK, "r")
        for d, recent in enumerate(["L", "O"]):
            v, w = row[2 * d : 2 * d + 2]
            yy = y + 40 + 44 * d
            txt(14, yy + 6, "Recent " + recent, 18, 1)
            txt(180, yy + 6, num(v), 18, 0, INK, "r")
            txt(448, yy + 6, num(w), 18, 0, INK, "r")
            line(195, yy, 365, yy, GRID, 1.6)
            line(280, yy - 16, 280, yy + 16, SUB, 1.6)
            arr(280 + 6 * v, yy, 280 + 6 * w, yy, col, 2.5, 8)
            mark(280 + 6 * v, yy, 4, col, "o", False)
    txt(231, 479, "The vertical line marks zero saving.", 17, 0, SUB, "c")
    finish()

    begin("german-sensitivity-mobile", 628, "Original fits on 21 and 19 stations", 478)
    txt(14, 29, "Saving vs. matched original × 1,000", 21, 1)
    txt(14, 57, "Whiskers show ±5 paired design SE", 18, 0, SUB)
    for x, m, c, t in [(24, "o", TEAL, "G   Amplify"), (236, "s", ORANGE, "C3   Scale")]:
        mark(x, 81, 5, c, m, True, 2.3)
        txt(x + 15, 87, t, 18, 1, c)
    for x, b, t in [(24, False, "No mean"), (236, True, "With mean")]:
        mark(x, 110, 5, INK, "o", b, 2.2)
        txt(x + 15, 116, t, 18, int(b))
    for pop, y in [("21", 146), ("19", 392)]:
        line(14, y - 12, 464, y - 12, INK, 2)
        stations(14, y, pop)
    finish()


if __name__ == "__main__":
    fig1()
    arms()
    fig2()
    contrast()
    earlier()
    germany()
    memory()
    memory_mobile()
    mobile()
