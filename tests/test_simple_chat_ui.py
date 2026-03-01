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


def test_simple_chat_demo_fallback():
    root = Path(__file__).resolve().parents[1]
    app_path = root / "05_src" / "simple_chat" / "app.py"
    if not app_path.exists():
        pytest.skip("simple_chat app not found; skipping")
    app = _load_module_from_path(app_path, "simple_chat.app")
    assert hasattr(app, "simple_chat")
    # Use empty history and a short message
    out = app.simple_chat("Hello test", [])
    assert isinstance(out, str)
    assert "Hello" in out or "demo" in out
