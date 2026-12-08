SELECT p.codigo AS codigo_material,
       p.nome AS material,
       c.nome_cat AS categoria_de_materiais,
       p.preco AS custo_unitario,
       p.estoque_minimo AS reserva_operacional_minima,
       COALESCE(SUM(l.qtd), 0) AS quantidade_disponivel,
       GREATEST(p.estoque_minimo - COALESCE(SUM(l.qtd), 0), 0)
           AS quantidade_recomendada_para_reposicao,
       ROUND(COALESCE(SUM(l.qtd * p.preco), 0), 2)
           AS custo_estimado_dos_materiais_disponiveis,
       CASE
           WHEN COALESCE(SUM(l.qtd), 0) = 0 THEN 'COMPRA IMEDIATA'
           WHEN COALESCE(SUM(l.qtd), 0) < p.estoque_minimo
               THEN 'ABAIXO DA RESERVA OPERACIONAL'
           WHEN COALESCE(SUM(l.qtd), 0) = p.estoque_minimo
               THEN 'NO LIMITE DA RESERVA'
           ELSE 'RESERVA ADEQUADA'
       END AS situacao_de_abastecimento
FROM produto p
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
LEFT JOIN lote l ON p.codigo = l.codigo_produto
GROUP BY p.codigo, p.nome, c.nome_cat, p.preco, p.estoque_minimo
ORDER BY
    CASE
        WHEN COALESCE(SUM(l.qtd), 0) < p.estoque_minimo THEN 0
        ELSE 1
    END,
    quantidade_recomendada_para_reposicao DESC,
    p.nome
