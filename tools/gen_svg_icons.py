#!/usr/bin/env python3
# Copyright The Phorepoc Authors
# SPDX-License-Identifier: AGPL-3.0-only
"""gen_svg_icons -- every icon of the theme as SVG-Tiny (rendered by the phone at the exact size; there are no bitmap icons),
drawn to the Etesian design language (https://language.etesian-design.com): "Iconography" and "Icon lighting (top-lit emboss)".
Original artwork; no icon of any vendor or of the language's storybook is copied.

The recipe of "Icon lighting", implemented from its numbers:
  1. tile = the squircle n = 2.8, 97.5 % of the canvas;
  2. tile gradient, vertical: stop 10 % = accent +6.5 % L (hue toward yellow for warm colours, toward cyan for blues, blues ~18 %
     less saturated), stop 72 % = accent -5.5 % L (hue the other way), flat below 72 %;
  3. top rim: a crescent 2.5 % of the size (the tile minus the tile moved down), white at 55 %;
  4. glyph: big and simple (50-75 % of the size), SOLID shapes, gradient #F6F8ED -> #EAE9E3 -> #D0C9C6 top to bottom, a 1 px
     #FFFFFF line along its top edges;
  5. cast shadow: the glyph in a darker shade of the tile, straight down, 1.5 % offset, faded over ~8 % (SVG Tiny has no blur:
     stacked copies with the measured luminance ratios);
  white-tile variant (clock, camera): #FCFCFD -> #D1D3D4 over the full height, glyph #231F20 -> #5E5E60, weak shadow.
  Not done, by the guide: gloss bands, top-left light, coloured glyphs on colour tiles, pure-white glyphs, inner shadows.
The skin's encoder (svgtbinencode) keeps gradients only with gradientUnits="userSpaceOnUse" (measured on the phone 2026-12-04).
    python3 tools/gen_svg_icons.py        writes skin/icons/<name>.svg"""
import colorsys, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "skin", "icons")
S = 172.0                     # canvas
C = S / 2
N = 2.8
R = S * 0.975 / 2             # the tile's half size (97.5 %)
GLYPH_LIT = ("#F6F8ED", "#EAE9E3", "#D0C9C6")
GLYPH_DARK = ("#231F20", "#3E3C3D", "#5E5E60")
SHADOW_RATIOS = (0.72, 0.74, 0.81, 0.88, 0.94, 0.97)        # the measured tile luminance ratios, 1..6 px of 80


# ---- colour (the guide's tile rule) ----
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
def rgbhex(c): return "#%02X%02X%02X" % tuple(max(0, min(255, round(v * 255))) for v in c)


def tile_colours(accent):
    r, g, b = hexrgb(accent)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hd = h * 360
    blue = 170 <= hd <= 260
    warm = hd < 75 or hd > 300
    lean = 10.0 if warm else (-5.0 if blue else 0.0)              # warm: toward yellow (hue up), blue: toward cyan (hue down)
    sat = s * (0.82 if blue else 1.0)
    top = colorsys.hls_to_rgb(((hd + lean) % 360) / 360, min(1, l + 0.065), sat)
    bot = colorsys.hls_to_rgb(((hd - lean) % 360) / 360, max(0, l - 0.055), s)
    return rgbhex(top), rgbhex(bot)


def shade(hexc, k):
    return rgbhex(tuple(v * k for v in hexrgb(hexc)))


# ---- geometry ----
def squircle_pts(cx, cy, r, count=180):
    pts = []
    for i in range(count):
        a = 2 * math.pi * i / count
        ca, sa = math.cos(a), math.sin(a)
        pts.append((cx + r * math.copysign(abs(ca) ** (2 / N), ca), cy + r * math.copysign(abs(sa) ** (2 / N), sa)))
    return pts


def path(pts, close=True):
    return "M" + " L".join("%.2f,%.2f" % p for p in pts) + (" Z" if close else "")


def clip_convex(subject, clipper):
    """Sutherland-Hodgman: subject polygon clipped by a convex clipper (both counter-clockwise or both clockwise)."""
    def inside(p, a, b): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0
    def cut(p, q, a, b):
        x1, y1, x2, y2, x3, y3, x4, y4 = p[0], p[1], q[0], q[1], a[0], a[1], b[0], b[1]
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    out = subject
    for i in range(len(clipper)):
        a, b = clipper[i], clipper[(i + 1) % len(clipper)]
        inp, out = out, []
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            if inside(q, a, b):
                if not inside(p, a, b): out.append(cut(p, q, a, b))
                out.append(q)
            elif inside(p, a, b):
                out.append(cut(p, q, a, b))
    return out


TILE = squircle_pts(C, C, R)
TILE_PATH = path(TILE)
RIM_INNER = path(clip_convex(TILE, squircle_pts(C, C + S * 0.025, R)))


