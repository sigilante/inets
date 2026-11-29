"""Writes hedera-live.ipynb, a draft: the operational model of Vine's IVM, shown on nets
written in Hedera (Vine's text for nets). Parts 1-4; cost and larger nets come
later. small-vi.iv and small-ivm.iv are small.vi compiled by Vine at cf0c325
(`vine build --no-opt --target none`, and `vine build --no-opt`).

    python notebooks/hedera/make.py

The facts about the IVM are from VineLang/vine at commit cf0c325 (ivm/src/runtime,
ivy/src/text), as transcribed in inets's `ivm` table and checked by inets's IVM tests.
"""

import json
from pathlib import Path

HERE = Path(__file__).parent
VINE = "https://github.com/VineLang/vine"


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n")}


HI = '''iv:main {
  ^ = ivm:x(io0 io2)
  io0 = ivm:ext:merge[root:io:print_char](ivm:n32#72 io1)
  io1 = ivm:ext:merge[root:io:print_char](ivm:n32#105 io2)
}'''

ADD = '''iv:main {
  ^ = ivm:x(io0 io1)
  ivm:n32#30 = ivm:ext:merge[vi:n32:add](ivm:n32#12 c)
  io0 = ivm:ext:merge[root:io:print_char](c io1)
}'''

GRAFT = '''iv:main {
  ^ = ivm:x(io0 io2)
  ivm:graft[iv:letter] = ivm:y(a b)
  io0 = ivm:ext:merge[root:io:print_char](a io1)
  io1 = ivm:ext:merge[root:io:print_char](b io2)
}

iv:letter { ^ = ivm:n32#79 }'''

BRANCH = '''iv:main {
  ^ = ivm:x(io0 io1)
  ivm:n32#1 = ivm:ext:merge[ivm:branch](ivm:branch[iv:no, iv:yes] c)
  io0 = ivm:ext:merge[root:io:print_char](c io1)
}

iv:no  { ^ = ivm:n32#78 }
iv:yes { ^ = ivm:n32#89 }'''

SMALL_VI = (HERE / "small.vi").read_text()

