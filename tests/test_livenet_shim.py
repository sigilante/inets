"""notebooks/lafont1990/livenet.py, kept for notebooks that import it: it re-exports
inets.live and refuses an inets too old to have it. The source archive leaves out the
notebooks, so there these tests are skipped."""

import importlib
import sys
from pathlib import Path

import pytest

import inets

HERE = Path(__file__).resolve().parent.parent / "notebooks" / "lafont1990"
if not (HERE / "livenet.py").exists():
    pytest.skip("notebooks/lafont1990 is not in this copy", allow_module_level=True)
sys.path.insert(0, str(HERE))
import livenet  # noqa: E402

from inets import live  # noqa: E402


def test_the_shim_is_inets_live():
    assert livenet.Net is live.Net and livenet.table is live.table and livenet.rule is live.rule


def test_the_version_gate(monkeypatch):
    monkeypatch.setattr(inets, "__version__", "0.1.5")
    with pytest.raises(ImportError, match="restart the kernel"):
        importlib.reload(livenet)
    monkeypatch.undo()
    importlib.reload(livenet)
