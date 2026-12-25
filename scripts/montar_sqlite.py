"""
Limpa os dados brutos e monta o banco SQLite usado no SQL e no notebook.

As regras são as mesmas aplicadas no Power Query do relatório, para que os
números do SQL, do Python e do Power BI possam ser comparados.

Como rodar, depois de gerar_dados.py:
    python scripts/montar_sqlite.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados" / "brutos"
DESTINO = RAIZ / "dados" / "meia_ponte.db"


def ler(arquivo):
    """Lê tudo como texto, para não perder zeros à esquerda nem trocar dia e mês."""
    return pd.read_csv(BRUTOS / arquivo, sep=";", dtype=str, encoding="utf-8-sig")


def numero(coluna):
    return pd.to_numeric(coluna.str.replace(",", ".", regex=False))


resumo = {}

# Efetivo mensal: a competência "mm/aaaa" vira o último dia do mês
e = ler("efetivo_mensal.csv")
e["competencia"] = pd.to_datetime("01/" + e["competencia"], format="%d/%m/%Y") + pd.offsets.MonthEnd(0)
e["salario"], e["horas_previstas"] = numero(e["salario"]), numero(e["horas_previstas"])
# Quem está de férias continua no quadro; só o desligado deixa de contar
e["ativo_fim_mes"] = (e["situacao_fim_mes"] != "Desligado").astype(int)

# Funcionários
f = ler("funcionarios.csv")
resumo["cadastros repetidos"] = int(f.duplicated().sum())
f = f.drop_duplicates()
f["nome"] = f["nome"].str.strip().str.title()
f["cargo"] = f["cargo"].replace({"Aux. de Limpeza": "Auxiliar de Limpeza", "PORTEIRO": "Porteiro",
                                 "Aux. Carga e Descarga": "Auxiliar de Carga e Descarga"})
for col in ["data_nascimento", "data_admissao", "data_desligamento"]:
    f[col] = pd.to_datetime(f[col], format="%d/%m/%Y")
f["distancia_km"] = numero(f["distancia_km"])
# Desligamento anterior à admissão: o ano foi digitado errado. A folha mostra o
# último mês da pessoa, então o ano certo pode ser provado e a data é corrigida.
ultimo_mes = f["matricula"].map(e.groupby("matricula")["competencia"].max())
errada = f["data_desligamento"] < f["data_admissao"]
f.loc[errada, "data_desligamento"] = [
    d.replace(year=u.year) for d, u in zip(f.loc[errada, "data_desligamento"], ultimo_mes[errada])]
resumo["datas de desligamento corrigidas"] = int(errada.sum())
f["motivo_saida"] = f["motivo_saida"].where(f["motivo_saida"].notna() | f["data_desligamento"].isna(), "Não informado")
f["dias_de_casa"] = (f["data_desligamento"] - f["data_admissao"]).dt.days

# Ausências
a = ler("ausencias.csv")
resumo["ausências repetidas"] = int(a.duplicated().sum())
a = a.drop_duplicates()
a["matricula"] = a["matricula"].str.zfill(5)
# Datas em dois formatos. Cada um é convertido à parte: pedir ao Pandas para adivinhar
# (format="mixed" com dayfirst=True) trocaria dia e mês em datas como 2024-03-05.
com_barra = a["data_inicio"].str.contains("/")
a["data_inicio"] = pd.to_datetime(a["data_inicio"].where(com_barra), format="%d/%m/%Y").fillna(
    pd.to_datetime(a["data_inicio"].where(~com_barra), format="%Y-%m-%d"))
a["tipo_ausencia"] = a["tipo_ausencia"].str.strip().str.capitalize().replace({"Atestado medico": "Atestado médico"})
a["dias"], a["horas"] = numero(a["dias"]), numero(a["horas"])
# Nenhuma jornada passa de 12 horas por dia. Acima disso, as horas foram digitadas 10 vezes maiores.
alta = a["horas"] > a["dias"] * 12
a.loc[alta, "horas"] /= 10
resumo["horas corrigidas"] = int(alta.sum())
# Ausência depois do desligamento não existe: a pessoa já não tinha contrato
saida = a["matricula"].map(f.set_index("matricula")["data_desligamento"])
depois = a["data_inicio"] > saida
a = a[~depois]
resumo["ausências depois da saída, removidas"] = int(depois.sum())

# Cadastros
p, c, g = ler("postos.csv"), ler("cargos.csv"), ler("gestores.csv")
p["cidade"] = p["cidade"].replace({"Aparecida de Goiania": "Aparecida de Goiânia"})
p["vagas_contratadas"] = numero(p["vagas_contratadas"])
for col in c.columns[1:]:
    c[col] = numero(c[col])
c["custo_reposicao"] = c.filter(like="custo_").sum(axis=1)

DESTINO.unlink(missing_ok=True)
with sqlite3.connect(DESTINO) as con:
    for nome, tabela in [("funcionarios", f), ("efetivo_mensal", e), ("ausencias", a),
                         ("postos", p), ("cargos", c), ("gestores", g)]:
        for col in tabela.select_dtypes("datetime").columns:
            tabela[col] = tabela[col].dt.strftime("%Y-%m-%d")
        tabela.to_sql(nome, con, index=False)
con.close()

print(f"Banco criado em {DESTINO}")
for item, total in resumo.items():
    print(f"  {item}: {total}")
