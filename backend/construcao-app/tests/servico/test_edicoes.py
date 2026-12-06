from decimal import Decimal

import pytest
from pydantic import ValidationError

from empresaconstrucao.admin import (
    CampoNaoEditavel,
    mensagem_validacao,
    preparar_adicao,
    preparar_edicao,
    validar_tabela_exibicao,
)


def test_valida_e_converte_preco() -> None:
    edicao = preparar_edicao("produto", "12", "preco", "19.95")

    assert edicao.identificador == 12
    assert edicao.valor == Decimal("19.95")


def test_valida_adicao_de_categoria() -> None:
    adicao = preparar_adicao("categoria", {"nome": "Bebidas"})

    assert adicao.tabela == "categoria"
    assert adicao.campos == ("nome_cat",)
    assert adicao.valores == ("Bebidas",)


def test_permite_limpar_gerente_com_null() -> None:
    edicao = preparar_edicao(
        "funcionario",
        "12345678901",
        "cpf_gerente",
        "NULL",
    )

    assert edicao.valor is None


def test_valor_invalido_informa_restricao_do_esquema() -> None:
    with pytest.raises(ValidationError) as erro:
        preparar_edicao("produto", "12", "estoque_minimo", "-1")

    mensagem = mensagem_validacao("produto", "estoque_minimo", erro.value)
    assert "produto_estoque_minimo_check" in mensagem


def test_rejeita_chave_primaria_e_cargo_invalido() -> None:
    with pytest.raises(CampoNaoEditavel):
        preparar_edicao("produto", "12", "codigo", "99")

    with pytest.raises(ValidationError):
        preparar_edicao("funcionario", "12345678901", "cargo", "Cargo inválido")


def test_validacao_da_tabela_de_exibicao() -> None:
    assert validar_tabela_exibicao("saida") == "saida"
    with pytest.raises(ValidationError):
        validar_tabela_exibicao("produto; DROP TABLE produto")
