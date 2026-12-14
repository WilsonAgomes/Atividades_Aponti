# ativida_apont_Danilo — Relatório Power BI PRF 2025

Projeto Power BI montado a partir de `Relatorio_EDA_PRF_2025.docx` e da base analítica tratada da PRF.

## Abrir

Abra `Projeto\ativida_apont_Danilo.pbip` no Power BI Desktop. O Power BI atualizará a tabela `Acidentes` a partir de `dados_prf_2025.csv`, nesta pasta. Para gerar o arquivo binário, abra o projeto e use **Arquivo > Salvar como** para salvar `ativida_apont_Danilo.pbix`.

## O que foi criado

- Projeto PBIP com modelo semântico TMDL e consulta M para importar a base CSV;
- três páginas: **Panorama**, **Gravidade e contexto** e **Distribuição regional**;
- cartões e gráficos para total de acidentes, acidentes fatais, percentual fatal, mortes, feridos, tendência por data, tipo de acidente, condição da pista, fase do dia, condição meteorológica e comparação entre UFs;
- medidas DAX para acidentes, mortes, feridos, vítimas e letalidade operacional.

## Validar as métricas

O relatório de origem informa: **72.529 acidentes**, **5.210 fatais (7,18%)**, **6.043 mortos**, **83.550 feridos** e **89.593 vítimas**. A taxa de acidentes fatais mede acidentes com ao menos uma morte divididos pelo total de acidentes; a letalidade operacional divide mortos pelo total de vítimas. São indicadores diferentes.

A análise é descritiva: não controla exposição ao tráfego, extensão das rodovias ou velocidade e não permite concluir causalidade.

## Arquivos

- `Projeto\ativida_apont_Danilo.pbip` — arquivo para abrir no Power BI Desktop;
- `Projeto\ativida_apont_Danilo.Report` — definição PBIR das páginas e visuais;
- `Projeto\ativida_apont_Danilo.SemanticModel` — modelo TMDL, consultas e medidas;
- `dados_prf_2025.csv` — base usada pelo modelo;
- `PowerQuery_M.txt` e `Medidas_DAX.txt` — cópias legíveis das expressões.
