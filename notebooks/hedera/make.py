"""Writes hedera-live.ipynb, a draft: the operational model of Vine's IVM, shown on nets
written in Hedera (Vine's text for nets). Parts 1-5; larger nets come later. small-vi.iv
and small-ivm.iv are small.vi compiled by Vine at cf0c325 (`vine build --no-opt --target
none`, and `vine build --no-opt`).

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
current version of Ivy, Vine's text format for nets (the name comes from Vine's design issue
#544 and pull request #545, "ivy: hedera"). The **IVM**, Vine's virtual machine, reduces
them. This notebook shows that machine at work on small nets you can read, change and run.

We took every fact about the IVM here from Vine's source at commit `cf0c325`
(`ivm/src/runtime`, `ivy/src/text`). The machine running in this notebook is not the IVM
itself but [`inets`](https://github.com/sigilante/inets), whose `ivm` table transcribes the
IVM's rules. On the IVM's own test programs, `inets` prints the same output and counts the
same interactions as the `ivm` binary; section 1 says what is counted.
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

An interaction net is made of **agents** joined by wires. Each agent has one **principal
port** and some number of **auxiliary ports**. Two agents interact only when their principal
ports are joined to each other; that joined pair is an **active pair**. A **rule** says what
an active pair becomes, and a net with no active pair is finished. These ideas, and why they
make a good model of computation, are set out in full in
[*Interaction nets, live*](https://sigilante.github.io/inets/), a companion to Lafont's paper that introduced them; this
section is about the IVM's own agents and rules.

The IVM has five kinds of agent:

| agent | in Hedera | auxiliary ports | what it is |
|---|---|---|---|
| **x**, **y** | `ivm:x(a b)`, `ivm:y(a b)` | 2 | a binary combinator; its **label** tells x (0) from y (1) |
| **era** | `ivm:eraser` | 0 | an eraser |
| **value** | `ivm:n32#72`, `ivm:nil`, the IO value, `ivm:branch[...]` | 0 | an **extrinsic** value: data from outside the net |
| **graft** | `ivm:graft[name]` | 0 | a reference to a named net, put in its place when needed |
| **function** | `ivm:ext:merge[f](a b)`, `ivm:ext:split[f](a b)` | 2 | an extrinsic function, applied when a value reaches it |

Every interaction is of one of six kinds, and the IVM counts each kind: **annihilate**,
**commute**, **copy**, **erase**, **graft** and **extrinsic**. Below, each kind gets a
paragraph and a picture. The pictures follow Lafont: the active pair on the left, what it
becomes on the right. Above each picture is the rule in text, written with the `inets`
table's names: `comb 0` is x, `comb 1` is y, then `era`, `val 7`, `graft name`, `fn add`.

**Annihilate.** Two combinators with the same label meet. They vanish, and their auxiliary
ports are joined across: the first to the first, the second to the second. Nothing is
created. Two `x`s annihilate, and so do two `y`s. This is how a structure meets the use that
takes it apart: in section 3, the `x` that a program starts with meets the `x` of `iv:main`
this way, and each wire on one side is joined to a wire on the other.
"""),
code("""
V.rule("comb 0 (a b) = comb 0 (c d)", "a = c; b = d")
"""),
md("""
**Commute.** Two combinators with different labels meet. Each is copied once, and each copy
takes one port of the other, so four agents replace two. Vine lowers duplication to `y`
(section 4), so think of a `y` meeting an `x` as a duplicator meeting a structure: the `y`
copies the structure, one level at a time. A combinator of either label meeting a function
node commutes in the same way, so a duplicated function stays a function. Without this rule
nothing built from combinators and functions could be copied, and Vine compiles functions
and tuples to exactly that.
"""),
code("""
V.rule("comb 0 (a b) = comb 1 (c d)",
       "a = comb 1 (p q); b = comb 1 (r s); c = comb 0 (p r); d = comb 0 (q s)")
"""),
code("""
V.rule("comb 0 (a b) = fn add (c d)",
       "a = fn add (p q); b = fn add (r s); c = comb 0 (p r); d = comb 0 (q s)")
"""),
md("""
**Copy.** An agent with no auxiliary ports meets a combinator, and the combinator duplicates
it: the combinator disappears, and one copy lands on each of its two ports. A value that may
be copied is duplicated this way. So is a graft that meets a combinator whose label is not 0:
it is copied as a name, without being expanded. An eraser meeting a combinator or a function
node copies itself onto both auxiliary ports, and so spreads: a discarded structure is taken
apart piece by piece until the erasers reach agents with no auxiliary ports. Vine uses
copying whenever a variable is used twice, and spreading erasers whenever a value is dropped.
A value that may not be copied, such as the IO value, becomes two erasers instead, and the
IVM raises the flag `ext_copy`.
"""),
code("""
V.rule("val 7 = comb 1 (a b)", "a = val 7; b = val 7")
"""),
code("""
V.rule("era = comb 1 (a b)", "a = era; b = era")
"""),
code("""
V.rule("graft name = comb 1 (a b)", "a = graft name; b = graft name")
"""),
md("""
**Erase.** Two agents that both have no auxiliary ports meet, and both vanish, leaving
nothing. The pairs are an eraser with an eraser, a value or a graft; a value with a value;
and a graft with a graft. This is where unwanted data ends: every copy nobody uses reaches
an eraser and stops here. A graft erased this way is never expanded, since nothing could see
the result. Erasing a value that may not be copied raises the flag `ext_erase`.
"""),
code("""
V.rule("val 7 = era", "")
"""),
code("""
V.rule("graft name = era", "")
"""),
md("""
To watch copy and erase together, run this program. The `y` copies 79; one copy meets an
eraser, and the other is printed as `O`.
"""),
code("""
COPY_ERASE = '''
iv:main {
  ^ = ivm:x(io0 io1)
  ivm:n32#79 = ivm:y(a ivm:eraser)
  io0 = ivm:ext:merge[root:io:print_char](a io1)
}
'''
p = V.Program(COPY_ERASE)
p.steps()
"""),
md("""
**Graft.** A graft stands for a whole net, named in its brackets. When a graft meets a
label-0 combinator, a function node or a value, the IVM puts a fresh copy of the named net
in its place, joined to the graft's partner by the net's free port. That expansion is the
interaction `graft`. A net is built only when something uses it: a graft met by a combinator
of another label is copied as a name (see Copy), and a graft met by an eraser or another
graft is erased (see Erase). Vine compiles each function to a named net and refers to it by
a graft, so a function's body costs nothing until it is called. A rule cannot show an
expansion, since its right side is the whole named net; section 3 steps programs in which
grafts expand and are copied.

**Extrinsic.** A value meets a function node's principal port, and the node calls the host
function. Functions come in two shapes. A *split* takes one value and gives two, one on each
auxiliary port. A *merge* takes two values and gives one: the value that arrived, and the
value waiting on the node's first auxiliary port; the result goes out on its second. If the
first auxiliary port does not yet hold a value, the node turns round to face it, keeping the
arrived value, and waits. In Hedera the turned node is written `ivm:ext:merge:swap`. The IVM
does not count the turn, and the step pictures in section 3 caption it "not counted".
Arithmetic, printing and branching are all extrinsic calls. Two function nodes that meet are
an error: the IVM raises the flag `invalid_interaction` and counts nothing.
"""),
code("""
V.rule("fn add (val 4 b) = val 3", "b = val 7")
"""),
md("""
The picture shows a call to `add`: the value 3 arrives, the node finds 4 waiting on its first
auxiliary port, and 7 goes out on `b`.
"""),

