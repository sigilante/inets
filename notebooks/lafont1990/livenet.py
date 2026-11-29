"""Kept so that notebooks written with ``import livenet as L`` still run: importing it gives
:mod:`inets.live` itself, part of inets from 0.1.6. New notebooks need only

    from inets import live as L
"""

import re

import inets

_v = tuple(int(re.match(r"\d*", x).group() or 0) for x in inets.__version__.split(".")[:3])
if _v < (0, 1, 6):
    raise ImportError(f"livenet needs inets 0.1.6 or later, and this Python has {inets.__version__}. "
                      "Upgrade it (in a notebook: %pip install -U inets), then restart the kernel: "
                      "an inets already imported stays in use until the kernel restarts.")

import sys  # noqa: E402

import inets.live  # noqa: E402

# Be inets.live itself, not a copy of its names: settings such as DRAW_UP_TO then reach it.
sys.modules[__name__] = inets.live
