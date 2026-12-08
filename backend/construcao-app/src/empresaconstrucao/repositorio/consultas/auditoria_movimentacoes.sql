SELECT m.id_mov,
       m.data_hora,
       CASE
           WHEN e.id_mov IS NOT NULL THEN 'RECEBIMENTO DE MATERIAL'
           WHEN s.id_mov IS NOT NULL THEN 'RETIRADA DE MATERIAL'
           ELSE 'MOVIMENTAÇÃO NÃO CLASSIFICADA'
       END AS operacao,
       c.nome_cat AS categoria_de_materiais,
       p.nome AS material,
       m.num_lote AS lote,
       m.qtd_movimentada AS quantidade,
       p.preco AS custo_unitario,
       ROUND(m.qtd_movimentada * p.preco, 2) AS custo_estimado,
       CASE
           WHEN e.id_mov IS NOT NULL THEN
               'NF ' || e.nota_fiscal || ' - ' || f.razao_social
           WHEN s.id_mov IS NOT NULL THEN s.motivo_baixa
           ELSE 'Sem referência'
       END AS documento_ou_motivo,
       fun.nome AS responsavel,
       fun.cargo AS funcao_responsavel
FROM movimentacao m
INNER JOIN produto p ON m.codigo_produto = p.codigo
INNER JOIN categoria c ON p.id_categoria = c.id_categoria
INNER JOIN funcionario fun ON m.cpf = fun.cpf
LEFT JOIN entrada e ON m.id_mov = e.id_mov
LEFT JOIN fornecedor f ON e.cnpj = f.cnpj
LEFT JOIN saida s ON m.id_mov = s.id_mov
ORDER BY m.data_hora DESC, m.id_mov DESC
