SELECT f.cnpj,
       f.razao_social AS fornecedor,
       COUNT(DISTINCT e.nota_fiscal) AS notas_fiscais_recebidas,
       COUNT(DISTINCT e.id_mov) AS materiais_recebidos,
       ROUND(COALESCE(SUM(m.qtd_movimentada * p.preco), 0), 2)
           AS custo_total_dos_materiais_recebidos
FROM fornecedor f
LEFT OUTER JOIN entrada e ON f.cnpj = e.cnpj
LEFT OUTER JOIN movimentacao m ON e.id_mov = m.id_mov
LEFT OUTER JOIN produto p ON m.codigo_produto = p.codigo
GROUP BY f.cnpj, f.razao_social
ORDER BY custo_total_dos_materiais_recebidos DESC, f.razao_social
