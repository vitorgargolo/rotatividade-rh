-- Pergunta: em quais postos de trabalho as saídas de 2025 se concentram?
-- LEFT JOIN mantém o posto mesmo que ninguém tenha saído dele.
-- A função de janela (OVER) calcula o percentual acumulado sem agrupar as linhas.
WITH efetivo AS (
    SELECT cod_posto, SUM(ativo_fim_mes) / 12.0 AS efetivo_medio
    FROM efetivo_mensal
    WHERE competencia BETWEEN '2025-01-01' AND '2025-12-31'
    GROUP BY cod_posto
),
saidas AS (
    SELECT cod_posto, COUNT(*) AS desligamentos
    FROM funcionarios
    WHERE data_desligamento BETWEEN '2025-01-01' AND '2025-12-31'
    GROUP BY cod_posto
)
SELECT p.nome_posto,
       g.nome_gestor,
       ROUND(e.efetivo_medio, 1)                                        AS efetivo_medio,
       COALESCE(s.desligamentos, 0)                                     AS desligamentos,
       ROUND(100.0 * COALESCE(s.desligamentos, 0) / e.efetivo_medio, 1) AS turnover_pct,
       ROUND(100.0 * SUM(COALESCE(s.desligamentos, 0)) OVER (ORDER BY COALESCE(s.desligamentos, 0) DESC, p.cod_posto)
             / SUM(COALESCE(s.desligamentos, 0)) OVER (), 1)            AS acumulado_pct
FROM postos AS p
JOIN gestores AS g ON g.cod_gestor = p.cod_gestor
JOIN efetivo AS e  ON e.cod_posto = p.cod_posto
LEFT JOIN saidas AS s ON s.cod_posto = p.cod_posto
ORDER BY desligamentos DESC, p.cod_posto;
