# Turnover e absenteísmo em uma empresa de serviços terceirizados

**Dois gestores têm turnover muito acima da média, mas só um deles tem um problema de gestão a investigar. Esta análise mostra como separar o efeito do cargo do efeito da equipe.**

Análise de dois anos de RH da Meia Ponte Serviços Terceirizados, uma empresa fictícia de Aparecida de Goiânia com cerca de 450 funcionários em 24 postos de trabalho. Empresa, pessoas e dados são fictícios.

![Prévia do painel: página Visão executiva](imagens/painel-1-visao-executiva.png)

## O problema

A empresa fornece limpeza, portaria, recepção e carga e descarga para outras empresas. Cada saída gera custo de recrutamento, exames, uniforme, treinamento e cobertura da vaga. As perguntas foram:

1. A rotatividade aumentou? Quanto custa?
2. Em quais postos, cargos e gestores ela se concentra?
3. Em que momento as pessoas saem, e por quê?
4. O que as faltas dizem sobre as saídas?

## O que os dados mostram

| Indicador | 2024 | 2025 |
| --- | ---: | ---: |
| Efetivo médio | 430,6 | 473,6 |
| Desligamentos | 172 | 211 |
| Turnover (desligamentos / efetivo médio) | 39,9% | 44,6% |
| Custo de reposição | R$ 427 mil | R$ 535 mil |
| Saídas em até 90 dias de casa | 46 | 78 |
| Absenteísmo | 3,7% | 3,7% |

- **O aumento veio dos contratos novos.** Nos postos que já existiam, o turnover ficou estável (39,9% e 40,4%). Nos dois contratos iniciados em 2025, foi de 86,4%.
- **Cinco dos 24 postos fazem 57% das saídas** de 2025, com 25% do efetivo.
- **Comparar gestores pelo turnover bruto engana.** Rogério Fontes tem 67,5%, mas cuida dos cargos que mais rodam: teve 68 saídas, e o esperado para os cargos dele era 64. Wagner Pacheco teve 77, contra 45 esperadas, e ficou 69% acima do esperado nos dois anos.
- **A liderança aparece nas entrevistas de saída.** É o motivo de 30% dos pedidos de demissão na equipe de Wagner Pacheco e de 7% nas demais.
- **Três em cada dez contratados saem em até 90 dias.** Entre quem mora a mais de 15 km do posto, são quatro em cada dez.
- **A ausência sobe antes do pedido de demissão:** 9,9% das horas no mês anterior à saída, contra 3,5% nos demais meses.

![Turnover e índice ajustado por gestor](imagens/02-gestores.png)

![Desligamentos por posto](imagens/01-saidas-por-posto.png)

![Desligamentos por tempo de casa](imagens/03-tempo-de-casa.png)

![Absenteísmo antes do pedido de demissão](imagens/04-ausencia-antes-da-saida.png)

## O painel

São 4 páginas com a mesma identidade: ameixa para o ano selecionado, lilás para o ano anterior e coral só para o que pede atenção. A borda em arcos lembra a ponte do nome da empresa. Clicar em uma barra filtra todos os outros quadros da página, e o título acompanha a seleção. Se um quadro ficar sem dados, uma mensagem explica o motivo.

| Onde se concentra | Quando e por que |
| --- | --- |
| ![Prévia da página Onde se concentra](imagens/painel-2-onde-se-concentra.png) | ![Prévia da página Quando e por que](imagens/painel-3-quando-e-por-que.png) |

![Prévia da página Absenteísmo e ações](imagens/painel-4-absenteismo-e-acoes.png)

As imagens do painel são prévias do layout, montadas com os números deste projeto. Não são capturas do Power BI Desktop, onde fontes e espaçamentos podem variar um pouco.

## Recomendações

