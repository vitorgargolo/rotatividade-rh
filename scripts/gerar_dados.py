"""
Gera a base fictícia do projeto: Meia Ponte Serviços Terceirizados.

Cria 6 arquivos CSV (separador ";" e decimal ",", padrão brasileiro) em
dados/brutos: funcionarios, efetivo_mensal, ausencias, postos, cargos e gestores.

A simulação trabalha por vaga. Cada vaga de um posto é ocupada por uma pessoa;
quando ela sai, a vaga fica aberta por alguns dias e outra pessoa é admitida.
A chance de saída depende de cargo, tempo de casa, gestor, distância e turno.
No fim, o script inclui os problemas de qualidade tratados na limpeza.

Como rodar, dentro da pasta do projeto:
    pip install -r requirements.txt
    python scripts/gerar_dados.py

A semente aleatória é fixa (SEED), então o resultado é sempre o mesmo.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 2024
rng = np.random.default_rng(SEED)

PASTA_SAIDA = Path(__file__).resolve().parent.parent / "dados" / "brutos"
PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

INICIO, FIM = pd.Timestamp("2024-01-01"), pd.Timestamp("2025-12-31")
DIA = pd.Timedelta(days=1)
FERIADOS = set(pd.to_datetime([
    "2024-01-01", "2024-03-29", "2024-04-21", "2024-05-01", "2024-05-30", "2024-09-07", "2024-10-12",
    "2024-11-02", "2024-11-15", "2024-11-20", "2024-12-25",
    "2025-01-01", "2025-04-18", "2025-04-21", "2025-05-01", "2025-06-19", "2025-09-07", "2025-10-12",
    "2025-11-02", "2025-11-15", "2025-11-20", "2025-12-25"]))


def cnpj_valido(base12: str) -> str:
    """Calcula os 2 dígitos verificadores e devolve o CNPJ formatado."""

    def digito(numeros, pesos):
        resto = sum(int(n) * p for n, p in zip(numeros, pesos)) % 11
        return "0" if resto < 2 else str(11 - resto)

    p1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    d1 = digito(base12, p1)
    s = base12 + d1 + digito(base12 + d1, [6] + p1)
    return f"{s[:2]}.{s[2:5]}.{s[5:8]}/{s[8:12]}-{s[12:]}"


# ---------------------------------------------------------------------------
# Cargos: salário de 2025, custo de repor uma pessoa e risco relativo de saída
# ---------------------------------------------------------------------------
cargos = pd.DataFrame(
    [
        ("Auxiliar de Limpeza", 1590, 320, 140, 260, 330, 1150, 1.00),
        ("Auxiliar de Limpeza Hospitalar", 1680, 340, 210, 380, 560, 1290, 1.35),
        ("Auxiliar de Carga e Descarga", 1760, 330, 190, 340, 380, 1360, 1.75),
        ("Porteiro", 1820, 360, 140, 290, 420, 1330, 0.75),
        ("Recepcionista", 1780, 380, 140, 270, 450, 1280, 0.70),
        ("Copeiro", 1600, 320, 150, 250, 330, 1160, 0.75),
        ("Jardineiro", 1850, 340, 180, 330, 360, 1220, 0.65),
        ("Encarregado de Equipe", 2650, 620, 140, 290, 900, 1650, 0.35),
    ],
    columns=["cargo", "salario_base_2025", "custo_recrutamento", "custo_exames", "custo_uniforme_epi",
             "custo_treinamento", "custo_cobertura_vaga", "risco"],
).set_index("cargo")

# ---------------------------------------------------------------------------
# Gestores e postos (locais onde a equipe trabalha)
# ---------------------------------------------------------------------------
gestores = pd.DataFrame(
    [
        ("G01", "Marlene Siqueira", "2015-04-06"),
        ("G02", "Rogério Fontes", "2017-08-14"),
        ("G03", "Cláudia Nogueira", "2018-02-05"),
        ("G04", "Wagner Pacheco", "2022-10-03"),
        ("G05", "Simone Tavares", "2019-06-10"),
        ("G06", "Adilson Mota", "2020-01-20"),
    ],
    columns=["cod_gestor", "nome_gestor", "data_inicio_gestao"],
)
risco_gestor = {"G01": 0.85, "G02": 1.0, "G03": 0.9, "G04": 2.0, "G05": 0.95, "G06": 1.0}

AL, AH, CD, PO, RE, CO, JA, EN = cargos.index
# posto, segmento, cidade, gestor, início do contrato, vagas por cargo
lista_postos = [
    ("Condomínio Parque das Seriemas", "Condomínio", "Goiânia", "G01", "2016-03-01", {AL: 8, PO: 10, JA: 2, EN: 1}),
    ("Condomínio Alto do Pequizeiro", "Condomínio", "Goiânia", "G01", "2018-07-02", {AL: 6, PO: 8, JA: 2, EN: 1}),
    ("Faculdade Ipê Branco", "Educação", "Aparecida de Goiânia", "G01", "2019-02-04", {AL: 17, PO: 4, RE: 4, JA: 1, EN: 1}),
    ("Edifício Lobeira Office", "Escritório", "Goiânia", "G01", "2017-05-02", {AL: 7, RE: 4, PO: 4, CO: 3}),
    ("CD Jatobá Logística", "Logística", "Aparecida de Goiânia", "G02", "2020-09-01", {CD: 20, AL: 4, PO: 4, EN: 1}),
    ("CD Rota do Tamanduá", "Logística", "Hidrolândia", "G02", "2025-02-03", {CD: 22, AL: 4, PO: 4, EN: 1}),
    ("Hospital Vereda Clara", "Saúde", "Goiânia", "G02", "2019-11-04", {AH: 20, RE: 4, CO: 3, EN: 1}),
    ("Indústria Lavras do Cerrado", "Indústria", "Anápolis", "G02", "2021-04-05", {AL: 9, CD: 5, PO: 4}),
    ("Colégio Bem-te-vi do Lago", "Educação", "Goiânia", "G03", "2018-01-15", {AL: 11, PO: 3, CO: 3, RE: 1}),
    ("Clínica Riacho Sereno", "Saúde", "Goiânia", "G03", "2021-08-02", {AH: 9, RE: 5, CO: 1}),
    ("Centro Comercial Vale do Baru", "Comércio", "Trindade", "G03", "2020-03-02", {AL: 14, PO: 6, JA: 1, EN: 1}),
    ("Edifício Cagaita Business", "Escritório", "Goiânia", "G03", "2022-06-01", {AL: 8, RE: 4, PO: 4, CO: 2}),
    ("Hospital Colinas do Araçá", "Saúde", "Aparecida de Goiânia", "G04", "2021-02-01", {AH: 22, RE: 4, CO: 3, EN: 1}),
    ("CD Buritizal", "Logística", "Aparecida de Goiânia", "G04", "2022-11-01", {CD: 14, AL: 3, PO: 3, EN: 1}),
    ("Centro Comercial Mangabeira", "Comércio", "Aparecida de Goiânia", "G04", "2021-10-04", {AL: 16, PO: 5, EN: 1}),
    ("Indústria Pedra Canga", "Indústria", "Senador Canedo", "G04", "2023-03-01", {AL: 10, CD: 4, PO: 3}),
    ("Escola Técnica Murici", "Educação", "Aparecida de Goiânia", "G05", "2020-02-03", {AL: 12, PO: 4, RE: 2, EN: 1}),
    ("Laboratório Água Limpa", "Saúde", "Goiânia", "G05", "2019-09-02", {AH: 9, RE: 4}),
    ("Condomínio Morada dos Tucanos", "Condomínio", "Senador Canedo", "G05", "2022-05-02", {AL: 6, PO: 8, JA: 3}),
    ("Unidade Médica Flor de Caliandra", "Saúde", "Goiânia", "G05", "2025-03-03", {AH: 13, RE: 3, CO: 2, EN: 1}),
    ("Sede Administrativa Gabiroba", "Escritório", "Goiânia", "G06", "2017-10-02", {AL: 9, RE: 3, PO: 4, CO: 3}),
    ("CD Trilha do Lobo", "Logística", "Goianira", "G06", "2021-06-01", {CD: 11, AL: 2, PO: 3, EN: 1}),
    ("Indústria Serra do Angico", "Indústria", "Anápolis", "G06", "2020-10-05", {AL: 11, PO: 4, JA: 1, EN: 1}),
    ("Centro Comercial Aroeira", "Comércio", "Goiânia", "G06", "2023-08-01", {AL: 10, PO: 4, RE: 1}),
]
postos = pd.DataFrame([p[:5] for p in lista_postos],
                      columns=["nome_posto", "segmento", "cidade", "cod_gestor", "data_inicio_contrato"])
postos.insert(0, "cod_posto", [f"P{i:02d}" for i in range(1, len(postos) + 1)])
postos.insert(2, "cnpj_cliente", [cnpj_valido(f"{31450000 + 137911 * i:08d}0001") for i in range(len(postos))])
postos["vagas_contratadas"] = [sum(p[5].values()) for p in lista_postos]

# ---------------------------------------------------------------------------
# Pessoas
# ---------------------------------------------------------------------------
NOMES = {
    "F": "Adriana Aline Amanda Ana Beatriz Bruna Camila Carla Cristiane Daniela Débora Edna Elaine Eliane Fabiana "
         "Fernanda Flávia Gabriela Gisele Ivone Jaqueline Jéssica Joana Juliana Kelly Larissa Letícia Lucimar Luana "
         "Márcia Maria Marta Natália Neide Patrícia Priscila Raquel Regina Renata Rosana Sandra Silvana Sônia Tatiane "
         "Teresa Valéria Vanessa Vera".split(),
    "M": "Adriano Alan Alex Anderson André Antônio Bruno Carlos César Cleiton Daniel Davi Diego Douglas Edson Eduardo "
         "Elias Fábio Felipe Fernando Francisco Gilberto Gustavo Henrique Igor Ivan Jair João Jonas Jorge José Júlio "
         "Leandro Lucas Luciano Luiz Marcelo Márcio Marcos Mateus Maurício Paulo Pedro Rafael Renato Ricardo Rodrigo "
         "Sérgio Tiago Valdir Vinícius".split(),
}
SOBRENOMES = ("Almeida Alves Araújo Barbosa Barros Batista Borges Campos Cardoso Carvalho Castro Correia Costa Cunha "
              "Dias Duarte Farias Ferreira Freitas Gomes Gonçalves Lima Lopes Macedo Machado Marques Martins Melo "
              "Mendes Miranda Monteiro Moraes Moreira Nascimento Nunes Oliveira Pereira Pinto Ramos Reis Ribeiro Rocha "
              "Rodrigues Santana Santos Silva Soares Sousa Teixeira Vieira Xavier").split()
prob_mulher = {AL: 0.72, AH: 0.78, CD: 0.06, PO: 0.15, RE: 0.82, CO: 0.85, JA: 0.05, EN: 0.45}
usados = set()


def novo_nome(sexo):
    while True:
        a, b = rng.choice(SOBRENOMES, 2, replace=False)
        nome = f"{rng.choice(NOMES[sexo])} {a} {b}"
        if nome not in usados:
            usados.add(nome)
            return nome


def risco_tempo_casa(dias):
    if dias < 90:
        return 2.7
    if dias < 180:
        return 1.5
    return 1.0 if dias < 365 else 0.58


def dia_de_semana(data):
    while data.weekday() > 4 or data in FERIADOS:
        data += DIA
    return data


def sortear_saida(admissao, inicio, risco):
    """Percorre blocos de 15 dias e sorteia se a pessoa sai em cada um."""
    data = inicio
    while data <= FIM:
        if rng.random() < 0.0145 * risco * risco_tempo_casa((data - admissao).days):
            return dia_de_semana(data + DIA * int(rng.integers(0, 15)))
        data += 15 * DIA
    return None


pessoas = []
for posto, dados in zip(postos.itertuples(), lista_postos):
    contrato = pd.Timestamp(posto.data_inicio_contrato)
    for cargo, vagas in dados[5].items():
        for vaga in range(vagas):
            escala = "12x36" if cargo == PO or (cargo == AH and vaga % 2 == 0) else "44h semanais"
            turno = "Noturno" if escala == "12x36" and vaga % 4 in (0, 1) else "Diurno"
            if contrato < INICIO:
                # quem já estava na empresa em 01/01/2024
                casa = min(rng.exponential(780) + 3, (INICIO - contrato).days)
                admissao, inicio = dia_de_semana(INICIO - DIA * int(casa)), INICIO
                admissao = min(admissao, pd.Timestamp("2023-12-28"))
            else:
                admissao = inicio = contrato
            while admissao <= FIM:
                distancia = float(np.clip(rng.gamma(2.6, 4.2), 0.8, 45))
                risco = cargos.risco[cargo] * risco_gestor[posto.cod_gestor]
                risco *= (1.4 if distancia > 15 else 0.9) * (1.15 if turno == "Noturno" else 1)
                saida = sortear_saida(admissao, inicio, risco)
                tipo = motivo = None
                if saida is not None:
                    casa = (saida - admissao).days
                    if casa <= 90 and rng.random() < 0.45:
                        # contrato de experiência: 45 dias, renovável por mais 45
                        fim_exp = admissao + DIA * (44 if casa < 45 else 89)
                        if fim_exp >= INICIO:
                            saida, tipo = fim_exp, "Término do contrato de experiência"
                    if tipo is None:
                        tipo = rng.choice(["Pedido de demissão", "Dispensa sem justa causa", "Dispensa por justa causa"],
                                          p=[0.64, 0.31, 0.05])
                    if saida > FIM:
                        saida = tipo = None
                if tipo == "Pedido de demissão" and rng.random() < 0.86:
                    pesos = np.array([22, 20, 17, 11, 19, 11], float)
                    if distancia > 15:
                        pesos[0] *= 2.6
                    if posto.cod_gestor == "G04":
                        pesos[3] *= 5
                    motivo = rng.choice(["Distância ou transporte", "Salário e benefícios", "Escala de trabalho",
                                         "Relação com a liderança", "Outra proposta de emprego", "Motivo pessoal"],
                                        p=pesos / pesos.sum())
                sexo = "F" if rng.random() < prob_mulher[cargo] else "M"
                nascimento = admissao - DIA * int(np.clip(rng.normal(35, 10), 18.2, 60) * 365.25)
                pessoas.append(dict(
                    nome=novo_nome(sexo), sexo=sexo, data_nascimento=nascimento, distancia_km=round(distancia, 1),
                    cargo=cargo, cod_posto=posto.cod_posto, escala=escala, turno=turno, data_admissao=admissao,
                    data_desligamento=saida, tipo_desligamento=tipo, motivo_saida=motivo, cod_gestor=posto.cod_gestor))
                if saida is None:
                    break
                admissao = inicio = dia_de_semana(saida + DIA * int(rng.integers(4, 24)))

f = pd.DataFrame(pessoas).sort_values("data_admissao", kind="stable").reset_index(drop=True)
f.insert(0, "matricula", [f"{i:05d}" for i in range(1041, 1041 + len(f))])

# ---------------------------------------------------------------------------
# Efetivo mensal (uma linha por pessoa e mês) e ausências
# ---------------------------------------------------------------------------
fim_mes = pd.date_range(INICIO, FIM, freq="ME")
efetivo, ausencias = [], []
for i, p in enumerate(f.itertuples()):
    saida = p.data_desligamento if pd.notna(p.data_desligamento) else None
    mes_ferias = int(rng.integers(1, 13))
    for ultimo in fim_mes:
        primeiro = ultimo.replace(day=1)
        de, ate = max(primeiro, p.data_admissao), min(ultimo, saida or ultimo)
        if de > ate:
            continue
        completo = de == primeiro and ate == ultimo
        ferias = completo and ultimo.month == mes_ferias and (primeiro - p.data_admissao).days >= 365
        dias = pd.date_range(de, ate)
        if p.escala == "12x36":
            jornada = {d: 12.0 for d in dias if (d.toordinal() + i) % 2 == 0}
        else:
            jornada = {d: (4.0 if d.weekday() == 5 else 8.0) for d in dias if d.weekday() < 6 and d not in FERIADOS}
        previstas = 0.0 if ferias else sum(jornada.values())
        reajuste = 1.0 if ultimo.year == 2025 else 1 / 1.06
        efetivo.append(dict(
            competencia=ultimo, matricula=p.matricula, cod_posto=p.cod_posto,
            salario=max(round(cargos.salario_base_2025[p.cargo] * reajuste, 2), 1412.0),
            horas_previstas=previstas, situacao_fim_mes="Desligado" if saida and saida <= ultimo else ("Férias" if ferias else "Ativo")))
        if not previstas:
            continue
        # frequência de ausências: gestor, turno e proximidade de um pedido de demissão
        taxa = 0.42 * len(jornada) / (15 if p.escala == "12x36" else 25)
        taxa *= {"G04": 1.45, "G01": 0.85}.get(p.cod_gestor, 1.0) * (1.2 if p.turno == "Noturno" else 1)
        if p.tipo_desligamento == "Pedido de demissão" and (saida - ultimo).days < 45:
            taxa *= 2.3
        livres = list(jornada)
        for _ in range(rng.poisson(taxa)):
            if not livres:
                break
            tipo = rng.choice(["Falta injustificada", "Atestado médico", "Falta justificada"], p=[0.46, 0.44, 0.10])
            peso = np.array([1.9 if d.weekday() == 0 and tipo == "Falta injustificada" else 1.0 for d in livres])
            k = int(rng.choice(len(livres), p=peso / peso.sum()))
            n = int(rng.choice([1, 2, 3, 5, 7, 10], p=[0.36, 0.24, 0.18, 0.12, 0.06, 0.04])) if tipo == "Atestado médico" else 1
            usados_dias = livres[k:k + n]
            ausencias.append(dict(matricula=p.matricula, data_inicio=usados_dias[0], tipo_ausencia=tipo,
                                  dias=len(usados_dias), horas=sum(jornada[d] for d in usados_dias)))
            livres = livres[:k] + livres[k + n:]
e = pd.DataFrame(efetivo).sort_values(["competencia", "matricula"], kind="stable").reset_index(drop=True)
a = pd.DataFrame(ausencias).sort_values(["data_inicio", "matricula"], kind="stable").reset_index(drop=True)

# ---------------------------------------------------------------------------
# Problemas de qualidade propositais
# ---------------------------------------------------------------------------
br, iso = "%d/%m/%Y", "%Y-%m-%d"
sorteio = lambda tabela, n: rng.choice(len(tabela), n, replace=False)

# 1. Ausências lançadas depois do desligamento
sairam = f[f.data_desligamento.notna() & (f.data_desligamento < FIM - 40 * DIA)]
extra = sairam.iloc[sorteio(sairam, 18)]
fantasmas = pd.DataFrame(dict(matricula=extra.matricula, data_inicio=[d + DIA * int(rng.integers(3, 30)) for d in extra.data_desligamento],
                              tipo_ausencia="Falta injustificada", dias=1, horas=8.0))
a = pd.concat([a, fantasmas]).sort_values(["data_inicio", "matricula"], kind="stable").reset_index(drop=True)
a.insert(0, "id_ausencia", range(1, len(a) + 1))

# 2. Horas digitadas 10 vezes maiores
a.loc[sorteio(a, 14), "horas"] *= 10
# 3. Datas em dois formatos
mistura = rng.random(len(a)) < 0.25
a["data_inicio"] = np.where(mistura, a.data_inicio.dt.strftime(br), a.data_inicio.dt.strftime(iso))
# 4. Matrícula sem os zeros à esquerda
sem_zero = rng.random(len(a)) < 0.12
a["matricula"] = np.where(sem_zero, a.matricula.str.lstrip("0"), a.matricula)
# 5. Tipo de ausência com grafias diferentes
troca = rng.random(len(a))
a["tipo_ausencia"] = np.where((a.tipo_ausencia == "Atestado médico") & (troca < 0.15), "ATESTADO MEDICO", a.tipo_ausencia)
a["tipo_ausencia"] = np.where((a.tipo_ausencia == "Falta injustificada") & (troca < 0.08), "falta injustificada ", a.tipo_ausencia)
# 6. Linhas repetidas
a = pd.concat([a, a.iloc[sorteio(a, 96)]]).sort_values("id_ausencia", kind="stable")

# 7. Ano do desligamento digitado errado: a data fica anterior à admissão
curtos = f[f.data_desligamento.notna() & ((f.data_desligamento - f.data_admissao).dt.days < 300)
           & (f.data_desligamento >= "2025-02-01")]
errados = curtos.index[sorteio(curtos, 7)]
f.loc[errados, "data_desligamento"] = [d.replace(year=d.year - 1) for d in f.loc[errados, "data_desligamento"]]
for col in ["data_nascimento", "data_admissao", "data_desligamento"]:
    f[col] = f[col].dt.strftime(br)
# 8. Cargo com grafias diferentes
troca = rng.random(len(f))
f["cargo"] = np.where((f.cargo == AL) & (troca < 0.10), "Aux. de Limpeza", f.cargo)
f["cargo"] = np.where((f.cargo == PO) & (troca < 0.12), "PORTEIRO", f.cargo)
f["cargo"] = np.where((f.cargo == CD) & (troca < 0.10), "Aux. Carga e Descarga", f.cargo)
# 9. Nomes com espaço sobrando e em maiúsculas
idx = sorteio(f, 40)
f.loc[idx, "nome"] = [("  " + n.upper()) for n in f.loc[idx, "nome"]]
# 10. Cadastros repetidos
f = pd.concat([f, f.iloc[sorteio(f, 9)]]).sort_values("matricula", kind="stable")

e["competencia"] = e.competencia.dt.strftime("%m/%Y")
postos.loc[postos.cod_posto == "P05", "cidade"] = "Aparecida de Goiania"

saida = {"sep": ";", "decimal": ",", "index": False, "encoding": "utf-8-sig", "lineterminator": "\n"}
f.drop(columns="cod_gestor").to_csv(PASTA_SAIDA / "funcionarios.csv", **saida)
e.to_csv(PASTA_SAIDA / "efetivo_mensal.csv", **saida)
a.to_csv(PASTA_SAIDA / "ausencias.csv", **saida)
postos.to_csv(PASTA_SAIDA / "postos.csv", **saida)
cargos.drop(columns="risco").reset_index().to_csv(PASTA_SAIDA / "cargos.csv", **saida)
gestores.to_csv(PASTA_SAIDA / "gestores.csv", **saida)
print(f"{len(f):,} funcionários, {len(e):,} linhas de efetivo e {len(a):,} ausências em {PASTA_SAIDA}")
