-- Pergunta: quais equipes mais faltam?
-- Absenteísmo = horas de ausência / horas previstas na escala. Férias ficam fora das previstas.
WITH previstas AS (
    SELECT p.cod_gestor, strftime('%Y', e.competencia) AS ano, SUM(e.horas_previstas) AS horas
    FROM efetivo_mensal AS e
    JOIN postos AS p ON p.cod_posto = e.cod_posto
    GROUP BY 1, 2
),
ausentes AS (
    SELECT p.cod_gestor, strftime('%Y', a.data_inicio) AS ano, SUM(a.horas) AS horas,
           SUM(CASE WHEN a.tipo_ausencia = 'Falta injustificada' THEN a.horas ELSE 0 END) AS horas_injustificadas
    FROM ausencias AS a
    JOIN funcionarios AS f ON f.matricula = a.matricula
    JOIN postos AS p       ON p.cod_posto = f.cod_posto
    GROUP BY 1, 2
)
SELECT g.nome_gestor, pr.ano,
       ROUND(100.0 * au.horas / pr.horas, 1)                AS absenteismo_pct,
       ROUND(100.0 * au.horas_injustificadas / pr.horas, 1) AS injustificadas_pct
FROM previstas AS pr
JOIN ausentes AS au ON au.cod_gestor = pr.cod_gestor AND au.ano = pr.ano
JOIN gestores AS g  ON g.cod_gestor = pr.cod_gestor
ORDER BY pr.ano, absenteismo_pct DESC;