md("""
## 2. Hedera, the text of nets

A Hedera file is a list of named nets. Each net is a set of equations in braces, and an
equation joins two **trees**. A tree is either a name, which is a wire, or an agent with its
auxiliary ports in parentheses: `ivm:x(a b)` is an `x` whose auxiliary ports are `a` and `b`.
An agent written in an equation stands for its principal port, so an equation between two
agents is an active pair.

- `^` is the net's free port, by which the rest of the program reaches it. (A net may have
  several, written `^0`, `^1`; the nets here have one.)
- A name used twice is a wire; `io0` and `io1` below are wires.
- `#72` is a value's payload. Square brackets hold names: a function's, or a net's.
- A name's first part says where it comes from: `ivm:` for the IVM's own agents, `iv:` for
  nets the program defines, and `root:` and `vi:` for names from Vine's library and compiler.

This program prints two characters. The IO value, the program's handle on the outside world,
arrives on the left auxiliary port of the combinator joined to `^`, passes through two
`print_char` calls, and leaves on its right.
"""),
code(f'''
HI = """
{HI}
"""
V.net(HI)
'''),
md("""
Take the equation `io0 = ivm:ext:merge[root:io:print_char](ivm:n32#72 io1)`. It puts a
`print_char` node with its principal port on the wire `io0`, the number 72 on its first
auxiliary port and `io1` on its second. When the IO value arrives on `io0`, the node prints
`H` (72 is the code for `H`) and sends the IO value on along `io1`.
"""),

