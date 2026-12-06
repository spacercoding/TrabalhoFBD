SELECT f.cpf,
       f.nome AS operador,
       f.cargo,
       COUNT(s.id_mov) AS total_ocorrencias_perda,
       SUM(m.qtd_movimentada) AS total_unidades_descartadas
FROM funcionario f
INNER JOIN movimentacao m ON f.cpf = m.cpf
INNER JOIN saida s ON m.id_mov = s.id_mov
WHERE s.motivo_baixa ILIKE '%perda%'
   OR s.motivo_baixa ILIKE '%vencid%'
   OR s.motivo_baixa ILIKE '%avaria%'
GROUP BY f.cpf, f.nome, f.cargo
ORDER BY total_unidades_descartadas DESC
