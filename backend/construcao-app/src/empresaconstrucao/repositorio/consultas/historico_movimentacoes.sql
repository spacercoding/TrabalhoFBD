SELECT m.id_mov,
       m.data_hora,
       p.nome AS material,
       l.num_lote,
       m.qtd_movimentada,
       p.preco AS custo_unitario_estimado,
       ROUND(m.qtd_movimentada * p.preco, 2) AS custo_estimado_movimentacao,
       CASE
           WHEN e.id_mov IS NOT NULL THEN
               'Recebimento de ' || forn.razao_social ||
               ' (NF: ' || e.nota_fiscal || ')'
           WHEN s.id_mov IS NOT NULL THEN
               'Retirada - Motivo: ' || s.motivo_baixa
           ELSE 'Indefinido'
       END AS operacao_e_referencia,
       f.nome AS responsavel_pela_movimentacao,
       f.cargo AS funcao_responsavel
FROM movimentacao m
INNER JOIN produto p ON m.codigo_produto = p.codigo
INNER JOIN lote l
    ON m.num_lote = l.num_lote
   AND m.codigo_produto = l.codigo_produto
INNER JOIN funcionario f ON m.cpf = f.cpf
LEFT OUTER JOIN entrada e ON m.id_mov = e.id_mov
LEFT OUTER JOIN fornecedor forn ON e.cnpj = forn.cnpj
LEFT OUTER JOIN saida s ON m.id_mov = s.id_mov
WHERE p.codigo = %s
ORDER BY m.data_hora DESC
