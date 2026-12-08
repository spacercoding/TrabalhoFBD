SELECT c.nome_cat AS categoria,
       p.codigo AS codigo_material,
       p.nome AS material,
       s.motivo_baixa AS motivo_da_baixa,
       f.nome AS responsavel_pela_baixa,
       COUNT(DISTINCT s.id_mov) AS ocorrencias,
       SUM(m.qtd_movimentada) AS quantidade_perdida,
       ROUND(SUM(m.qtd_movimentada * p.preco), 2)
           AS custo_estimado_das_perdas
FROM saida s
INNER JOIN movimentacao m ON s.id_mov = m.id_mov
INNER JOIN produto p ON m.codigo_produto = p.codigo
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
INNER JOIN funcionario f ON m.cpf = f.cpf
WHERE s.motivo_baixa ILIKE '%%perda%%'
   OR s.motivo_baixa ILIKE '%%avaria%%'
   OR s.motivo_baixa ILIKE '%%quebra%%'
   OR s.motivo_baixa ILIKE '%%danific%%'
   OR s.motivo_baixa ILIKE '%%desperd%%'
   OR s.motivo_baixa ILIKE '%%impróprio%%'
GROUP BY c.id_categoria, c.nome_cat, p.codigo, p.nome,
         s.motivo_baixa, f.cpf, f.nome
ORDER BY custo_estimado_das_perdas DESC, quantidade_perdida DESC
