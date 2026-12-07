# Aplicação Python

API FastAPI para as dez consultas do banco de estoque descrito em
[`database/schema.sql`](../../database/schema.sql). Para subir a API e o
PostgreSQL já configurados, consulte o README da raiz do repositório.
As consultas estão separadas por camada: a API e o CLI ficam em
`apresentacao/`, os casos de uso em `servico/consultas.py` e a execução/arquivos
SQL em `repositorio/consulta.py` e `repositorio/consultas/`. A API e o CLI
compartilham a mesma camada de serviço.

Para executar a aplicação localmente, com o banco acessível pelas variáveis
`PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` e `PGPASSWORD`:

```bash
uv sync --locked
uv run empresaconstrucao
```

Com o PostgreSQL acessível e as variáveis de conexão configuradas, crie o banco
e o esquema e então carregue os dados:

```bash
uv run empresaconstrucao banco criar
uv run empresaconstrucao banco povoar
```

`banco criar` requer permissão para criar bancos e falha se o banco de destino
já existir. Ele se conecta ao banco administrativo `postgres` somente para
emitir `CREATE DATABASE`; o esquema é aplicado ao banco recém-criado. Rode
`banco povoar` uma vez após a criação.

Para exibir, editar ou remover informações:

```bash
uv run empresaconstrucao banco exibir produto
uv run empresaconstrucao banco exibir produto --pagina 2
uv run empresaconstrucao banco editar produto --id 1 --campo preco --valor 27.50
uv run empresaconstrucao banco adicionar categoria --nome Bebidas
uv run empresaconstrucao banco adicionar produto --id_categoria 1 --nome "Arroz" --estoque_minimo 10 --preco 27.50
uv run empresaconstrucao banco remover produto --id 1
uv run empresaconstrucao banco remover categoria --nome Bebidas
uv run empresaconstrucao banco remover lote --id 4 --id 12
```

O comando `exibir` aceita qualquer uma das dez tabelas do esquema e retorna
todas as linhas em JSON, paginadas em grupos de 5 itens. Use `--pagina` para
selecionar outra página. `adicionar` aceita `produto`, `funcionario` e
`categoria`, com os campos correspondentes. `editar` aceita campos não-chave de `produto`,
`funcionario` ou `categoria`, valida os valores com Pydantic, aplica a
alteração via psycopg e imprime a tabela toda após sucesso. Para limpar o
gerente de um funcionário, use `--campo cpf_gerente --valor NULL`. Violações
das restrições do banco são mostradas com o nome da restrição.
Os campos editáveis são `produto` (`id_categoria`, `nome`, `estoque_minimo`,
`preco`), `funcionario` (`nome`, `cargo`, `escala`, `cpf_gerente`) e
`categoria` (`nome_cat`). `--id` recebe `codigo` do produto, CPF do funcionário
ou `id_categoria`, conforme a tabela.

`remover` aceita `--id` ou `--nome` e imprime a tabela atualizada em JSON.
A busca por nome exato está disponível para produto (`nome`), funcionário
(`nome`), fornecedor (`razao_social`) e categoria (`nome_cat`). Se mais de um
registro corresponder ao nome, o comando não remove nenhum e pede o uso do ID.
Para as chaves compostas de `telefone_fornecedor` (`cnpj_fornecedor`, `numero`),
`telefone_funcionario` (`cpf_funcionario`, `numero`) e `lote`
(`num_lote`, `codigo_produto`), repita `--id` para informar os dois valores na
ordem indicada. As restrições de chave estrangeira do esquema são respeitadas:
algumas remoções podem ser impedidas ou remover registros dependentes conforme
as regras `ON DELETE`.

Sem argumentos, o comando inicia a API. Para executar uma consulta diretamente
no terminal, use `consulta` e o nome da busca:

```bash
uv run empresaconstrucao consulta estoque-valorizado-por-categoria
uv run empresaconstrucao consulta historico-movimentacoes --codigo 1
uv run empresaconstrucao consulta fornecedores-por-categoria --categoria Alimentos
uv run empresaconstrucao consulta estoque-abaixo-minimo --pagina 2
uv run empresaconstrucao consulta estoque-abaixo-minimo
```

As demais buscas estão disponíveis como subcomandos de `consulta`; veja
`uv run empresaconstrucao consulta --help`. A conexão é lida do ambiente ou do
arquivo `.env`, portanto os comandos não precisam receber o host do banco.

Adicione dependências com `uv add <pacote>`; esse comando atualiza o
`pyproject.toml` e o `uv.lock`. O Docker usa `uv sync --locked` para instalar
as versões registradas no lockfile e falha se ele estiver desatualizado.

Os testes estão organizados por camada em `tests/apresentacao/`,
`tests/servico/` e `tests/repositorio/`. Execute todos com:

```bash
uv run pytest
```

Documentação interativa: <http://localhost:8000/docs>.