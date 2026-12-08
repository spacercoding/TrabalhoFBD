from empresaconstrucao.apresentacao import api as apresentacao


def test_openapi_exibe_rotas_com_nomes_de_materiais_de_construcao() -> None:
    rotas = apresentacao.app.openapi()["paths"]

    assert "/consultas/custo-de-materiais-por-categoria" in rotas
    assert "/consultas/materiais-para-reposicao" in rotas
    assert "/consultas/materiais-acima-da-media-de-custo" in rotas
    assert "/consultas/painel-de-abastecimento-de-materiais" in rotas
    assert "/consultas/auditoria-de-movimentacoes-de-materiais" in rotas
    assert "/consultas/estoque-abaixo-minimo" not in rotas


def test_historico_delega_validacao_e_execucao_ao_servico(
    fake_connection,
    monkeypatch,
) -> None:
    chamadas = []
    monkeypatch.setattr(
        apresentacao.servico,
        "historico_movimentacoes",
        lambda conn, codigo: chamadas.append((conn, codigo)) or [],
    )

    resposta = apresentacao.historico_movimentacoes(
        fake_connection,  # type: ignore[arg-type]
        codigo=17,
    )

    assert resposta == []
    assert chamadas == [(fake_connection, 17)]


def test_fornecedores_delega_categoria_ao_servico(
    fake_connection,
    monkeypatch,
) -> None:
    chamadas = []
    monkeypatch.setattr(
        apresentacao.servico,
        "fornecedores_por_categoria",
        lambda conn, categoria: chamadas.append((conn, categoria)) or [],
    )

    resposta = apresentacao.fornecedores_por_categoria(
        fake_connection,  # type: ignore[arg-type]
        categoria="Materiais Hidráulicos",
    )

    assert resposta == []
    assert chamadas == [(fake_connection, "Materiais Hidráulicos")]
