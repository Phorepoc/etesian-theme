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
    # a call's buttons: green answers, red rejects, hold looks like a plain button
    "Answer": lit("1F7A36", "2FA84C", ho=0.22), "AnswerHighlight": lit("1F7A36", "FFFFFF", ho=0.22), "AnswerPressed": lit("14532A", "2FA84C", ho=0.10), "AnswerInactive": lit("1A2A1E", "2A4030", ho=0.05, fo=0.8, ro=0.8),
    "Reject": lit("9A2222", "CC3A3A", ho=0.22), "RejectHighlight": lit("9A2222", "FFFFFF", ho=0.22), "RejectPressed": lit("661616", "CC3A3A", ho=0.10), "RejectInactive": lit("2C1A1A", "442A2A", ho=0.05, fo=0.8, ro=0.8),
    "SetOpt": lit("202020", "505050", ho=0.0),      # a setting page's list or slider
    "Call": lit("292929", "505050", ho=0.14), "CallEnded": lit("181818", "3A3A3A", ho=0.06),
    "Paper": lit("101010", "3A3A3A", ho=0.0),       # the calculator's roll of results
    "Cale": lit("1A1A1A", "3A3A3A", ho=0.0, fo=0.7), "CaleHeading": lit("2A2A2A", "3A3A3A", ho=0.10), "CaleSide": lit("222222", "3A3A3A", ho=0.0),
}
CONTENT_DARK = {   # content surfaces on the dark skin
    "Button": lit("2A2A2A", "505050"), "ButtonPressed": PRESSED, "ButtonInactive": lit("1C1C1C", "343434", ho=0.05, fo=0.8, ro=0.8), "ButtonHighlight": lit("1B3C70", ACC, ho=0.10),
    "List": lit(ACC, ACC, ho=0.0, fo=0.30, ro=0.0), "ListPressed": lit(ACC, ACC, ho=0.0, fo=0.50, ro=0.0),
    "Grid": lit(ACC, ACC, ho=0.0, fo=0.20, ro=0.9), "GridPressed": lit(ACC, ACC, ho=0.0, fo=0.40, ro=1.0),
    "Input": lit("202020", "505050", ho=0.0), "InputCharPreview": lit("202020", ACC, ho=0.0), "Notepad": lit("222222", "3A3A3A", ho=0.0),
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
    ("QsnFrButtonNormalAnswer", "Answer"), ("QsnFrButtonHighlightAnswer", "AnswerHighlight"), ("QsnFrButtonPressedAnswer", "AnswerPressed"), ("QsnFrButtonInactiveAnswer", "AnswerInactive"),
    ("QsnFrButtonNormalReject", "Reject"), ("QsnFrButtonHighlightReject", "RejectHighlight"), ("QsnFrButtonPressedReject", "RejectPressed"), ("QsnFrButtonInactiveReject", "RejectInactive"),
    ("QsnFrButtonNormalHold", "Button"), ("QsnFrButtonHighlightHold", "ButtonHighlight"), ("QsnFrButtonPressedHold", "ButtonPressed"), ("QsnFrButtonInactiveHold", "ButtonInactive"),
    ("QsnFrButtonLatchdown", "ButtonHighlight"), ("QsnFrButtonTpNormal", "Button"), ("QsnFrButtonTpPressed", "ButtonPressed"), ("QsnFrButtonTpInactive", "ButtonInactive"),
    ("QsnFrNotepadCont", "Notepad"), ("QsnFrCalcPaper", "Paper"),
    ("QsnFrSetOpt", "SetOpt"), ("QsnFrHome", "Grid"), ("QsnFrHomePressed", "GridPressed"), ("QgnGrafPopupTrans", "Popup"),
    ("QsnFrCall2Bubble", "Call"), ("QsnFrCall2BubbleFirst", "Call"), ("QsnFrCall2BubbleSecond", "Call"), ("QsnFrCall2Rect", "Call"), ("QsnFrCall3Rect", "Call"),
    ("QsnFrCall2BubbleFirstDisconn", "CallEnded"), ("QsnFrCall2BubbleSecondDisconn", "CallEnded"), ("QsnFrCall2RectDisconn", "CallEnded"), ("QsnFrCall3RectDisconn", "CallEnded"),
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
                                                 "QsnFrSetOptFoc", "QsnFrCale", "QsnFrCaleHeading", "QsnFrCaleSide", "QsnFrCalcPaper", "QsnFrSetOpt")})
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


