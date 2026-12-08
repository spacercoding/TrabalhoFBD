SELECT f.cpf,
       f.nome AS responsavel,
       f.cargo AS funcao,
       c.nome_cat AS categoria_de_materiais,
       p.codigo AS codigo_material,
       p.nome AS material,
       s.motivo_baixa AS finalidade_da_retirada,
       COUNT(DISTINCT m.id_mov) AS retiradas_registradas,
       SUM(m.qtd_movimentada) AS quantidade_retirada,
       ROUND(SUM(m.qtd_movimentada * p.preco), 2)
           AS custo_estimado_das_retiradas
FROM saida s
INNER JOIN movimentacao m ON s.id_mov = m.id_mov
INNER JOIN funcionario f ON m.cpf = f.cpf
INNER JOIN produto p ON m.codigo_produto = p.codigo
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
GROUP BY f.cpf, f.nome, f.cargo, c.id_categoria, c.nome_cat,
         p.codigo, p.nome, s.motivo_baixa
ORDER BY custo_estimado_das_retiradas DESC, f.nome, p.nome
