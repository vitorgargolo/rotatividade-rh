-- Pergunta: quais cargos mais perdem gente, e quanto custa repor uma pessoa em cada um?
WITH efetivo AS (
    SELECT f.cargo, SUM(e.ativo_fim_mes) / 12.0 AS efetivo_medio
    FROM efetivo_mensal AS e
    JOIN funcionarios AS f ON f.matricula = e.matricula
    WHERE e.competencia BETWEEN '2025-01-01' AND '2025-12-31'
    GROUP BY f.cargo
),
saidas AS (
    SELECT cargo, COUNT(*) AS desligamentos
    FROM funcionarios
    WHERE data_desligamento BETWEEN '2025-01-01' AND '2025-12-31'
    GROUP BY cargo
)
SELECT c.cargo,
       ROUND(e.efetivo_medio, 1)                                        AS efetivo_medio,
       COALESCE(s.desligamentos, 0)                                     AS desligamentos,
       ROUND(100.0 * COALESCE(s.desligamentos, 0) / e.efetivo_medio, 1) AS turnover_pct,
       c.custo_reposicao                                                AS custo_por_pessoa,
       c.custo_reposicao * COALESCE(s.desligamentos, 0)                 AS custo_total
FROM cargos AS c
JOIN efetivo AS e ON e.cargo = c.cargo
LEFT JOIN saidas AS s ON s.cargo = c.cargo
ORDER BY turnover_pct DESC;
