-- Pergunta: o gestor perde mais gente porque tem cargos difíceis ou porque perde acima do normal?
-- Esperado = efetivo do gestor em cada cargo x turnover médio da empresa naquele cargo e ano.
-- Índice = observado / esperado. Perto de 1, a equipe se comporta como a média dos mesmos cargos.
WITH base AS (
    SELECT strftime('%Y', e.competencia) AS ano, p.cod_gestor, f.cargo,
           SUM(e.ativo_fim_mes) / 12.0   AS efetivo_medio
    FROM efetivo_mensal AS e
    JOIN funcionarios AS f ON f.matricula = e.matricula
    JOIN postos AS p       ON p.cod_posto = e.cod_posto
    GROUP BY 1, 2, 3
),
saidas AS (
    SELECT strftime('%Y', f.data_desligamento) AS ano, p.cod_gestor, f.cargo, COUNT(*) AS desligamentos
    FROM funcionarios AS f
    JOIN postos AS p ON p.cod_posto = f.cod_posto
    WHERE f.data_desligamento IS NOT NULL
    GROUP BY 1, 2, 3
),
uniao AS (
    SELECT b.*, COALESCE(s.desligamentos, 0) AS desligamentos
    FROM base AS b
    LEFT JOIN saidas AS s ON s.ano = b.ano AND s.cod_gestor = b.cod_gestor AND s.cargo = b.cargo
),
taxa_cargo AS (
    SELECT ano, cargo, SUM(desligamentos) / SUM(efetivo_medio) AS taxa
    FROM uniao
    GROUP BY ano, cargo
)
SELECT u.ano, g.nome_gestor,
       ROUND(100.0 * SUM(u.desligamentos) / SUM(u.efetivo_medio), 1)     AS turnover_pct,
       SUM(u.desligamentos)                                              AS observados,
       ROUND(SUM(u.efetivo_medio * t.taxa), 1)                           AS esperados,
       ROUND(SUM(u.desligamentos) / SUM(u.efetivo_medio * t.taxa), 2)    AS indice
FROM uniao AS u
JOIN taxa_cargo AS t ON t.ano = u.ano AND t.cargo = u.cargo
JOIN gestores AS g   ON g.cod_gestor = u.cod_gestor
GROUP BY u.ano, g.nome_gestor
ORDER BY u.ano, indice DESC;
