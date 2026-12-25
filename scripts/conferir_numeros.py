"""
Gera docs/numeros_de_conferencia.md com os totais calculados em SQL.

Servem para conferir o painel: cada número deve bater com a medida de mesmo
nome no Power BI, usando os mesmos filtros.

Como rodar, depois de montar_sqlite.py:
    python scripts/conferir_numeros.py
"""

import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Resume cada tabela pelas mesmas chaves antes de juntar, para não multiplicar linhas
CONSULTA = """
WITH e AS (
    SELECT {chave} AS chave, SUM(e.ativo_fim_mes) / 12.0 AS efetivo, SUM(e.horas_previstas) AS horas
    FROM efetivo_mensal e JOIN funcionarios f USING (matricula)
    JOIN postos p ON p.cod_posto = f.cod_posto JOIN gestores g USING (cod_gestor)
    WHERE strftime('%Y', e.competencia) = '{ano}' GROUP BY 1
), s AS (
    SELECT {chave} AS chave, COUNT(*) AS saidas, SUM(c.custo_reposicao) AS custo,
           SUM(f.dias_de_casa <= 90) AS iniciais
    FROM funcionarios f JOIN cargos c USING (cargo)
    JOIN postos p USING (cod_posto) JOIN gestores g USING (cod_gestor)
    WHERE strftime('%Y', f.data_desligamento) = '{ano}' GROUP BY 1
), a AS (
    SELECT {chave} AS chave, SUM(a.horas) AS horas
    FROM ausencias a JOIN funcionarios f USING (matricula)
    JOIN postos p USING (cod_posto) JOIN gestores g USING (cod_gestor)
    WHERE strftime('%Y', a.data_inicio) = '{ano}' GROUP BY 1
)
SELECT e.chave, e.efetivo, COALESCE(s.saidas, 0), 100.0 * COALESCE(s.saidas, 0) / e.efetivo,
       COALESCE(s.custo, 0), COALESCE(s.iniciais, 0), 100.0 * COALESCE(a.horas, 0) / e.horas
FROM e LEFT JOIN s USING (chave) LEFT JOIN a USING (chave) ORDER BY 1
"""
VISOES = [
    ("Total de 2024", "Ano", "'2024'", 2024),
    ("Total de 2025", "Ano", "'2025'", 2025),
    ("Gestores em 2025", "Gestor", "g.nome_gestor", 2025),
    ("Cargos em 2025", "Cargo", "f.cargo", 2025),
    ("Postos em 2025", "Posto", "p.nome_posto", 2025),
]


def br(valor, casas):
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


texto = ["# Números de conferência", "",
         "Calculados em SQL sobre `dados/meia_ponte.db`. Compare com as medidas do Power BI, usando os mesmos filtros.", ""]
with sqlite3.connect(RAIZ / "dados" / "meia_ponte.db") as con:
    for titulo, rotulo, chave, ano in VISOES:
        texto += [f"## {titulo}", "",
                  f"| {rotulo} | Efetivo Médio | Desligamentos | Turnover % | Custo de Reposição (R$) | Saídas até 90 Dias | Absenteísmo % |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for nome, efetivo, saidas, turnover, custo, iniciais, absent in con.execute(CONSULTA.format(chave=chave, ano=ano)):
            texto.append(f"| {nome} | {br(efetivo, 1)} | {saidas} | {br(turnover, 1)} | {br(custo, 0)} | {iniciais} | {br(absent, 1)} |")
        texto.append("")
    texto += ["## Desligamentos esperados e índice ajustado", "",
              "| Ano | Gestor | Desligamentos | Desligamentos Esperados | Índice Ajustado |", "| --- | --- | ---: | ---: | ---: |"]
    for ano, nome, _, obs, esp, indice in con.execute((RAIZ / "sql" / "05_gestor_observado_e_esperado.sql").read_text(encoding="utf-8")):
        texto.append(f"| {ano} | {nome} | {obs} | {br(esp, 1)} | {br(indice, 2)} |")
con.close()

destino = RAIZ / "docs" / "numeros_de_conferencia.md"
destino.parent.mkdir(exist_ok=True)
destino.write_text("\n".join(texto) + "\n", encoding="utf-8")
print(f"Conferência salva em {destino}")
