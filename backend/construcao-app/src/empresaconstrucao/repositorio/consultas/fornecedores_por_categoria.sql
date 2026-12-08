SELECT f.cnpj,
       f.razao_social AS fornecedor,
       tf.numero AS telefone,
       fornecimento.recebimentos_na_categoria,
       fornecimento.custo_recebido_na_categoria
FROM fornecedor f
INNER JOIN (
    SELECT e.cnpj,
           COUNT(DISTINCT e.id_mov) AS recebimentos_na_categoria,
           ROUND(SUM(m.qtd_movimentada * p.preco), 2)
               AS custo_recebido_na_categoria
    FROM entrada e
    INNER JOIN movimentacao m ON e.id_mov = m.id_mov
    INNER JOIN produto p ON m.codigo_produto = p.codigo
    INNER JOIN categoria c ON p.id_categoria = c.id_categoria
    WHERE c.nome_cat = %s
    GROUP BY e.cnpj
) AS fornecimento ON f.cnpj = fornecimento.cnpj
LEFT JOIN telefone_fornecedor tf ON f.cnpj = tf.cnpj_fornecedor
ORDER BY fornecimento.custo_recebido_na_categoria DESC,
         f.razao_social,
         tf.numero
