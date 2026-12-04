#!/usr/bin/env python3
# Copyright The Phorepoc Authors
# SPDX-License-Identifier: AGPL-3.0-only
"""gen_hybrid -- maintainer tool: writes skin/etesian.txt, the skin named "Etesian" (UID E7016B33), from skin/etesian-dark.txt.

Etesian is dark-dominated, like the N9: dark surfaces, light text, the accent for highlights. "Etesian" is
therefore the dark palette, the same colours as "Etesian Dark" (UID E7016B31, the one the Etesian shell selects), under its own
UID and name so that a device on which "Etesian" was already picked in Themes keeps it and gets the dark look.
The earlier Hybrid mode (light content, dark chrome) is gone: it made the main area a washed-out light grey.
    python3 tools/gen_hybrid.py > skin/etesian.txt
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DARK = os.path.join(HERE, "..", "skin", "etesian-dark.txt")


def main():
    txt = open(DARK, "rb").read().decode("utf-16").replace("\r", "").lstrip("﻿")
    txt = txt.replace("// Etesian Dark -- a Phorepoc skin", "// Etesian -- a Phorepoc skin")
    txt = txt.replace("tools/gen_descriptor.py; edit that", "tools/gen_hybrid.py from etesian-dark.txt; edit that")
    txt = txt.replace("UID 0xE7016B31", "UID 0xE7016B33").replace('NAME 1 "Etesian Dark"', 'NAME 1 "Etesian"')
    sys.stdout.buffer.write(("﻿" + txt.replace("\n", "\r\n")).encode("utf-16-le"))


main()
