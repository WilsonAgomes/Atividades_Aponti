# Atividade 2 — Unidade 6: importação validada da base analítica

**Aluno:** Wilson A. Gomes. **Fonte:** base analítica completa da PRF 2025, tratada na Unidade 3.

A entrega é o modelo de dados em Power BI, sem gráficos, conforme o enunciado fornecido. O arquivo final fica em `entrega/Atividade_2_Unidade_6_Importacao_Validada_Base_Analitica_PRF_2025.pbix`.

## Fonte e tratamento

O CSV `dados/base_analitica_prf_2025.csv` é uma cópia integral da base analítica da Unidade 3. A fonte original foi preservada. O parâmetro `CaminhoCSV` identifica o arquivo utilizado pelo Power Query.

- Importação UTF-8 com BOM, separador ponto e vírgula e respeito às aspas do CSV: valores como `RETA;DECLIVE` permanecem em uma única célula.
- Tipos explícitos para todas as 44 colunas: datas, horários, inteiros, decimais e textos. A cultura `en-US` interpreta os decimais com ponto e as datas ISO da fonte; a exibição no modelo usa português brasileiro.
- Renomeações: `data_inversa` para `data`; `condicao_metereologica` para `condicao_meteorologica`.
- Ausências em regional (2), delegacia (22) e UOP (38) recebem `NÃO INFORMADO`. Não foram excluídos acidentes.
- Campos descritivos foram distribuídos nas dimensões. Ano, mês, trimestre, dia da semana e fim de semana são gerados em DimData, evitando cópias redundantes na fato. `chave_localidade`, concatenação textual redundante, foi substituída pela chave inteira `id_localidade`.
- A consulta `BaseAnalitica` mantém a base completa como etapa de preparação; ela não é carregada como uma segunda tabela fato.

## Modelo estrela

**Granularidade:** uma linha por acidente (ID original único). A tabela `FatoAcidentes` contém os 72.529 registros, os resultados numéricos, horário e as chaves estrangeiras.

| Dimensão | Chave | Conteúdo |
|---|---|---|
| DimData | data | Calendário completo de 2025; ano, mês, trimestre, dia da semana e fim de semana |
| DimCausa | id_causa | Causa do acidente |
| DimTipoAcidente | id_tipo_acidente | Tipo e classificação do acidente |
| DimVia | id_via | Tipo de pista, traçado e sentido |
| DimContexto | id_contexto | Fase do dia e condição meteorológica |
| DimLocalidade | id_localidade | UF, município, rodovia, km, coordenadas, uso do solo e unidade administrativa |

Todas as dimensões se ligam diretamente à fato em relações ativas **1:***, com filtro único da dimensão para a fato. Não há relações entre dimensões. A dimensão de localização tem alta cardinalidade porque conserva km, coordenadas e unidade administrativa de cada local; não reduz os dados apenas ao município.

As chaves substitutas são construídas nas consultas auxiliares e incorporadas à fato por junções à esquerda. As combinações das dimensões são únicas; a validação verifica que as junções não eliminam nem multiplicam acidentes.

## Indicadores para conferência

| Indicador | Valor esperado em Python e Power BI |
|---|---:|
| Acidentes / IDs distintos | 72.529 |
| Mortos | 6.043 |
| Feridos leves | 63.532 |
| Feridos graves | 20.018 |
| Feridos | 83.550 |
| Total de vítimas | 89.593 |
| Acidentes fatais | 5.210 |
| Pessoas | 188.346 |
| Veículos | 144.922 |

`total_vitimas = mortos + feridos_leves + feridos_graves`. Não soma novamente `feridos`, nem inclui ilesos ou ignorados. Letalidade de vítimas e taxa de acidentes fatais são medidas distintas. Os dados tratados são preservados: não foi imposta uma igualdade adicional entre pessoas e os totais dos desfechos.

Os números mensais, os totais globais e a integridade referencial ficam registrados em `validacao/`. As medidas de conferência estão no modelo; não foram criados visuais.

## Arquivos

- `entrega/`: PBIX para a atividade.
- `projeto/`: projeto PBIP editável, modelo TMDL e página de relatório vazia.
- `dados/`: cópia da base analítica completa.
- `validacao/`: evidências produzidas em Python e consultas DAX executadas no modelo.
- `preparar_modelo.py`: valida a fonte e gera o projeto; executar antes de abrir o PBIP. Reexecutar sobrescreve a definição do projeto gerado, portanto guarde alterações manuais antes.
- `carregar_validar_powerbi.ps1`: carga sequencial e validação do modelo aberto, usando as bibliotecas do Power BI instalado. Recebe a porta local dessa sessão via `-Porta`; não usa uma porta fixa.

O PBIX inclui os dados importados. Para atualizar em outro computador, ajuste `CaminhoCSV` para a localização da cópia do CSV. A pasta inteira não é necessária para visualizar o PBIX já carregado.
