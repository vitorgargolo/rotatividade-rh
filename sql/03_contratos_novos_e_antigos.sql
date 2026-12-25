-- Pergunta: o aumento veio da operação que já existia ou dos contratos iniciados em 2025?
-- CASE separa os postos em dois grupos. É a mesma ideia de comparar "mesmas lojas" no varejo.
WITH grupo AS (
    SELECT cod_posto,
           CASE WHEN data_inicio_contrato >= '2025-01-01' THEN 'Iniciado em 2025' ELSE 'Já existia' END AS contrato
    FROM postos
),
efetivo AS (
    SELECT g.contrato, strftime('%Y', e.competencia) AS ano, SUM(e.ativo_fim_mes) / 12.0 AS efetivo_medio
    FROM efetivo_mensal AS e
    JOIN grupo AS g ON g.cod_posto = e.cod_posto
    GROUP BY 1, 2
),
saidas AS (
    SELECT g.contrato, strftime('%Y', f.data_desligamento) AS ano, COUNT(*) AS desligamentos
    FROM funcionarios AS f
    JOIN grupo AS g ON g.cod_posto = f.cod_posto
    WHERE f.data_desligamento IS NOT NULL
    GROUP BY 1, 2
)
SELECT e.contrato, e.ano,
       ROUND(e.efetivo_medio, 1)                           AS efetivo_medio,
       s.desligamentos,
       ROUND(100.0 * s.desligamentos / e.efetivo_medio, 1) AS turnover_pct
FROM efetivo AS e
JOIN saidas AS s ON s.contrato = e.contrato AND s.ano = e.ano
ORDER BY e.contrato DESC, e.ano;
