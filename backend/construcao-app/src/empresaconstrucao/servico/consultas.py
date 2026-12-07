from psycopg import Connection

from empresaconstrucao.repositorio import consulta as repositorio


def estoque_valorizado_por_categoria(
    conn: Connection,
    pagina: int = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return repositorio.executar_consulta(conn, "estoque_valorizado_por_categoria")
    return repositorio.executar_consulta(
        conn, "estoque_valorizado_por_categoria", (), pagina
    )


def historico_movimentacoes(
    conn: Connection,
    codigo: int,
    pagina: int = 1,
) -> list[dict[str, object]]:
    parametros = (codigo,)
    if pagina == 1:
        return repositorio.executar_consulta(
            conn,
            "historico_movimentacoes",
            parametros,
        )
    return repositorio.executar_consulta(
        conn,
        "historico_movimentacoes",
        parametros,
        pagina,
    )


def estoque_abaixo_minimo(
    conn: Connection,
    pagina: int = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return repositorio.executar_consulta(conn, "estoque_abaixo_minimo")
    return repositorio.executar_consulta(
        conn, "estoque_abaixo_minimo", (), pagina
    )


def fornecedores_por_categoria(
    conn: Connection,
    categoria: str,
    pagina: int = 1,
) -> list[dict[str, object]]:
    parametros = (categoria,)
    if pagina == 1:
        return repositorio.executar_consulta(
            conn,
            "fornecedores_por_categoria",
            parametros,
        )
    return repositorio.executar_consulta(
        conn,
        "fornecedores_por_categoria",
        parametros,
        pagina,
    )


def total_entregas_por_fornecedor(
    conn: Connection,
    pagina: int = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return repositorio.executar_consulta(conn, "total_entregas_por_fornecedor")
    return repositorio.executar_consulta(
        conn, "total_entregas_por_fornecedor", (), pagina
    )

def produtos_acima_preco_medio(
    conn: Connection,
    pagina: int = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return repositorio.executar_consulta(conn, "produtos_acima_preco_medio")
    return repositorio.executar_consulta(
        conn, "produtos_acima_preco_medio", (), pagina
    )

def perdas_de_materiais(
    conn: Connection,
    pagina: int = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return repositorio.executar_consulta(conn, "perdas_de_materiais")
    return repositorio.executar_consulta(
        conn, "perdas_de_materiais", (), pagina
    )


def movimentacoes_de_materiais_por_funcionario_sabado(
    conn: Connection,
    pagina: int = 1,
) -> list[dict[str, object]]:
    parametros = ("%Sábado%",)
    if pagina == 1:
        return repositorio.executar_consulta(
            conn,
            "movimentacoes_de_materiais_por_funcionario_sabado",
            parametros,
        )
    return repositorio.executar_consulta(
        conn, "movimentacoes_de_materiais_por_funcionario_sabado",
        parametros,
        pagina,
    )

def painel_geral_estoque(
    conn: Connection,
    pagina: int = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return repositorio.executar_consulta(conn, "painel_geral_estoque")
    return repositorio.executar_consulta(
        conn, "painel_geral_estoque", (), pagina
    )

def auditoria_movimentacoes(
    conn: Connection,
    pagina: int = 1,
) -> list[dict[str, object]]:
    if pagina == 1:
        return repositorio.executar_consulta(conn, "auditoria_movimentacoes")
    return repositorio.executar_consulta(
        conn, "auditoria_movimentacoes", (), pagina
    )


def verificar_saude(conn: Connection) -> None:
    repositorio.verificar_conexao(conn)
