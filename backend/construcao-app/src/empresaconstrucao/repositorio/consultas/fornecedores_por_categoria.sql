SELECT DISTINCT f.cnpj,
       f.razao_social,
       tf.numero AS telefone
FROM fornecedor f
LEFT JOIN telefone_fornecedor tf ON f.cnpj = tf.cnpj_fornecedor
WHERE f.cnpj IN (
    SELECT e.cnpj
    FROM entrada e
    INNER JOIN movimentacao m ON e.id_mov = m.id_mov
    INNER JOIN produto p ON m.codigo_produto = p.codigo
    INNER JOIN categoria c ON p.id_categoria = c.id_categoria
    WHERE c.nome_cat = %s
)
ORDER BY f.razao_social
