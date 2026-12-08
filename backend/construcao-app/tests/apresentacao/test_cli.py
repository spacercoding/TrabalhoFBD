import json
from contextlib import nullcontext

import pytest

from empresaconstrucao import admin, banco
from empresaconstrucao.apresentacao import cli
from empresaconstrucao.apresentacao.cli import criar_parser
from empresaconstrucao.config import Config


def test_consulta_historico_pede_codigo() -> None:
    args = criar_parser().parse_args(
        ["consulta", "historico-movimentacoes", "--codigo", "17"]
    )

    assert args.codigo == 17
    assert args.nome_consulta == "historico-movimentacoes"


def test_consulta_sem_filtros_nao_pede_parametros() -> None:
    args = criar_parser().parse_args(["consulta", "estoque-abaixo-minimo"])

    assert args.nome_consulta == "estoque-abaixo-minimo"


def test_consulta_de_retiradas_aceita_nome_novo_e_alias_antigo() -> None:
    parser = criar_parser()
    atual = parser.parse_args(
        ["consulta", "retiradas-de-materiais-por-responsavel"]
    )
    legado = parser.parse_args(
        ["consulta", "movimentacoes-de-materiais-por-funcionario-sabado"]
    )

    assert atual.nome_consulta == "retiradas-de-materiais-por-responsavel"
    assert legado.nome_consulta == "movimentacoes-de-materiais-por-funcionario-sabado"


def test_parser_aceita_nomes_de_consulta_de_construcao() -> None:
    parser = criar_parser()

    for nome in (
        "custo-de-materiais-por-categoria",
        "materiais-para-reposicao",
        "materiais-acima-da-media-de-custo",
        "painel-de-abastecimento-de-materiais",
        "auditoria-de-movimentacoes-de-materiais",
    ):
        args = parser.parse_args(["consulta", nome])
        assert args.nome_consulta == nome


def test_consulta_fornecedores_pede_categoria() -> None:
    args = criar_parser().parse_args(
        [
            "consulta",
            "fornecedores-por-categoria",
            "--categoria",
            "Materiais Hidráulicos",
        ]
    )

    assert args.categoria == "Materiais Hidráulicos"


def test_comandos_de_criacao_e_povoamento() -> None:
    criar = criar_parser().parse_args(["banco", "criar"])
    povoar = criar_parser().parse_args(["banco", "povoar"])

    assert criar.acao_banco == "criar"
    assert povoar.acao_banco == "povoar"


def test_banco_criar_cria_database_antes_do_esquema(monkeypatch) -> None:
    eventos = []

    class FakePool:
        def __init__(self, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args: object) -> None:
            return None

    monkeypatch.setattr(cli, "carregar", lambda: Config("conninfo"))
    monkeypatch.setattr(cli, "ConnectionPool", FakePool)
    monkeypatch.setattr(
        banco,
        "criar_banco",
        lambda conninfo: eventos.append("database"),
    )
    monkeypatch.setattr(banco, "criar", lambda pool: eventos.append("schema"))

    cli._executar_comando_banco("criar")

    assert eventos == ["database", "schema"]


def test_banco_criar_nao_conecta_se_database_existir(monkeypatch) -> None:
    monkeypatch.setattr(cli, "carregar", lambda: Config("conninfo"))

    def banco_existente(_conninfo: str) -> None:
        raise banco.BancoDestinoJaExisteError("O banco já existe.")

    monkeypatch.setattr(
        banco,
        "criar_banco",
        banco_existente,
    )
    monkeypatch.setattr(
        cli,
        "ConnectionPool",
        lambda **kwargs: pytest.fail("não deve conectar ao banco de destino"),
    )

    with pytest.raises(SystemExit, match="O banco já existe"):
        cli._executar_comando_banco("criar")


def test_comandos_de_exibicao_e_edicao() -> None:
    exibir = criar_parser().parse_args(["banco", "exibir", "categoria"])
    editar = criar_parser().parse_args(
        [
            "banco",
            "editar",
            "produto",
            "--id",
            "1",
            "--campo",
            "preco",
            "--valor",
            "9.90",
        ]
    )

    assert exibir.acao_banco == "exibir"
    assert exibir.tabela == "categoria"
    assert editar.acao_banco == "editar"
    assert editar.identificador == "1"


def test_comando_adicionar_e_paginacao() -> None:
    adicionar = criar_parser().parse_args(
        [
            "banco",
            "adicionar",
            "categoria",
            "--nome",
            "Bebidas",
        ]
    )
    exibir = criar_parser().parse_args(
        ["banco", "exibir", "produto", "--pagina", "3"]
    )
    consulta = criar_parser().parse_args(
        ["consulta", "estoque-abaixo-minimo", "--pagina", "2"]
    )

    assert adicionar.acao_banco == "adicionar"
    assert adicionar.nome == "Bebidas"
    assert exibir.pagina == 3
    assert consulta.pagina == 2


def test_parser_aceita_id_repetido_para_chave_composta_e_nome() -> None:
    por_id = criar_parser().parse_args(
        [
            "banco",
            "remover",
            "lote",
            "--id",
            "4",
            "--id",
            "12",
        ]
    )
    por_nome = criar_parser().parse_args(
        ["banco", "remover", "produto", "--nome", "Arroz"]
    )

    assert por_id.identificadores == ["4", "12"]
    assert por_id.acao_banco == "remover"
    assert por_nome.nome == "Arroz"


def test_banco_remover_exibe_tabela_atualizada(
    monkeypatch,
    capsys,
) -> None:
    conexao = object()
    remocao = object()
    eventos = []

    class FakePool:
        def __init__(self, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args: object) -> None:
            return None

        def connection(self):
            return nullcontext(conexao)

    monkeypatch.setattr(cli, "carregar", lambda: Config("conninfo"))
    monkeypatch.setattr(cli, "ConnectionPool", FakePool)
    monkeypatch.setattr(
        admin,
        "preparar_remocao",
        lambda tabela, identificadores, nome: remocao,
    )
    monkeypatch.setattr(
        admin,
        "remover_tabela",
        lambda conn, comando: eventos.append((conn, comando)) or [{"codigo": 2}],
    )
    args = criar_parser().parse_args(["banco", "remover", "produto", "--id", "1"])

    cli._executar_administracao_banco(args)

    assert eventos == [(conexao, remocao)]
    assert json.loads(capsys.readouterr().out) == [{"codigo": 2}]
