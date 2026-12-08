import argparse
import json

import psycopg
from psycopg_pool import ConnectionPool
from pydantic import ValidationError

from empresaconstrucao.config import carregar
from empresaconstrucao.servico import consultas as servico

TABELAS_BANCO = (
    "categoria",
    "fornecedor",
    "funcionario",
    "telefone_fornecedor",
    "telefone_funcionario",
    "produto",
    "lote",
    "movimentacao",
    "entrada",
    "saida",
)


def _codigo_positivo(valor: str) -> int:
    try:
        codigo = int(valor)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("informe um código inteiro") from exc
    if codigo < 1:
        raise argparse.ArgumentTypeError("o código deve ser maior que zero")
    return codigo


def _pagina_positiva(valor: str) -> int:
    try:
        pagina = int(valor)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("informe um número inteiro") from exc
    if pagina < 1:
        raise argparse.ArgumentTypeError("a página deve ser maior que zero")
    return pagina


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="empresaconstrucao")
    comandos = parser.add_subparsers(dest="comando")
    comandos.add_parser("serve", help="inicia a API HTTP")

    banco = comandos.add_parser("banco", help="opera no banco de dados")
    acoes_banco = banco.add_subparsers(dest="acao_banco", required=True)
    acoes_banco.add_parser("criar", help="cria um banco novo e aplica o esquema")
    acoes_banco.add_parser("povoar", help="carrega os dados de exemplo")
    exibir = acoes_banco.add_parser("exibir", help="exibe uma tabela")
    exibir.add_argument("tabela", choices=TABELAS_BANCO)
    exibir.add_argument("--pagina", type=_pagina_positiva, default=1)
    editar = acoes_banco.add_parser("editar", help="edita um campo de um registro")
    editar.add_argument("tabela", choices=("produto", "funcionario", "categoria"))
    editar.add_argument("--id", dest="identificador", required=True)
    editar.add_argument("--campo", required=True)
    editar.add_argument("--valor", required=True)
    adicionar = acoes_banco.add_parser(
        "adicionar",
        aliases=("inserir",),
        help="adiciona um item a uma tabela",
    )
    adicionar.add_argument("tabela", choices=("produto", "funcionario", "categoria"))
    adicionar.add_argument(
        "--campo",
        dest="campos",
        action="append",
        help="campo a adicionar; repita --campo com --valor",
    )
    adicionar.add_argument(
        "--valor",
        dest="valores",
        action="append",
        help="valor correspondente; repita na mesma ordem",
    )
    adicionar.add_argument("--id_categoria", dest="id_categoria")
    adicionar.add_argument("--nome")
    adicionar.add_argument("--nome_cat", dest="nome_cat")
    adicionar.add_argument("--estoque_minimo", dest="estoque_minimo")
    adicionar.add_argument("--preco")
    adicionar.add_argument("--cpf")
    adicionar.add_argument("--cargo")
    adicionar.add_argument("--escala")
    adicionar.add_argument("--cpf_gerente", dest="cpf_gerente")
    remover = acoes_banco.add_parser("remover", help="remove um registro da tabela")
    remover.add_argument("tabela", choices=TABELAS_BANCO)
    identificacao = remover.add_mutually_exclusive_group(required=True)
    identificacao.add_argument(
        "--id",
        dest="identificadores",
        action="append",
        metavar="ID",
        help="identificador; repita --id para tabelas com chave composta",
    )
    identificacao.add_argument("--nome", help="nome exato do registro")

    consulta = comandos.add_parser("consulta", help="executa uma consulta do estoque")
    consultas = consulta.add_subparsers(dest="nome_consulta", required=True)

    nomes = (
        "custo-de-materiais-por-categoria",
        "estoque-valorizado-por-categoria",
        "historico-movimentacoes",
        "materiais-para-reposicao",
        "estoque-abaixo-minimo",
        "fornecedores-por-categoria",
        "total-entregas-por-fornecedor",
        "materiais-acima-da-media-de-custo",
        "produtos-acima-preco-medio",
        "perdas-de-materiais",
        "retiradas-de-materiais-por-responsavel",
        "movimentacoes-de-materiais-por-funcionario-sabado",
        "painel-de-abastecimento-de-materiais",
        "painel-geral-estoque",
        "auditoria-de-movimentacoes-de-materiais",
        "auditoria-movimentacoes",
    )
    for nome in nomes:
        subcomando = consultas.add_parser(nome)
        subcomando.add_argument("--pagina", type=_pagina_positiva, default=1)
        if nome == "historico-movimentacoes":
            subcomando.add_argument("--codigo", required=True, type=_codigo_positivo)
        elif nome == "fornecedores-por-categoria":
            subcomando.add_argument("--categoria", required=True)

    return parser


