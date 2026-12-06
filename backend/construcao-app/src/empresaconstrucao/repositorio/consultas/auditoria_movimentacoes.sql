SELECT id_mov,
       data_hora,
       tipo_operacao,
       produto,
       qtd_movimentada,
       valor_financeiro_estimado,
       detalhe_origem_destino,
       operador_responsavel
FROM vw_auditoria_movimentacoes
ORDER BY id_mov
