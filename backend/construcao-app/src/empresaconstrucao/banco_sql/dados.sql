INSERT INTO categoria (id_categoria, nome_cat) VALUES
(1, 'Cimentos e Argamassas'),
(2, 'Tintas e Vernizes'),
(3, 'Materiais Hidráulicos'),
(4, 'Materiais Elétricos'),
(5, 'Ferragens'),
(6, 'Madeiras'),
(7, 'Pisos e Revestimentos'),
(8, 'Ferramentas'),
(9, 'Telhas e Coberturas'),
(10, 'Segurança de Obra');

INSERT INTO fornecedor (cnpj, razao_social) VALUES
('11111111000111', 'Cimentos ConstruMaster S.A.'),
('22222222000122', 'Tintas e Revestimentos Nordeste Ltda'),
('33333333000133', 'HidroConex Hidráulica e Sanitários S.A.'),
('44444444000144', 'Elétrica Forte Distribuição Ltda'),
('55555555000155', 'Ferragens Central da Obra S.A.'),
('66666666000166', 'Madeiras e Compensados Verde Vida Ltda'),
('77777777000177', 'Pisos Cerâmica Serra Ltda'),
('88888888000188', 'Ferramentas Pro Construção S.A.'),
('99999999000199', 'Coberturas Impertec Telhas Ltda'),
('00000000000100', 'Segurança Total para Construção Ltda');

INSERT INTO funcionario (cpf, nome, cargo, escala, cpf_gerente) VALUES
('11111111111', 'Ana Paula Silva', 'Gerente Geral', '5x2 (Seg a Sex)', NULL),
('22222222222', 'Bruno Carvalho Souza', 'Vendedor de Balcão', '6x1 (com Sábados)', '11111111111'),
('33333333333', 'Carlos Eduardo Oliveira', 'Almoxarife Chefe', '5x2 (Seg a Sex)', '11111111111'),
('44444444444', 'Daniela Lima Ferreira', 'Repositor de Materiais', '6x1 (com Sábados)', '11111111111'),
('55555555555', 'Eduardo Martins Santos', 'Atendente Comercial', '6x1 (com Sábados)', '11111111111'),
('66666666666', 'Fernanda Costa Ribeiro', 'Especialista em Tintas', '6x1 (com Sábados)', '11111111111'),
('77777777777', 'Gabriel Rocha Mendes', 'Encarregado de Materiais', '5x2 (Seg a Sex)', '11111111111'),
('88888888888', 'Helena Beatriz Martins', 'Operadora de Caixa', 'Plantão Final de Semana (Sábado/Domingo)', '11111111111'),
('99999999999', 'Igor Nascimento Alves', 'Auxiliar de Depósito', '5x2 (Seg a Sex)', '11111111111'),
('00000000000', 'Juliana Cristina Ribeiro', 'Fiscal de Prevenção e Perdas', '6x1 (com Sábados)', '11111111111');

INSERT INTO telefone_fornecedor (cnpj_fornecedor, numero) VALUES
('11111111000111', '85988881111'),
('11111111000111', '8532221111'),
('22222222000122', '85988882222'),
('33333333000133', '85988883333'),
('44444444000144', '85988884444'),
('55555555000155', '85988885555'),
('66666666000166', '85988886666'),
('77777777000177', '85988887777'),
('88888888000188', '85988888888'),
('99999999000199', '85988889999'),
('00000000000100', '85988880000');

INSERT INTO telefone_funcionario (cpf_funcionario, numero) VALUES
('11111111111', '85999991111'),
('11111111111', '85981112233'),
('22222222222', '85999992222'),
('33333333333', '85999993333'),
('44444444444', '85999994444'),
('55555555555', '85999995555'),
('66666666666', '85999996666'),
('77777777777', '85999997777'),
('88888888888', '85999998888'),
('99999999999', '85999999999'),
('00000000000', '85999990000');

INSERT INTO produto (codigo, id_categoria, nome, estoque_minimo, preco) VALUES
(1, 1, 'Cimento Portland CP II 50kg', 20, 39.90),
(2, 1, 'Argamassa AC-II 20kg', 15, 28.50),
(3, 2, 'Tinta Acrílica Branca 18L', 30, 189.90),
(4, 3, 'Tubo PVC para Esgoto 100mm', 12, 74.90),
(5, 4, 'Cabo Elétrico 2,5mm 100m', 10, 329.90),
(6, 5, 'Parafuso Sextavado com Porca', 10, 12.50),
(7, 6, 'Madeira Pinus Serrada m³', 15, 750.00),
(8, 7, 'Porcelanato Polido 60x60cm', 10, 58.90),
(9, 8, 'Martelete Perfurador 800W', 12, 499.90),
(10, 10, 'Capacete de Segurança com Carneira', 25, 32.90);

