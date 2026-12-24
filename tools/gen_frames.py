#!/usr/bin/env python3
# Copyright The Phorepoc Authors
# SPDX-License-Identifier: AGPL-3.0-only
"""gen_frames -- the 9-piece frames and the bar backgrounds of the Etesian skins, drawn as SVG-Tiny in the Etesian look (the squircle, a lit top edge,
a rim) with an alpha plane everywhere (fill-opacity, read as the soft mask: the bar is translucent where a compositing window server blends it).

The structure follows the reference skins' configuration (ClearBlack II for the frame families and colours, DarkForest for the masking: every piece has a
mask, sides stretch); the art is ours. A frame is the 9 pieces in the order of the skin format: TL TR BL BR T B L R C; every piece is a 16 x 16 viewBox
that the skin scales (corners) or stretches (sides, centre).
    python3 tools/gen_frames.py            writes skin/frames/*.svg and skin/frames/frames.inc (appended to the descriptors by build_skin.py)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "skin", "frames")
K = 5.4          # the squircle corner: the Bezier handle of a 16 unit radius (a circle would be 7.2)
S = 16
RIM = 1.5

# family -> style: fill / opacity, rim / opacity, top highlight (a lighter line just inside the top edge) / opacity
ACC = "4591FF"
def lit(fill, rim, hi="FFFFFF", ho=0.16, fo=1.0, ro=1.0):
    return dict(fill=fill, fo=fo, rim=rim, ro=ro, hi=hi, ho=ho)
PRESSED = lit("1B3C70", ACC, ho=0.10)
CHROME = {   # the bottom bar and its buttons, popups: dark in both skins (guide 20-phone: chrome and popups are "always inverted")
    # soft keys: flat labels on the bar, a button only while pressed (no boxed buttons on a dark phone)
    # the buttons cover the whole bar (the home screen draws no bar item behind them), so they ARE the bar: one opaque band (the values of
    # band with square corners and no rim, the same on every screen; the bar items below are transparent so nothing stacks
    "SkButton": dict(lit("161616", "161616", ho=0.0, fo=1.0, ro=0.0), band=dict(stops=((0, "60605B"), (0.37, "4C4C47"), (0.70, "3F3F3A"), (1, "3A3A35")), hi=0.25, op=0.6)), "SkButtonPressed": dict(PRESSED, band=dict(stops=((0, "355CA6"), (1, "4D8DCA")), hi=0.25)),
    "SkButtonCenter": dict(lit("161616", "161616", ho=0.0, fo=1.0, ro=0.0), band=dict(stops=((0, "60605B"), (0.37, "4C4C47"), (0.70, "3F3F3A"), (1, "3A3A35")), hi=0.25, op=0.6)), "SkButtonCenterPressed": dict(PRESSED, band=dict(stops=((0, "355CA6"), (1, "4D8DCA")), hi=0.25)),
    "FnButtonNormal": lit("2A2A2A", "505050"), "FnButtonPressed": PRESSED, "FnButtonInactive": lit("1C1C1C", "343434", ho=0.05, fo=0.8, ro=0.8),
    "TbButton": lit("2A2A2A", "505050"), "TbButtonPressed": PRESSED, "TbButtonInactive": lit("1C1C1C", "343434", ho=0.05, fo=0.8, ro=0.8), "TbButtonMode": lit("1B3C70", ACC, ho=0.10),
    "Popup": lit("1A1A1A", "3A3A3A", ho=0.10, fo=0.96), "PopupHeading": lit("262626", "3A3A3A", ho=0.14), "PopupSub": lit("202020", "3A3A3A", ho=0.08),
    "PopupPreview": lit("1A1A1A", "505050", ho=0.10, fo=0.96), "SetOptFoc": lit("1B3C70", ACC, ho=0.0, fo=0.6, ro=0.9),
    # the touch keypad keys (ITU-T / VKB): dark grey tiles with a lit top edge; the gaps between keys are the
    # squircle corners' alpha. Without these items the keypad stretched a fallback gradient over the whole key block
    "Key": lit("4A4A47", "5E5E5A", ho=0.22), "KeyPressed": PRESSED, "KeyInactive": lit("2E2E2C", "3E3E3B", ho=0.06, fo=0.9, ro=0.9),
    # the calendar's month and week views: the grid's sheet, the weekday row on top, the week numbers at the side. The stock
    # frames are light and half transparent: white weekday letters on light grey
    "Cale": lit("1A1A1A", "3A3A3A", ho=0.0, fo=0.7), "CaleHeading": lit("2A2A2A", "3A3A3A", ho=0.10), "CaleSide": lit("222222", "3A3A3A", ho=0.0),
}
CONTENT_DARK = {   # content surfaces on the dark skin
    "Button": lit("2A2A2A", "505050"), "ButtonPressed": PRESSED, "ButtonInactive": lit("1C1C1C", "343434", ho=0.05, fo=0.8, ro=0.8), "ButtonHighlight": lit("1B3C70", ACC, ho=0.10),
    "List": lit(ACC, ACC, ho=0.0, fo=0.30, ro=0.0), "ListPressed": lit(ACC, ACC, ho=0.0, fo=0.50, ro=0.0),
    "Grid": lit(ACC, ACC, ho=0.0, fo=0.20, ro=0.9), "GridPressed": lit(ACC, ACC, ho=0.0, fo=0.40, ro=1.0),
    "Input": lit("1E1E1E", "505050", ho=0.0), "InputCharPreview": lit("1E1E1E", ACC, ho=0.0), "Notepad": lit("222222", "3A3A3A", ho=0.0),
}
CONTENT_LIGHT = {   # content surfaces on the Hybrid skin (light content, dark chrome)
    "Button": lit("F2F2F4", "B4B4B8", hi="FFFFFF", ho=0.8), "ButtonPressed": lit("CFE0FF", ACC, ho=0.0), "ButtonInactive": lit("E8E8EA", "D0D0D4", ho=0.0, fo=0.8, ro=0.8),
    "ButtonHighlight": lit("CFE0FF", ACC, ho=0.0),
    "List": lit(ACC, ACC, ho=0.0, fo=0.22, ro=0.0), "ListPressed": lit(ACC, ACC, ho=0.0, fo=0.40, ro=0.0),
    "Grid": lit(ACC, ACC, ho=0.0, fo=0.16, ro=0.9), "GridPressed": lit(ACC, ACC, ho=0.0, fo=0.32, ro=1.0),
    "Input": lit("FFFFFF", "B4B4B8", ho=0.0), "InputCharPreview": lit("FFFFFF", ACC, ho=0.0), "Notepad": lit("FAFAF2", "D0D0C0", ho=0.0),
}

# the skin frame item -> our family. Group 1 (the bar): SkButton*, FnButton*, Tb*; group 2: Button*, List, Grid, Input; group 3: Popup*, Notepad, SetOptFoc
FRAMES = [
    ("QgnFrSctrlSkButton", "SkButton"), ("QgnFrSctrlSkButtonPressed", "SkButtonPressed"),
    # QgnFrSctrlSkButtonCenter(+Pressed) are the centre parts of the two frames above (base + 9), not frames of their own
    # (the default skin defines them as single images); a frame of their own drew the app soft keys with empty centres
    ("QsnFrFunctionButtonNormal", "FnButtonNormal"), ("QsnFrFunctionButtonPressed", "FnButtonPressed"), ("QsnFrFunctionButtonInactive", "FnButtonInactive"),
    ("QsnFrButtonTb", "TbButton"), ("QsnFrButtonTbPressed", "TbButtonPressed"), ("QsnFrButtonTbInactive", "TbButtonInactive"), ("QsnFrButtonTbMode", "TbButtonMode"),
    ("QsnFrButtonNormal", "Button"), ("QsnFrButtonPressed", "ButtonPressed"), ("QsnFrButtonInactive", "ButtonInactive"), ("QsnFrButtonHighlight", "ButtonHighlight"),
    ("QgnFrSctrlButton", "Button"), ("QgnFrSctrlButtonPressed", "ButtonPressed"),
    ("QsnFrList", "List"), ("QsnFrListPressed", "ListPressed"), ("QsnFrGrid", "Grid"), ("QsnFrGridPressed", "GridPressed"),
    ("QsnFrInput", "Input"), ("QsnFrInputCharPreview", "InputCharPreview"),
    ("QsnFrPopup", "Popup"), ("QsnFrPopupHeading", "PopupHeading"), ("QsnFrPopupSub", "PopupSub"), ("QsnFrPopupPreview", "PopupPreview"),
    ("QsnFrNotepad", "Notepad"), ("QsnFrSetOptFoc", "SetOptFoc"),
    ("QsnFrKeypadButtonFrNormal", "Key"), ("QsnFrKeypadButtonFrPressed", "KeyPressed"), ("QsnFrKeypadButtonFrInactive", "KeyInactive"),
    ("QsnFrCale", "Cale"), ("QsnFrCaleHeading", "CaleHeading"), ("QsnFrCaleSide", "CaleSide"),
]

# bar backgrounds: scalable items, a translucent dark bar with a lighter top edge
# QsnBgAreaControl and QsnBgAreaControlIdle are empty items in the descriptor, as in the reference themes (ClearBlack II, DarkForest)
BARS = ["QsnBgAreaControlMp", "QsnBgAreaControlPopup"]
BAR = dict(fill="0C0C0C", fo=1.0, edge="FFFFFF", eo=0.22)	# the bar outside the home screen: opaque near-black with the lit top edge (nothing draws under it there)


def svg(body):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.2" baseProfile="tiny" preserveAspectRatio="none" width="%d" height="%d" '
            'viewBox="0 0 %d %d">\n%s</svg>\n' % (S, S, S, S, body))


def rect(x, y, w, h, c, o):
    return '<rect x="%g" y="%g" width="%g" height="%g" fill="#%s" fill-opacity="%g"/>\n' % (x, y, w, h, c, o)


def corner(flip_x, flip_y, st):
    """One corner piece: the quarter squircle filled, its rim along the curve, a highlight along the top (corners at the top)."""
    def X(x): return S - x if flip_x else x
    def Y(y): return S - y if flip_y else y
    d = "M%g,%g C%g,%g %g,%g %g,%g L%g,%g Z" % (X(0), Y(S), X(0), Y(K), X(K), Y(0), X(S), Y(0), X(S), Y(S))
    curve = "M%g,%g C%g,%g %g,%g %g,%g" % (X(0), Y(S), X(0), Y(K), X(K), Y(0), X(S), Y(0))
    out = '<path d="%s" fill="#%s" fill-opacity="%g"/>\n' % (d, st["fill"], st["fo"])
    out += '<path d="%s" fill="none" stroke="#%s" stroke-opacity="%g" stroke-width="%g"/>\n' % (curve, st["rim"], st["ro"], RIM)
    if not flip_y:
        curve2 = "M%g,%g C%g,%g %g,%g %g,%g" % (X(RIM * 1.6), Y(S), X(RIM * 1.6), Y(K + 1.5), X(K + 1.5), Y(RIM * 1.6), X(S), Y(RIM * 1.6))
        out += '<path d="%s" fill="none" stroke="#%s" stroke-opacity="%g" stroke-width="1"/>\n' % (curve2, st["hi"], st["ho"])
    return out


def piece(name, st):
    f, fo, r, ro = st["fill"], st["fo"], st["rim"], st["ro"]
    base = rect(0, 0, S, S, f, fo)
    if st.get("band"):
        # the lit band (the soft-key bar): the top pieces carry a light line and the lighter top shade, the rest fades to near-black --
        # the guide's lit top edge, as on its icons and surfaces
        b = st["band"]
        # the platform default skin's soft-key frame values: an OPAQUE vertical gradient
        # (b["stops"]); gradients in
        # userSpaceOnUse units (the only form the skin encoder keeps)
        gid = "g" + name
        grad = ('<defs><linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="%g">' % (gid, S)
                + "".join('<stop offset="%g" stop-color="#%s"/>' % (o, c) for o, c in b["stops"]) + '</linearGradient></defs>'
                + '<rect x="0" y="0" width="%g" height="%g" fill="url(#%s)" fill-opacity="%g"/>' % (S, S, gid, b.get("op", 1.0)))
        # the top and bottom pieces are a few pixels high: a whole gradient in each drew light and dark stripes along the bar's
        # edges. They take the gradient's end colours; the sides and the centre stretch to the same height and carry the one gradient
        if name in ("t", "tl", "tr"):
            return rect(0, 0, S, S, b["stops"][0][1], b.get("op", 1.0))
        if name in ("b", "bl", "br"):
            return rect(0, 0, S, S, b["stops"][-1][1], b.get("op", 1.0))
        return grad
    if name == "tl": return corner(False, False, st)
    if name == "tr": return corner(True, False, st)
    if name == "bl": return corner(False, True, st)
    if name == "br": return corner(True, True, st)
    if name == "t": return base + rect(0, 0, S, RIM, r, ro) + rect(0, RIM * 1.6, S, 1, st["hi"], st["ho"])
    if name == "b": return base + rect(0, S - RIM, S, RIM, r, ro)
    if name == "l": return base + rect(0, 0, RIM, S, r, ro)
    if name == "r": return base + rect(S - RIM, 0, RIM, S, r, ro)
    return base                                       # c


# the frames whose platform code also draws a SEPARATE centre item by its own id (DrawFrame(.., frameID, centerID); every
# <frame>Center of the 2010 AknsConstants.hrh that this theme has a frame for): without it the default skin's centre shows
# through -- the light strip under a popup's heading (QsnFrPopupHeadingCenter, 2026-12-05)
CENTRES = {"QgnFrSctrlSkButton": "QgnFrSctrlSkButtonCenter", "QgnFrSctrlSkButtonPressed": "QgnFrSctrlSkButtonCenterPressed"}
CENTRES.update({iid: iid + "Center" for iid in ("QsnFrButtonTb", "QgnFrSctrlButton", "QsnFrList", "QsnFrGrid", "QsnFrInput",
                                                 "QsnFrInputCharPreview", "QsnFrPopup", "QsnFrPopupHeading", "QsnFrNotepad",
                                                 "QsnFrSetOptFoc", "QsnFrCale", "QsnFrCaleHeading", "QsnFrCaleSide")})
ORDER = ["tl", "tr", "bl", "br", "t", "b", "l", "r", "c"]


def pic(w, h, body):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.2" baseProfile="tiny" preserveAspectRatio="none" width="%g" height="%g" '
            'viewBox="0 0 %g %g">\n%s</svg>\n' % (w, h, w, h, body))


def singles():
    """Tabs and scroll bars: single pictures, each stretched to its area; {item: svg}. The geometry is the platform's (the 2010 themes):
    a tab's end pieces are 77.5 x 100 with the tab in the inner 40.5 and nothing in the overhang; a scroll bar piece is 100 x 100
    with the bar in the middle 50 and rounded ends that begin at 16."""
    out = {}
    for state, fill, line in (("Active", "2E2E2E", ACC), ("Passive", "1A1A1A", None)):
        w, a, r = 77.5, 37.0, 12.0
        for side in "LMR":
            if side == "M":
                b = rect(0, 3, 62.5, 97, fill, 1.0) + (rect(0, 92, 62.5, 8, line, 1.0) if line else "")
                out["QgnGrafTab%sM" % state] = pic(62.5, 100, b)
                continue
            X = (lambda x: x) if side == "L" else (lambda x: w - x)
            b = '<path d="M%g,100 L%g,%g C%g,%g %g,3 %g,3 L%g,3 L%g,100 Z" fill="#%s"/>\n' % (X(a), X(a), 3 + r, X(a), 3 + r * 0.34, X(a + r * 0.34), X(a + r), X(w), X(w), fill)
            if line:
                b += rect(min(X(a), X(w)), 92, w - a, 8, line, 1.0)
            out["QgnGrafTab%s%s" % (state, side)] = pic(w, 100, b)
    for part, col, op in (("Bg", "2A2A2A", 0.7), ("BgPressed", "2A2A2A", 0.7), ("Handle", "8C8C8C", 1.0), ("HandlePressed", ACC, 1.0)):
        name, pressed = part.replace("Pressed", ""), "Pressed" if part.endswith("Pressed") else ""
        for hor in ("", "Horizontal"):
            def shape(end):
                # vertical: the bar's upper end; the lower end mirrored; horizontal: x and y exchanged
                def P(x, y):
                    y = 100 - y if end == "Bottom" else y
                    return "%g,%g" % ((y, x) if hor else (x, y))
                if end == "Middle":
                    return "M%s L%s L%s L%s Z" % (P(25, 0), P(75, 0), P(75, 100), P(25, 100))
                return "M%s L%s C%s %s %s C%s %s %s L%s Z" % (P(25, 100), P(25, 41), P(25, 27), P(36, 16), P(50, 16), P(64, 16), P(75, 27), P(75, 41), P(75, 100))
            for end in ("Top", "Middle", "Bottom"):
                out["QsnCpScroll%s%s%s%s" % (hor, name, end, pressed)] = pic(100, 100, '<path d="%s" fill="#%s" fill-opacity="%g"/>\n' % (shape(end), col, op))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    nl = chr(10)
    for mode, content in (("dark", CONTENT_DARK), ("hybrid", CONTENT_LIGHT)):
        styles = dict(CHROME)
        styles.update(content)
        inc = ["// generated by tools/gen_frames.py (AGPL-3.0-only): the frames and bar backgrounds of the %s skin, drawn in the Etesian look" % mode]
        done = set()
        for iid, fam in FRAMES:
            st = styles[fam]
            lines = ["FRAME IID=%s" % iid]
            for p in ORDER:
                fn = "frames/%s_%s_%s.svg" % (mode if fam in content else "chrome", fam.lower(), p)
                if fn not in done:
                    open(os.path.join(OUT, os.path.basename(fn)), "w", newline=nl).write(svg(piece(p, st)))
                    done.add(fn)
                lines.append(chr(9) + "c16 %s SOFTMASK%s" % (fn, " STRETCH" if p in ("t", "b", "l", "r", "c") else ""))   # sides and centre stretch to the area (ClearBlack II: Stretch|NBC)
            lines.append("END")
            inc.append(nl.join(lines))
            if iid in CENTRES:
                # the separate centre item (DrawFrame(.., frameID, centerID)): a single image, the frame's own centre
                # piece -- as the default skin defines it; without it the stock centre shows through
                inc.append("BITMAP IID=%s c16 frames/%s_%s_c.svg SOFTMASK STRETCH" % (CENTRES[iid], mode if fam in content else "chrome", fam.lower()))
        for iid, text in singles().items():
            fn = "frames/single_%s.svg" % iid.lower()
            open(os.path.join(OUT, os.path.basename(fn)), "w", newline=nl).write(text)
            inc.append("BITMAP IID=%s c16 %s SOFTMASK STRETCH" % (iid, fn))
        body = rect(0, 0, S, S, BAR["fill"], BAR["fo"]) + rect(0, 0, S, 1, BAR["edge"], BAR["eo"])
        open(os.path.join(OUT, "bar.svg"), "w", newline=nl).write(svg(body))
        t = chr(9)
        for iid in BARS:
            inc.append("SCALABLEITEM IID=%s INPUT=none OUTPUT=0/RGBA" % iid + nl + t + "EFFECT UID=0x101F8748 INPUTA=none INPUTB=none OUTPUT=0/RGBA" + nl
                       + t * 3 + "BMP f c16 frames/bar.svg SOFTMASK" + nl + t * 3 + "INT ms 0" + nl + t * 2 + "END" + nl + "END")
        open(os.path.join(OUT, mode + ".inc"), "w", newline=nl).write(nl.join(inc) + nl)
        print(mode, "frames:", len(FRAMES), "svgs:", len(done) + 1)


if __name__ == "__main__":
    main()
