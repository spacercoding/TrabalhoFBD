SELECT c.nome_cat AS categoria_de_materiais,
       COUNT(DISTINCT p.codigo) AS materiais_cadastrados,
       ROUND(COALESCE(SUM(l.qtd * p.preco), 0), 2)
           AS custo_estimado_dos_materiais_disponiveis
FROM categoria c
INNER JOIN produto p ON c.id_categoria = p.id_categoria
LEFT JOIN lote l ON p.codigo = l.codigo_produto
GROUP BY c.id_categoria, c.nome_cat
ORDER BY custo_estimado_dos_materiais_disponiveis DESC, c.nome_cat
