# 🚧 Análise de Acidentes da PRF — 2025

Repositório com as atividades práticas desenvolvidas no curso de **Análise de Dados da Aponti Academy**, utilizando dados de acidentes registrados pela Polícia Rodoviária Federal (PRF) em 2025.

| Informação | Detalhes |
|---|---|
| **Aluno** | Wilson A. Gomes |
| **Professor** | Danilo Cavalcanti |
| **Curso** | Análise de Dados |

**Comece por:** [Guia rápido para localizar as atividades e entregas](GUIA_DO_PROFESSOR.md).

As atividades extras, o Pitch e a Extra 2 da Unidade 7 ficam somente no notebook e não fazem parte desta publicação.

---

## 📌 Sobre o repositório

As atividades estão organizadas por unidade e acompanham a evolução do projeto: da exploração inicial dos dados à criação de indicadores, dashboards, tratamento de dados e análises exploratórias com Python.

As pastas das unidades têm um `README.md` próprio, com os objetivos, arquivos e resultados. As entregas das Unidades 3 e 6 estão listadas no [guia](GUIA_DO_PROFESSOR.md).

## 🎯 Objetivo

Aplicar, de forma prática, os principais conceitos de análise de dados por meio da exploração da base de acidentes da PRF de 2025.

O projeto busca transformar dados brutos em informações relevantes, utilizando consultas, tratamento, indicadores e visualizações para identificar padrões e apoiar a compreensão das ocorrências nas rodovias federais brasileiras.

Além do aprendizado acadêmico, o repositório tem como objetivo demonstrar a evolução das habilidades em **SQL, Excel e Python**, reunindo as atividades desenvolvidas em um portfólio organizado e documentado.

## 🗂️ Atividades

| Unidade | Descrição | Tecnologias |
| :---: |---|---|
| [**01**](atividade_unidade_1_prf/README.md) | Hipóteses, decisão analítica, classificação de variáveis, mapa CRISP-DM e perguntas mensuráveis. | Excel · Word |
| [**02**](atividade_unidade_2_prf/README.md) | Inventário de dados, filtros, tabelas dinâmicas, painel visual e síntese interpretativa. | Excel · SQL |
| **03** ([arquivos da entrega](atividade_unidade_3_prf/entrega/outputs/)) | Importação, filtros, indicadores, cruzamentos e exportação de consultas. | DuckDB · SQL |
| [**04**](atividade_unidade_4_prf/README.md) | Etapas 1–5 da análise exploratória de dados da PRF 2025. | Excel · Word · PDF |
| [**05**](atividade_unidade_5_prf/README.md) | Relatório de EDA, etapas 1–5. | Python · Pandas · NumPy · Matplotlib |
| [**05.3**](atividade_unidade_5_3_prf/README.md) | Projeto complementar de EDA aprofundada sobre acidentes fatais. | Python · Pandas · NumPy · Matplotlib · Word |
| **06** ([guia de entregas](GUIA_DO_PROFESSOR.md)) | Importação validada, medidas DAX, páginas analíticas e dashboard navegável. | Power BI · DAX |
| [**07**](atividade_unidade_7_prf/README.md) | Modelagem com árvore de decisão. Atividade 1: auditoria da base modelável, remoção de variáveis com vazamento e separação de X e y. Atividade 2: One-Hot Encoding, treino/teste e primeira árvore com métricas. Atividade 3: avaliação com matriz de confusão e relatório de classificação. Atividades 4 e 5: regras ranqueadas por lift e comparação com a EDA da Unidade 5. Pitch e Extra 2 ficam fora desta publicação. | Python · Pandas · scikit-learn · Excel |
| [**08**](atividade_unidade_8_prf/README.md) | Mensagens analíticas, esqueleto do relatório gerencial e regras da árvore em linguagem gerencial. | Word · PDF |
| [**09**](atividade_unidade_9_prf/README.md) | Inventário do projeto, auditoria das bases, revisão das regras, relatório gerencial e apresentação final. | Python · Word · PowerPoint |

## ⭐ Resultado final

- [Relatório gerencial (PDF)](atividade_unidade_9_prf/entrega/outputs/atividade4/M9_Atividade_4_Unidade_9_Relatorio_Gerencial_PRF2025.pdf)
- [Apresentação final (PowerPoint)](atividade_unidade_9_prf/entrega/outputs/atividade4/M9_Atividade_4_Unidade_9_Apresentacao_Final_PRF2025.pptx)
- [Dashboard (Power BI)](atividade_unidade_6_prf/entrega/Dashboard_Completo/Dashboard_Completo_PRF_2025.pbix)

