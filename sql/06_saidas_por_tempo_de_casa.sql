-- Pergunta: em que momento da vida na empresa as pessoas saem?
SELECT strftime('%Y', data_desligamento) AS ano,
       CASE
           WHEN dias_de_casa <= 90  THEN '1. Até 90 dias'
           WHEN dias_de_casa <= 180 THEN '2. De 91 a 180 dias'
           WHEN dias_de_casa <= 365 THEN '3. De 181 a 365 dias'
           ELSE '4. Mais de 1 ano'
       END                               AS tempo_de_casa,
       COUNT(*)                          AS desligamentos,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY strftime('%Y', data_desligamento)), 1) AS pct_do_ano
FROM funcionarios
WHERE data_desligamento IS NOT NULL
GROUP BY 1, 2
ORDER BY 1, 2;
