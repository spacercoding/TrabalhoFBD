SELECT f.cpf,
       f.nome AS funcionario,
       f.cargo,
       c.nome_cat AS categoria_material,
       COUNT(DISTINCT m.id_mov) AS total_movimentacoes,
       COUNT(DISTINCT p.codigo) AS materiais_movimentados,
       SUM(m.qtd_movimentada) AS quantidade_total_movimentada
FROM funcionario f
INNER JOIN movimentacao m ON f.cpf = m.cpf
INNER JOIN produto p ON m.codigo_produto = p.codigo
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
WHERE f.escala ILIKE %s
GROUP BY f.cpf, f.nome, f.cargo, c.id_categoria, c.nome_cat
ORDER BY quantidade_total_movimentada DESC, f.nome, c.nome_cat
