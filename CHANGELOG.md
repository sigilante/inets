# Changes

## 0.1.6

Added:

- `inets.live`, for notebooks: what was `notebooks/lafont1990/livenet.py` is now part of
  the package, so a notebook needs only `pip install inets` and `from inets import live as L`,
  wherever it is opened. It holds `table`, `Net` (a net built from equations, shown as a
  picture; `steps`, `reduce`, `picture`, `same`), `rule` and `side_by_side`, and the
  switches `retro` and `arrows`. It imports nothing from Jupyter or IPython. Its tests now
  run in the source archive too.

Changed:

- `notebooks/lafont1990/livenet.py`, kept for notebooks that import it, needs inets 0.1.6
  and gives `inets.live` itself, so its settings (`DRAW_UP_TO`, `VIZ`) still take effect.

inets-kernel 0.1.6 has no changes; its version is kept in step with inets, and it needs
inets 0.1.6.

## 0.1.5

Added, to `inets.draw` (for following a large net as it reduces):

- `draw.dot(..., label=f)`: `f(name, parameter)` gives the text drawn in an agent's ellipse,
  in Lafont's style, in place of the name and the parameter. The IVM's agents can be shown
  as `x`, `y`, `72`, `IO`, and so on.
- `draw.window(net, radius=2, around=)`: the agents within `radius` wires of `around`, by
  default of the active pairs. Numbers in `around` that are not agents are ignored; with
  nothing to centre on, the window is empty.
- `draw.dot(..., nodes=)` draws only the agents in `nodes`. A wire that leaves them ends in a
  stub marked `⋯`; a free port keeps its name, and two named free ports joined to each
  other are kept. `draw.dot(..., mark=)` shades the agents in `mark`. Numbers that are not
  agents are ignored in both; `top` is still checked.
- `notebooks/lafont1990/livenet.py`: `Net.steps(window=r)` draws each step as a window of
  radius `r` around the pair the order fires next and, when it is eight agents or fewer,
  what the last interaction made (a graft's expansion is shown only where it meets the next
  pair); what each step made is shaded where it is drawn. When nothing is left to fire, the
  frame is the whole net. `Net.picture(nodes, mark)` draws part of a net, and `Net.label`
  chooses agents' text. `Net.step()` returns "not counted", where it returned "?", for an
  interaction no counter counts. `livenet.py` now needs inets 0.1.5, and says how to
  upgrade.

inets-kernel 0.1.5 has no changes; its version is kept in step with inets, and it needs
inets 0.1.5.

## 0.1.4

Added:

- `inets.text`: nets written as equations between ports, as on the right-hand side of a
  rule. `text.read(system, text)` builds a net and returns it with its named free ports;
  `text.write(net, free)` writes one back; `text.same(...)` says whether two nets are the
  same up to the numbering of their nodes, in time quadratic in the largest closed piece.
  `y = x`, with each name used nowhere else, is two free ports joined to each other. Errors
  are `inets.NetTextError`. Reading and writing use loops, not recursion, so long chains and
  rings are fine. What `write` gives reads back as the same net when free ports' names are
  names that are not agents' names and parameters are whole numbers or names.
- `inets.text` and `inets.draw` are in `inets.__all__`, so `from inets import *` now binds
  `text` and `draw`.
- `inets.draw`: pictures of nets in the style of Lafont's figures (ellipses, an arrowhead on
  each principal port, italic free ports, `_`-names as bare ends). With signs, outputs sit
  on top and inputs below, and a wire that closes a cycle does not shape the layout.
  `draw.dot(net, names, top=, style=, arrows=)` gives Graphviz text, with `style="ports"`
  for `Net.dot`'s drawing; `draw.svg` runs Graphviz's `dot`; `draw.roughen` gives an SVG
  the look of a photocopied 1990 figure.
