SELECT c.nome_cat AS categoria,
       p.codigo AS codigo_material,
       p.nome AS material,
       COUNT(s.id_mov) AS total_ocorrencias,
       SUM(m.qtd_movimentada) AS quantidade_perdida,
       ROUND(SUM(m.qtd_movimentada * p.preco), 2)
           AS valor_estimado_das_perdas
FROM saida s
INNER JOIN movimentacao m ON s.id_mov = m.id_mov
INNER JOIN produto p ON m.codigo_produto = p.codigo
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
WHERE s.motivo_baixa ILIKE '%perda%'
   OR s.motivo_baixa ILIKE '%avaria%'
   OR s.motivo_baixa ILIKE '%quebra%'
   OR s.motivo_baixa ILIKE '%danific%'
GROUP BY c.id_categoria, c.nome_cat, p.codigo, p.nome
ORDER BY quantidade_perdida DESC, valor_estimado_das_perdas DESC
