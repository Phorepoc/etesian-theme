#!/usr/bin/env python3
# Copyright The Phorepoc Authors
# SPDX-License-Identifier: AGPL-3.0-only
"""gen_svg_icons -- our own icons as SVG (rendered by the phone at the exact size: no scaling aliasing), the same look as
gen_n9_style_icons.py: a squircle (n = 2.8) with a vertical gradient, a lighter top gloss and a white glyph.
    python3 tools/gen_svg_icons.py        writes skin/icons/<name>.svg"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "skin", "icons")
N = 172.0
C = N / 2


def squircle(inset=3.0, n=2.8, steps=96):
    r = C - inset
    pts = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        ca, sa = math.cos(a), math.sin(a)
        x = C + r * math.copysign(abs(ca) ** (2 / n), ca)
        y = C + r * math.copysign(abs(sa) ** (2 / n), sa)
        pts.append("%.2f,%.2f" % (x, y))
    return "M" + " L".join(pts) + " Z"


def gradient_strips(top, bottom, inset=3.0, n=2.8, strips=24, sub=4):
    """The vertical gradient as solid strips cut to the squircle (the phone's SVG encoder drops linearGradient)."""
    r = C - inset
    def half(y):                                            # the squircle's half-width at height y
        t = min(abs(y - C) / r, 1.0)
        return r * (1 - t ** n) ** (1 / n)
    out = ""
    y0s = C - r
    for k in range(strips):
        a, b = y0s + 2 * r * k / strips, y0s + 2 * r * (k + 1) / strips + (1.2 if k < strips - 1 else 0)
        ys = [a + (b - a) * j / sub for j in range(sub + 1)]
        pts = [(C + half(y), y) for y in ys] + [(C - half(y), y) for y in reversed(ys)]
        m = (k + 0.5) / strips
        col = tuple(round(top[i] + (bottom[i] - top[i]) * m) for i in range(3))
        out += '<polygon points="%s" fill="%s"/>\n' % (" ".join("%.2f,%.2f" % p for p in pts), hexc(col))
    return out


def hexc(t): return "#%02X%02X%02X" % t


def rr(x0, y0, x1, y1, r, fill="#FFFFFF", op=1.0):
    return '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="%s" fill-opacity="%g"/>\n' % (x0, y0, x1 - x0, y1 - y0, r, fill, op)


def circ(cx, cy, r, fill="#FFFFFF"):
    return '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>\n' % (cx, cy, r, fill)


def ring(cx, cy, rx, ry, w):
    return '<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="none" stroke="#FFFFFF" stroke-width="%g"/>\n' % (cx, cy, rx, ry, w)


def line(pts, w, col="#FFFFFF"):
    return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"/>\n' % (
        " ".join("%.2f,%.2f" % p for p in pts), col, w)


def folder_tab():
    return rr(C - 50, C - 46, C - 6, C - 26, 8, op=0.6) + '<rect x="%g" y="%g" width="%g" height="3" fill="#FFFFFF" fill-opacity="0.47"/>\n' % (C - 62, C - 23.5, 124)


def glyph(name):
    y = C + 16
    dk = "#DC8C00"
    if name == "folder":
        return folder_tab()
    if name == "folder_internet":
        return folder_tab() + ring(C, y, 30, 30, 6) + ring(C, y, 13, 30, 5) + line([(C - 30, y), (C + 30, y)], 5)
    if name == "folder_games":
        return (folder_tab() + rr(C - 40, y - 18, C + 40, y + 20, 18) + rr(C - 28, y - 3, C - 12, y + 3, 1, dk) + rr(C - 23, y - 8, C - 17, y + 8, 1, dk)
                + circ(C + 16, y - 4, 5, dk) + circ(C + 27, y + 5, 5, dk))
    if name == "folder_apps":
        return folder_tab() + "".join(rr(C + i * 22 - 8, y + j * 22 - 8, C + i * 22 + 8, y + j * 22 + 8, 4) for i in (-1, 0, 1) for j in (-1, 0, 1))
    if name == "messages":
        return rr(C - 46, C - 32, C + 46, C + 32, 7) + line([(C - 42, C - 26), (C, C + 4), (C + 42, C - 26)], 5, "#288CAA")
    if name == "newmessage":                                # an envelope with a plus badge
        return (rr(C - 46, C - 28, C + 34, C + 30, 7) + line([(C - 42, C - 22), (C - 6, C + 4), (C + 30, C - 22)], 5, "#288CAA")
                + circ(C + 34, C + 30, 20, "#FFFFFF") + line([(C + 34, C + 20), (C + 34, C + 40)], 6, "#288CAA")
                + line([(C + 24, C + 30), (C + 44, C + 30)], 6, "#288CAA"))
    if name == "scut_call":                                 # a handset
        return ('<path d="M%g,%g Q%g,%g %g,%g" fill="none" stroke="#FFFFFF" stroke-width="16" stroke-linecap="round"/>\n' % (C - 30, C - 30, C - 30, C + 30, C + 30, C + 30)
                + rr(C - 46, C - 44, C - 18, C - 24, 8) + rr(C + 18, C + 24, C + 46, C + 44, 8))
    if name == "scut_settings":                             # a gear
        teeth = "".join('<rect x="%.2f" y="%.2f" width="16" height="22" rx="3" fill="#FFFFFF" transform="rotate(%d %g %g)"/>\n'
                        % (C - 8, C - 46, a, C, C) for a in range(0, 360, 45))
        return teeth + circ(C, C, 32) + circ(C, C, 13, "#5A6478")
    if name == "scut_feed":                                 # the feed mark
        return (circ(C - 26, C + 26, 9) + '<path d="M%g,%g A44,44 0 0 1 %g,%g" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round"/>\n'
                % (C - 34, C - 8, C + 8, C + 34) + '<path d="M%g,%g A72,72 0 0 1 %g,%g" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round"/>\n'
                % (C - 34, C - 36, C + 36, C + 34))
    if name == "scut_refresh":                              # a circular arrow
        return ('<path d="M%g,%g A34,34 0 1 1 %g,%g" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round"/>\n' % (C + 30, C - 16, C + 34, C + 8)
                + '<polygon points="%g,%g %g,%g %g,%g" fill="#FFFFFF"/>\n' % (C + 16, C - 34, C + 44, C - 34, C + 36, C - 6))
    raise KeyError(name)


SPEC = {
    "folder": ((255, 216, 70), (236, 160, 0)), "folder_internet": ((255, 216, 70), (236, 160, 0)),
    "folder_games": ((255, 216, 70), (236, 160, 0)), "folder_apps": ((255, 216, 70), (236, 160, 0)),
    "messages": ((60, 190, 215), (10, 120, 160)), "newmessage": ((60, 190, 215), (10, 120, 160)),
    "scut_call": ((110, 210, 70), (40, 140, 20)), "scut_settings": ((150, 160, 180), (80, 90, 110)),
    "scut_feed": ((255, 160, 60), (220, 100, 10)), "scut_refresh": ((80, 160, 250), (30, 90, 200)),
}


def main():
    for name, (top, bottom) in sorted(SPEC.items()):
        body = gradient_strips(top, bottom)
        body += '<path d="%s" fill="none" stroke="#FFFFFF" stroke-opacity="0.35" stroke-width="2"/>\n' % squircle(inset=4.5)
        body += glyph(name)
        svg = ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.2" baseProfile="tiny" '
               'width="172" height="172" viewBox="0 0 172 172">\n%s</svg>\n' % body)
        open(os.path.join(OUT, name + ".svg"), "w", newline="\n").write(svg)
        print(name)


if __name__ == "__main__":
    main()
