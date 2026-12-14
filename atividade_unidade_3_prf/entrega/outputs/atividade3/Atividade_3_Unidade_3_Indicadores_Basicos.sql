-- Atividade 2: Indicadores Básicos
-- Aluno: Wilson Antonio Gomes
-- Curso: Análise de Dados — Aponti Academy
-- Professor: Danilo Cavalcanti
 
-- Executar no banco que contém a tabela acidentes_prf_2025.

-- 1. Acidentes por UF
-- Pergunta: quais UFs concentram o maior número de acidentes registrados?
WITH acidentes_por_uf AS (
    SELECT uf, COUNT(*) AS total_acidentes
    FROM acidentes_prf_2025
    GROUP BY uf
)
SELECT
    RANK() OVER (ORDER BY total_acidentes DESC) AS ranking,
    uf,
    total_acidentes
FROM acidentes_por_uf
ORDER BY ranking, uf;

-- 2. Mortes por BR
-- Pergunta: quais rodovias concentram o maior número de mortes registradas?
-- BR igual a zero ou nula é apresentada como não informada.
WITH mortes_por_br AS (
    SELECT
        CASE WHEN br IS NULL OR br = 0 THEN 'Não informada'
             ELSE 'BR-' || LPAD(CAST(br AS VARCHAR), 3, '0') END AS rodovia,
        SUM(mortos) AS total_mortes
    FROM acidentes_prf_2025
    GROUP BY rodovia
)
SELECT
    RANK() OVER (ORDER BY total_mortes DESC) AS ranking,
    rodovia,
    total_mortes
FROM mortes_por_br
ORDER BY ranking, rodovia;

-- 3. Acidentes fatais por mês
-- Pergunta: como varia o número de acidentes fatais ao longo dos meses?
-- Acidente fatal: ocorrência com pelo menos uma morte (mortos > 0).
-- A contagem considera acidentes, e não o número de pessoas mortas.
SELECT
    CAST(DATE_TRUNC('month', data_inversa) AS DATE) AS mes,
    COUNT(*) FILTER (WHERE mortos > 0) AS total_acidentes_fatais
FROM acidentes_prf_2025
GROUP BY mes
ORDER BY mes;