def bar(w, h, r, lx, ly, side, fill, rim):
    """One part of a three-part bar in a w x h box: side L or R has rounded ends of radius r, M none; lx, ly: the rim's width in x and y."""
    if side == "M":
        return rect(0, 0, w, h, rim, 1.0) + rect(0, ly, w, h - 2 * ly, fill, 1.0)
    def shape(x0, y0, q, col):
        X = (lambda x: x) if side == "L" else (lambda x: w - x)
        ry = q * ly / lx
        return ('<path d="M%g,%g L%g,%g C%g,%g %g,%g %g,%g L%g,%g C%g,%g %g,%g %g,%g L%g,%g Z" fill="#%s"/>\n'
                % (X(w), y0, X(x0 + q), y0, X(x0 + q * 0.34), y0, X(x0), y0 + ry * 0.34, X(x0), y0 + ry,
                   X(x0), h - y0 - ry, X(x0), h - y0 - ry * 0.34, X(x0 + q * 0.34), h - y0, X(x0 + q), h - y0, X(w), h - y0, col))
    return shape(0, 0, r, rim) + shape(lx, ly, r - lx, fill)


def bars():
    """Bars, sliders and arrows: {item: svg}, and the frames of the wait bar's animation. The boxes are the platform's."""
    out = {"QgnGrafCalcPaper": pic(100, 100, rect(0, 0, 100, 100, "101010", 1.0)),
           "QsnFrPopupCenterSubmenu": pic(S, S, rect(0, 0, S, S, "202020", 1.0))}
    for part, side in (("SideL", "L"), ("Center", "M"), ("SideR", "R")):
        w = 100 if side == "M" else 12.5
        out["QsnFrCalcDisplay" + part] = pic(w, 100, bar(w, 100, 7.0, 1.4, 3.0, side, "202020", "505050"))
        out["QgnGrafBarFrame" + part] = pic(8, 20, bar(8, 20, 5.0, 1.0, 1.0, side, "202020", "505050"))
    for part, side in (("SideL", "L"), ("Middle", "M"), ("SideR", "R")):
        w = 90 if side == "M" else 16
        out["QsnFrInputPreview" + part] = pic(w, 40, bar(w, 40, 9.0, 1.2, 1.2, side, "202020", ACC))
    for kind in ("Candi", "Compose"):                   # the text input's candidate and composing buttons
        for state, fill, rim in (("", "292929", "505050"), ("Pressed", PRESSED["fill"], PRESSED["rim"])):
            for part, side in (("SideL", "L"), ("Middle", "M"), ("SideR", "R")):
                w = 90 if side == "M" else 16
                out["QsnFrItutButton" + kind + state + part] = pic(w, 40, bar(w, 40, 9.0, 1.2, 1.2, side, fill, rim))
    for state, st in (("Normal", CHROME["Key"]), ("Pressed", CHROME["KeyPressed"]), ("Inactive", CHROME["KeyInactive"])):
        out["QsnFrKeypadButton" + state] = pic(40, 40, '<rect x="0.8" y="0.8" width="38.4" height="38.4" rx="5" ry="5" fill="#%s" fill-opacity="%g" stroke="#%s" stroke-width="1.2"/>\n'
                                               % (st["fill"], st["fo"], st["rim"]))
    out["QgnFrSctrlButtonCenterPressed"] = pic(S, S, rect(0, 0, S, S, PRESSED["fill"], 1.0))
    for way in ("Horizontal", "Vertical"):              # behind a tool bar
        out["QgnGrafBgTouch" + way] = pic(S, S, rect(0, 0, S, S, "181818", 0.9))
    out["QgnGrafBarProgress"] = pic(100, 6.5, '<rect x="1" y="1" width="98" height="4.5" rx="1.5" ry="1.5" fill="#%s"/>\n' % ACC)
    out["QgnGrafBarWaitIdle"] = pic(306, 20, rect(4, 5, 298, 10, "2E2E2E", 1.0))
    wait = []
    for k in range(7):
        x = 1 + k * 14.0                                # a lit part that runs along the bar and comes in again at its start
        b = rect(1, 1, 98, 4.5, "24406E", 1.0) + rect(x, 1, min(28, 99 - x), 4.5, ACC, 1.0)
        if x + 28 > 99:
            b += rect(1, 1, x + 28 - 99, 4.5, ACC, 1.0)
        wait.append(pic(100, 6.5, b))
    # sliders: the track in the middle of its 32 box, the marker over it
    def P(ver, x, y): return "%g,%g" % ((y, x) if ver else (x, y))
    for ver, first, last, name in ((False, "EndLeft", "EndRight", "QgnGrafNslider"), (True, "Top", "Bottom", "QgnGrafNsliderVertical")):
        lo, hi = (13.5, 18.5) if ver else (18.0, 23.0)
        mid = (lo + hi) / 2
        out[name + "Middle"] = pic(32, 32, '<path d="M%s L%s L%s L%s Z" fill="#5A5A5A"/>\n' % (P(ver, 0, lo), P(ver, 32, lo), P(ver, 32, hi), P(ver, 0, hi)))
        for end, X in ((first, lambda x: x), (last, lambda x: 32 - x)):
            out[name + end] = pic(32, 32, '<path d="M%s L%s C%s %s %s C%s %s %s L%s Z" fill="#5A5A5A"/>\n' % (
                P(ver, X(32), lo), P(ver, X(4), lo), P(ver, X(2.4), lo), P(ver, X(1.5), mid - 1.2), P(ver, X(1.5), mid),
                P(ver, X(1.5), mid + 1.2), P(ver, X(2.4), hi), P(ver, X(4), hi), P(ver, X(32), hi)))
    out["QgnGrafNsliderTickMajor"] = pic(8, 32, rect(3, 25, 2, 6, "8C8C8C", 1.0))
    out["QgnGrafNsliderTickMinor"] = pic(8, 32, rect(3, 25, 2, 3.5, "5A5A5A", 1.0))
    out["QgnGrafNsliderVerticalTickMajor"] = pic(32, 8, rect(25, 3, 6, 2, "8C8C8C", 1.0))
    out["QgnGrafNsliderVerticalTickMinor"] = pic(32, 8, rect(25, 3, 3.5, 2, "5A5A5A", 1.0))
    for state, col in (("", "D8D8D8"), ("Selected", ACC)):
        out["QgnGrafNsliderMarker" + state] = pic(16, 16, '<rect x="0.5" y="6" width="15" height="9" rx="3" ry="3" fill="#%s"/>\n' % col)
    out["QgnGrafNsliderVerticalMarker"] = pic(32, 18, '<rect x="2" y="2" width="28" height="14" rx="4" ry="4" fill="#D8D8D8"/>\n')
    for way, d in (("Up", "M6,3 L10.5,9 L1.5,9 Z"), ("Down", "M6,9 L10.5,3 L1.5,3 Z"), ("Left", "M3,6 L9,1.5 L9,10.5 Z"), ("Right", "M9,6 L3,1.5 L3,10.5 Z")):
        out["QgnGrafScrollArrow" + way] = pic(12, 12, '<path d="%s" fill="#8C8C8C"/>\n' % d)
    return out, wait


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
        more, wait = bars()
        lines = ["BMPANIM IID=QgnGrafBarWaitAnim INTERVAL=125 MODE=play"]
        for k, text in enumerate(wait):
            fn = "frames/single_qgngrafbarwaitanim_%d.svg" % (k + 1)
            open(os.path.join(OUT, os.path.basename(fn)), "w", newline=nl).write(text)
            lines.append(chr(9) + "TIME=125 c16 %s SOFTMASK STRETCH" % fn)
        inc.append(nl.join(lines + ["END"]))
        for iid, text in list(singles().items()) + list(more.items()):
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
