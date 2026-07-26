from typing import Any, Callable, NamedTuple, Union


class Ok(NamedTuple):
    value: Any

    def map(self, f: Callable) -> "Result":
        return Ok(f(self.value))

    def bind(self, f: Callable) -> "Result":
        return f(self.value)

    def is_ok(self) -> bool:
        return True


class Err(NamedTuple):
    error: Any

    def map(self, f: Callable) -> "Result":
        return self

    def bind(self, f: Callable) -> "Result":
        return self

    def is_ok(self) -> bool:
        return False


Result = Union[Ok, Err]
