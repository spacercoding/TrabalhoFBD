import pytest

from empresaconstrucao.servico import consultas


@pytest.mark.parametrize(
    ("metodo", "nome", "argumentos"),
    [
        ("produtos_proximos_vencimento", "produtos_proximos_vencimento", ()),
        ("historico_movimentacoes", "historico_movimentacoes", (17,)),
        ("estoque_abaixo_minimo", "estoque_abaixo_minimo", ()),
        ("fornecedores_por_categoria", "fornecedores_por_categoria", ("Alimentos",)),
        ("total_entregas_por_fornecedor", "total_entregas_por_fornecedor", ()),
        ("produtos_acima_preco_medio", "produtos_acima_preco_medio", ()),
        ("perdas_por_funcionario", "perdas_por_funcionario", ()),
        (
            "funcionarios_escalados_sabado",
            "funcionarios_escalados_sabado",
            (),
        ),
        ("painel_geral_estoque", "painel_geral_estoque", ()),
        ("auditoria_movimentacoes", "auditoria_movimentacoes", ()),
    ],
)
def test_servico_delega_consulta_ao_repositorio(
    metodo,
    nome,
    argumentos,
    monkeypatch,
) -> None:
    chamadas = []
    conexao = object()

    def executar(conn, consulta, parametros=()):
        chamadas.append((conn, consulta, parametros))
        return [{"codigo": 12}]

    monkeypatch.setattr(consultas.repositorio, "executar_consulta", executar)

    resultado = getattr(consultas, metodo)(conexao, *argumentos)

    parametros_esperados = (
        ("%Sábado%",) if nome == "funcionarios_escalados_sabado" else argumentos
    )
    assert resultado == [{"codigo": 12}]
    assert chamadas == [(conexao, nome, parametros_esperados)]
