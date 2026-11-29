"""notebooks/lafont1990/livenet.py, kept for notebooks that import it: it re-exports
inets.live and refuses an inets too old to have it. The source archive leaves out the
notebooks, so there these tests are skipped."""

import importlib
import importlib.util
import sys
from pathlib import Path

import pytest

import inets

HERE = Path(__file__).resolve().parent.parent / "notebooks" / "lafont1990"
if not (HERE / "livenet.py").exists():
    pytest.skip("notebooks/lafont1990 is not in this copy", allow_module_level=True)
from inets import live  # noqa: E402


def _load_shim():
    """The shim, imported afresh from its file."""
    spec = importlib.util.spec_from_file_location("livenet", HERE / "livenet.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["livenet"] = module
    spec.loader.exec_module(module)
    return sys.modules["livenet"]


def test_the_shim_is_inets_live():
    shim = _load_shim()
    assert shim is live
    shim.DRAW_UP_TO = 2                     # a setting made through the shim reaches inets.live
    try:
        assert "too many" in live.Net(live.table("agent A 1\nagent B 0"), "z = A (B)").picture()
    finally:
        shim.DRAW_UP_TO = 80


def test_the_version_gate(monkeypatch):
    monkeypatch.setattr(inets, "__version__", "0.1.5")
    with pytest.raises(ImportError, match="restart the kernel"):
        _load_shim()
