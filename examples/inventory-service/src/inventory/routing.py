from typing import Callable, Dict, Tuple

Handler = Callable[..., object]


class Router:
    """Minimal decorator-based router; stands in for a web framework."""

    def __init__(self) -> None:
        self.routes: Dict[Tuple[str, str], Handler] = {}

    def _register(self, method: str, path: str) -> Callable[[Handler], Handler]:
        def decorator(func: Handler) -> Handler:
            self.routes[(method, path)] = func
            return func

        return decorator

    def get(self, path: str) -> Callable[[Handler], Handler]:
        return self._register("GET", path)

    def post(self, path: str) -> Callable[[Handler], Handler]:
        return self._register("POST", path)

    def dispatch(self, method: str, path: str, **kwargs: object) -> object:
        return self.routes[(method, path)](**kwargs)
