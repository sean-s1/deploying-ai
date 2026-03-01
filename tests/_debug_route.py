import pathlib, importlib.util, types
BASE = pathlib.Path(__file__).resolve().parents[1] / "05_src" / "assignment_chat"

def load_mod(p):
    spec = importlib.util.spec_from_file_location(p.stem, str(p))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

utils = load_mod(BASE / "utils.py")
semantic = load_mod(BASE / "services" / "semantic_service.py")
tool = load_mod(BASE / "services" / "tool_service.py")
api = load_mod(BASE / "services" / "api_service.py")

src = (BASE / "app.py").read_text(encoding="utf-8")
src = src.replace("from . import utils", "# injected utils")
src = src.replace("from .services import api_service, semantic_service, tool_service", "# injected services")

app_mod = types.ModuleType("ac_app")
g = app_mod.__dict__
g["utils"] = utils
g["api_service"] = api
g["semantic_service"] = semantic
g["tool_service"] = tool
exec(compile(src, str(BASE / "app.py"), 'exec'), g)

print('route_message exists:', callable(g.get('route_message')))
res = g['route_message']('api: alice', [])
print('route_message returned:', repr(res))
