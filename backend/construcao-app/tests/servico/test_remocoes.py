import pytest
from pydantic import ValidationError

from empresaconstrucao.admin import (
    CampoNaoRemovivel,
    EntradaRemocaoInvalida,
    preparar_remocao,
)


def test_prepara_remocao_por_id() -> None:
    remocao = preparar_remocao("produto", ["12"], None)

    assert remocao.tabela == "produto"
    assert remocao.chaves == ("codigo",)
    assert remocao.identificadores == (12,)


def test_chave_composta_exige_os_dois_ids() -> None:
    with pytest.raises(EntradaRemocaoInvalida, match="exige 2"):
        preparar_remocao("telefone_fornecedor", ["12345678901234"], None)

    remocao = preparar_remocao(
        "telefone_fornecedor",
        ["12345678901234", "85999990000"],
        None,
    )
    assert remocao.identificadores == ("12345678901234", "85999990000")


def test_prepara_remocao_por_nome_e_rejeita_nome_em_tabela_sem_nome() -> None:
    remocao = preparar_remocao("categoria", None, "  Bebidas  ")

    assert remocao.coluna_nome == "nome_cat"
    assert remocao.nome == "Bebidas"

    with pytest.raises(CampoNaoRemovivel, match="use --id"):
        preparar_remocao("lote", None, "Bebidas")


def test_exige_exatamente_um_identificador() -> None:
    with pytest.raises(ValidationError):
        preparar_remocao("produto", None, None)

    with pytest.raises(ValidationError):
        preparar_remocao("produto", ["1"], "Arroz")