md("""
## 3. Running a program

A program starts as a single net, `iv:main`, with one free port. The machine makes a
combinator `x` whose auxiliary ports hold the IO value and an empty port named `result`, and
joins it to a graft of `iv:main`. (`ivm run` does this, and so does `V.Program`.) Then
`steps()` draws the net after each interaction, captioned with the kind the IVM counts it as.
"""),
code("""
p = V.Program(HI)
p.steps()
"""),
md("""
The output, and the counts as the IVM tallies them:
"""),
code("""
print(repr(p.output), dict(p.net.counts))
"""),
md("""
That is four interactions: the graft `iv:main` is expanded, its `x` annihilates the starting
`x`, and two extrinsic calls print `H` and `i`. The net is now finished: the IO value sits on
`result`, and nothing else is left.

**Arithmetic is extrinsic.** N32 numbers are values, and adding them is a single function
call. This net adds 12 and 30 with the function `vi:n32:add`; the sum, 42, is the code for
`*`, so the program prints `*`. Step 3 is the `print_char` node turning round to wait for its
character, the uncounted turn described under Extrinsic in section 1.
"""),
code(f'''
ADD = """
{ADD}
"""
p = V.Program(ADD)
p.steps()
'''),
md("""
**Named nets and sharing.** Here `iv:letter` is a separate net, and `iv:main` uses its
output twice by passing it through a `y`. The `y` meets the graft first, so it copies the graft
as a name and does not expand it. Each copy expands only when something uses it. The counts
show this: 3 grafts (`iv:main` and the two copies), 1 copy, and the letter printed twice.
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
**Branching.** There is no `if` agent. Instead, a *branch value* holds the names of nets, and
the function `ivm:branch` takes that value and a number: 0 picks the first name, 1 the second
(a number with no name to pick is an error). The function's result is a graft of the chosen
net, which then expands. Here 1 picks `iv:yes`, which prints `Y`; change `#1` to `#0` to print
`N`. The net that is not chosen is never built.
"""),
code(f'''
BRANCH = """
{BRANCH}
"""
p = V.Program(BRANCH)
p.steps()
'''),
md("""
**A larger program, through a window.** This one, from the tests of `inets`, exercises the
N32 arithmetic, bitwise and comparison functions and a branch, and prints
`ABCDEFGHJK101011Z`. Expanded, it is some eighty agents: too many to read in one picture.
`steps(window=1)` draws, at each step, only the agents within one wire of the action: the pair
that fires next, and what the last interaction made when that is small (shaded). `⋯` marks a
wire that leads out of the window.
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

Vine does not write `ivm:` nets directly. It first writes nets in a richer interaction
system of its own, whose agents keep the meaning of the source: `vi:fn` for a function,
`vi:ref` for a reference, `vi:tuple`, `vi:bool:if` for a conditional, and more. A later stage,
the backend, **lowers** them to the IVM's five agents. Both stages write Hedera; only the
vocabulary changes. (The lowering rules are in `vine/src/backend.rs`, run by
`ivy/src/translate.rs`.)

Here is a tiny Vine program with a conditional:
"""),
md(f"""
```rust
{SMALL_VI.strip()}
```

Vine compiled it twice, at commit `cf0c325`, with its optimisations off (`--no-opt`) so that
the nets stay close to the source. `vine build --no-opt --target none` stops before lowering
and gives `vi:` nets; `vine build --no-opt` lowers them to `ivm:` nets. Both outputs sit beside
this notebook. Here is the net for `main`, before and after lowering:
"""),
code('''
VI = open("small-vi.iv").read()       # vine build small.vi --no-opt --target none
IVM = open("small-ivm.iv").read()     # vine build small.vi --no-opt
L.side_by_side(V.system_net(VI, ":small::main"), V.net(IVM, ":small::main"))
'''),
md("""
The shape is the same; the vocabulary shrinks. Functions, references, tuples and Vine's
interfaces all become the combinator `x`; one with three parts becomes a chain of two `x`s,
one with a single part is elided to a plain wire, and one with none becomes the eraser.
Duplication becomes `y`, and erasure becomes the eraser. Numbers stay values, and booleans
become N32 numbers, 0 and 1. A call to a Vine function of the host (`vi:ext`) becomes a merge
or a split node that keeps its `vi:` name, such as `ivm:ext:merge[vi:n32:lt]`.

The conditional changes most. In Vine's system, `vi:bool:if[#2, #3]` is one agent that names
its two branches. In the IVM it becomes the extrinsic `ivm:branch`: given the boolean and a
table of the two branch nets, it returns a graft of the chosen one, which then expands. The
table is written false first, so the names swap places: `ivm:branch[#3, #2]`. Only the
branch chosen is ever built.

Running the lowered program prints `Y`. Vine's own runtime (`vine run small.vi --no-opt`)
reports 66 interactions: 18 grafts, 27 annihilations, 16 erasures, 2 copies and 3 extrinsic
calls, with no commutations. This notebook's machine gives the same counts and a total of 67;
the extra one is a merge node's turn, which the IVM does not count:
"""),
code("""
p = V.Program(IVM)
p.reduce()
print(repr(p.output))
"""),
md("""
## 5. What an interaction costs

The IVM counts an extrinsic call as one interaction. Once both numbers are values, adding
two N32 numbers is one interaction whether they are 12 and 30 or 1,000,000 and 2,345,678:
the **host**, the program running the IVM, does the adding. (If the second number is not
yet a value, the call first makes the uncounted merge turn of section 1.) Here those two
large numbers are added and the sum is thrown away:
"""),
code("""
ADD_BIG = '''
iv:main {
  ^ = ivm:x(io io)
  ivm:n32#1000000 = ivm:ext:merge[vi:n32:add](ivm:n32#2345678 ivm:eraser)
}
'''
p = V.Program(ADD_BIG)
p.reduce()
"""),
md("""
The count shows one `extrinsic` interaction for the sum. The graft, the annihilation and the
erasure are the program starting and the sum being dropped.

A net can also add without a host. Lafont's unary numbers are the simplest way (see
[*Interaction nets, live*](https://sigilante.github.io/inets/)): the number n is a chain of n
agents `S` ending in `0`, and an agent `Add` walks down the number on its principal port, one
`S` per step. Here is Lafont's table for adding, multiplying, copying and erasing unary
numbers:
"""),
code("""
UNARY = L.table('''
agent 0     +
agent S     + -
agent Add   - - +
agent Mult  - - +
agent Dupl  - + + duplicator
agent Erase -
rule Add (y z) >< 0
  => z = y
  count add
rule Add (y z) >< S (x)
  => x = Add (y t); z = S (t)
  count add
rule Mult (y z) >< 0
  => y = Erase; z = 0
  count mult
rule Mult (y z) >< S (x)
  => x = Mult (y1 w); w = Add (y2 z); y = Dupl (y1 y2)
  count mult
rule Dupl (a b) >< 0
  => a = 0; b = 0
  count dupl
rule Dupl (a b) >< S (x)
  => x = Dupl (p q); a = S (p); b = S (q)
  count dupl
rule Erase >< 0
  =>
  count erase
rule Erase >< S (x)
  => x = Erase
  count erase
''')

def unary(n):
    return "S (" * n + "0" + ")" * n

L.Net(UNARY, f"Add (m z) = {unary(2)}; m = {unary(3)}").steps()
"""),
md("""
2 + 3 takes three interactions: one for each `S` of 2, the number `Add` walks, and one for
its `0`. Copying costs the same way. The IVM copies an N32 value in one `copy` interaction,
whatever the number; `Dupl` copies a unary number one `S` at a time, so copying n costs
n + 1. Multiplication repeats additions and copies, so its cost grows roughly with the square
of n. The cell below computes the three unary columns; the IVM column is not computed here,
but taken from the count above and the rules of section 1:
"""),
code("""
def cost(text):
    n = L.Net(UNARY, text)
    n.net.reduce()
    return n.net.interactions

print(f"{'n':>4}  {'n + n':>7}  {'copy n':>7}  {'n x n':>7}   IVM: add, copy, mul")
for n in (1, 2, 5, 10, 20):
    print(f"{n:>4}  {cost(f'Add (b z) = {unary(n)}; b = {unary(n)}'):>7}"
          f"  {cost(f'Dupl (a b) = {unary(n)}'):>7}"
          f"  {cost(f'Mult (b z) = {unary(n)}; b = {unary(n)}'):>7}   1 each")
"""),
md("""
An interaction count measures the work done inside the net and leaves out the work done by
the host. The extrinsic call counts one because the host does its arithmetic. A comparison
of the IVM column with the unary columns would add the host's instructions to the first.
The two forms also differ in what they hold: a unary n is n agents, with no upper limit,
while an N32 is one value whose arithmetic wraps at 2³². Which form costs less in practice
may depend on the machine underneath, and this notebook does not measure that. In the nets
Vine produces (section 4), numbers stay values and arithmetic becomes extrinsic calls.

## Still to come

- **Larger nets.** A program compiled by Vine runs to hundreds of agents; drawing it whole
  needs folding, with named nets drawn as boxes.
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
