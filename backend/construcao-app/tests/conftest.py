from contextlib import nullcontext
from typing import Self

import pytest


class FakeCursor:
    def __init__(self) -> None:
        self.sql: object = ""
        self.parametros: tuple[object, ...] = ()
        self.execucoes: list[tuple[object, tuple[object, ...]]] = []
        self.rowcount = 1
        self.linhas: list[dict[str, object]] = [{"codigo": 12}]

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def execute(
        self,
        sql: object,
        parametros: tuple[object, ...] = (),
    ) -> None:
        self.sql = sql
        self.parametros = parametros
        self.execucoes.append((sql, parametros))

    def fetchall(self) -> list[dict[str, object]]:
        return self.linhas


class FakeConnection:
    def __init__(self) -> None:
        self.cursor_instance = FakeCursor()

    def cursor(self, *, row_factory: object) -> FakeCursor:
        return self.cursor_instance

    def transaction(self):
        return nullcontext()


@pytest.fixture
def fake_connection() -> FakeConnection:
    return FakeConnection()
