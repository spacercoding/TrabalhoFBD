SELECT p.codigo,
       p.nome AS produto,
       c.nome_cat AS categoria,
       p.estoque_minimo,
       COALESCE(SUM(l.qtd), 0) AS estoque_total_atual,
       p.estoque_minimo - COALESCE(SUM(l.qtd), 0) AS deficit_reposicao
FROM produto p
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
LEFT OUTER JOIN lote l ON p.codigo = l.codigo_produto
GROUP BY p.codigo, p.nome, c.nome_cat, p.estoque_minimo
HAVING COALESCE(SUM(l.qtd), 0) < p.estoque_minimo
ORDER BY deficit_reposicao DESC
