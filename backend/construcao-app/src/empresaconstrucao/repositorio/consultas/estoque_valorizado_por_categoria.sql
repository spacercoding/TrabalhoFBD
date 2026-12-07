SELECT c.nome_cat AS categoria,
       COUNT(DISTINCT p.codigo) AS total_materiais,
       COALESCE(SUM(l.qtd), 0) AS quantidade_total,
       ROUND(COALESCE(SUM(l.qtd * p.preco), 0), 2)
           AS valor_estimado_em_estoque
FROM categoria c
INNER JOIN produto p ON c.id_categoria = p.id_categoria
LEFT JOIN lote l ON p.codigo = l.codigo_produto
GROUP BY c.id_categoria, c.nome_cat
ORDER BY valor_estimado_em_estoque DESC, c.nome_cat
