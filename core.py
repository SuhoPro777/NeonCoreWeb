import re, json, urllib.parse
from typing import Any, Callable, Dict, List, Optional, Tuple


class Router:
    def __init__(self):
        self._routes: List[Dict] = []

    def add(self, method: str, pattern: str, handler: Callable):
        self._routes.append({
            "method": method.upper(),
            "pattern": pattern,
            "regex": re.compile("^" + re.sub(r":(\w+)", r"(?P<\1>[^/]+)", pattern) + "$"),
            "handler": handler,
        })

    def match(self, method: str, path: str) -> Tuple[Optional[Callable], Dict]:
        for route in self._routes:
            if route["method"] == method.upper():
                m = route["regex"].match(path)
                if m:
                    return route["handler"], m.groupdict()
        return None, {}


class NeonCoreWeb:
    """Low-level web abstraction — the foundation of the NeonWeb framework."""

    def __init__(self):
        self.router = Router()
        self._middleware_stack: List[Callable] = []
        self._error_handler: Optional[Callable] = None
        self._static_paths: Dict[str, str] = {}

    def route(self, method: str, path: str, handler: Callable) -> 'NeonCoreWeb':
        self.router.add(method, path, handler)
        return self

    def use(self, fn: Callable) -> 'NeonCoreWeb':
        self._middleware_stack.append(fn)
        return self

    def on_error(self, handler: Callable) -> 'NeonCoreWeb':
        self._error_handler = handler
        return self

    def static(self, url_prefix: str, directory: str) -> 'NeonCoreWeb':
        self._static_paths[url_prefix] = directory
        return self

    def dispatch(self, method: str, path: str, body: bytes = b"", headers: Dict = None) -> Dict:
        """Core dispatch function - process a raw HTTP request."""
        headers = headers or {}
        ctx = {"method": method, "path": path, "headers": headers, "body": body, "params": {}, "query": {}}
        if "?" in path:
            path, qs = path.split("?", 1)
            ctx["query"] = dict(urllib.parse.parse_qsl(qs))

        for mw in self._middleware_stack:
            result = mw(ctx)
            if result is not None:
                ctx.update(result)

        handler, params = self.router.match(method, path)
        ctx["params"] = params

        if not handler:
            return self._response(404, {"error": "Not Found"})

        try:
            result = handler(ctx)
            if isinstance(result, dict):
                return self._response(200, result)
            return self._response(200, {"data": result})
        except Exception as e:
            if self._error_handler:
                return self._error_handler(e, ctx)
            return self._response(500, {"error": str(e)})

    def _response(self, status: int, body: Any) -> Dict:
        return {
            "status": status,
            "headers": {"Content-Type": "application/json", "X-Powered-By": "NeonCoreWeb"},
            "body": json.dumps(body),
            "ok": status < 400,
        }

    def parse_body(self, raw: bytes, content_type: str = "application/json") -> Any:
        if "json" in content_type:
            try:
                return json.loads(raw.decode())
            except Exception:
                return {}
        if "form" in content_type:
            return dict(urllib.parse.parse_qsl(raw.decode()))
        return raw

    def registered_routes(self) -> List[Dict]:
        return [{"method": r["method"], "pattern": r["pattern"]} for r in self.router._routes]