cells = [
md(f"""
# Hedera, live: how the IVM runs a net

*A companion to the interaction-net machine behind [Vine]({VINE}). Draft.*

Vine compiles a program to an **interaction net**: agents joined by wires, and a fixed set of
rules for what happens when two agents meet. The nets travel as text in **Hedera**, the
current form of Ivy. The **IVM**, Vine's virtual machine, reduces them. This notebook shows
that machine at work on small nets you can read, change and run.

Everything about the IVM here is from Vine's source at commit `cf0c325` (`ivm/src/runtime`,
`ivy/src/text`). The machine running in this notebook is not the IVM itself but
[`inets`](https://github.com/sigilante/inets), whose `ivm` table transcribes the IVM's
rules; on the IVM's own test programs it gives the same output and the same interaction
counts as the `ivm` binary.

If interaction nets are new to you, [*Interaction nets, live*](https://sigilante.github.io/inets/)
introduces them through Lafont's paper.
"""),
code("""
%pip install -q "inets>=0.1.6,<0.2"
import inets
from inets import live as L
import ivmnet as V          # beside this notebook: Hedera programs as live nets
print("inets", inets.__version__)
"""),

md("""
## 1. The IVM's interaction system

The IVM has five kinds of agent:

| agent | in Hedera | ports | what it is |
|---|---|---|---|
| **x**, **y** | `ivm:x(a b)`, `ivm:y(a b)` | 2 | binary combinators, told apart by a label (x is 0, y is 1) |
| **era** | `ivm:eraser` | 0 | an eraser |
| **value** | `ivm:n32#72`, `ivm:nil`, the IO value, `ivm:branch[...]` | 0 | an extrinsic value: data from outside the net |
| **graft** | `ivm:graft[name]` | 0 | a reference to a named net, put in its place when needed |
| **function** | `ivm:ext:merge[f](a b)`, `ivm:ext:split[f](a b)` | 2 | an extrinsic function, applied when a value reaches it |

Every interaction falls into one of six kinds, and the IVM counts each kind: **annihilate**,
**commute**, **copy**, **erase**, **graft** and **extrinsic**. Here is a rule of each kind,
drawn as Lafont draws rules: the two agents that meet on the left, what they become on the
right.

**Annihilate.** Two combinators with the same label cancel, joining their ports straight across.
"""),
code("""
V.rule("comb 0 (a b) = comb 0 (c d)", "a = c; b = d")
"""),
md("""
**Commute.** Two combinators with different labels pass through each other, each copied
once. This is how an `x` structure gets duplicated by a `y`, and the reason labels exist.
"""),
code("""
V.rule("comb 0 (a b) = comb 1 (c d)",
       "a = comb 1 (p q); b = comb 1 (r s); c = comb 0 (p r); d = comb 0 (q s)")
"""),
md("""
**Copy.** A combinator meeting something with no auxiliary ports copies it: an eraser
becomes two erasers, and a value that may be copied becomes two values. (The IO value may
not be copied; copying it is flagged as an error.)
"""),
code("""
V.rule("val 7 = comb 1 (a b)", "a = val 7; b = val 7")
"""),
md("""
**Erase.** Two agents with no auxiliary ports that meet both vanish: an eraser and a value,
two erasers, two grafts.

**Graft.** A graft is a name standing for a whole net. It is replaced by a fresh copy of that
net only when it meets a label-0 combinator, a function, or a value; meeting a combinator of
another label, it is copied instead, as a name, without being expanded. So named nets, which
is how Vine compiles functions, are built only as far as they are used.

**Extrinsic.** A value meeting a function node calls the function. A *merge* takes two
values and gives one; a *split* takes one and gives two. If a merge's other argument is not
yet a value, the node turns round to wait for it; that step is not counted.
"""),
code("""
V.rule("fn add (val 4 b) = val 3", "b = val 7")
"""),

md("""
## 2. Hedera, the text of nets

A Hedera file is a list of named nets. Each net is a set of equations between trees, in
braces:

- `^` is the net's one free port: what it gives to whoever uses it;
- a name used twice is a wire, as `io0` and `io1` below;
- `ivm:x(a b)` is an agent, standing for its principal port, its auxiliary ports in brackets;
- `#72` is a value's payload, and `[...]` holds names: a function's, or a graft's net.

This program prints two characters. The IO value comes in on the left port of the
combinator joined to `^`, is threaded through two `print_char` calls, and leaves on its right.
"""),
code(f'''
HI = """
{HI}
"""
V.net(HI)
'''),
md("""
Reading it: the equation `io0 = ivm:ext:merge[root:io:print_char](ivm:n32#72 io1)` puts a
`print_char` node with its principal port on `io0`, the number 72 on its first auxiliary port
and `io1` on its second. When the IO value arrives on `io0`, the function takes it and 72, prints
`H`, and gives the IO value back on `io1`.
"""),

md("""
## 3. Running a program

`ivm run` starts a program by making `iv:main` meet a label-0 combinator that holds the IO
value and a port for the result. `V.Program` does the same; `steps()` then shows each
interaction, with the kind the IVM counts it as.
"""),
code("""
p = V.Program(HI)
p.steps()
"""),
code("""
print(repr(p.output), dict(p.net.counts))
"""),
md("""
Four interactions: the graft `iv:main` is expanded, its `x` annihilates the starting `x`,
and two extrinsic calls print `H` and `i`. The IO value is all that is left on `result`,
which is how a program ends well.

**Arithmetic is extrinsic.** N32 numbers are values, and adding them is a function call,
not a net that computes. Here 12 + 30 is added, and printed as the character `*`.
"""),
code(f'''
ADD = """
{ADD}
"""
p = V.Program(ADD)
p.steps()
'''),
md("""
**Named nets and sharing.** Here `iv:letter` is a separate net, and `iv:main` uses its value
twice through a `y` combinator. The graft meets the `y` first, so it is copied as a name;
each copy is expanded only when it is needed, and the letter is printed twice.
"""),
code(f'''
GRAFT = """
{GRAFT}
"""
p = V.Program(GRAFT)
p.steps(limit=16)
'''),
code("""
print(repr(p.output), dict(p.net.counts))
"""),
md("""
**Branching.** There is no `if` agent. A branch is a value that holds the names of nets, and
the function `ivm:branch` picks one by a number: its result is a graft of the chosen net,
which then expands. Here 1 picks `iv:yes`, which prints `Y`; change the `#1` to `#0` for `N`.
"""),
code(f'''
BRANCH = """
{BRANCH}
"""
p = V.Program(BRANCH)
p.steps()
'''),
md("""
**A larger program, through a window.** This one, from the tests of `inets`, exercises
every arithmetic and comparison function and prints `ABCDEFGHJK101011Z`. Expanded, it is
some eighty agents: too many to read in one picture. `steps(window=1)` draws, at each step,
only the agents within one wire of the action (what the last interaction made, shaded, and
the pair that fires next), with `⋯` where wires lead out of the window.
"""),
code('''
ARITHMETIC = open("arithmetic.iv").read()      # beside this notebook
p = V.Program(ARITHMETIC)
p.steps(limit=8, window=1)
'''),
code("""
p.reduce()
print(repr(p.output))
"""),
md("""
## 4. Lowering: from Vine's agents to the IVM's

The Vine compiler does not write `ivm:` nets directly. It first writes nets in an
interaction system of its own, whose agents keep the meaning of the source: `vi:fn` for a
function, `vi:ref` for a reference, `vi:tuple`, `vi:bool:if` for a conditional, and more. A
backend then *lowers* them to the five agents of the IVM. Both are Hedera; only the
vocabulary changes. (The rules are in `vine/src/backend.rs`, run by `ivy/src/translate.rs`.)

Here is a tiny Vine program with a conditional:
"""),
md(f"""
```rust
{SMALL_VI.strip()}
```

Compiled with `vine build --no-opt --target none` it is a set of `vi:` nets, and with
`vine build --no-opt` the same nets lowered to `ivm:`. (`--no-opt` keeps the `if`: otherwise
the compiler works out `3 < 5` itself.) The compiled text below was produced by Vine at
commit `cf0c325`. Here is the net for `main`, before and after lowering:
"""),
code('''
VI = open("small-vi.iv").read()       # vine build small.vi --no-opt --target none
IVM = open("small-ivm.iv").read()     # vine build small.vi --no-opt
L.side_by_side(V.system_net(VI, ":small::main"), V.net(IVM, ":small::main"))
'''),
md("""
The shape is the same; the vocabulary shrinks. Functions, references, tuples and interfaces
all become the combinator `x` (with more than two parts, a chain of them), duplication
becomes `y`, and erasure the eraser. Numbers stay values.

The conditional changes most. In Vine's system, `vi:bool:if[#2, #3]` is one agent that names
its two branches. In the IVM it becomes the extrinsic `ivm:branch`: given the boolean and a
table of the two branch nets, it returns a graft of the chosen one, which then expands. The
table is written false first, so the names swap places: `ivm:branch[#3, #2]`. Only the
branch chosen is ever built.

Running the lowered program prints `Y`. Vine's own runtime (`vine run small.vi --no-opt`)
reports 18 grafts, 27 annihilations, 16 erasures, 2 copies, 3 extrinsic calls and no
commutations, 66 interactions in all; this notebook's machine makes the same counts (its
total also counts the one turn of a merge node that the IVM does not count):
"""),
code("""
p = V.Program(IVM)
p.reduce()
print(repr(p.output))
"""),
md("""
## Still to come

- **Cost.** The same arithmetic done by an extrinsic call and by a pure net, counted in
  interactions.
- **Larger nets.** A program compiled by Vine runs to hundreds of agents; drawing it needs
  folding (named nets as boxes) or a window around the active pairs.
"""),
]

for i, cell in enumerate(cells):
    cell["id"] = f"cell-{i}"
notebook = {
    "cells": cells,
    "metadata": {
        # JupyterLite's kernel, as the published page runs it; locally, pick Python 3.
        "kernelspec": {"display_name": "Python (Pyodide)", "language": "python", "name": "python"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
(HERE / "hedera-live.ipynb").write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n")
print("wrote", HERE / "hedera-live.ipynb")