# ---- glyph primitives: SVG fragments with the fill left as {F} ----
def rr(x0, y0, x1, y1, r): return '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="{F}"/>' % (x0, y0, x1 - x0, y1 - y0, r)
def circ(cx, cy, r): return '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="{F}"/>' % (cx, cy, r)
def poly(pts): return '<path d="%s" fill="{F}"/>' % path(pts)
def ring(cx, cy, ro, ri):
    """a solid ring (fill-rule evenodd), not a stroke: strokes do not take the glyph gradient on the phone"""
    return '<path d="%s %s" fill="{F}" fill-rule="evenodd"/>' % (path(ellipse_pts(cx, cy, ro, ro)), path(ellipse_pts(cx, cy, ri, ri)))
def ellipse_pts(cx, cy, rx, ry, n=72): return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
def bar(p, q, w):
    """a thick segment as a solid rounded shape"""
    (x1, y1), (x2, y2) = p, q
    a = math.atan2(y2 - y1, x2 - x1)
    nx, ny = -math.sin(a) * w / 2, math.cos(a) * w / 2
    return poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]) + circ(x1, y1, w / 2) + circ(x2, y2, w / 2)
def polyline(pts, w): return "".join(bar(pts[i], pts[i + 1], w) for i in range(len(pts) - 1))
def arcband(cx, cy, ro, ri, a0, a1, n=24):
    """a solid arc band from angle a0 to a1 (degrees, screen: 0 = right, clockwise)"""
    o = [(cx + ro * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ro * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    i_ = [(cx + ri * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ri * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n, -1, -1)]
    return poly(o + i_)
def star(cx, cy, ro, ri, k=5, rot=-90):
    return poly([(cx + (ro if i % 2 == 0 else ri) * math.cos(math.radians(rot + i * 180 / k)),
                  cy + (ro if i % 2 == 0 else ri) * math.sin(math.radians(rot + i * 180 / k))) for i in range(2 * k)])


u = S / 100.0   # glyphs are drawn on a 100 grid centred on (50, 50)
def P(x, y): return (C + (x - 50) * u, C + (y - 50) * u)
def X(v): return v * u


def g_handset():
    # a classic handset: two ear/mouth pads joined by a curved grip, diagonal
    return (polyline([P(33, 30), P(30, 44), P(38, 60), P(56, 70), P(70, 67)], X(11)) + rr(*P(23, 22), *P(37, 36), X(5)) + rr(*P(64, 63), *P(78, 77), X(5)))


def g_person():
    return circ(*P(50, 37), X(15)) + '<path d="M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" fill="{F}"/>' % (
        *P(22, 80), *P(22, 54), *P(78, 54), *P(78, 80))


def g_bubble():
    return rr(*P(20, 24), *P(80, 66), X(18)) + poly([P(34, 62), P(30, 80), P(48, 64)])


def g_at():
    return ring(*P(50, 50), X(30), X(22)) + ring(*P(50, 50), X(12), X(5)) + rr(*P(58, 36), *P(66, 62), X(4)) + rr(*P(58, 56), *P(80, 64), X(4))


def g_globe():
    return (ring(*P(50, 50), X(30), X(24)) + rr(*P(47, 22), *P(53, 78), X(2)) + rr(*P(22, 47), *P(78, 53), X(2))
            + '<path d="%s %s" fill="{F}" fill-rule="evenodd"/>' % (path(ellipse_pts(*P(50, 50), X(15), X(29))), path(ellipse_pts(*P(50, 50), X(10), X(27)))))


def g_lens():
    return ring(*P(44, 44), X(22), X(15)) + polyline([P(60, 60), P(76, 76)], X(11))


def g_calendar():
    # the tile is the page; a header band is drawn by the caller; here: binder rings and a big "12"
    return (rr(*P(34, 12), *P(40, 26), X(3)) + rr(*P(60, 12), *P(66, 26), X(3))
            + polyline([P(24, 50), P(33, 44), P(33, 80)], X(9))
            + polyline([P(46, 50), P(53, 43), P(64, 43), P(70, 50), P(67, 60), P(46, 80), P(74, 80)], X(9)))


def g_clockface():
    return polyline([P(50, 50), P(50, 24)], X(5)) + polyline([P(50, 50), P(68, 62)], X(5)) + circ(*P(50, 50), X(5))


def g_lensbig():
    return ring(*P(50, 50), X(30), X(18)) + circ(*P(50, 50), X(12))


def g_flower():
    return "".join('<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="{F}" transform="rotate(%d %.2f %.2f)"/>' % (
        *P(50, 31), X(11), X(19), a, *P(50, 50)) for a in range(0, 360, 72))


def g_note():
    return circ(*P(33, 70), X(12)) + circ(*P(65, 63), X(12)) + rr(*P(40, 26), *P(46, 70), X(2)) + rr(*P(71, 20), *P(77, 63), X(2)) + poly([P(40, 26), P(77, 18), P(77, 30), P(40, 38)])


def g_play():
    return poly([P(36, 24), P(76, 50), P(36, 76)])


def g_gear():
    teeth = "".join('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="{F}" transform="rotate(%d %.2f %.2f)"/>' % (
        *P(44, 18), X(12), X(16), X(2), a, *P(50, 50)) for a in range(0, 360, 45))
    return teeth + ring(*P(50, 50), X(25), X(10))


def g_equals():
    return rr(*P(24, 34), *P(76, 46), X(5)) + rr(*P(24, 56), *P(76, 68), X(5))


def g_sticky():
    lines = "".join('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="#000000" fill-opacity="0.22"/>' % (*P(30, y), X(w), X(4), X(2))
                    for y, w in ((34, 40), (46, 40), (58, 28)))
    return rr(*P(24, 20), *P(76, 80), X(4)) + lines


def g_folder():
    return rr(*P(18, 24), *P(46, 38), X(5)) + rr(*P(18, 32), *P(82, 78), X(7))


def g_bag():
    return '<path d="%s %s" fill="{F}" fill-rule="evenodd"/>' % (path(ellipse_pts(*P(50, 34), X(12), X(14))), path(ellipse_pts(*P(50, 34), X(7), X(10)))) + poly([P(24, 36), P(76, 36), P(80, 80), P(20, 80)])


def g_feed():
    return circ(*P(30, 70), X(8)) + arcband(*P(28, 72), X(30), X(21), -90, 0) + arcband(*P(28, 72), X(50), X(41), -90, 0)


def g_bluetooth():
    return polyline([P(34, 34), P(64, 62), P(50, 76), P(50, 24), P(64, 38), P(34, 66)], X(8))


def g_list():
    return "".join(circ(*P(28, y), X(5)) + rr(*P(40, y - 4), *P(76, y + 4), X(4)) for y in (32, 50, 68))


def g_radio():
    return rr(*P(18, 38), *P(82, 78), X(8)) + polyline([P(28, 36), P(68, 18)], X(5))


def g_info():
    return circ(*P(50, 28), X(7)) + rr(*P(43, 40), *P(57, 78), X(4))


def g_question():
    return arcband(*P(50, 38), X(18), X(9), 180, 405) + rr(*P(45, 50), *P(55, 62), X(3)) + circ(*P(50, 74), X(6))


def g_wifi():
    return "".join(arcband(*P(50, 72), r, r - X(8), 225, 315) for r in (X(18), X(34), X(50))) + circ(*P(50, 72), X(6))


def g_bars():
    return "".join(rr(*P(24, y - 5), *P(76, y + 5), X(5)) for y in (32, 50, 68))


def g_tape():
    return ring(*P(32, 46), X(14), X(7)) + ring(*P(68, 46), X(14), X(7)) + rr(*P(32, 62), *P(68, 68), X(3))


def g_speaker():
    return poly([P(22, 40), P(36, 40), P(54, 24), P(54, 76), P(36, 60), P(22, 60)]) + arcband(*P(54, 50), X(18), X(12), -50, 50) + arcband(*P(54, 50), X(30), X(24), -50, 50)


def g_brush():
    return poly([P(70, 18), P(80, 28), P(48, 60), P(38, 50)]) + circ(*P(34, 68), X(13))


def g_sim():
    return poly([P(30, 18), P(60, 18), P(74, 32), P(74, 82), P(30, 82)])


def g_star():
    return star(*P(50, 52), X(32), X(14))


def g_picture():
    return '<path d="%s %s" fill="{F}" fill-rule="evenodd"/>' % (path([P(18, 26), P(82, 26), P(82, 74), P(18, 74)]), path([P(24, 32), P(76, 32), P(76, 68), P(24, 68)])) + circ(*P(38, 44), X(6)) + poly([P(26, 66), P(44, 46), P(56, 58), P(64, 50), P(74, 66)])


def g_mic():
    return rr(*P(40, 16), *P(60, 56), X(10)) + arcband(*P(50, 46), X(22), X(16), 0, 180) + rr(*P(47, 66), *P(53, 80), X(2)) + rr(*P(36, 78), *P(64, 84), X(3))


def g_podcast():
    return circ(*P(50, 42), X(9)) + arcband(*P(50, 42), X(24), X(18), 140, 400) + rr(*P(45, 54), *P(55, 84), X(5))


def g_hourglass():
    return poly([P(28, 18), P(72, 18), P(54, 50), P(72, 82), P(28, 82), P(46, 50)])


def g_smile():
    return ring(*P(50, 50), X(32), X(25)) + circ(*P(39, 42), X(5)) + circ(*P(61, 42), X(5)) + arcband(*P(50, 50), X(19), X(13), 25, 155)


def g_window():
    return '<path d="%s %s" fill="{F}" fill-rule="evenodd"/>' % (path([P(16, 22), P(84, 22), P(84, 78), P(16, 78)]), path([P(22, 34), P(78, 34), P(78, 72), P(22, 72)]))


def g_prompt():
    return polyline([P(26, 34), P(44, 50), P(26, 66)], X(8)) + rr(*P(50, 62), *P(76, 70), X(3))


def g_envelope():
    return '<path d="%s" fill="{F}"/>' % path([P(16, 26), P(84, 26), P(84, 74), P(16, 74)]) + '<path d="%s" fill="#000000" fill-opacity="0.18"/>' % path([P(18, 28), P(50, 54), P(82, 28), P(82, 32), P(50, 58), P(18, 32)])


def g_newmsg():
    return g_bubble() + '<path d="%s" fill="#000000" fill-opacity="0.22"/>' % path([P(46, 34), P(54, 34), P(54, 41), P(61, 41), P(61, 49), P(54, 49), P(54, 56), P(46, 56), P(46, 49), P(39, 49), P(39, 41), P(46, 41)])


def g_refresh():
    return arcband(*P(50, 52), X(28), X(19), -40, 260) + poly([P(64, 18), P(82, 34), P(60, 40)])


def g_gamepad():
    return (rr(*P(14, 34), *P(86, 70), X(17)) + '<path d="%s" fill="#000000" fill-opacity="0.22"/>' % path([P(26, 49), P(32, 49), P(32, 43), P(38, 43), P(38, 49), P(44, 49), P(44, 55), P(38, 55), P(38, 61), P(32, 61), P(32, 55), P(26, 55)])
            + '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#000000" fill-opacity="0.22"/><circle cx="%.2f" cy="%.2f" r="%.2f" fill="#000000" fill-opacity="0.22"/>' % (*P(64, 47), X(5), *P(73, 57), X(5)))


def g_grid():
    return "".join(rr(*P(x - 9, y - 9), *P(x + 9, y + 9), X(4)) for x in (26, 50, 74) for y in (26, 50, 74))


def g_globe_small(): return g_globe()


# ---- objects: glyphs with their own colours and shading (the N9-era look: the object fills the tile, lit from the top) ----
# Our own drawings. The tile palette pairs below were measured (top / bottom colour of each tile), the shapes are drawn here.
def lg(gid, p0, p1, stops):
    """a linear gradient in user space between two 100-grid points; stops = [(offset, colour[, opacity])]"""
    (x1, y1), (x2, y2) = P(*p0), P(*p1)
    s = "".join('<stop offset="%g" stop-color="%s"%s/>' % (st[0], st[1], ' stop-opacity="%g"' % st[2] if len(st) > 2 else "") for st in stops)
    return ('<defs><linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f">%s</linearGradient></defs>'
            % (gid, x1, y1, x2, y2, s))


def rg(gid, c, r, stops, f=None):
    (cx, cy), (fx, fy) = P(*c), P(*(f or c))
    s = "".join('<stop offset="%g" stop-color="%s"%s/>' % (st[0], st[1], ' stop-opacity="%g"' % st[2] if len(st) > 2 else "") for st in stops)
    return ('<defs><radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="%.2f" cy="%.2f" r="%.2f" fx="%.2f" fy="%.2f">%s</radialGradient></defs>'
            % (gid, cx, cy, X(r), fx, fy, s))


def fill(frag, f, op=None):
    return frag.replace('fill="{F}"', 'fill="%s"%s' % (f, ' fill-opacity="%g"' % op if op is not None else ""))


def soft_shadow(frag, dy=2.2, steps=4, op=0.10):
    """a contact shadow under an object: copies of its outline, darker, stepped down (SVG Tiny has no blur)"""
    return "".join('<g transform="translate(0 %.2f)">%s</g>' % (X(dy) * (i + 1) / steps, fill(frag, "#000000", op)) for i in range(steps))


def o_globe():
    sphere = circ(*P(50, 50), X(33))
    land = ("M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
        *P(30, 30), *P(38, 22), *P(52, 24), *P(52, 32), *P(54, 40), *P(44, 44), *P(46, 54), *P(46, 64), *P(36, 66), *P(32, 56))
        + " M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
        *P(58, 26), *P(68, 26), *P(80, 36), *P(80, 48), *P(76, 56), *P(66, 50), *P(64, 58), *P(58, 52), *P(64, 44), *P(56, 38))
        + " M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" % (
        *P(58, 66), *P(66, 62), *P(74, 66), *P(70, 74), *P(64, 80), *P(56, 76), *P(58, 66)))
    return (soft_shadow(sphere) + rg("gs", (40, 36), 40, [(0, "#3FC6E8"), (0.6, "#1676B8"), (1, "#0B3F7A")], f=(38, 32))
            + fill(sphere, "url(#gs)")
            + lg("gl", (50, 20), (50, 80), [(0, "#FFFFFF"), (1, "#D8E2E8")])
            + '<path d="%s" fill="url(#gl)"/>' % land
            + lg("gh", (50, 17), (50, 52), [(0, "#FFFFFF", 0.55), (1, "#FFFFFF", 0.0)])
            + '<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="url(#gh)"/>' % (*P(50, 34), X(24), X(16)))


