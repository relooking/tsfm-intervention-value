"""Draw paired savings on one shared scale. Coordinates use thousandths of risk."""
from .germany import RULES


def forest(rows):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="500" '
             'viewBox="0 0 1000 500" role="img" aria-labelledby="title description">',
             '<title id="title">German savings with fixed output maps</title>',
             '<desc id="description">Issued intervals cross zero on 19 sites. '
             'With the mean, both edits beat matched native on both panels.</desc>',
             '<rect width="1000" height="500" fill="white"/>',
             '<g fill="#132f40" font-family="Arial, sans-serif" font-size="15">']

    def label(x, y, text, size=15, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}">{text}</text>')

    label(26, 34, "Does the edit beat native under the same output rule?", 23)
    label(26, 62, "Paired savings × 1,000   /   Scaled twice pinball   /   Fixed fits, five design SE on each side")
    for i, rule in enumerate(RULES.values()):
        label(26, 143+57*i, rule)
    for p, zero in [("21", 435), ("19", 850)]:
        label(zero-70, 100, p+" stations", 19, "middle")
        for tick in range(-40, 21, 10):
            x = zero+6*tick
            stroke = "#455e68" if not tick else "#d7e0e5"
            parts.append(f'<path d="M{x} 112V393" stroke="{stroke}"/>')
            label(x, 415, str(tick), 14, "middle")
        for i, rule in enumerate(RULES):
            for arm, dy, color in [("G", -9, "#00655f"), ("C", 9, "#9b4713")]:
                r = rows[f"{p}/S/{rule}/{arm}"]
                left, x, right = [zero+6000*r[k] for k in ("low", "estimate", "high")]
                y = 138+57*i+dy
                parts.append(f'<path d="M{left:.3f} {y}H{right:.3f}" stroke="{color}" stroke-width="2.5"/>')
                if arm == "G":
                    parts.append(f'<circle cx="{x:.3f}" cy="{y}" r="5" fill="{color}"/>')
                else:
                    parts.append(f'<rect x="{x-4:.3f}" y="{y-4}" width="8" height="8" '
                                 f'stroke="{color}" stroke-width="2" fill="white"/>')
    label(26, 457, "●  G     □  C3", 17)
    label(195, 457, "Negative favors native")
    label(970, 457, "Positive favors the edit", anchor="end")
    parts.append("</g></svg>")
    return "\n".join(parts)+"\n"
