SELECT p.codigo,
       p.nome AS produto,
       c.nome_cat AS categoria,
       l.num_lote,
       l.qtd AS quantidade_disponivel,
       l.data_validade,
       (l.data_validade - CURRENT_DATE) AS dias_para_vencer
FROM produto p
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
INNER JOIN lote l ON p.codigo = l.codigo_produto
WHERE l.data_validade BETWEEN CURRENT_DATE
      AND (CURRENT_DATE + INTERVAL '45 days')::DATE
ORDER BY l.data_validade ASC