def bez(p0, p1, p2, p3, n=10):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
            for t in (i / n for i in range(1, n + 1))]


def o_person():
    """a head-and-shoulders bust that fills the lower tile, cut by the squircle (polygon clipped to the tile: no clipPath in SVG Tiny)"""
    pts = [P(50, 15)]
    pts += bez(P(50, 15), P(63, 15), P(67, 28), P(65, 42))       # right of the head
    pts += bez(P(65, 42), P(63, 54), P(59, 59), P(60, 64))       # jaw -> neck
    pts += bez(P(60, 64), P(74, 70), P(92, 74), P(100, 88))      # right shoulder
    pts += [P(100, 102), P(0, 102)]
    pts += bez(P(0, 88), P(8, 74), P(26, 70), P(40, 64))         # left shoulder
    pts += bez(P(40, 64), P(41, 59), P(37, 54), P(35, 42))
    pts += bez(P(35, 42), P(33, 28), P(37, 15), P(50, 15))
    bust = poly(clip_convex(pts[::-1] if False else pts, TILE))
    return lg("gp", (50, 15), (50, 100), [(0, "#FBF8F2"), (0.55, "#E9E3DA"), (1, "#C9C2B8")]) + fill(bust, "url(#gp)")


def o_calendar_page():
    """the page fills the tile: orange header with two binder rings, the day in big orange numerals, a turned corner"""
    band = clip_convex(TILE, [(0, 0), (S, 0), (S, P(0, 30)[1]), (0, P(0, 30)[1])])
    digits = (polyline([P(24, 54), P(33, 46), P(33, 82)], X(10))
              + polyline([P(46, 52), P(53, 45), P(65, 45), P(71, 52), P(68, 62), P(46, 82), P(76, 82)], X(10)))
    curl = '<path d="M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f Z" fill="{F}"/>' % (*P(98, 74), *P(74, 98), *P(80, 80))
    return (lg("ch", (50, 0), (50, 30), [(0, "#F2793A"), (1, "#E2531A")]) + '<path d="%s" fill="url(#ch)"/>' % path(band)
            + fill(circ(*P(36, 14), X(3.2)), "#FFFFFF", 0.85) + fill(circ(*P(64, 14), X(3.2)), "#FFFFFF", 0.85)
            + lg("cd", (50, 44), (50, 84), [(0, "#F06A28"), (1, "#D9480F")]) + fill(digits, "url(#cd)")
            + lg("cc", (80, 80), (90, 90), [(0, "#FFFFFF"), (1, "#C9CACC")]) + fill(curl, "url(#cc)"))


