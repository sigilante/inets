"""Hedera nets of the IVM, live in a notebook: read Ivy/Hedera text, draw a net, start a
program as ``ivm run`` does, and step it one interaction at a time.

    import ivmnet as V
    V.net(HEDERA_TEXT, "iv:main")     # one named net, drawn
    p = V.Program(HEDERA_TEXT)          # iv:main meets the IO value, as `ivm run` starts it
    p.steps()                           # its reduction, picture by picture
    p.output                            # what it printed

Built on :mod:`inets.ivm` (the IVM's interaction system, read from Vine's source, with its
extrinsic functions) and :mod:`inets.live` (inets 0.1.6 or later). Agents are labelled
as the IVM names them: ``x`` and ``y`` for the two combinators, a number for an N32 value,
``IO`` for the IO value, a net's name for a graft, and a function's last name for an
extrinsic function (``~`` before it when a merge's arguments are exchanged).
"""

import inets
from inets import ivy
from inets.ivm import IO, IvmHost, agent_of

from inets import live as L

IVM = inets.bundled("ivm")


def label(kind, param):
    """The text of an IVM agent in a picture."""
    if kind == "comb":
        return {0: "x", 1: "y"}.get(param, f"c{param}")
    if kind == "era":
        return "era"
    if kind == "graft":
        return str(param)
    if kind == "fn":
        if isinstance(param, str):          # written as text: fn add (a b)
            return param
        name = param.name.rsplit(":", 1)[-1]
        return ("~" if param.exchanged else "") + name
    if kind == "val":
        if not hasattr(param, "type"):      # written as text: val 72
            return str(param)
        if param.type == "n32":
            return str(param.data)
        if param.type == "f32":
            return f"{param.data}f"
        if param.type == "io":
            return "IO"
        return param.type
    return kind


class _IvmNet(L.Net):
    """A livenet Net over an IVM net built from Hedera text, not from equations."""

    def __init__(self, net, free, host):
        self.system, self.text, self.top = IVM, "", None
        self.net, self.free, self.host = net, free, host
        self.label = label

    @property
    def output(self):
        """What the program has printed so far."""
        return self.host.out.getvalue()


def rule(left, right):
    """An IVM rule drawn as Lafont draws a rule, from equations in the ``ivm`` table's own
    names: ``comb 0`` and ``comb 1`` for x and y, ``val 72``, ``graft name``, ``fn name``."""
    nets = []
    for text in (left, right):
        n = L.Net(IVM, text)
        n.label = label
        nets.append(n)
    return L.side_by_side(*nets)


def net(text, name="iv:main"):
    """The net called ``name`` in Hedera text, built and drawn as written, with its free
    port ``^`` named ``^``. Grafts stay unexpanded until something meets them."""
    nets = ivy.read(text)
    host = IvmHost(nets)
    n = inets.Net(IVM, host)
    root = n.free()
    n.wire(root, ivy.instantiate(n, nets[name], agent_of))
    return _IvmNet(n, {"^": root}, host)


class Program(_IvmNet):
    """A program started as ``ivm run`` starts it: a graft of ``iv:main`` meets a label-0
    combinator that holds the IO value and the result, named ``result``."""

    def __init__(self, text):
        nets = ivy.read(text)
        host = IvmHost(nets)
        n = inets.Net(IVM, host)
        root = n.free()
        start = n.make("comb", n.make("val", param=IO), root, param=0)
        n.wire(n.make("graft", param="iv:main"), start)
        super().__init__(n, {"result": root}, host)
