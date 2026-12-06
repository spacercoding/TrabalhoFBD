SELECT codigo_produto,
       produto,
       categoria,
       estoque_total_atual,
       estoque_minimo,
       status_abastecimento,
       status_validade
FROM vw_painel_geral_estoque
ORDER BY codigo_produto