def o_clock():
    hand = lambda p, q, w, col: fill(polyline([p, q], X(w)), col)
    # a clean dial: no numerals or ticks, long thin hands, an orange seconds hand
    return (hand(P(50, 50), P(74, 26), 2.4, "#1C1C1E") + hand(P(50, 50), P(26, 34), 3.0, "#1C1C1E")
            + hand(P(44, 41), P(68, 78), 1.1, "#F26B1D") + fill(circ(*P(50, 50), X(2.6)), "#1C1C1E")
            + fill(circ(*P(50, 50), X(1.2)), "#F26B1D"))


def o_lens():
    ring_ = circ(*P(50, 50), X(30))
    return (soft_shadow(ring_, op=0.08)
            + lg("cr", (50, 20), (50, 80), [(0, "#FFFFFF"), (1, "#C4C6C8")]) + fill(ring_, "url(#cr)")
            + rg("cb", (50, 56), 22, [(0, "#3A3A3C"), (0.7, "#0C0C0E"), (1, "#000000")]) + fill(circ(*P(50, 50), X(23)), "url(#cb)")
            + fill(circ(*P(50, 50), X(21)), "#000000", 0.0)
            + lg("cg", (50, 32), (50, 50), [(0, "#FFFFFF", 0.75), (1, "#FFFFFF", 0.0)])
            + '<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="url(#cg)"/>' % (*P(50, 40), X(13), X(8)))


