from decimal import Decimal

import pytest

from empresaconstrucao.admin import (
    NomeAmbiguoError,
    editar_tabela,
    exibir_tabela,
    preparar_remocao,
    remover_tabela,
)
from empresaconstrucao.repositorio.consulta import (
    carregar_consulta,
    executar_consulta,
)
from empresaconstrucao.sql import carregar_script_banco


def test_arquivos_sql_das_dez_consultas_estao_disponiveis() -> None:
    nomes = (
        "estoque_valorizado_por_categoria",
        "historico_movimentacoes",
        "estoque_abaixo_minimo",
        "fornecedores_por_categoria",
        "total_entregas_por_fornecedor",
        "produtos_acima_preco_medio",
        "perdas_de_materiais",
        "movimentacoes_de_materiais_por_funcionario_sabado",
        "painel_geral_estoque",
        "auditoria_movimentacoes",
    )

    for nome in nomes:
        assert carregar_consulta(nome).lstrip().startswith("SELECT")


def test_repositorio_executa_sql_com_parametros_vinculados(fake_connection) -> None:
    resultado = executar_consulta(
        fake_connection,  # type: ignore[arg-type]
        "historico_movimentacoes",
        (17,),
    )

    assert "WHERE p.codigo = %s" in fake_connection.cursor_instance.sql
    assert fake_connection.cursor_instance.parametros == (17, 5, 0)
    assert resultado == [{"codigo": 12}]


def test_scripts_de_esquema_e_dados_estao_disponiveis() -> None:
    esquema = carregar_script_banco("esquema")
    dados = carregar_script_banco("dados")

    assert "CREATE TABLE categoria" in esquema
    assert "DROP TABLE IF EXISTS" in esquema
    assert "INSERT INTO categoria" in dados
    assert "FROM vw_auditoria_movimentacoes" not in dados


def test_exibir_usa_identificadores_da_whitelist(fake_connection) -> None:
    exibir_tabela(fake_connection, "telefone_fornecedor")  # type: ignore[arg-type]

    consulta = fake_connection.cursor_instance.sql
    assert consulta.as_string(None) == (
        'SELECT * FROM "telefone_fornecedor" ORDER BY "cnpj_fornecedor", '
        '"numero" LIMIT %s OFFSET %s'
    )
    assert fake_connection.cursor_instance.parametros == (5, 0)


def test_editar_usa_identificadores_e_valores_parametrizados(fake_connection) -> None:
    tabela = editar_tabela(
        fake_connection,  # type: ignore[arg-type]
        "produto",
        "12",
        "preco",
        "29.90",
    )

    atualizacao, parametros = fake_connection.cursor_instance.execucoes[0]
    assert atualizacao.as_string(None) == (
        'UPDATE "produto" SET "preco" = %s WHERE "codigo" = %s'
    )
    assert parametros == (Decimal("29.90"), 12)
    assert tabela == [{"codigo": 12}]


def test_editar_trata_texto_como_valor_nao_como_sql(fake_connection) -> None:
    texto = "Produto'; DROP TABLE produto; --"

    editar_tabela(  # type: ignore[arg-type]
        fake_connection,
        "produto",
        "12",
        "nome",
        texto,
    )

    atualizacao, parametros = fake_connection.cursor_instance.execucoes[0]
    assert "%s" in atualizacao.as_string(None)
    assert texto not in atualizacao.as_string(None)
    assert parametros == (texto, 12)


def test_remover_por_chave_composta_e_retornar_tabela_atualizada(
    fake_connection,
) -> None:
    fake_connection.cursor_instance.linhas = []
    remocao = preparar_remocao(
        "telefone_fornecedor",
        ["12345678901234", "85999990000"],
        None,
    )

    tabela = remover_tabela(fake_connection, remocao)  # type: ignore[arg-type]

    consulta, parametros = fake_connection.cursor_instance.execucoes[0]
    assert consulta.as_string(None) == (
        'DELETE FROM "telefone_fornecedor" WHERE "cnpj_fornecedor" = %s '
        'AND "numero" = %s'
    )
    assert parametros == ("12345678901234", "85999990000")
    assert tabela == []


def test_remover_por_nome_apaga_apenas_o_registro_inequivoco(
    fake_connection,
    monkeypatch,
) -> None:
    cursor = fake_connection.cursor_instance
    resultados = iter([[{"codigo": 12}], []])
    monkeypatch.setattr(cursor, "fetchall", lambda: next(resultados))
    remocao = preparar_remocao("produto", None, "Arroz")

    tabela = remover_tabela(fake_connection, remocao)  # type: ignore[arg-type]

    busca, parametros_busca = cursor.execucoes[0]
    exclusao, parametros_exclusao = cursor.execucoes[1]
    assert busca.as_string(None) == (
        'SELECT "codigo" FROM "produto" WHERE "nome" = %s FOR UPDATE'
    )
    assert parametros_busca == ("Arroz",)
    assert exclusao.as_string(None) == ('DELETE FROM "produto" WHERE "codigo" = %s')
    assert parametros_exclusao == (12,)
    assert tabela == []


def test_nome_duplicado_nao_remove_registros(
    fake_connection,
) -> None:
    cursor = fake_connection.cursor_instance
    cursor.linhas = [{"codigo": 12}, {"codigo": 13}]
    remocao = preparar_remocao("produto", None, "Arroz")

    with pytest.raises(NomeAmbiguoError, match="use --id"):
        remover_tabela(fake_connection, remocao)  # type: ignore[arg-type]

    assert len(cursor.execucoes) == 1
