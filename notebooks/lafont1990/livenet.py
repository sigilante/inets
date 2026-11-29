"""Kept so that notebooks written with ``import livenet as L`` still run. Everything that was
here is now :mod:`inets.live`, part of inets from 0.1.6; new notebooks need only

    from inets import live as L
"""

import re

import inets

_v = tuple(int(re.match(r"\d*", x).group() or 0) for x in inets.__version__.split(".")[:3])
if _v < (0, 1, 6):
    raise ImportError(f"livenet needs inets 0.1.6 or later, and this Python has {inets.__version__}. "
                      "Upgrade it (in a notebook: %pip install -U inets), then restart the kernel: "
                      "an inets already imported stays in use until the kernel restarts.")

from inets.live import *  # noqa: E402,F401,F403
from inets.live import __all__  # noqa: E402,F401
