SELECT p.codigo,
       p.nome AS produto,
       c.nome_cat AS categoria,
       p.preco,
       (SELECT ROUND(AVG(preco), 2) FROM produto) AS preco_medio_mercado,
       SUM(l.qtd) AS estoque_disponivel,
       ROUND(SUM(l.qtd) * p.preco, 2) AS valor_financeiro_em_estoque
FROM produto p
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
INNER JOIN lote l ON p.codigo = l.codigo_produto
WHERE p.preco > (SELECT AVG(preco) FROM produto)
GROUP BY p.codigo, p.nome, c.nome_cat, p.preco
HAVING SUM(l.qtd) > 0
ORDER BY p.preco DESC