Colisão frontal e atropelamento de pedestre são 10,7% dos acidentes registrados em 2025, mas respondem por 44,1% dos acidentes com morte.

## 🔎 Unidade 05.3 — Análise Exploratória de Dados

Na Unidade 05.3 foi desenvolvida uma análise exploratória mais aprofundada da base de acidentes da PRF de 2025.

A análise utiliza a variável-alvo `acidente_fatal`, definida como:

- `1` → acidente com pelo menos uma morte;
- `0` → acidente sem ocorrência de morte.

Foram analisados **72.529 registros de acidentes**, buscando compreender os fatores associados à ocorrência de acidentes fatais.

Entre as análises realizadas estão:

- indicadores globais de acidentes, mortos, feridos, total de vítimas e fatalidade;
- rankings por Unidade da Federação;
- rankings por rodovia federal;
- comparação entre macrorregiões;
- análise mensal dos acidentes;
- análise por dia da semana;
- comparação entre tipos de acidente;
- análise das principais causas;
- condição meteorológica;
- fase do dia;
- tipo de pista;
- uso do solo;
- cruzamentos entre diferentes fatores;
- matriz de correlação;
- levantamento de hipóteses;
- identificação das limitações da análise.

Um dos principais cuidados adotados nesta etapa foi diferenciar **volume de acidentes** de **proporção de acidentes fatais**, evitando concluir que os locais ou categorias com maior número de ocorrências sejam necessariamente aqueles com maior gravidade proporcional.

## 🔄 Fluxo do projeto

```text
Dados da PRF
    ↓
Consultas e exploração em SQL
    ↓
Tratamento e preparação dos dados
    ↓
Indicadores e dashboards
    ↓
Análise exploratória em Python
    ↓
Frequências e rankings
    ↓
Análise de acidentes fatais
    ↓
Cruzamentos, correlações e interpretação dos resultados
    ↓
Árvore de decisão e regras explicáveis
    ↓
Relatório gerencial e apresentação final

```

## Cálculo do total de vítimas

`total_vitimas = mortos + feridos_leves + feridos_graves`. O total de um recorte é a soma dessa coluna nos acidentes selecionados. Não inclui ilesos ou ignorados e não soma novamente a coluna `feridos`, que já agrega leves e graves.

Na base de 2025: **6.043 mortos + 83.550 feridos = 89.593 vítimas**. A letalidade operacional é `mortos / total_vitimas × 100` (6,74%); quando não há vítimas, a taxa é indefinida. Esse indicador difere do percentual de acidentes fatais.

## Como reproduzir

1. Instale o Python 3 e as bibliotecas: `pip install -r atividade_unidade_5_prf/requirements.txt scikit-learn`.
2. Execute o [notebook de preparação da Unidade 4](atividade_unidade_4_prf/preparacao_dados/notebooks/01_preparacao_dados_prf_2025.ipynb). Ele lê o CSV original da PRF, que já está no repositório, e gera as duas bases tratadas.
3. Execute os [notebooks da Unidade 7](atividade_unidade_7_prf/entrega/outputs/), da Atividade 1 à 5, para refazer a árvore e as regras.
4. Abra o [dashboard](atividade_unidade_6_prf/entrega/Dashboard_Completo/Dashboard_Completo_PRF_2025.pbix) no Power BI Desktop. Os dados já estão no arquivo; não é preciso clicar em Atualizar.

**Valores para conferir:** 72.529 acidentes, 5.210 com morte (7,18%), 6.043 mortos e 89.593 vítimas. A base analítica tem 44 colunas e a modelável, 19. Todas estão explicadas no [dicionário de variáveis](atividade_unidade_4_prf/preparacao_dados/dados_tratados/dicionario_variaveis_completo.csv).

## Indicador padronizado nas atividades

O critério da unidade 5.3 é adotado no SQL, nas bases tratadas, nos notebooks, nos relatórios de frequência e nas três planilhas. A soma utiliza **63.532 feridos leves + 20.018 feridos graves + 6.043 mortos**. As contagens são de vítimas registradas nas ocorrências, não uma contagem deduplicada de pessoas ao longo do ano.
