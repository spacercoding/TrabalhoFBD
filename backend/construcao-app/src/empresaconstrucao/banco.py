import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo
from psycopg_pool import ConnectionPool
from pydantic import BaseModel, Field, field_validator

from empresaconstrucao.sql import carregar_script_banco


class BancoDestino(BaseModel):
    nome: str = Field(min_length=1)

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, valor: str) -> str:
        if len(valor.encode("utf-8")) > 63:
            raise ValueError(
                "o nome do banco excede o limite de 63 bytes do PostgreSQL"
            )
        if valor.casefold() in {"postgres", "template0", "template1"}:
            raise ValueError("não é permitido usar um banco de sistema como destino")
        return valor


class BancoDestinoJaExisteError(Exception):
    pass


def criar_banco(conninfo: str) -> None:
    parametros = conninfo_to_dict(conninfo)
    nome_banco = BancoDestino.model_validate({"nome": parametros.pop("dbname")}).nome
    conninfo_admin = make_conninfo(**parametros, dbname="postgres")

    with psycopg.connect(conninfo_admin, autocommit=True) as conn:
        existe = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (nome_banco,),
        ).fetchone()
        if existe:
            raise BancoDestinoJaExisteError(
                f"O banco de dados '{nome_banco}' já existe; "
                "banco criar só cria bancos novos."
            )

        try:
            conn.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nome_banco))
            )
        except psycopg.errors.DuplicateDatabase as error:
            raise BancoDestinoJaExisteError(
                f"O banco de dados '{nome_banco}' já existe."
            ) from error


def _executar(pool: ConnectionPool, nome_script: str) -> None:
    with pool.connection() as conn, conn.transaction():
        conn.execute(carregar_script_banco(nome_script))


def criar(pool: ConnectionPool) -> None:
    """Cria o esquema, as views e as permissões no banco recém-criado."""
    _executar(pool, "esquema")
    print("Esquema, views e permissões criados com sucesso.")


def povoar(pool: ConnectionPool) -> None:
    """Insere os dados de exemplo; execute após banco criar."""
    _executar(pool, "dados")
    print("Dados de exemplo carregados com sucesso.")