def o_flower():
    petal = lambda a: ('<path d="M%.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f C%.2f,%.2f %.2f,%.2f %.2f,%.2f Z" fill="{F}" transform="rotate(%d %.2f %.2f)"/>'
                       % (*P(50, 50), *P(38, 40), *P(42, 22), *P(50, 14), *P(58, 22), *P(62, 40), *P(50, 50), a, *P(50, 50)))
    petals = "".join(petal(a) for a in range(0, 360, 72))
    return (soft_shadow(petals, op=0.08) + lg("fp", (50, 14), (50, 86), [(0, "#FFFFFF"), (1, "#DCD6EA")]) + fill(petals, "url(#fp)")
            + rg("fc", (50, 50), 8, [(0, "#FFF6D0"), (1, "#C9B8E8")]) + fill(circ(*P(50, 50), X(6)), "url(#fc)"))


def o_sticky():
    note = poly([P(16, 16), P(84, 16), P(84, 70), P(70, 84), P(16, 84)])
    curl = poly([P(84, 70), P(70, 84), P(72, 72)])
    scrib = "".join(fill(polyline(pts, X(1.6)), "#2A2A2A") for pts in (
        [P(26, 40), P(30, 34), P(33, 42), P(37, 34), P(40, 42), P(44, 34), P(47, 42), P(51, 34), P(54, 42), P(60, 36), P(66, 40)],
        [P(26, 56), P(30, 50), P(33, 58), P(37, 50), P(40, 58), P(44, 50), P(48, 58), P(54, 52), P(62, 56), P(70, 52)]))
    return (soft_shadow(note, op=0.09) + lg("sn", (50, 16), (50, 84), [(0, "#FBEF7E"), (1, "#F2DC45")]) + fill(note, "url(#sn)")
            + scrib + lg("sc", (72, 72), (80, 80), [(0, "#FFFBE0"), (1, "#D8C24A")]) + fill(curl, "url(#sc)"))


