-- Pergunta: a rotatividade aumentou de 2024 para 2025, e quanto custou repor as pessoas?
-- Turnover = desligamentos do ano / efetivo médio (média dos 12 fechamentos de mês).
-- Cada CTE resume uma tabela antes do JOIN, para uma não multiplicar as linhas da outra.
WITH efetivo AS (
    SELECT strftime('%Y', competencia) AS ano,
           SUM(ativo_fim_mes) / 12.0   AS efetivo_medio
    FROM efetivo_mensal
    GROUP BY ano
),
saidas AS (
    SELECT strftime('%Y', f.data_desligamento) AS ano,
           COUNT(*)                            AS desligamentos,
           SUM(c.custo_reposicao)              AS custo_reposicao
    FROM funcionarios AS f
    JOIN cargos AS c ON c.cargo = f.cargo
    WHERE f.data_desligamento IS NOT NULL
    GROUP BY 1
)
SELECT e.ano,
       ROUND(e.efetivo_medio, 1)                           AS efetivo_medio,
       s.desligamentos,
       ROUND(100.0 * s.desligamentos / e.efetivo_medio, 1) AS turnover_pct,
       s.custo_reposicao
FROM efetivo AS e
JOIN saidas AS s ON s.ano = e.ano
ORDER BY e.ano;