def _executar_consulta(args: argparse.Namespace) -> None:
    config = carregar()
    with (
        ConnectionPool(
            conninfo=config.conninfo,
            min_size=1,
            max_size=config.pool_max,
        ) as pool,
        pool.connection() as conn,
    ):
        match args.nome_consulta:
            case "custo-de-materiais-por-categoria" | "estoque-valorizado-por-categoria":
                resultado = servico.estoque_valorizado_por_categoria(
                    conn, args.pagina
                )
            case "historico-movimentacoes":
                resultado = servico.historico_movimentacoes(
                    conn, args.codigo, args.pagina
                )
            case "materiais-para-reposicao" | "estoque-abaixo-minimo":
                resultado = servico.estoque_abaixo_minimo(conn, args.pagina)
            case "fornecedores-por-categoria":
                resultado = servico.fornecedores_por_categoria(
                    conn,
                    args.categoria,
                    args.pagina,
                )
            case "total-entregas-por-fornecedor":
                resultado = servico.total_entregas_por_fornecedor(
                    conn, args.pagina
                )
            case "materiais-acima-da-media-de-custo" | "produtos-acima-preco-medio":
                resultado = servico.produtos_acima_preco_medio(
                    conn, args.pagina
                )
            case "perdas-de-materiais":
                resultado = servico.perdas_de_materiais(conn, args.pagina)
            case (
                "retiradas-de-materiais-por-responsavel"
                | "movimentacoes-de-materiais-por-funcionario-sabado"
            ):
                resultado = servico.retiradas_de_materiais_por_responsavel(
                    conn, args.pagina
                )
            case "painel-de-abastecimento-de-materiais" | "painel-geral-estoque":
                resultado = servico.painel_geral_estoque(conn, args.pagina)
            case (
                "auditoria-de-movimentacoes-de-materiais"
                | "auditoria-movimentacoes"
            ):
                resultado = servico.auditoria_movimentacoes(
                    conn, args.pagina
                )
            case _:
                raise ValueError(f"Consulta desconhecida: {args.nome_consulta}")

    print(json.dumps(resultado, ensure_ascii=False, indent=2, default=str))


def _executar_comando_banco(acao: str) -> None:
    from empresaconstrucao import banco

    config = carregar()
    if acao == "criar":
        try:
            banco.criar_banco(config.conninfo)
        except banco.BancoDestinoJaExisteError as error:
            raise SystemExit(str(error)) from error
        except ValidationError as error:
            detalhe = "; ".join(item["msg"] for item in error.errors())
            raise SystemExit(f"PGDATABASE inválido: {detalhe}") from error
        print("Banco de dados criado.")

    with ConnectionPool(
        conninfo=config.conninfo,
        min_size=1,
        max_size=min(config.pool_max, 2),
    ) as pool:
        if acao == "criar":
            banco.criar(pool)
        elif acao == "povoar":
            banco.povoar(pool)


def _executar_administracao_banco(args: argparse.Namespace) -> None:
    from empresaconstrucao import admin

    try:
        if args.acao_banco == "exibir":
            tabela = admin.validar_tabela_exibicao(args.tabela)
        elif args.acao_banco == "editar":
            edicao = admin.preparar_edicao(
                args.tabela,
                args.identificador,
                args.campo,
                args.valor,
            )
        elif args.acao_banco in ("adicionar", "inserir"):
            campos: dict[str, str] = {}
            nomes_campos = (
                "id_categoria",
                "nome",
                "nome_cat",
                "estoque_minimo",
                "preco",
                "cpf",
                "cargo",
                "escala",
                "cpf_gerente",
            )
            for campo in nomes_campos:
                valor = getattr(args, campo, None)
                if valor is not None:
                    campos[campo] = valor
            if getattr(args, "campos", None):
                valores = getattr(args, "valores", None) or []
                if len(args.campos) != len(valores):
                    raise SystemExit(
                        "Use a mesma quantidade de --campo e --valor."
                    )
                campos.update(zip(args.campos, valores))
            adicao = admin.preparar_adicao(args.tabela, campos)
        else:
            remocao = admin.preparar_remocao(
                args.tabela,
                args.identificadores,
                args.nome,
            )

        config = carregar()
        with (
            ConnectionPool(
                conninfo=config.conninfo,
                min_size=1,
                max_size=min(config.pool_max, 2),
            ) as pool,
            pool.connection() as conn,
        ):
            if args.acao_banco == "exibir":
                resultado = admin.exibir_tabela(conn, tabela, args.pagina)
            elif args.acao_banco == "editar":
                resultado = admin.aplicar_edicao(conn, edicao)
            elif args.acao_banco in ("adicionar", "inserir"):
                resultado = admin.adicionar_tabela(conn, adicao)
            else:
                resultado = admin.remover_tabela(conn, remocao)
    except ValidationError as error:
        if args.acao_banco == "remover":
            detalhes = "; ".join(item["msg"] for item in error.errors())
            raise SystemExit(f"Entrada inválida: {detalhes}") from error
        raise SystemExit(
            admin.mensagem_validacao(
                getattr(args, "tabela", ""),
                getattr(args, "campo", ""),
                error,
            )
        ) from error
    except admin.CampoNaoEditavel as error:
        raise SystemExit(str(error)) from error
    except (
        admin.CampoNaoRemovivel,
        admin.EntradaRemocaoInvalida,
        admin.EntradaAdicaoInvalida,
        admin.NomeAmbiguoError,
    ) as error:
        raise SystemExit(str(error)) from error
    except admin.RegistroNaoEncontrado as error:
        raise SystemExit(str(error)) from error
    except psycopg.IntegrityError as error:
        nome = error.diag.constraint_name or "sem nome"
        detalhe = error.diag.message_primary or str(error)
        raise SystemExit(f"Restrição violada '{nome}': {detalhe}") from error

    print(json.dumps(resultado, ensure_ascii=False, indent=2, default=str))


def main() -> None:
    args = criar_parser().parse_args()
    if args.comando in (None, "serve"):
        import uvicorn

        uvicorn.run("empresaconstrucao.apresentacao.api:app", host="0.0.0.0", port=8000)
        return

    if args.comando == "banco":
        if args.acao_banco in {"criar", "povoar"}:
            _executar_comando_banco(args.acao_banco)
        else:
            _executar_administracao_banco(args)
    else:
        _executar_consulta(args)
