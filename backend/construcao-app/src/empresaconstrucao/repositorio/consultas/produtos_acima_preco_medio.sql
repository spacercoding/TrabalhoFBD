SELECT materiais.codigo AS codigo_material,
       materiais.nome AS material,
       materiais.categoria_de_materiais,
       materiais.preco AS custo_unitario,
       ROUND(materiais.preco_medio_categoria, 2)
           AS custo_unitario_medio_da_categoria,
       ROUND(materiais.preco - materiais.preco_medio_categoria, 2)
           AS diferenca_para_media_da_categoria,
       ROUND(
           (materiais.preco / NULLIF(materiais.preco_medio_categoria, 0) - 1)
               * 100,
           2
       ) AS percentual_acima_da_media
FROM (
    SELECT p.codigo,
           p.nome,
           c.nome_cat AS categoria_de_materiais,
           p.preco,
           AVG(p.preco) OVER (PARTITION BY p.id_categoria)
               AS preco_medio_categoria
    FROM produto p
    INNER JOIN categoria c ON p.id_categoria = c.id_categoria
) AS materiais
WHERE materiais.preco > materiais.preco_medio_categoria
ORDER BY diferenca_para_media_da_categoria DESC,
         materiais.categoria_de_materiais,
         materiais.nome
