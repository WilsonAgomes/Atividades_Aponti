# Unidade 7 — Modelagem: árvore de decisão (PRF 2025)

A Unidade 7 prepara e treina um modelo de árvore de decisão para prever se um acidente nas rodovias federais é fatal (`acidente_fatal`).

## Atividade 1 — Auditoria da Base Modelável

| Item | Detalhe |
|---|---|
| Pasta | [`entrega/outputs/atividade1`](entrega/outputs/atividade1/) |
| Produto (tabela de decisões) | [`Atividade_1_Unidade_7_Tabela_de_Decisoes.xlsx`](entrega/outputs/atividade1/Atividade_1_Unidade_7_Tabela_de_Decisoes.xlsx) (também em `.csv`) |
| Notebook com os passos | [`Atividade_1_Unidade_7_Auditoria_da_Base_Modelavel.ipynb`](entrega/outputs/atividade1/Atividade_1_Unidade_7_Auditoria_da_Base_Modelavel.ipynb) |
| Base utilizada | `atividade_unidade_4_prf/preparacao_dados/dados_tratados/base_modelavel_prf_2025.csv` (gerada na Unidade 4) |

### O que foi feito

1. **Carregar e conferir:** 72.529 acidentes e 19 colunas, sem valores nulos. Ausências já estavam marcadas como `IGNORADO` (1.000 registros em `condicao_metereologica`).
2. **Confirmar e remover:** o alvo `acidente_fatal` confere com a regra `mortos >= 1` em todas as linhas (5.210 fatais, 7,18%). As 11 colunas que revelam o desfecho (mortos, feridos, ilesos, ignorados, pessoas, classificação do acidente, total de vítimas, acidente grave e índice de gravidade) estão fora da base modelável; o vazamento foi comprovado por cruzamento com a base analítica.
3. **Separar X e y:** `y = acidente_fatal` e X com 12 variáveis: `uf`, `br_formatada`, `mes`, `dia_semana_num`, `hora`, `fase_dia`, `causa_acidente`, `tipo_acidente`, `condicao_metereologica`, `tipo_pista`, `tracado_via` e `uso_solo`.

Também saíram de X seis colunas que não revelam o desfecho, mas são redundantes ou têm categorias demais: `trimestre`, `dia_semana`, `fim_de_semana`, `faixa_horaria`, `turno` (calculadas a partir de outras colunas) e `municipio` (1.844 valores, 38 deles com até 3 acidentes, todos fatais).

### Pontos de atenção para a modelagem

- `causa_acidente` e `tipo_acidente` são registradas após o acidente, mas descrevem como ele aconteceu. Nenhuma categoria tem 100% de acidentes fatais (a maior taxa é 55,8%), por isso ficam em X.
- `tracado_via` tem 605 combinações, 17 delas com um único acidente, fatal. Recomenda-se desmembrá-la em indicadores (reta, curva, declive etc.) antes de treinar a árvore.
- As classes são desbalanceadas (7,18% de acidentes fatais), o que deve ser considerado na avaliação do modelo.

### Planilha

| Aba | Conteúdo |
|---|---|
| `Decisoes` | Produto pedido, com três colunas: variável, decisão (manter/remover) e justificativa |
| `Auditoria_colunas` | Tipo, nulos, marcadores de ausência, valores distintos e exemplo de cada coluna |
| `Resumo` | Números principais da auditoria |
| `Colunas_X` | Lista final das variáveis explicativas |

### Como reproduzir

Na pasta da atividade, com Python, pandas e openpyxl instalados:

```bash
jupyter nbconvert --to notebook --execute --inplace Atividade_1_Unidade_7_Auditoria_da_Base_Modelavel.ipynb
```

O notebook localiza a base da Unidade 4 sozinho e regrava a planilha e o CSV.

## Atividade 2 — Treinar a Primeira Árvore

| Item | Detalhe |
|---|---|
| Pasta | [`entrega/outputs/atividade2`](entrega/outputs/atividade2/) |
| Notebook comentado (produto principal) | [`Atividade_2_Unidade_7_Treinar_a_Primeira_Arvore.ipynb`](entrega/outputs/atividade2/Atividade_2_Unidade_7_Treinar_a_Primeira_Arvore.ipynb) |
| Visualização da árvore | [`Atividade_2_Unidade_7_Arvore_de_Decisao.png`](entrega/outputs/atividade2/Atividade_2_Unidade_7_Arvore_de_Decisao.png) e regras em texto (`Atividade_2_Unidade_7_Regras_da_Arvore.txt`) |
| Métricas iniciais | `Atividade_2_Unidade_7_Metricas_Iniciais.csv` e `.json` |
| Modelo treinado | `Atividade_2_Unidade_7_Arvore_Treinada.joblib` (One-Hot + árvore) |

### O que foi feito