def o_magnifier():
    glass = circ(*P(44, 44), X(24))
    handle = polyline([P(60, 60), P(78, 78)], X(10))
    return (soft_shadow(glass + handle, op=0.10)
            + lg("mh", (60, 60), (80, 80), [(0, "#6E7072"), (1, "#2E3032")]) + fill(handle, "url(#mh)")
            + lg("mr", (44, 20), (44, 68), [(0, "#FFFFFF"), (1, "#B8BABC")]) + fill(glass, "url(#mr)")
            + rg("mg", (44, 40), 20, [(0, "#E8F0F4"), (1, "#9AA6AE")]) + fill(circ(*P(44, 44), X(19)), "url(#mg)")
            + lg("mx", (44, 26), (44, 44), [(0, "#FFFFFF", 0.8), (1, "#FFFFFF", 0.0)])
            + '<ellipse cx="%.2f" cy="%.2f" rx="%.2f" ry="%.2f" fill="url(#mx)"/>' % (*P(44, 35), X(12), X(8)))


def o_gear():
    teeth = "".join('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="{F}" transform="rotate(%d %.2f %.2f)"/>' % (
        *P(43, 14), X(14), X(16), X(2.5), a, *P(50, 50)) for a in range(0, 360, 45))
    body = teeth + circ(*P(50, 50), X(28))
    return (soft_shadow(body, op=0.14) + lg("gg", (50, 14), (50, 86), [(0, "#FFFFFF"), (0.5, "#D6D8DA"), (1, "#9A9C9E")]) + fill(body, "url(#gg)")
            + lg("gi", (50, 34), (50, 66), [(0, "#8E9092"), (1, "#E6E8EA")]) + fill(circ(*P(50, 50), X(15)), "url(#gi)")
            + rg("gk", (50, 50), 10, [(0, "#4A4C4E"), (1, "#1E2022")]) + fill(circ(*P(50, 50), X(9)), "url(#gk)"))


# name -> ((top, bottom) tile colours or "light", object). Overrides ICONS: the objects carry their own shading
OBJECTS = {
    "browser": (("#32B6D0", "#155392"), o_globe), "contacts": (("#259EDC", "#1046B5"), o_person),
    "calendar": ("light", o_calendar_page), "clock": ("light", o_clock), "camera": (("#E3E3E3", "#B5B5B5"), o_lens),
    "gallery": (("#8B01D5", "#3A019D"), o_flower), "notes": (("#F3DB4B", "#E8C93A"), o_sticky),
    "search": (("#A0A0A0", "#4F4F4F"), o_magnifier), "settings": (("#717171", "#2F2F2F"), o_gear),
}
# the lit-glyph icons take the measured tile pairs too
TILES = {"phone": ("#99D300", "#409700"), "messages": ("#28ACE2", "#1148B9"), "newmessage": ("#28ACE2", "#1148B9"),
         "email": ("#0089D2", "#004BAA"), "music": ("#DA14D9", "#A809A7"), "calculator": ("#F0C000", "#DC6A00"),
         "catalogue": ("#428ADE", "#1C39B1"), "scut_call": ("#99D300", "#409700"), "scut_settings": ("#717171", "#2F2F2F")}


# name -> (accent or "light", glyph). Accents: the language's accent table where it names the app, else a palette colour.
ICONS = {
    "phone": ("#62B700", g_handset), "contacts": ("#007DC9", g_person), "messages": ("#09A7CC", g_bubble),
    "newmessage": ("#09A7CC", g_newmsg), "email": ("#0067BC", g_at), "browser": ("#2EA8C7", g_globe),
    "search": ("#7D8590", g_lens), "calendar": ("light", g_calendar), "clock": ("light", g_clockface),
    "camera": ("light", g_lensbig), "gallery": ("#821DDE", g_flower), "images": ("#821DDE", g_picture),
    "music": ("#CC09BA", g_note), "videos": ("#870CBA", g_play), "settings": ("#4A4F57", g_gear),
    "calculator": ("#ED9507", g_equals), "notes": ("#F2B111", g_sticky), "files": ("#F2B111", g_folder),
    "catalogue": ("#1C51AF", g_bag), "podcasts": ("#F77219", g_feed), "bluetooth": ("#1C51AF", g_bluetooth),
    "logs": ("#3D890C", g_list), "radio": ("#F77219", g_radio), "about": ("#4591FF", g_info), "help": ("#4591FF", g_question),
    "connections": ("#2EA8C7", g_wifi), "wlan": ("#2EA8C7", g_wifi), "menu": ("#4A4F57", g_bars), "voicemail": ("#09A7CC", g_tape),
    "profiles": ("#3D890C", g_speaker), "themes": ("#821DDE", g_brush), "simservices": ("#EF5500", g_sim),
    "speeddial": ("#F2B111", g_star), "recorder": ("#DA201E", g_mic), "eggtimer": ("#ED9507", g_hourglass),
    "pebble": ("#F77219", g_smile), "shell": ("#1C51AF", g_window), "terminal": ("#2B2B2E", g_prompt),
    # menu folders: the folder colour with the content's glyph
    "folder": ("#F2B111", g_folder), "folder_internet": ("#F2B111", g_globe), "folder_games": ("#F2B111", g_gamepad),
    "folder_apps": ("#F2B111", g_grid),
    # the home shortcut widget
    "scut_call": ("#62B700", g_handset), "scut_settings": ("#4A4F57", g_gear), "scut_feed": ("#F77219", g_feed),
    "scut_refresh": ("#4591FF", g_refresh),
}


