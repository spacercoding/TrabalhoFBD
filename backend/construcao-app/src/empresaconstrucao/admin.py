from dataclasses import dataclass
from decimal import Decimal
from typing import Annotated, Any, Literal

from psycopg import Connection, sql
from psycopg.rows import dict_row
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    TypeAdapter,
    ValidationError,
    model_validator,
)

Tabela = Literal[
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
]
TabelaEditavel = Literal["produto", "funcionario", "categoria"]
InteiroPositivo = Annotated[int, Field(gt=0, le=2_147_483_647)]
InteiroNaoNegativo = Annotated[int, Field(ge=0, le=2_147_483_647)]
InteiroBanco = Annotated[int, Field(ge=-2_147_483_648, le=2_147_483_647)]
Texto255 = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]
Texto20 = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=20),
]
Cnpj = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=14),
]
Cpf = Annotated[str, StringConstraints(pattern=r"^\d{11}$")]
Cargo = Literal[
    "Gerente Geral",
    "Subgerente de Loja",
    "Operador de Caixa",
    "Estoquista Chefe",
    "Repositora de Estoque",
    "Atendente Comercial",
    "Açougueira Especialista",
    "Padeiro Líder",
    "Operadora de Caixa",
    "Auxiliar de Limpeza",
    "Fiscal de Prevenção e Perdas",
]


