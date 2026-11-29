"""Pictures of nets (inets.draw): the Graphviz text in Lafont's style, and SVG."""

import shutil

import pytest

import inets
from inets import draw, text

ARITH = inets.System.parse("""
agent 0   +
agent S   + -
agent Add - - +
""")

DIFF = inets.System.parse("""
agent P    +
agent Cons + - -
agent Diff + - +
""")

UNSIGNED = inets.System.parse("agent A 2\nagent B 0\n")


def picture(system, net, **options):
    n, free = text.read(system, net)
    return draw.dot(n, {p: name for name, p in free.items()}, **options)


def test_a_table_with_signs_is_laid_out_by_direction():
    graph = picture(ARITH, "Add (one z) = S (S (0)); one = S (0)")
    assert graph.startswith("digraph")
    assert "{ rank=min;" in graph            # the result, z, is put on top
    assert picture(UNSIGNED, "z = A (B B)").startswith("graph")


def test_cycles_mistyped_wires_and_joined_free_ports_are_drawn():
    assert "constraint=false" in picture(DIFF, "r = Diff (a b); a = Cons (P b)")   # the hole
    picture(ARITH, "S (a) = S (b)")            # two outputs joined
    picture(ARITH, "Add (a b) = Add (c d)")    # two inputs joined
    picture(ARITH, "y = x")


def test_arrows_bare_ends_and_the_ports_style():
    assert "arrowtail=inv" in picture(ARITH, "z = S (0)") or "arrowhead=inv" in picture(ARITH, "z = S (0)")
    assert "=inv" not in picture(ARITH, "z = S (0)", arrows=False)
    bare = picture(ARITH, "_a = S (_b)")
    assert "_a" not in bare and "_b" not in bare
    assert picture(ARITH, "z = S (0)", style="ports").startswith("graph net {")
    with pytest.raises(ValueError):
        picture(ARITH, "z = S (0)", style="sketch")


@pytest.mark.skipif(shutil.which("dot") is None, reason="Graphviz's dot is not installed")
def test_svg_and_its_retro_look():
    svg = draw.svg(picture(ARITH, "z = S (0)"))
    assert svg.startswith("<svg")
    rough = draw.roughen(svg)
    assert 'filter id="retro"' in rough and 'filter="url(#retro)"' in rough


def test_a_window_draws_part_of_a_net_with_stubs_and_shading():
    arith = inets.System.parse("""
agent 0   +
agent S   + -
agent Mult - - +
""")
    n, free = text.read(arith, "Mult (two z) = S (S (S (0))); two = S (S (0))")
    names = {p: name for name, p in free.items()}
    agents = {k for k, kind in n.kind.items() if kind != "@"}
    near = draw.window(n, 1)
    assert near < agents and draw.window(n, 99) == agents
    assert draw.window(n, 0, around={min(near)}) == {min(near)}
    graph = draw.dot(n, names, nodes=near, mark={min(near)})
    assert "⋯" in graph and "fillcolor" in graph
    assert "⋯" not in draw.dot(n, names, nodes=agents)      # the whole net: no stubs


def test_window_edges_labels_and_tops():
    arith = inets.System.parse("agent 0 +\nagent S + -\nagent Add - - +")
    n, free = text.read(arith, "z = S (0); y = x")
    names = {p: name for name, p in free.items()}
    assert draw.window(n, 1) == set()                       # no active pair: nothing to centre on
    assert draw.window(n, 0, around={999, free["z"].node}) == set()
    agents = {k for k, kind in n.kind.items() if kind != "@"}
    whole = draw.dot(n, names, nodes=agents)
    assert "y" in whole and "x" in whole                    # two free ports joined are kept
    with pytest.raises(ValueError):
        draw.dot(n, names, nodes=agents, top=[inets.Port(999, 0)])
    odd = draw.dot(n, names, label=lambda kind, param: 'say "hi" \\')
    assert 'say \\"hi\\" \\\\' in odd
    if shutil.which("dot"):
        assert draw.svg(odd) is not None                    # the escaped label still draws
    draw.dot(n, names, label=lambda kind, param: param)     # not a string: turned into one
