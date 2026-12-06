DROP VIEW IF EXISTS vw_auditoria_movimentacoes CASCADE;
DROP VIEW IF EXISTS vw_painel_geral_estoque CASCADE;

DROP TABLE IF EXISTS saida CASCADE;
DROP TABLE IF EXISTS entrada CASCADE;
DROP TABLE IF EXISTS movimentacao CASCADE;
DROP TABLE IF EXISTS lote CASCADE;
DROP TABLE IF EXISTS produto CASCADE;
DROP TABLE IF EXISTS telefone_funcionario CASCADE;
DROP TABLE IF EXISTS telefone_fornecedor CASCADE;
DROP TABLE IF EXISTS funcionario CASCADE;
DROP TABLE IF EXISTS fornecedor CASCADE;
DROP TABLE IF EXISTS categoria CASCADE;

DROP SEQUENCE IF EXISTS seq_categoria;
DROP SEQUENCE IF EXISTS seq_produto;
DROP SEQUENCE IF EXISTS seq_movimentacao;

CREATE SEQUENCE seq_categoria START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_produto START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_movimentacao START WITH 1 INCREMENT BY 1;

CREATE TABLE categoria (
    id_categoria INT PRIMARY KEY DEFAULT nextval('seq_categoria'),
    nome_cat VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE fornecedor (
    cnpj VARCHAR(14) PRIMARY KEY,
    razao_social VARCHAR(255) NOT NULL
);

CREATE TABLE funcionario (
    cpf VARCHAR(11) PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    cargo VARCHAR(255) NOT NULL CHECK (
        cargo IN (
            'Gerente Geral',
            'Subgerente de Loja',
            'Operador de Caixa',
            'Estoquista Chefe',
            'Repositora de Estoque',
            'Atendente Comercial',
            'Açougueira Especialista',
            'Padeiro Líder',
            'Operadora de Caixa',
            'Auxiliar de Limpeza',
            'Fiscal de Prevenção e Perdas'
        )
    ),
    escala VARCHAR(255) NOT NULL,
    cpf_gerente VARCHAR(11),
    CONSTRAINT fk_funcionario_gerente FOREIGN KEY (cpf_gerente) 
        REFERENCES funcionario(cpf) ON DELETE SET NULL
);

CREATE TABLE telefone_fornecedor (
    cnpj_fornecedor VARCHAR(14) NOT NULL,
    numero VARCHAR(20) NOT NULL,
    PRIMARY KEY (cnpj_fornecedor, numero),
    CONSTRAINT fk_tel_fornecedor FOREIGN KEY (cnpj_fornecedor) 
        REFERENCES fornecedor(cnpj) ON DELETE CASCADE
);

CREATE TABLE telefone_funcionario (
    cpf_funcionario VARCHAR(11) NOT NULL,
    numero VARCHAR(20) NOT NULL,
    PRIMARY KEY (cpf_funcionario, numero),
    CONSTRAINT fk_tel_funcionario FOREIGN KEY (cpf_funcionario) 
        REFERENCES funcionario(cpf) ON DELETE CASCADE
);

CREATE TABLE produto (
    codigo INT PRIMARY KEY DEFAULT nextval('seq_produto'),
    id_categoria INT NOT NULL,
    nome VARCHAR(255) NOT NULL,
    estoque_minimo INT NOT NULL DEFAULT 0 CHECK (estoque_minimo >= 0),
    preco DECIMAL(10, 2) NOT NULL CHECK (preco >= 0),
    CONSTRAINT fk_produto_categoria FOREIGN KEY (id_categoria) 
        REFERENCES categoria(id_categoria) ON DELETE RESTRICT
);

CREATE TABLE lote (
    num_lote INT NOT NULL,
    codigo_produto INT NOT NULL,
    data_validade DATE NOT NULL,
    qtd INT NOT NULL DEFAULT 0 CHECK (qtd >= 0),
    PRIMARY KEY (num_lote, codigo_produto),
    CONSTRAINT fk_lote_produto FOREIGN KEY (codigo_produto) 
        REFERENCES produto(codigo) ON DELETE CASCADE
);

CREATE TABLE movimentacao (
    id_mov INT PRIMARY KEY DEFAULT nextval('seq_movimentacao'),
    cpf VARCHAR(11) NOT NULL,
    codigo_produto INT NOT NULL,
    num_lote INT NOT NULL,
    data_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    qtd_movimentada INT NOT NULL CHECK (qtd_movimentada > 0),
    CONSTRAINT fk_mov_funcionario FOREIGN KEY (cpf) 
        REFERENCES funcionario(cpf) ON DELETE RESTRICT,
    CONSTRAINT fk_mov_lote FOREIGN KEY (num_lote, codigo_produto) 
        REFERENCES lote(num_lote, codigo_produto) ON DELETE RESTRICT
);

CREATE TABLE entrada (
    id_mov INT PRIMARY KEY,
    cnpj VARCHAR(14) NOT NULL,
    nota_fiscal INT NOT NULL,
    CONSTRAINT fk_entrada_movimentacao FOREIGN KEY (id_mov) 
        REFERENCES movimentacao(id_mov) ON DELETE CASCADE,
    CONSTRAINT fk_entrada_fornecedor FOREIGN KEY (cnpj) 
        REFERENCES fornecedor(cnpj) ON DELETE RESTRICT
);

CREATE TABLE saida (
    id_mov INT PRIMARY KEY,
    motivo_baixa VARCHAR(255) NOT NULL,
    CONSTRAINT fk_saida_movimentacao FOREIGN KEY (id_mov) 
        REFERENCES movimentacao(id_mov) ON DELETE CASCADE
);

-- Visão responsável por consolidar o estoque atual, valor em estoque e status de validade dos produtos, relacionando produto, categoria e lote.
CREATE OR REPLACE VIEW vw_painel_geral_estoque AS
SELECT p.codigo AS codigo_produto,
    p.nome AS produto,
    c.nome_cat AS categoria,
    p.preco AS preco_unitario,
    p.estoque_minimo,
    COUNT(l.num_lote) AS total_lotes_cadastrados,
    COALESCE(SUM(l.qtd), 0) AS estoque_total_atual,
    ROUND(COALESCE(SUM(l.qtd), 0) * p.preco, 2) AS valor_total_em_estoque,
    MIN(l.data_validade) AS validade_mais_proxima,
    CASE WHEN COALESCE(SUM(l.qtd), 0) = 0 THEN 'SEM ESTOQUE'
        WHEN COALESCE(SUM(l.qtd), 0) < p.estoque_minimo THEN 'ESTOQUE CRÍTICO (ABAIXO DO MÍNIMO)'
        WHEN COALESCE(SUM(l.qtd), 0) = p.estoque_minimo THEN 'ESTOQUE NO LIMITE'
        ELSE 'ESTOQUE REGULAR' END AS status_abastecimento,
    CASE WHEN MIN(l.data_validade) < CURRENT_DATE THEN 'ATENÇÃO: LOTE VENCIDO DETECTADO'
        WHEN MIN(l.data_validade) <= (CURRENT_DATE + INTERVAL '30 days')::DATE THEN 'ALERTA: VENCIMENTO PRÓXIMO'
        ELSE 'VALIDADE OK' END AS status_validade
FROM produto p
INNER JOIN categoria c 
ON p.id_categoria = c.id_categoria
LEFT OUTER JOIN lote l 
ON p.codigo = l.codigo_produto
GROUP BY p.codigo, p.nome, c.nome_cat, p.preco, p.estoque_minimo;

-- Visão responsável por auditar todas as movimentações de entrada e saída de estoque, relacionando movimentacao, produto, categoria, funcionario, lote, entrada, fornecedor e saida.
CREATE OR REPLACE VIEW vw_auditoria_movimentacoes AS
SELECT m.id_mov,
    m.data_hora,
    CASE WHEN e.id_mov IS NOT NULL THEN 'ENTRADA'
        WHEN s.id_mov IS NOT NULL THEN 'SAÍDA'
        ELSE 'NÃO CLASSIFICADO' END AS tipo_operacao,
    p.nome AS produto,
    c.nome_cat AS categoria,
    m.num_lote AS lote,
    l.data_validade AS validade_lote,
    m.qtd_movimentada,
    ROUND(m.qtd_movimentada * p.preco, 2) AS valor_financeiro_estimado,
    CASE WHEN e.id_mov IS NOT NULL THEN 'NF: ' || e.nota_fiscal || ' | Forn: ' || forn.razao_social
        WHEN s.id_mov IS NOT NULL THEN 'Motivo: ' || s.motivo_baixa
        ELSE '-' END AS detalhe_origem_destino,
    f.nome AS operador_responsavel,
    f.cargo AS cargo_operador
FROM movimentacao m
INNER JOIN produto p 
ON m.codigo_produto = p.codigo
INNER JOIN categoria c 
ON p.id_categoria = c.id_categoria
INNER JOIN funcionario f 
ON m.cpf = f.cpf
INNER JOIN lote l 
ON m.num_lote = l.num_lote AND m.codigo_produto = l.codigo_produto
LEFT OUTER JOIN entrada e 
ON m.id_mov = e.id_mov
LEFT OUTER JOIN fornecedor forn 
ON e.cnpj = forn.cnpj
LEFT OUTER JOIN saida s 
ON m.id_mov = s.id_mov;

DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'usuario_admin') THEN
        CREATE USER usuario_admin WITH PASSWORD 'admin_pass123';
    ELSE
        ALTER USER usuario_admin WITH PASSWORD 'admin_pass123';
    END IF;

    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'usuario_leitura') THEN
        CREATE USER usuario_leitura WITH PASSWORD 'leitura_pass123';
    ELSE
        ALTER USER usuario_leitura WITH PASSWORD 'leitura_pass123';
    END IF;

    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'renan') THEN
        CREATE USER renan WITH PASSWORD '00';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'jose') THEN
        CREATE USER jose WITH PASSWORD '01';
    END IF;
END
$$;

REVOKE CONNECT ON DATABASE postgres FROM usuario_admin, usuario_leitura, renan, jose;
DO $$
BEGIN
    EXECUTE format(
        'GRANT CONNECT ON DATABASE %I TO usuario_admin, usuario_leitura, renan, jose',
        current_database()
    );
END
$$;

GRANT ALL PRIVILEGES ON SCHEMA public TO usuario_admin, renan;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO usuario_admin, renan;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO usuario_admin, renan;
GRANT ALL PRIVILEGES ON ALL ROUTINES IN SCHEMA public TO usuario_admin, renan;

ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO usuario_admin, renan;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON SEQUENCES TO usuario_admin, renan;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON ROUTINES TO usuario_admin, renan;

REVOKE ALL ON SCHEMA public FROM usuario_leitura, jose;
GRANT USAGE ON SCHEMA public TO usuario_leitura, jose;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO usuario_leitura, jose;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO usuario_leitura, jose;

ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO usuario_leitura, jose;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON SEQUENCES TO usuario_leitura, jose;
