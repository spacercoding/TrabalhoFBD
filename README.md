# Trabalho de FBD

Aplicação Python para consultar um banco PostgreSQL com o esquema corrigido do
Trabalho 2.

## Preparar o ambiente

Configure as variáveis de ambiente e sincronize as dependências:

```bash
cp .env.example .env
uv sync --project backend/construcao-app --locked
```

## Criar e popular o banco

Inicie primeiro o serviço PostgreSQL:

```bash
docker compose up -d db
```

O Compose inicia o servidor, mas não cria o banco da aplicação nem executa os
scripts de esquema e dados. Crie o banco indicado por `PGDATABASE` e carregue
os dados de exemplo:

```bash
uv run --project backend/construcao-app empresaconstrucao banco criar
uv run --project backend/construcao-app empresaconstrucao banco povoar
```

> **Atenção:** `banco criar` precisa de um usuário PostgreSQL com permissão
> para criar bancos e falha se `PGDATABASE` já existir. O comando não reutiliza
> nem apaga um banco existente.
>
> Execute `banco povoar` uma única vez, após criar um banco vazio. Ele carrega
> dados de exemplo e não deve ser repetido em um banco já povoado.

O comando `banco criar` conecta-se ao banco administrativo `postgres` para
criar o banco da aplicação e, em seguida, aplica o esquema. Os scripts SQL
usados pelo CLI estão em
[`backend/construcao-app/src/empresaconstrucao/banco_sql/`](./backend/construcao-app/src/empresaconstrucao/banco_sql/).

## Iniciar a API

### Executar localmente

Inicie a API em um terminal:

```bash
uv run --project backend/construcao-app empresaconstrucao serve
```

O processo permanece em execução. Mantenha esse terminal aberto e use outro
para executar consultas, `curl` ou testes.

### Executar com Docker Compose

Como alternativa, suba a API em segundo plano:

```bash
docker compose up --build -d app
```

## Acessar a API

A documentação interativa está disponível em <http://localhost:8000/docs>.
Também é possível testar os endpoints pelo terminal:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/consultas/materiais-para-reposicao
```

## Gerenciar materiais e lotes pelo CLI

No esquema, `produto` representa um material de construção. Estes exemplos
usam cimento, argamassa e lotes de materiais:

```bash
uv run --project backend/construcao-app empresaconstrucao banco exibir produto

uv run --project backend/construcao-app empresaconstrucao banco exibir lote --pagina 2

uv run --project backend/construcao-app empresaconstrucao banco editar produto --id 1 --campo preco --valor 42.90

uv run --project backend/construcao-app empresaconstrucao banco adicionar categoria --nome "Impermeabilização"

uv run --project backend/construcao-app empresaconstrucao banco adicionar produto --id_categoria 1 --nome "Argamassa AC-III para porcelanato 20 kg" --estoque_minimo 10 --preco 42.90

uv run --project backend/construcao-app empresaconstrucao banco remover produto --nome "Argamassa AC-III para porcelanato 20 kg"

uv run --project backend/construcao-app empresaconstrucao banco remover categoria --nome "Impermeabilização"

uv run --project backend/construcao-app empresaconstrucao banco remover lote --id 113 --id 8
```

### Exibir e editar

- `exibir` aceita qualquer uma das dez tabelas do esquema e retorna os registros
  em JSON, em páginas de cinco itens. Use `--pagina` para escolher a página.

- `editar` altera um campo não-chave de `produto`, `funcionario` ou `categoria`
  e retorna a tabela atualizada.

- Os campos editáveis são:
  - `produto`: `id_categoria`, `nome`, `estoque_minimo`, `preco`;
  - `funcionario`: `nome`, `cargo`, `escala`, `cpf_gerente`;
  - `categoria`: `nome_cat`.

- Para remover o gerente de um funcionário, use
  `--campo cpf_gerente --valor NULL`.

- O argumento `--id` corresponde à chave primária: código do produto, CPF do
  funcionário ou ID da categoria.

Os valores são validados pelo Pydantic. O psycopg usa identificadores
permitidos e parâmetros vinculados; violações de restrições do PostgreSQL são
reportadas com o nome da restrição.

### Remover registros

- `remover` aceita uma chave com `--id` ou uma busca por nome exato com
  `--nome`.

- A busca por nome está disponível para produto, funcionário, fornecedor e
  categoria. Nomes repetidos são recusados para evitar remoções ambíguas.

- Em tabelas com chave composta, repita `--id` para informar os componentes na
  ordem da chave.

- Após a remoção, o comando retorna a tabela atualizada em JSON.

- As chaves estrangeiras são respeitadas: o PostgreSQL pode impedir a remoção
  ou aplicar os `CASCADE` definidos no esquema.

## Consultas da API

As dez consultas estão disponíveis em `/consultas`. Exemplos:

- `GET /consultas/historico-movimentacoes?codigo=1`
- `GET /consultas/custo-de-materiais-por-categoria`
- `GET /consultas/fornecedores-por-categoria?categoria=Materiais%20Hidráulicos`
- `GET /consultas/retiradas-de-materiais-por-responsavel`

As demais rotas estão listadas na
[documentação interativa](http://localhost:8000/docs). Configure a conexão
pelas variáveis de ambiente documentadas em [`.env.example`](./.env.example).

## Consultas pelo CLI

Também é possível executar as consultas diretamente no terminal, sem informar
URL ou host. Configure a conexão no ambiente ou no arquivo `.env`:

```bash
uv run --project backend/construcao-app empresaconstrucao consulta custo-de-materiais-por-categoria

uv run --project backend/construcao-app empresaconstrucao consulta historico-movimentacoes --codigo 1

uv run --project backend/construcao-app empresaconstrucao consulta fornecedores-por-categoria --categoria "Materiais Hidráulicos"

uv run --project backend/construcao-app empresaconstrucao consulta materiais-para-reposicao --pagina 2
```

Para ver todas as opções:

```bash
uv run --project backend/construcao-app empresaconstrucao consulta --help
```

## Testes

Execute os testes automatizados com:

```bash
uv run --project backend/construcao-app pytest
```