| Ação | Efeito estimado sobre 2025 |
| --- | --- |
| Ouvir as equipes dos quatro postos de Wagner Pacheco e apoiar a liderança | R$ 81 mil, se a equipe chegar ao esperado para os cargos (31 saídas a menos) |
| Informar escala e trajeto na seleção e acompanhar os primeiros 90 dias | R$ 66 mil, se 1 em cada 3 saídas iniciais for evitada (26 a menos) |
| Prever turnover maior no preço e no recrutamento de contratos novos | Não estimado |
| Conversar com a pessoa quando as faltas aumentarem, sem punição automática | Não estimado |

Os valores são simulações simples e não devem ser somados, porque parte das saídas iniciais é da equipe de Wagner Pacheco. Verbas rescisórias não estão incluídas.

## Limites da análise

- O índice ajustado considera só o cargo. Turno, distância e cliente também podem pesar. Ele indica onde investigar, e não prova culpa de ninguém.
- Postos pequenos oscilam muito: em um posto de 15 pessoas, duas saídas mudam o turnover em 13 pontos.
- A relação entre falta e saída foi vista olhando para trás. Serve de alerta, não de previsão.

## Como o projeto foi feito

1. **Limpeza (Python e Power Query):** 9 cadastros e 96 ausências repetidos, datas em dois formatos, matrículas sem os zeros à esquerda, cargos com grafias diferentes, 14 lançamentos de horas 10 vezes maiores e 18 ausências posteriores ao desligamento. Sete desligamentos tinham o ano errado e foram corrigidos com a folha mensal, que mostra o último mês de cada pessoa.
2. **Análise (Python com Pandas):** o notebook [`analise/analise_turnover.ipynb`](analise/analise_turnover.ipynb) traz média, mediana, quartis, desvio-padrão, correlação, coorte de admitidos e o índice ajustado por cargo.
3. **Consultas (SQL):** 8 perguntas de negócio em SQLite, com CTE, LEFT JOIN, CASE e funções de janela.
4. **Modelo e painel (Power BI):** 3 tabelas fato, 3 dimensões compartilhadas, 67 medidas DAX (34 de análise e 33 de apoio visual) e 4 páginas.

Dados de pessoas pedem cuidado, conforme a LGPD: o painel não recebe nome, sexo nem data de nascimento, e a base não guarda o diagnóstico dos atestados.

Uso IA como apoio para trazer eficiência, conferência e automatização para as minhas atividades na construção do código e do painel.

## Estrutura

```text
dados/brutos/    6 CSVs como saíram do sistema, com os problemas de qualidade
dados/           banco SQLite já tratado
analise/         notebook com a análise comentada e identidade visual dos gráficos
sql/             8 consultas, uma por pergunta de negócio
powerbi/         projeto do Power BI (.pbip), com modelo e relatório em texto
scripts/         geração da base, limpeza e conferência
docs/            números de conferência entre SQL e Power BI
imagens/         gráficos e prévias do painel usados neste README
```

## Como abrir o painel

1. Instale a versão atual do [Power BI Desktop](https://www.microsoft.com/pt-br/power-platform/products/power-bi/desktop).
2. Baixe o repositório em **Code > Download ZIP** e extraia em uma pasta de caminho curto, como `C:\Projetos`.
3. Abra `powerbi/MeiaPonte.pbip`. O painel abre vazio, porque o formato `.pbip` não leva os dados.
4. Clique em **Atualizar**. Se o Power BI pedir credenciais, escolha **Anônimo**. Se pedir o nível de privacidade, escolha **Público**.
5. Para guardar o painel com os dados, use **Arquivo > Salvar como** e escolha `.pbix`.

Os dados vêm deste repositório. Para usar os arquivos do computador, troque o parâmetro `FonteDados` pelo caminho da pasta `dados\brutos\`, com a barra no final.

## Como reproduzir

```bash
pip install -r requirements.txt
python scripts/gerar_dados.py
python scripts/montar_sqlite.py
python scripts/conferir_numeros.py
jupyter nbconvert --to notebook --execute --inplace analise/analise_turnover.ipynb
```

## Autor

Vitor Argolo, em transição da área administrativa para análise de dados. [GitHub](https://github.com/VitorArgolo-BI)
