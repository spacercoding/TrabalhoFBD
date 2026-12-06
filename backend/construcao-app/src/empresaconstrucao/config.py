import os
from dataclasses import dataclass

from dotenv import load_dotenv
from psycopg.conninfo import make_conninfo


@dataclass(frozen=True)
class Config:
    conninfo: str
    pool_max: int = 10


def carregar() -> Config:
    load_dotenv(override=False)

    obrigatorias = ("PGHOST", "PGDATABASE", "PGUSER")
    faltando = [nome for nome in obrigatorias if not os.getenv(nome)]
    if faltando:
        raise ValueError("Variáveis de ambiente ausentes: " + ", ".join(faltando))

    pool_max = int(os.getenv("POOL_MAX", "10"))
    if pool_max < 1:
        raise ValueError("POOL_MAX deve ser maior que zero.")

    conninfo = make_conninfo(
        host=os.environ["PGHOST"],
        port=os.getenv("PGPORT", "5432"),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.getenv("PGPASSWORD", ""),
        connect_timeout=int(os.getenv("PGCONNECT_TIMEOUT", "5")),
        application_name="empresa-app",
    )
    return Config(conninfo=conninfo, pool_max=pool_max)