1. **X, y e One-Hot Encoding:** X e y são lidos da tabela de decisões da Atividade 1, e o notebook confere que nenhuma das 11 colunas de vazamento entrou em X. `tracado_via` virou 12 indicadores 0/1; as 8 categóricas passaram por One-Hot, com categorias de menos de 30 casos agrupadas em "outras" (217 colunas no total).
2. **Treino e teste:** 70% / 30%, estratificado (7,18% de fatais nos dois) e com semente fixa.
3. **Árvore:** profundidades 3 e 4 com `class_weight="balanced"` e `min_samples_leaf=100`. A de profundidade 4 foi escolhida pela acurácia balanceada.
4. **Visualização e métricas:** desenho da árvore, regras em texto, perfis por folha, importância das variáveis e matriz de confusão.

### Resultados no teste (profundidade 4)

| Métrica | Valor |
|---|---:|
| Recall (fatais encontrados) | 71,3% |
| Precisão (sinalizados que eram fatais) | 13,4% |
| Acurácia balanceada | 0,678 |
| ROC AUC | 0,745 |

Os maiores sinais de risco são colisão frontal, atropelamento de pedestre e área rural. A precisão baixa indica que a árvore serve para apontar perfis de risco, não para prever um acidente específico.

## Atividade 3 — Avaliar o Modelo

| Item | Detalhe |
|---|---|
| Pasta | [`entrega/outputs/atividade3`](entrega/outputs/atividade3/) |
| Notebook com a seção "Avaliação do modelo" (produto principal) | [`Atividade_3_Unidade_7_Avaliar_o_Modelo.ipynb`](entrega/outputs/atividade3/Atividade_3_Unidade_7_Avaliar_o_Modelo.ipynb) |
| Matriz de confusão | [`Atividade_3_Unidade_7_Matriz_de_Confusao.png`](entrega/outputs/atividade3/Atividade_3_Unidade_7_Matriz_de_Confusao.png) |
| Relatório de classificação | `Atividade_3_Unidade_7_Relatorio_de_Classificacao.csv` |

O notebook carrega a árvore da Atividade 2, recria o mesmo conjunto de teste e confere que as previsões batem. Depois calcula a matriz de confusão, o relatório de classificação por classe, uma validação cruzada no treino e o efeito do ponto de corte, e responde às quatro perguntas do enunciado.

| Classe | Precisão | Recall | F1-score | Acidentes no teste |
|---|---:|---:|---:|---:|
| Não fatal (0) | 96,7% | 64,3% | 77,2% | 20.196 |
| Fatal (1) | 13,4% | 71,3% | 22,5% | 1.563 |

Acurácia geral: 64,8%. O erro dominante é o alarme falso (7.212 não fatais sinalizados como fatais, contra 448 fatais não detectados).

## Atividade 4 — Extrair e Ranquear Regras

| Item | Detalhe |
|---|---|
| Pasta | [`entrega/outputs/atividade4`](entrega/outputs/atividade4/) |
| Tabela de regras (produto principal) | [`Atividade_4_Unidade_7_Tabela_de_Regras.xlsx`](entrega/outputs/atividade4/Atividade_4_Unidade_7_Tabela_de_Regras.xlsx) e CSV equivalente |
| Notebook | [`Atividade_4_Unidade_7_Extrair_e_Ranquear_Regras.ipynb`](entrega/outputs/atividade4/Atividade_4_Unidade_7_Extrair_e_Ranquear_Regras.ipynb) |

As 15 folhas da árvore da Atividade 2 viram regras em linguagem analítica. Registros, fatais, cobertura, confiança e lift são calculados no conjunto de teste. Ficam as regras com pelo menos 50 registros e lift de pelo menos 1,2 no teste e no treino: 10 regras, ordenadas por lift, cada uma com interpretação e cautelas. Juntas, cobrem 43% dos fatais com 10% dos acidentes. A aba `Regras` tem as oito colunas pedidas; `Verificacao` e `Excluidas` documentam estabilidade e exclusões.

## Atividade 5 — EDA versus Regras da Árvore

| Item | Detalhe |
|---|---|
| Pasta | [`entrega/outputs/atividade5`](entrega/outputs/atividade5/) |
| Quadro comparativo (produto principal) | [`Atividade_5_Unidade_7_Quadro_EDA_x_Arvore.xlsx`](entrega/outputs/atividade5/Atividade_5_Unidade_7_Quadro_EDA_x_Arvore.xlsx) e CSV equivalente |
| Notebook | [`Atividade_5_Unidade_7_EDA_versus_Regras_da_Arvore.ipynb`](entrega/outputs/atividade5/Atividade_5_Unidade_7_EDA_versus_Regras_da_Arvore.ipynb) |

Dez achados dos relatórios da Unidade 5 são recalculados na base atual e comparados com as 5 principais regras por lift. O quadro tem as quatro colunas pedidas (achado da EDA, regra relacionada, interpretação conjunta e cautela metodológica) e marca cada linha como convergência, convergência parcial ou divergência. Uma análise de composição ajuda a explicar as divergências (pista simples, fim de semana, UF e clima). A síntese separa associação, hipótese e causalidade.
