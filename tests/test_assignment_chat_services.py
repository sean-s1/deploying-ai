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


def _project_root() -> Path:
	return Path(__file__).resolve().parents[1]


def test_semantic_search_basic():
	root = _project_root()
	svc_path = root / "05_src" / "assignment_chat" / "services" / "semantic_service.py"
	if not svc_path.exists():
		pytest.skip("semantic_service not found in repo; skipping")
	svc = _load_module_from_path(svc_path, "assignment_chat.services.semantic_service")
	assert hasattr(svc, "semantic_search"), "semantic_search() missing"
	results = svc.semantic_search("career planning", top_k=2)
	assert isinstance(results, list)
	assert all(len(r) == 3 for r in results)


def test_utils_contains_forbidden_topic():
	root = _project_root()
	utils_path = root / "05_src" / "assignment_chat" / "utils.py"
	if not utils_path.exists():
		pytest.skip("utils.py not found; skipping")
	utils = _load_module_from_path(utils_path, "assignment_chat.utils")
	assert hasattr(utils, "contains_forbidden_topic")
	# call function and ensure it returns a boolean or list of matches
	res = utils.contains_forbidden_topic("This text mentions politics and war")
	assert isinstance(res, (bool, list))


def test_tool_service_get_current_time():
	root = _project_root()
	tool_path = root / "05_src" / "assignment_chat" / "services" / "tool_service.py"
	if not tool_path.exists():
		pytest.skip("tool_service not found; skipping")
	tool = _load_module_from_path(tool_path, "assignment_chat.services.tool_service")
	assert hasattr(tool, "get_current_time")
	t = tool.get_current_time()
	# accept either a human-readable string or a dict with a time_utc key
	assert isinstance(t, (str, dict))
	if isinstance(t, dict):
		assert "time_utc" in t
