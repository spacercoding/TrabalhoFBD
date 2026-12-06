SELECT f.cnpj,
       f.razao_social AS fornecedor,
       COUNT(e.id_mov) AS total_entregas_realizadas,
       COALESCE(SUM(m.qtd_movimentada), 0)
           AS volume_total_itens_fornecidos
FROM fornecedor f
LEFT OUTER JOIN entrada e ON f.cnpj = e.cnpj
LEFT OUTER JOIN movimentacao m ON e.id_mov = m.id_mov
GROUP BY f.cnpj, f.razao_social
ORDER BY volume_total_itens_fornecidos DESC
