SELECT f.cpf,
       f.nome AS funcionario,
       f.cargo,
       f.escala,
       ger.nome AS supervisor_direto,
       COALESCE(tf.numero, 'Sem telefone cadastrado') AS telefone_contato
FROM funcionario f
LEFT JOIN funcionario ger ON f.cpf_gerente = ger.cpf
LEFT JOIN telefone_funcionario tf ON f.cpf = tf.cpf_funcionario
WHERE f.escala ILIKE %s
ORDER BY f.nome ASC
