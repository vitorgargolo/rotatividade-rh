-- Pergunta: por que as pessoas pedem demissão, e a resposta muda na equipe com maior índice (G04)?
-- Só entram pedidos de demissão com motivo informado. COUNT com CASE compara dois grupos lado a lado.
WITH pedidos AS (
    SELECT f.motivo_saida, p.cod_gestor = 'G04' AS equipe_g04
    FROM funcionarios AS f
    JOIN postos AS p ON p.cod_posto = f.cod_posto
    WHERE f.tipo_desligamento = 'Pedido de demissão'
      AND f.motivo_saida <> 'Não informado'
)
SELECT motivo_saida,
       COUNT(CASE WHEN equipe_g04 THEN 1 END)                                                       AS pedidos_g04,
       ROUND(100.0 * COUNT(CASE WHEN equipe_g04 THEN 1 END) / (SELECT SUM(equipe_g04) FROM pedidos), 1)     AS pct_g04,
       COUNT(CASE WHEN NOT equipe_g04 THEN 1 END)                                                   AS pedidos_demais,
       ROUND(100.0 * COUNT(CASE WHEN NOT equipe_g04 THEN 1 END) / (SELECT SUM(NOT equipe_g04) FROM pedidos), 1) AS pct_demais
FROM pedidos
GROUP BY motivo_saida
ORDER BY COUNT(*) DESC;