# Crystal Project objects (Everaldo Coelho, LGPL; traced from the 128 px PNGs into skin/icons/crystal/*.svgfrag, 172 px canvas)
# set on our tile at 70 %, with a soft contact shadow
CRYSTAL = {"browser": ("browser", ("#32B6D0", "#155392")), "calendar": ("date", "light"), "clock": ("clock", "light"),
           "settings": ("kcmsystem", ("#717171", "#2F2F2F")), "notes": ("knotes", ("#F3DB4B", "#E8C93A")),
           "folder_games": ("package_games", ("#60AD00", "#336500")), "themes": ("kcoloredit", ("#8B01D5", "#3A019D")),
           "messages": ("chat", ("#28ACE2", "#1148B9")), "contacts": ("kaddressbook", ("#259EDC", "#1046B5")),
           "phone": ("linphone", ("#99D300", "#409700")), "music": ("mp3", ("#DA14D9", "#A809A7")),
           "search": ("kfind", ("#A0A0A0", "#4F4F4F")),
           # camera: camera_mount without its green "mounted" dot and without the brand-like lettering on the body
           "camera": ("camera", ("#5A5D62", "#24262A")), "email": ("mail", ("#0089D2", "#004BAA")),
           # the menu's Internet folder: the browser's globe on the folder colour
           "folder_internet": ("browser", tile_colours("#F2B111")), "folder_apps": ("package_applications", tile_colours("#F2B111")),
           "videos": ("player_play", ("#9A2BD0", "#4A0A86")), "gallery": ("kview", ("#8B01D5", "#3A019D")),
           "images": ("kview", ("#8B01D5", "#3A019D")),
           "calculator": ("calc", tile_colours("#ED9507")), "files": ("folder", tile_colours("#F2B111")),
           "folder": ("folder", tile_colours("#F2B111")), "help": ("help", tile_colours("#4591FF")),
           "about": ("info", "light"), "bluetooth": ("kdebluetooth", "light"),
           "terminal": ("konsole", tile_colours("#2B2B2E")), "shell": ("konsole", tile_colours("#1C51AF")),
           "connections": ("wifi", tile_colours("#2EA8C7")), "wlan": ("wifi", tile_colours("#2EA8C7")),
           "eggtimer": ("kalarm", tile_colours("#ED9507")), "profiles": ("kmix", tile_colours("#3D890C")),
           "speeddial": ("bookmark", tile_colours("#1C51AF")), "recorder": ("krec", tile_colours("#DA201E")),
           "podcasts": ("kaboodle", tile_colours("#F77219")), "radio": ("remote", tile_colours("#F77219")),
           "pebble": ("ksmiletris", tile_colours("#1C51AF")), "logs": ("toggle_log", tile_colours("#3D890C")),
           "newmessage": ("kedit", tile_colours("#09A7CC")),
           "scut_refresh": ("reload", "light"), "scut_call": ("linphone", ("#99D300", "#409700")),
           "scut_settings": ("kcmsystem", ("#717171", "#2F2F2F")), "scut_feed": ("remote", "light"),
           "voicemail": ("voice-support", tile_colours("#09A7CC")), "simservices": ("kcmprocessor", tile_colours("#EF5500"))}


def crystal_icon(frag, tile):
    body = open(os.path.join(OUT, "crystal", frag + ".svgfrag")).read()
    k, off = 0.70, S * 0.15          # the object fills 70 % of the tile, centred (trace.py crops each object to its outline)
    # the cast shadow sits right at the object's bottom edge (top light, as the Etesian emboss): the object's own silhouette
    # in a darker shade of the tile, 1.5 % then 3 % down -- no floor shadow under it
    sil = open(os.path.join(OUT, "crystal", frag + ".svgsil")).read()
    shade_c = "#000000" if tile == "light" else shade(tile[1], 0.45)
    sh = "".join('<g transform="translate(%.2f %.2f) scale(%g)">%s</g>' % (off, off + S * d, k, sil.replace('fill="{F}"', 'fill="%s" fill-opacity="%g"' % (shade_c, op)))
                 for d, op in ((0.030, 0.18), (0.015, 0.30)))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.2" baseProfile="tiny" '
            'width="%d" height="%d" viewBox="0 0 %d %d">\n%s%s<g transform="translate(%.2f %.2f) scale(%g)">%s</g>\n</svg>\n'
            % (S, S, S, S, tile_svg(tile), sh, off, off, k, body))


