from functools import lru_cache
from importlib.resources import files


@lru_cache(maxsize=2)
def carregar_script_banco(nome: str) -> str:
    if nome not in {"esquema", "dados"}:
        raise ValueError(f"Script de banco desconhecido: {nome}")
    return (
        files("empresaconstrucao")
        .joinpath("banco_sql", f"{nome}.sql")
        .read_text(encoding="utf-8")
    )
