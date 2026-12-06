from collections.abc import Generator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request
from psycopg import Connection
from psycopg_pool import ConnectionPool

from empresaconstrucao.config import carregar
from empresaconstrucao.servico import consultas as servico


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = carregar()
    pool = ConnectionPool(
        conninfo=config.conninfo,
        min_size=1,
        max_size=config.pool_max,
        open=False,
    )
    pool.open(wait=True)
    app.state.pool = pool
    try:
        yield
    finally:
        pool.close()


app = FastAPI(
    title="API de Estoque e Movimentações",
    description="Consultas do sistema de estoque conforme o esquema do Trabalho 2.",
    version="1.0.0",
    lifespan=lifespan,
)


def obter_conexao(request: Request) -> Generator[Connection, None, None]:
    with request.app.state.pool.connection() as conn:
        yield conn


@app.get("/health")
def health(conn: Annotated[Connection, Depends(obter_conexao)]) -> dict[str, str]:
    servico.verificar_saude(conn)
    return {"status": "ok"}


@app.get("/consultas/produtos-proximos-vencimento")
def produtos_proximos_vencimento(
    conn: Annotated[Connection, Depends(obter_conexao)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.produtos_proximos_vencimento(conn)
    return servico.produtos_proximos_vencimento(conn, pagina)


@app.get("/consultas/historico-movimentacoes")
def historico_movimentacoes(
    conn: Annotated[Connection, Depends(obter_conexao)],
    codigo: Annotated[int, Query(gt=0)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.historico_movimentacoes(conn, codigo)
    return servico.historico_movimentacoes(conn, codigo, pagina)


@app.get("/consultas/estoque-abaixo-minimo")
def estoque_abaixo_minimo(
    conn: Annotated[Connection, Depends(obter_conexao)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.estoque_abaixo_minimo(conn)
    return servico.estoque_abaixo_minimo(conn, pagina)


@app.get("/consultas/fornecedores-por-categoria")
def fornecedores_por_categoria(
    conn: Annotated[Connection, Depends(obter_conexao)],
    categoria: Annotated[str, Query(min_length=1)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.fornecedores_por_categoria(conn, categoria)
    return servico.fornecedores_por_categoria(conn, categoria, pagina)


@app.get("/consultas/total-entregas-por-fornecedor")
def total_entregas_por_fornecedor(
    conn: Annotated[Connection, Depends(obter_conexao)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.total_entregas_por_fornecedor(conn)
    return servico.total_entregas_por_fornecedor(conn, pagina)


@app.get("/consultas/produtos-acima-preco-medio")
def produtos_acima_preco_medio(
    conn: Annotated[Connection, Depends(obter_conexao)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.produtos_acima_preco_medio(conn)
    return servico.produtos_acima_preco_medio(conn, pagina)


@app.get("/consultas/perdas-por-funcionario")
def perdas_por_funcionario(
    conn: Annotated[Connection, Depends(obter_conexao)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.perdas_por_funcionario(conn)
    return servico.perdas_por_funcionario(conn, pagina)


@app.get("/consultas/funcionarios-escalados-sabado")
def funcionarios_escalados_sabado(
    conn: Annotated[Connection, Depends(obter_conexao)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.funcionarios_escalados_sabado(conn)
    return servico.funcionarios_escalados_sabado(conn, pagina)


@app.get("/consultas/painel-geral-estoque")
def painel_geral_estoque(
    conn: Annotated[Connection, Depends(obter_conexao)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.painel_geral_estoque(conn)
    return servico.painel_geral_estoque(conn, pagina)


@app.get("/consultas/auditoria-movimentacoes")
def auditoria_movimentacoes(
    conn: Annotated[Connection, Depends(obter_conexao)],
    pagina: Annotated[int, Query(gt=0)] = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return servico.auditoria_movimentacoes(conn)
    return servico.auditoria_movimentacoes(conn, pagina)
