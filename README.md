# Trabalho de FBD

Aplicação Python para consultar o banco PostgreSQL do esquema corrigido do
Trabalho 2. Configure e sincronize o ambiente:

```bash
cp .env.example .env
uv sync --project construcao-app --locked
```

Suba primeiro somente o servidor PostgreSQL:

```bash
docker compose up -d db
```

O Compose não cria o banco da aplicação nem executa os scripts de esquema e
dados. Crie o banco configurado em `PGDATABASE` e carregue os dados de exemplo
com o CLI:

```bash
uv run --project construcao-app empresaconstrucao banco criar
uv run --project construcao-app empresaconstrucao banco povoar
```

`banco criar` precisa de um usuário PostgreSQL com permissão para criar bancos
e falha se `PGDATABASE` já existir, em vez de reutilizar ou apagar esse banco.
Ele se conecta ao banco administrativo `postgres` apenas para emitir
`CREATE DATABASE`, e aplica o esquema no banco recém-criado. Execute
`banco povoar` uma vez depois da criação. Os scripts do ZIP ficam empacotados em
`construcao-app/src/empresaconstrucao/banco_sql/`.

Inicie a API em um terminal:

```bash
uv run --project construcao-app empresaconstrucao serve
```

Esse comando permanece em execução e ocupa esse terminal. Mantenha-o aberto e
use um segundo terminal para executar consultas, `curl` ou testes.

Como alternativa, suba o serviço da API pelo Compose em modo destacado; o
terminal ficará disponível:

```bash
docker compose up --build -d app
```

Confira a API em <http://localhost:8000/docs> ou teste pelo terminal:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/consultas/estoque-abaixo-minimo
```

Para exibir, editar ou remover elementos:

```bash
uv run --project construcao-app empresaconstrucao banco exibir produto
uv run --project construcao-app empresaconstrucao banco exibir produto --pagina 2
uv run --project construcao-app empresaconstrucao banco editar produto --id 1 --campo preco --valor 27.50
uv run --project construcao-app empresaconstrucao banco adicionar categoria --nome Bebidas
uv run --project construcao-app empresaconstrucao banco adicionar produto --id_categoria 1 --nome "Arroz" --estoque_minimo 10 --preco 27.50
uv run --project construcao-app empresaconstrucao banco remover produto --id 1
uv run --project construcao-app empresaconstrucao banco remover categoria --nome Bebidas
uv run --project construcao-app empresaconstrucao banco remover lote --id 4 --id 12
```

`exibir` aceita qualquer uma das dez tabelas do esquema e retorna as linhas em
JSON em páginas de 5 itens. Use `--pagina` para escolher a página. `editar` altera um campo não-chave de `produto`, `funcionario` ou
`categoria` e retorna a tabela inteira atualizada. Pydantic valida os campos e
valores; psycopg usa identificadores permitidos e parâmetros vinculados.
Violações de restrições do PostgreSQL são reportadas com o nome da restrição.
Os campos editáveis são `produto` (`id_categoria`, `nome`, `estoque_minimo`,
`preco`), `funcionario` (`nome`, `cargo`, `escala`, `cpf_gerente`) e
`categoria` (`nome_cat`). Para remover o gerente de um funcionário, use
`--campo cpf_gerente --valor NULL`. O argumento `--id` corresponde à chave
primária: código do produto, CPF do funcionário ou id da categoria.
`remover` aceita uma chave via `--id` ou busca por nome exato via `--nome`;
nomes repetidos são recusados para evitar remoções ambíguas. A busca por nome
está disponível para produto, funcionário, fornecedor e categoria. Em tabelas
com chave composta, repita `--id` para informar os componentes na ordem da
chave. Após remover, o comando retorna a tabela atualizada em JSON. As
restrições de chave estrangeira são respeitadas: o PostgreSQL pode impedir a
remoção ou aplicar os `CASCADE` definidos no esquema.

Abra a documentação interativa da API em <http://localhost:8000/docs>. As dez
consultas estão disponíveis em `/consultas`; para as duas consultas com
parâmetros, use:

- `GET /consultas/historico-movimentacoes?codigo=1`
- `GET /consultas/fornecedores-por-categoria?categoria=Alimentos`

As demais rotas estão listadas na documentação interativa. A conexão pode ser
configurada pelas variáveis de ambiente documentadas em [`.env.example`](./.env.example).

Também é possível executar as buscas diretamente no terminal, sem informar
URL ou host na chamada. Configure a conexão no ambiente ou em `.env` e use:

```bash
uv run --project construcao-app empresaconstrucao consulta estoque-valorizado-por-categoria
uv run --project construcao-app empresaconstrucao consulta historico-movimentacoes --codigo 1
uv run --project construcao-app empresaconstrucao consulta fornecedores-por-categoria --categoria Alimentos
uv run --project construcao-app empresaconstrucao consulta estoque-abaixo-minimo --pagina 2
```

As demais opções estão em `uv run --project construcao-app empresaconstrucao consulta --help`.

Execute os testes automatizados com:

```bash
uv run --project construcao-app pytest
```
