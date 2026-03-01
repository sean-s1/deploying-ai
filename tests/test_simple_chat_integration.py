import importlib.util
import sys
from pathlib import Path

import pytest


def _load_module_from_path(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load spec for {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_age_api_integration():
    root = Path(__file__).resolve().parents[1]
    app_path = root / "05_src" / "simple_chat" / "app.py"
    if not app_path.exists():
        pytest.skip("simple_chat app not found; skipping")
    app = _load_module_from_path(app_path, "simple_chat.app")
    # call with trigger phrase
    out = app.simple_chat("What's the age of Alice?", [])
    assert isinstance(out, str)
    assert "age" in out.lower() or "estimated" in out.lower()


def test_semantic_integration():
    root = Path(__file__).resolve().parents[1]
    app_path = root / "05_src" / "simple_chat" / "app.py"
    if not app_path.exists():
        pytest.skip("simple_chat app not found; skipping")
    app = _load_module_from_path(app_path, "simple_chat.app")
    out = app.simple_chat("Can you search career planning for me?", [])
    assert isinstance(out, str)
    assert "career" in out.lower() or "relevant passages" in out.lower()