class ComandoExibir(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tabela: Tabela


class ComandoEditar(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tabela: TabelaEditavel
    identificador: str = Field(min_length=1)
    campo: str = Field(min_length=1)
    valor: str


class ComandoAdicionar(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tabela: TabelaEditavel
    campos: dict[str, str]


class ComandoRemover(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tabela: Tabela
    identificadores: list[str] | None = Field(default=None, min_length=1)
    nome: str | None = Field(default=None, min_length=1, max_length=255)

    @model_validator(mode="after")
    def validar_identificador(self) -> "ComandoRemover":
        if (self.identificadores is None) == (self.nome is None):
            raise ValueError("informe --id ou --nome, mas não ambos")
        return self


class ValorTexto(BaseModel):
    valor: Texto255


class ValorInteiroPositivo(BaseModel):
    valor: InteiroPositivo


class ValorInteiroNaoNegativo(BaseModel):
    valor: InteiroNaoNegativo


class ValorPreco(BaseModel):
    valor: Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]


class ValorCpf(BaseModel):
    valor: Cpf


class ValorCpfOpcional(BaseModel):
    valor: Cpf | None


class ValorCargo(BaseModel):
    valor: Cargo


@dataclass(frozen=True)
class EspecificacaoTabela:
    chave: str
    validador_chave: TypeAdapter[Any]
    campos: dict[str, type[BaseModel]]


@dataclass(frozen=True)
class EdicaoValidada:
    tabela: str
    chave: str
    identificador: Any
    campo: str
    valor: Any


@dataclass(frozen=True)
class AdicaoValidada:
    tabela: str
    campos: tuple[str, ...]
    valores: tuple[Any, ...]


@dataclass(frozen=True)
class RemocaoValidada:
    tabela: str
    chaves: tuple[str, ...]
    identificadores: tuple[object, ...] | None
    coluna_nome: str | None = None
    nome: str | None = None


TABELAS_EXIBICAO: dict[str, tuple[str, ...]] = {
    "categoria": ("id_categoria",),
    "fornecedor": ("cnpj",),
    "funcionario": ("cpf",),
    "telefone_fornecedor": ("cnpj_fornecedor", "numero"),
    "telefone_funcionario": ("cpf_funcionario", "numero"),
    "produto": ("codigo",),
    "lote": ("num_lote", "codigo_produto"),
    "movimentacao": ("id_mov",),
    "entrada": ("id_mov",),
    "saida": ("id_mov",),
}

VALIDADORES_CHAVE_REMOCAO: dict[str, tuple[TypeAdapter[Any], ...]] = {
    "categoria": (TypeAdapter(InteiroPositivo),),
    "fornecedor": (TypeAdapter(Cnpj),),
    "funcionario": (TypeAdapter(Cpf),),
    "telefone_fornecedor": (TypeAdapter(Cnpj), TypeAdapter(Texto20)),
    "telefone_funcionario": (TypeAdapter(Cpf), TypeAdapter(Texto20)),
    "produto": (TypeAdapter(InteiroPositivo),),
    "lote": (TypeAdapter(InteiroBanco), TypeAdapter(InteiroPositivo)),
    "movimentacao": (TypeAdapter(InteiroPositivo),),
    "entrada": (TypeAdapter(InteiroPositivo),),
    "saida": (TypeAdapter(InteiroPositivo),),
}

COLUNAS_NOME_REMOCAO = {
    "categoria": "nome_cat",
    "fornecedor": "razao_social",
    "funcionario": "nome",
    "produto": "nome",
}

TABELAS_EDITAVEIS: dict[str, EspecificacaoTabela] = {
    "produto": EspecificacaoTabela(
        chave="codigo",
        validador_chave=TypeAdapter(InteiroPositivo),
        campos={
            "id_categoria": ValorInteiroPositivo,
            "nome": ValorTexto,
            "estoque_minimo": ValorInteiroNaoNegativo,
            "preco": ValorPreco,
        },
    ),
    "funcionario": EspecificacaoTabela(
        chave="cpf",
        validador_chave=TypeAdapter(Cpf),
        campos={
            "nome": ValorTexto,
            "cargo": ValorCargo,
            "escala": ValorTexto,
            "cpf_gerente": ValorCpfOpcional,
        },
    ),
    "categoria": EspecificacaoTabela(
        chave="id_categoria",
        validador_chave=TypeAdapter(InteiroPositivo),
        campos={"nome_cat": ValorTexto},
    ),
}

TABELAS_ADICAO: dict[str, dict[str, type[BaseModel]]] = {
    "categoria": {"nome_cat": ValorTexto},
    "produto": TABELAS_EDITAVEIS["produto"].campos,
    "funcionario": {
        "cpf": ValorCpf,
        "nome": ValorTexto,
        "cargo": ValorCargo,
        "escala": ValorTexto,
        "cpf_gerente": ValorCpfOpcional,
    },
}

CAMPOS_OBRIGATORIOS_ADICAO: dict[str, tuple[str, ...]] = {
    "categoria": ("nome_cat",),
    "produto": ("id_categoria", "nome", "preco"),
    "funcionario": ("cpf", "nome", "cargo", "escala"),
}


class RegistroNaoEncontrado(Exception):
    pass


class CampoNaoEditavel(Exception):
    pass


class CampoNaoRemovivel(Exception):
    pass


class NomeAmbiguoError(Exception):
    pass


class EntradaRemocaoInvalida(Exception):
    pass


class EntradaAdicaoInvalida(Exception):
    pass


def mensagem_validacao(
    tabela: str,
    campo: str,
    erro: ValidationError,
) -> str:
    restricoes = {
        (
            "produto",
            "estoque_minimo",
            "greater_than_equal",
        ): "produto_estoque_minimo_check",
        ("produto", "preco", "greater_than_equal"): "produto_preco_check",
        ("funcionario", "cargo", "literal_error"): "funcionario_cargo_check",
    }
    erros = erro.errors()
    restricao = next(
        (
            nome
            for (
                tabela_restricao,
                campo_restricao,
                tipo_erro,
            ), nome in restricoes.items()
            if tabela == tabela_restricao
            and campo == campo_restricao
            and any(item["type"] == tipo_erro for item in erros)
        ),
        None,
    )
    detalhes = "; ".join(item["msg"] for item in erros)
    if restricao is not None:
        return f"Restrição violada '{restricao}': {detalhes}"
    return f"Entrada inválida: {detalhes}"


def preparar_edicao(
    tabela: str,
    identificador: str,
    campo: str,
    valor: str,
) -> EdicaoValidada:
    comando = ComandoEditar.model_validate(
        {
            "tabela": tabela,
            "identificador": identificador,
            "campo": campo,
            "valor": valor,
        }
    )
    especificacao = TABELAS_EDITAVEIS[comando.tabela]
    modelo_valor = especificacao.campos.get(comando.campo)
    if modelo_valor is None:
        permitidos = ", ".join(especificacao.campos)
        raise CampoNaoEditavel(
            f"Campo '{comando.campo}' não pode ser editado em {comando.tabela}. "
            f"Campos permitidos: {permitidos}."
        )

    chave = especificacao.validador_chave.validate_python(comando.identificador)
    if comando.campo == "cpf_gerente" and comando.valor.casefold() == "null":
        valor_validado: Any = None
    else:
        valor_validado = modelo_valor.model_validate(
            {"valor": comando.valor}
        ).model_dump()["valor"]
    return EdicaoValidada(
        tabela=comando.tabela,
        chave=especificacao.chave,
        identificador=chave,
        campo=comando.campo,
        valor=valor_validado,
    )


def preparar_adicao(tabela: str, campos: dict[str, str]) -> AdicaoValidada:
    if tabela == "categoria":
        campos = dict(campos)
        if "nome" in campos and "nome_cat" not in campos:
            campos["nome_cat"] = campos.pop("nome")

    comando = ComandoAdicionar.model_validate(
        {"tabela": tabela, "campos": campos}
    )
    campos_adicao = TABELAS_ADICAO[comando.tabela]
    obrigatorios = CAMPOS_OBRIGATORIOS_ADICAO[comando.tabela]
    faltantes = [campo for campo in obrigatorios if campo not in comando.campos]
    if faltantes:
        raise EntradaAdicaoInvalida(
            f"Campos obrigatórios para {comando.tabela}: "
            f"{', '.join(faltantes)}."
        )
    campos_validados: list[str] = []
    valores_validados: list[Any] = []

    for campo, valor in comando.campos.items():
        modelo_valor = campos_adicao.get(campo)
        if modelo_valor is None:
            permitidos = ", ".join(campos_adicao)
            raise CampoNaoEditavel(
                f"Campo '{campo}' não pode ser adicionado em {comando.tabela}. "
                f"Campos permitidos: {permitidos}."
            )
        if campo == "cpf_gerente" and valor.casefold() == "null":
            valor_validado: Any = None
        else:
            valor_validado = modelo_valor.model_validate(
                {"valor": valor}
            ).model_dump()["valor"]
        campos_validados.append(campo)
        valores_validados.append(valor_validado)

    return AdicaoValidada(
        tabela=comando.tabela,
        campos=tuple(campos_validados),
        valores=tuple(valores_validados),
    )


def adicionar_tabela(
    conn: Connection,
    adicao: AdicaoValidada,
) -> list[dict[str, object]]:
    if not adicao.campos:
        raise EntradaAdicaoInvalida("Informe ao menos um campo para adicionar.")

    with conn.transaction():
        with conn.cursor(row_factory=dict_row) as cursor:
            consulta = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
                sql.Identifier(adicao.tabela),
                sql.SQL(", ").join(sql.Identifier(campo) for campo in adicao.campos),
                sql.SQL(", ").join(sql.Placeholder() for _ in adicao.valores),
            )
            cursor.execute(consulta, adicao.valores)

    return exibir_tabela(conn, adicao.tabela)


def exibir_tabela(
    conn: Connection,
    tabela: str,
    pagina: int = 1,
) -> list[dict[str, object]]:
    pagina = max(pagina, 1)
    limite = 5
    offset = (pagina - 1) * limite
    tabela_validada = validar_tabela_exibicao(tabela)
    chaves = TABELAS_EXIBICAO[tabela_validada]
    consulta = sql.SQL(
        "SELECT * FROM {} ORDER BY {} LIMIT %s OFFSET %s"
    ).format(
        sql.Identifier(tabela_validada),
        sql.SQL(", ").join(sql.Identifier(chave) for chave in chaves),
    )
    with conn.cursor(row_factory=dict_row) as cursor:
        cursor.execute(consulta, (limite, offset))
        return cursor.fetchall()


def validar_tabela_exibicao(tabela: str) -> Tabela:
    return ComandoExibir.model_validate({"tabela": tabela}).tabela


def aplicar_edicao(conn: Connection, edicao: EdicaoValidada) -> list[dict[str, object]]:
    atualizar = sql.SQL("UPDATE {} SET {} = %s WHERE {} = %s").format(
        sql.Identifier(edicao.tabela),
        sql.Identifier(edicao.campo),
        sql.Identifier(edicao.chave),
    )
    listar = sql.SQL("SELECT * FROM {} ORDER BY {}").format(
        sql.Identifier(edicao.tabela),
        sql.Identifier(edicao.chave),
    )

    with conn.transaction(), conn.cursor(row_factory=dict_row) as cursor:
        cursor.execute(atualizar, (edicao.valor, edicao.identificador))
        if cursor.rowcount == 0:
            raise RegistroNaoEncontrado(
                f"Nenhum registro de {edicao.tabela} encontrado para "
                f"{edicao.chave}={edicao.identificador}."
            )
        cursor.execute(listar)
        return cursor.fetchall()


def editar_tabela(
    conn: Connection,
    tabela: str,
    identificador: str,
    campo: str,
    valor: str,
) -> list[dict[str, object]]:
    return aplicar_edicao(
        conn,
        preparar_edicao(tabela, identificador, campo, valor),
    )


def preparar_remocao(
    tabela: str,
    identificadores: list[str] | None,
    nome: str | None,
) -> RemocaoValidada:
    comando = ComandoRemover.model_validate(
        {
            "tabela": tabela,
            "identificadores": identificadores,
            "nome": nome,
        }
    )
    chaves = TABELAS_EXIBICAO[comando.tabela]

    if comando.identificadores is not None:
        if len(comando.identificadores) != len(chaves):
            raise EntradaRemocaoInvalida(
                f"A chave de {comando.tabela} exige {len(chaves)} valor(es) para --id."
            )
        validadores = VALIDADORES_CHAVE_REMOCAO[comando.tabela]
        valores = tuple(
            validador.validate_python(valor)
            for validador, valor in zip(
                validadores,
                comando.identificadores,
                strict=True,
            )
        )
        return RemocaoValidada(
            tabela=comando.tabela,
            chaves=chaves,
            identificadores=valores,
        )

    coluna_nome = COLUNAS_NOME_REMOCAO.get(comando.tabela)
    if coluna_nome is None:
        raise CampoNaoRemovivel(
            f"A tabela {comando.tabela} não possui busca por nome; use --id."
        )
    nome_validado = TypeAdapter(Texto255).validate_python(comando.nome)
    return RemocaoValidada(
        tabela=comando.tabela,
        chaves=chaves,
        identificadores=None,
        coluna_nome=coluna_nome,
        nome=nome_validado,
    )


def remover_tabela(
    conn: Connection,
    remocao: RemocaoValidada,
) -> list[dict[str, object]]:
    with conn.transaction(), conn.cursor(row_factory=dict_row) as cursor:
        if remocao.nome is not None and remocao.coluna_nome is not None:
            buscar_chaves = sql.SQL(
                "SELECT {} FROM {} WHERE {} = %s FOR UPDATE"
            ).format(
                sql.SQL(", ").join(sql.Identifier(chave) for chave in remocao.chaves),
                sql.Identifier(remocao.tabela),
                sql.Identifier(remocao.coluna_nome),
            )
            cursor.execute(buscar_chaves, (remocao.nome,))
            encontrados = cursor.fetchall()
            if not encontrados:
                raise RegistroNaoEncontrado(
                    f"Nenhum registro de {remocao.tabela} encontrado para "
                    f"{remocao.coluna_nome}={remocao.nome}."
                )
            if len(encontrados) > 1:
                raise NomeAmbiguoError(
                    f"Mais de um registro de {remocao.tabela} corresponde ao "
                    f"nome '{remocao.nome}'; use --id para identificar um."
                )
            identificadores = tuple(encontrados[0][chave] for chave in remocao.chaves)
        else:
            identificadores = remocao.identificadores
            if identificadores is None:
                raise ValueError("A remoção exige identificadores ou nome.")

        condicoes = sql.SQL(" AND ").join(
            sql.SQL("{} = %s").format(sql.Identifier(chave)) for chave in remocao.chaves
        )
        remover = sql.SQL("DELETE FROM {} WHERE {}").format(
            sql.Identifier(remocao.tabela),
            condicoes,
        )
        cursor.execute(remover, identificadores)
        if cursor.rowcount == 0:
            chaves = ", ".join(
                f"{chave}={valor}"
                for chave, valor in zip(
                    remocao.chaves,
                    identificadores,
                    strict=True,
                )
            )
            raise RegistroNaoEncontrado(
                f"Nenhum registro de {remocao.tabela} encontrado para {chaves}."
            )

        listar = sql.SQL("SELECT * FROM {} ORDER BY {}").format(
            sql.Identifier(remocao.tabela),
            sql.SQL(", ").join(sql.Identifier(chave) for chave in remocao.chaves),
        )
        cursor.execute(listar)
        return cursor.fetchall()
