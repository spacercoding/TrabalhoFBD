SELECT p.codigo AS codigo_material,
       p.nome AS material,
       c.nome_cat AS categoria_de_materiais,
       p.estoque_minimo AS reserva_operacional_minima,
       COALESCE(SUM(l.qtd), 0) AS quantidade_disponivel,
       p.estoque_minimo - COALESCE(SUM(l.qtd), 0)
           AS quantidade_recomendada_para_reposicao
FROM produto p
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
LEFT OUTER JOIN lote l ON p.codigo = l.codigo_produto
GROUP BY p.codigo, p.nome, c.nome_cat, p.estoque_minimo
HAVING COALESCE(SUM(l.qtd), 0) < p.estoque_minimo
ORDER BY quantidade_recomendada_para_reposicao DESC
