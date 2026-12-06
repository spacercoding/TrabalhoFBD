from empresaconstrucao.apresentacao import api as apresentacao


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
        categoria="Alimentos",
    )

    assert resposta == []
    assert chamadas == [(fake_connection, "Alimentos")]
