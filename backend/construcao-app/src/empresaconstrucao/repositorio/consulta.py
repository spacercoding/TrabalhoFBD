from functools import lru_cache
from importlib.resources import files

from psycopg import Connection
from psycopg.rows import dict_row


@lru_cache(maxsize=10)
def carregar_consulta(nome: str) -> str:
    return (
        files("empresaconstrucao.repositorio.consultas")
        .joinpath(f"{nome}.sql")
        .read_text(encoding="utf-8")
    )


def executar_consulta(
    conn: Connection,
    nome: str,
    parametros: tuple[object, ...] = (),
    pagina: int = 1,
) -> list[dict[str, object]]:
    pagina = max(pagina, 1)
    limite = 5
    offset = (pagina - 1) * limite
    sql_consulta = carregar_consulta(nome).strip().rstrip(";")
    sql_paginado = (
        f"SELECT * FROM ({sql_consulta}) AS resultado "
        "LIMIT %s OFFSET %s"
    )
    with conn.cursor(row_factory=dict_row) as cursor:
        cursor.execute(sql_paginado, parametros + (limite, offset))
        return cursor.fetchall()


def verificar_conexao(conn: Connection) -> None:
    conn.execute("SELECT 1").fetchone()