INSERT INTO lote (num_lote, codigo_produto, data_validade, qtd) VALUES
(101, 1, (CURRENT_DATE + INTERVAL '300 days')::DATE, 100),
(102, 1, (CURRENT_DATE + INTERVAL '20 days')::DATE, 15),
(103, 2, (CURRENT_DATE + INTERVAL '180 days')::DATE, 80),
(104, 3, (CURRENT_DATE + INTERVAL '90 days')::DATE, 120),
(105, 4, (CURRENT_DATE + INTERVAL '400 days')::DATE, 50),
(106, 5, (CURRENT_DATE + INTERVAL '15 days')::DATE, 8),
(107, 6, (CURRENT_DATE + INTERVAL '3 days')::DATE, 25),
(108, 7, (CURRENT_DATE + INTERVAL '5 days')::DATE, 40),
(109, 8, (CURRENT_DATE + INTERVAL '10 days')::DATE, 5),
(110, 9, (CURRENT_DATE + INTERVAL '7 days')::DATE, 30),
(111, 10, (CURRENT_DATE + INTERVAL '240 days')::DATE, 200),
(112, 2, (CURRENT_DATE - INTERVAL '5 days')::DATE, 10),
(113, 8, (CURRENT_DATE + INTERVAL '45 days')::DATE, 25),
(114, 3, (CURRENT_DATE + INTERVAL '120 days')::DATE, 50);

INSERT INTO movimentacao (id_mov, cpf, codigo_produto, num_lote, data_hora, qtd_movimentada) VALUES
(1, '33333333333', 1, 101, '2026-10-01 08:30:00', 100),
(2, '33333333333', 1, 102, '2026-10-02 09:15:00', 30),
(3, '33333333333', 2, 103, '2026-10-03 10:00:00', 80),
(4, '33333333333', 3, 104, '2026-10-05 11:20:00', 120),
(5, '44444444444', 4, 105, '2026-10-06 14:00:00', 50),
(6, '44444444444', 5, 106, '2026-10-07 15:30:00', 40),
(7, '44444444444', 6, 107, '2026-10-08 07:00:00', 50),
(8, '44444444444', 7, 108, '2026-10-09 06:45:00', 60),
(9, '33333333333', 8, 109, '2026-10-10 08:10:00', 30),
(10, '33333333333', 9, 110, '2026-10-11 09:50:00', 50),
(11, '33333333333', 10, 111, '2026-10-12 16:00:00', 200),
(12, '22222222222', 1, 102, '2026-10-15 11:00:00', 15),
(13, '22222222222', 5, 106, '2026-10-16 13:45:00', 32),
(14, '22222222222', 6, 107, '2026-10-17 18:00:00', 25),
(15, '22222222222', 7, 108, '2026-10-18 19:20:00', 20),
(16, '88888888888', 8, 109, '2026-10-19 10:15:00', 25),
(17, '88888888888', 9, 110, '2026-10-20 12:30:00', 20),
(18, '00000000000', 2, 112, '2026-10-22 15:00:00', 10),
(19, '00000000000', 4, 105, '2026-10-23 16:20:00', 2),
(20, '88888888888', 3, 104, '2026-10-25 17:10:00', 10),
(21, '22222222222', 10, 111, '2026-10-26 14:00:00', 15),
(22, '00000000000', 7, 108, '2026-10-27 11:30:00', 5);

INSERT INTO entrada (id_mov, cnpj, nota_fiscal) VALUES
(1, '11111111000111', 1001),
(2, '11111111000111', 1002),
(3, '11111111000111', 1003),
(4, '22222222000122', 2001),
(5, '33333333000133', 3001),
(6, '44444444000144', 4001),
(7, '55555555000155', 5001),
(8, '66666666000166', 6001),
(9, '77777777000177', 7001),
(10, '88888888000188', 8001),
(11, '00000000000100', 9001);

INSERT INTO saida (id_mov, motivo_baixa) VALUES
(12, 'Venda ao cliente'),
(13, 'Venda ao cliente'),
(14, 'Venda ao cliente'),
(15, 'Venda ao cliente'),
(16, 'Venda ao cliente'),
(17, 'Venda ao cliente'),
(18, 'Lote danificado / Perda'),
(19, 'Avaria no transporte / Quebra'),
(20, 'Venda ao cliente'),
(21, 'Venda ao cliente'),
(22, 'Material impróprio para uso / Perda');

UPDATE funcionario 
SET cargo = 'Subgerente de Loja', escala = '5x2 (Seg a Sex)' 
WHERE cpf = '22222222222';

UPDATE produto 
SET preco = ROUND(preco * 1.05, 2) 
WHERE id_categoria = 1;

UPDATE produto 
SET estoque_minimo = 25 
WHERE codigo = 1;

UPDATE lote 
SET qtd = 35 
WHERE num_lote = 108 AND codigo_produto = 7;

SELECT setval('seq_categoria', (SELECT MAX(id_categoria) FROM categoria));
SELECT setval('seq_produto', (SELECT MAX(codigo) FROM produto));
SELECT setval('seq_movimentacao', (SELECT MAX(id_mov) FROM movimentacao));