def icon_for(name):
    if name in CRYSTAL:
        return crystal_icon(*CRYSTAL[name])
    if name in OBJECTS:
        return obj_icon(*OBJECTS[name])
    accent, glyph = ICONS[name]
    return icon(TILES.get(name, accent), glyph)


def tile_svg(tile):
    light = tile == "light"
    top, bot = ("#FCFCFD", "#C7C8C9") if light else tile
    out = ('<defs><linearGradient id="t" gradientUnits="userSpaceOnUse" x1="0" y1="%.2f" x2="0" y2="%.2f">'
           '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>\n'
           '<path d="%s" fill="url(#t)"/>\n' % (C - R * 0.75, C + R * 0.75, top, bot, TILE_PATH))
    rim = "#FFFFFF" if light else rgbhex(tuple(min(1, v + 0.10) for v in hexrgb(top)))
    return out + '<path d="%s %s" fill="%s" fill-opacity="0.55" fill-rule="evenodd"/>\n' % (TILE_PATH, RIM_INNER, rim)


def obj_icon(tile, draw):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.2" baseProfile="tiny" '
            'width="%d" height="%d" viewBox="0 0 %d %d">\n%s%s\n</svg>\n' % (S, S, S, S, tile_svg(tile), draw()))


def icon(accent, glyph):
    light = accent == "light"
    if light:
        top, bot = "#FCFCFD", "#D1D3D4"
        g0, g1 = 0.0, 1.0
        gcol = GLYPH_DARK
    elif isinstance(accent, tuple):
        top, bot = accent
        g0, g1 = 0.10, 0.90
        gcol = GLYPH_LIT
    else:
        top, bot = tile_colours(accent)
        g0, g1 = 0.10, 0.72
        gcol = GLYPH_LIT
    rim = rgbhex(tuple(min(1, v + 0.10) for v in hexrgb(top)))
    body = glyph()
    import re
    base = re.sub(r'<(path|circle|rect)[^>]*fill="#000000"[^>]*/>', '', body)      # the darker details stay off the shadow/highlight copies
    y_lo, y_hi = C - R * 0.75, C + R * 0.75
    defs = ('<defs>\n<linearGradient id="t" gradientUnits="userSpaceOnUse" x1="0" y1="%.2f" x2="0" y2="%.2f">'
            '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>\n'
            '<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="%.2f" x2="0" y2="%.2f">'
            '<stop offset="0" stop-color="%s"/><stop offset="0.5" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>\n</defs>\n'
            % (C - R + 2 * R * g0, C - R + 2 * R * g1, top, bot, y_lo, y_hi, *gcol))
    out = defs + '<path d="%s" fill="url(#t)"/>\n' % TILE_PATH
    if glyph is g_calendar:            # the page's header band, cut to the tile, lit like an orange tile
        ct, cb = tile_colours("#EF5500")
        band = clip_convex(TILE, [(0, 0), (S, 0), (S, C - X(12)), (0, C - X(12))])
        out += ('<defs><linearGradient id="h" gradientUnits="userSpaceOnUse" x1="0" y1="%.2f" x2="0" y2="%.2f"><stop offset="0" stop-color="%s"/>'
                '<stop offset="1" stop-color="%s"/></linearGradient></defs>\n<path d="%s" fill="url(#h)"/>\n' % (C - R, C - X(12), ct, cb, path(band)))
    out += '<path d="%s %s" fill="%s" fill-opacity="0.55" fill-rule="evenodd"/>\n' % (TILE_PATH, RIM_INNER, rim if not light else "#FFFFFF")
    # cast shadow: straight down, the measured fade (tile luminance ratio per px of an 80 px icon -> our scale)
    step = S / 80.0
    sh = shade(bot, 0.55)
    for i, k in enumerate(SHADOW_RATIOS):
        op = (1 - k) * (0.35 if light else 1.0) * 0.55
        out += '<g transform="translate(0 %.2f)">%s</g>\n' % ((i + 1) * step, base.replace("{F}", sh).replace('fill="%s"' % sh, 'fill="%s" fill-opacity="%.3f"' % (sh, op)))
    # the 1 px white top-edge highlight (the glyph moved up 1 px under the glyph), then the glyph
    out += '<g transform="translate(0 %.2f)">%s</g>\n' % (-step, base.replace("{F}", "#FFFFFF" if not light else "#7A7A7C"))
    out += body.replace("{F}", "url(#g)") + "\n"
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.2" baseProfile="tiny" '
            'width="%d" height="%d" viewBox="0 0 %d %d">\n%s</svg>\n' % (S, S, S, S, out))


def main():
    for name in sorted(set(ICONS) | set(OBJECTS)):
        open(os.path.join(OUT, name + ".svg"), "w", newline="\n").write(icon_for(name))
        print(name)


if __name__ == "__main__":
    main()
