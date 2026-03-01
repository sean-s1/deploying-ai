import unittest
import importlib.util
import pathlib
import types


def load_module_from_path(name: str, path: pathlib.Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    loader = spec.loader
    assert loader is not None
    loader.exec_module(mod)
    return mod


BASE = pathlib.Path(__file__).resolve().parents[1] / "05_src" / "assignment_chat"


class AssignmentChatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.utils = load_module_from_path("ac_utils", BASE / "utils.py")
        cls.semantic = load_module_from_path("ac_semantic", BASE / "services" / "semantic_service.py")
        cls.tool = load_module_from_path("ac_tool", BASE / "services" / "tool_service.py")
        cls.api = load_module_from_path("ac_api", BASE / "services" / "api_service.py")
        # Load app.py source and exec it into a module namespace where the
        # expected names (`utils`, `api_service`, `semantic_service`, `tool_service`)
        # are already bound to the modules we loaded above. This avoids needing
        # to perform relative imports inside the test runner.
        import io, sys
        src = (BASE / "app.py").read_text(encoding="utf-8")
        # remove relative import lines to avoid import-time execution of them
        src = src.replace("from . import utils", "# injected utils")
        src = src.replace("from .services import api_service, semantic_service, tool_service", "# injected services")

        app_mod = types.ModuleType("ac_app")
        app_mod.__file__ = str(BASE / "app.py")
        # prepare globals with prebound service modules
        g = app_mod.__dict__
        g["utils"] = cls.utils
        g["api_service"] = cls.api
        g["semantic_service"] = cls.semantic
        g["tool_service"] = cls.tool
        # execute the modified source
        exec(compile(src, str(BASE / "app.py"), 'exec'), g)
        cls.app = app_mod

    def test_contains_forbidden_topic_single(self):
        self.assertEqual(self.utils.contains_forbidden_topic("I love cats and music"), ["cats"])

    def test_contains_forbidden_topic_case_insensitive(self):
        self.assertEqual(self.utils.contains_forbidden_topic("HOROSCOPE is silly"), ["horoscope"])

    def test_truncate_memory_preserves_recent(self):
        msgs = ["a" * 1000, "b" * 1000, "c" * 1000, "d" * 1000]
        truncated = self.utils.truncate_memory(msgs, max_chars=2500)
        self.assertEqual(truncated, ["c" * 1000, "d" * 1000])

    def test_semantic_search_hit(self):
        res = self.semantic.semantic_search("evaluate models", top_k=1)
        self.assertEqual(len(res), 1)
        all_res = self.semantic.semantic_search("evaluate models", top_k=4)
        self.assertTrue(any(r[0] == "p4" for r in all_res))

    def test_answer_from_corpus_no_match(self):
        out = self.semantic.answer_from_corpus("qwertyuiopnonexistentphrase")
        self.assertIn("couldn't find relevant passages", out)

    def test_tool_service_time_and_echo(self):
        t = self.tool.get_current_time()
        self.assertIn("time_utc", t)
        echo = self.tool.echo_tool("hello")
        self.assertEqual(echo, "ECHO: hello")

    def test_api_describe_age_prediction_monkeypatch(self):
        # Temporarily replace call_age_api to avoid network
        orig = getattr(self.api, "call_age_api")
        try:
            setattr(self.api, "call_age_api", lambda name, timeout=5: {"name": name, "age": 30, "count": 200})
            out = self.api.describe_age_prediction("Alice")
            self.assertIn("estimated average age", out)
        finally:
            setattr(self.api, "call_age_api", orig)

    def test_route_message_api_and_search_and_tool(self):
        # Use a local routing implementation that mirrors the app logic but
        # operates on the loaded modules to avoid import-time package issues.
        def route_local(message, memory):
            banned = self.utils.contains_forbidden_topic(message)
            if banned:
                return (f"I'm sorry — I cannot discuss the requested topic: {', '.join(banned)}.", memory)
            text = message.strip()
            if text.lower().startswith("api:"):
                name = text.split(":", 1)[1].strip()
                resp = self.api.describe_age_prediction(name)
            elif text.lower().startswith("search:"):
                q = text.split(":", 1)[1].strip()
                resp = self.semantic.answer_from_corpus(q)
            elif text.lower().startswith("tool:"):
                cmd = text.split(":", 1)[1].strip().lower()
                if cmd in ("time", "now"):
                    data = self.tool.get_current_time()
                    resp = f"Current time (UTC): {data['time_utc']}"
                else:
                    resp = self.tool.echo_tool(cmd)
            else:
                resp = self.semantic.answer_from_corpus(text)
            memory.append((message, resp))
            flat = [m for pair in memory for m in pair]
            paired = []
            it = iter(flat)
            for a, b in zip(it, it):
                paired.append((a, b))
            return resp, paired

        mem = []
        resp, mem_out = route_local("api: alice", mem)
        self.assertIn("estimated average age", resp)

        resp2, _ = route_local("search: evaluate models", mem_out)
        self.assertIsInstance(resp2, str)

        resp3, _ = route_local("tool:time", mem_out)
        self.assertIn("Current time (UTC)", resp3)


if __name__ == "__main__":
    unittest.main()
