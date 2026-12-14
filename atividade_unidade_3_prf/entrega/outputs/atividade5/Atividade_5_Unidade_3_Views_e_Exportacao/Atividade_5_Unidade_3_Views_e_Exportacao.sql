-- Atividade 5: Views e Exportação
-- Aluno: Wilson Antonio Gomes
-- Curso: Análise de Dados — Aponti Academy
-- Professor: Danilo Cavalcanti
-- Executar no banco com a tabela acidentes_prf_2025, a partir desta pasta.
-- A pasta resultados deve existir antes da execução dos comandos COPY.
-- Taxa fatal: percentual de acidentes com mortos > 0; não é taxa por viagem.

CREATE OR REPLACE VIEW vw_indicadores_mensais AS
SELECT CAST(DATE_TRUNC('month', data_inversa) AS DATE) AS mes,
    COUNT(*) AS total_acidentes,
    COUNT(*) FILTER (WHERE mortos > 0) AS acidentes_fatais,
    SUM(mortos) AS total_mortes,
    ROUND(100.0 * COUNT(*) FILTER (WHERE mortos > 0) / COUNT(*), 2) AS taxa_fatal_pct
FROM acidentes_prf_2025
GROUP BY mes;

CREATE OR REPLACE VIEW vw_indicadores_uf_br AS
SELECT uf,
    CASE WHEN br IS NULL OR br = 0 THEN 'Não informada'
         ELSE 'BR-' || LPAD(CAST(br AS VARCHAR), 3, '0') END AS rodovia,
    COUNT(*) AS total_acidentes,
    COUNT(*) FILTER (WHERE mortos > 0) AS acidentes_fatais,
    SUM(mortos) AS total_mortes,
    ROUND(100.0 * COUNT(*) FILTER (WHERE mortos > 0) / COUNT(*), 2) AS taxa_fatal_pct
FROM acidentes_prf_2025
GROUP BY uf, rodovia;

CREATE OR REPLACE VIEW vw_bivariada_tipo_acidente AS
SELECT tipo_acidente,
    COUNT(*) AS total_acidentes,
    COUNT(*) FILTER (WHERE mortos > 0) AS acidentes_fatais,
    SUM(mortos) AS total_mortes,
    ROUND(100.0 * COUNT(*) FILTER (WHERE mortos > 0) / COUNT(*), 2) AS taxa_fatal_pct,
    COUNT(*) FILTER (WHERE mortos = 0) AS acidentes_nao_fatais
FROM acidentes_prf_2025
GROUP BY tipo_acidente;

-- A view bivariada cruza tipo de acidente com desfecho fatal/não fatal.
-- Exportação: separador ;, decimal com vírgula e texto em UTF-8.
COPY (SELECT * REPLACE (REPLACE(CAST(taxa_fatal_pct AS VARCHAR), '.', ',') AS taxa_fatal_pct) FROM vw_indicadores_mensais ORDER BY mes) TO 'resultados/vw_indicadores_mensais.csv' (HEADER, DELIMITER ';');

COPY (SELECT * REPLACE (REPLACE(CAST(taxa_fatal_pct AS VARCHAR), '.', ',') AS taxa_fatal_pct) FROM vw_indicadores_uf_br ORDER BY uf, rodovia) TO 'resultados/vw_indicadores_uf_br.csv' (HEADER, DELIMITER ';');

COPY (SELECT * REPLACE (REPLACE(CAST(taxa_fatal_pct AS VARCHAR), '.', ',') AS taxa_fatal_pct) FROM vw_bivariada_tipo_acidente ORDER BY vw_bivariada_tipo_acidente.taxa_fatal_pct DESC, tipo_acidente) TO 'resultados/vw_bivariada_tipo_acidente.csv' (HEADER, DELIMITER ';');

-- Os CSVs entregues incluem BOM UTF-8 para reconhecimento dos acentos pelo Excel.