- The kernel's commands `%style lafont|ports`, `%arrows on|off` and `%retro on|off`.
- `notebooks/lafont1990/`: *Interaction nets, live*, a notebook companion to Lafont's
  *Interaction Nets* (1990), for JupyterLite, with its helper `livenet.py` (nets written as
  equations, drawn as in Lafont's figures, reduced step by step, compared up to numbering). `livenet.py` imports
  `inets.text` and `inets.draw`, so it needs inets 0.1.4. The notebook is published as a
  JupyterLite page at https://sigilante.github.io/inets/.

Changed, for users of the kernel (inets-kernel 0.1.4, which needs inets 0.1.4):

- Net cells are drawn in Lafont's style by default; `%style ports` brings back the boxes
  with port numbers.
- Net cells are read by `inets.text`. A cell may now join two free ports (`a = b`), which
  was refused before. `Session.build` raises `inets.NetTextError` for text that is not a
  net, where it raised `CellError`; a cell still shows either as an error.
- Reading a net wires each nested agent to its parent before reading the agent's own ports,
  so `Net.link` is filled in a different order, and `Net.dot` (`%style ports`) may list the
  same net's edges in a different order and Graphviz lay it out a little differently.

Fixed:

- A test of `unfold` on a deep term compared 5,000-deep tuples with `==`, which
  recurses past Python 3.10's limit; it compares their prefix forms. The 0.1.3 source
  archive's tests show that one failure on Python 3.10; the code is not affected.

## 0.1.3

Changes to the interface, made before 1.0:

- A table can declare that an agent is a duplicator: `agent dup - + + duplicator`.
  `Agent.duplicator` and `System.duplicators` say so, and `System.check` reports a
  duplicator whose signs are not `- + +`. The bundled `ski` and `lazy` tables declare
  `dup`.
- `Net.sweep` and `Net.reduce_by_need` collapse the table's duplicators unless told
  otherwise: `collapse=None`, the default, means the declared ones, and `()` none. Before,
  the default collapsed nothing; a caller that reduced the `ski` table by need without
  `collapse=("dup",)` now gets fewer copies, and the same contractions and answers. A table of your own
  is collapsed only if it declares its duplicators: one that does not now collapses
  nothing unless given `collapse=` by name.
- The options of `Net.reduce_by_need` after the port are keyword-only.
- `inets.ski.run` takes `table` (`"ski"`, `"lazy"` or a `System`) and `schedule`
  (`"need"` or `"rounds"`) separately, and `net_class`, the class of net to build. A
  table with an `nf` agent carries its own demand and is reduced in rounds.
  `schedule="lazy"` still works, with a `DeprecationWarning`.
- The ends of a link in a rule's body are the classes `Ext`, `New` and `Pair`, not tagged
  tuples. They, `Side`, `Rewrite`, `Expand`, `Call`, `Compare`, `Test`, `Peek` and
  `Otherwise` are exported from `inets`.
- `inets-kernel` 0.1.3 needs `inets` 0.1.3.

Fixes:

- Reduction by need kept a list entry for every interaction it made, so its memory grew
  with the length of a run even when the net stayed small. The list is now pruned. No
  count changes. On vine-aviary's SKIjack t1 check, the process's peak memory is lower
  (625 and 715 MB against 769 and 931 MB; that check runs the reference reducer and three
  runs by need) and the time of t1 by need as applications about the same (55 and 56 s
  against 57 and 50 s), in runs alternated with 0.1.2 on one loaded machine.
- `Net.sweep` and `Net.reduce_by_need` raise `Error` for a port that is wired to nothing;
  they raised `KeyError`.
- `inets.ivm`: printing a number that is no character (above `0x10FFFF`, or a surrogate,
  `0xD800` to `0xDFFF`) fails as an extrinsic function given a wrong argument does (the
  `ext_generic` flag); it raised an exception and lost the output. What the IVM itself
  does there has not been checked.
- `inets.ski.unfold` no longer reaches Python's recursion limit on deep terms, and a
  definition that refers to itself raises `TermError` (it raised `RecursionError`).
- The source archive holds the IVM test programs and their recorded results, so its
  tests run, and the change list.

## 0.1.2

- `Net.sweep` and `Net.reduce_by_need` take a new argument, `collapse`: the names of
  agents that are duplicators. In a sweep, a duplicator that has lost one of its copies
  is removed, and its input is joined to the other copy. `inets.ski.run` collapses `dup`
  in runs by need. Copy counts fall; contraction counts and answers do not change.
- `inets.ski.encode` now builds the arguments of an atom as applications unless `direct`
  is given, as its docstring says; it built them as a stuck application even without
  `direct`. Answers and contraction counts do not change. Other counts change for terms
  that apply an atom: one more `collect` for each such application and, with the `lazy`
  table, more `demand` and `arrive`. Counts recorded under 0.1.1 for such terms differ.

## 0.1.1

- `inets`: reduction by need no longer runs without end on a net built against its table's
  signs (an input joined to an input) or on a value that waits on itself. It raises
  `Stuck`. Before, the cap on interactions did not stop either case.
- `inets-kernel`: an equation with a side missing (`con (a b) =`) is reported in words; it
  raised a Python exception before.
- Counts are worded in the singular where there is one (`1 interaction`).
- The kernel's `%help` said a trace draws the net before each round; it draws it after.
- The README has an Install section for both packages, and its links work on PyPI. The
  kernel's README says what it left out: the table it starts with, separators and
  comments in a net, and that a Jupyter front end is installed separately.
- The notebooks are regenerated, with corrections to their wording.

## 0.1.0

First release: tables of rules, a checker, a net machine with three schedules, Ivy text,
four bundled systems, a command line, a Jupyter kernel and three notebooks.
