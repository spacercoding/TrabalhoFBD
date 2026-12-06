import pytest
from psycopg.conninfo import conninfo_to_dict, make_conninfo
from pydantic import ValidationError

from empresaconstrucao.banco import BancoDestinoJaExisteError, criar_banco


class FakeResult:
    def __init__(self, row) -> None:
        self.row = row

    def fetchone(self):
        return self.row


class FakeAdminConnection:
    def __init__(self, existe: bool) -> None:
        self.existe = existe
        self.execucoes: list[tuple[object, tuple[object, ...]]] = []

    def __enter__(self):
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def execute(
        self,
        query: object,
        parametros: tuple[object, ...] = (),
    ) -> FakeResult:
        self.execucoes.append((query, parametros))
        if isinstance(query, str):
            return FakeResult((1,) if self.existe else None)
        return FakeResult(None)


def test_garante_criacao_do_banco_com_identificador_escapado(monkeypatch) -> None:
    conn = FakeAdminConnection(existe=False)

    def fake_connect(conninfo: str, *, autocommit: bool):
        assert conninfo_to_dict(conninfo)["dbname"] == "postgres"
        assert autocommit is True
        return conn

    monkeypatch.setattr("empresaconstrucao.banco.psycopg.connect", fake_connect)
    conninfo = make_conninfo(host="localhost", dbname="meu-banco", user="admin")

    criar_banco(conninfo)

    criacao, _ = conn.execucoes[1]
    assert criacao.as_string(None) == 'CREATE DATABASE "meu-banco"'


def test_falha_se_banco_destino_ja_existe(monkeypatch) -> None:
    conn = FakeAdminConnection(existe=True)
    monkeypatch.setattr(
        "empresaconstrucao.banco.psycopg.connect",
        lambda *args, **kwargs: conn,
    )
    conninfo = make_conninfo(host="localhost", dbname="mydatabase", user="admin")

    with pytest.raises(BancoDestinoJaExisteError, match="já existe"):
        criar_banco(conninfo)
    assert len(conn.execucoes) == 1


def test_nao_permite_banco_de_sistema_como_destino() -> None:
    conninfo = make_conninfo(host="localhost", dbname="postgres", user="admin")

    with pytest.raises(ValidationError):
        criar_banco(conninfo)
