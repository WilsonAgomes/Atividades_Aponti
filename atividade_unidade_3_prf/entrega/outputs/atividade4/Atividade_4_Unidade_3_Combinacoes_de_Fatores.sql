-- Atividade 4: Combinações de Fatores
-- Aluno: Wilson Antonio Gomes
-- Curso: Análise de Dados — Aponti Academy
-- Professor: Danilo Cavalcanti

-- Taxa de acidentes fatais = acidentes com mortos > 0 / total de acidentes.
-- Cobertura mínima adotada: 100 acidentes por combinação, pois o enunciado
-- não estabelece um valor. Esse corte reduz a influência de grupos pequenos,
-- mas não garante significância estatística.
-- A taxa global considera toda a base, antes do corte de cobertura.

-- 1. Tipo de pista e fase do dia
-- Pergunta: quais combinações apresentam maior proporção de acidentes
-- fatais e como elas se comparam à taxa global?
WITH global AS (
    SELECT COUNT(*) AS total_base,
           100.0 * COUNT(*) FILTER (WHERE mortos > 0) / COUNT(*) AS taxa_global
    FROM acidentes_prf_2025
), combinacoes AS (
    SELECT tipo_pista, fase_dia,
           COUNT(*) AS total_acidentes,
           COUNT(*) FILTER (WHERE mortos > 0) AS acidentes_fatais
    FROM acidentes_prf_2025
    GROUP BY tipo_pista, fase_dia
    HAVING COUNT(*) >= 100
)
SELECT tipo_pista, fase_dia, total_acidentes, acidentes_fatais,
       ROUND(100.0 * total_acidentes / total_base, 2) AS cobertura_base_pct,
       ROUND(100.0 * acidentes_fatais / total_acidentes, 2) AS taxa_fatal_pct,
       ROUND(taxa_global, 2) AS taxa_global_pct,
       ROUND(100.0 * acidentes_fatais / total_acidentes - taxa_global, 2)
           AS diferenca_pontos_percentuais
FROM combinacoes CROSS JOIN global
ORDER BY 100.0 * acidentes_fatais / total_acidentes DESC,
         total_acidentes DESC, tipo_pista, fase_dia;

-- Interpretação dos resultados:
-- A taxa global foi de 7,18%: 5.210 acidentes fatais em 72.529 acidentes.
-- Entre as combinações com pelo menos 100 registros, pista simples ao
-- amanhecer teve a maior taxa: 264 acidentes fatais em 1.803 (14,64%),
-- ficando 7,46 pontos percentuais acima da taxa global.
-- Pista simples em plena noite teve 1.610 fatais em 12.244 (13,15%),
-- 5,97 pontos percentuais acima da taxa global, com maior volume de casos.
-- Esses resultados mostram uma associação no conjunto registrado.
-- Não provam que a fase do dia ou a pista causem o desfecho: composição
-- dos acidentes, tráfego e outras condições também podem influenciar.

-- 2. Causa registrada e tipo de acidente
-- Pergunta: quais combinações de causa e tipo apresentam maior proporção
-- de acidentes fatais, respeitando a cobertura mínima?
WITH global AS (
    SELECT COUNT(*) AS total_base,
           100.0 * COUNT(*) FILTER (WHERE mortos > 0) / COUNT(*) AS taxa_global
    FROM acidentes_prf_2025
), combinacoes AS (
    SELECT causa_acidente, tipo_acidente,
           COUNT(*) AS total_acidentes,
           COUNT(*) FILTER (WHERE mortos > 0) AS acidentes_fatais
    FROM acidentes_prf_2025
    GROUP BY causa_acidente, tipo_acidente
    HAVING COUNT(*) >= 100
)
SELECT causa_acidente, tipo_acidente, total_acidentes, acidentes_fatais,
       ROUND(100.0 * total_acidentes / total_base, 2) AS cobertura_base_pct,
       ROUND(100.0 * acidentes_fatais / total_acidentes, 2) AS taxa_fatal_pct,
       ROUND(taxa_global, 2) AS taxa_global_pct,
       ROUND(100.0 * acidentes_fatais / total_acidentes - taxa_global, 2)
           AS diferenca_pontos_percentuais
FROM combinacoes CROSS JOIN global
ORDER BY 100.0 * acidentes_fatais / total_acidentes DESC,
         total_acidentes DESC, causa_acidente, tipo_acidente;

-- Interpretação dos resultados:
-- A combinação “Pedestre andava na pista” e “Atropelamento de Pedestre”
-- apresentou a maior taxa entre os grupos selecionados: 247 acidentes
-- fatais em 579 (42,66%), 35,48 pontos percentuais acima da taxa global.
-- “Transitar na contramão” com “Colisão frontal” também se destacou:
-- 626 acidentes fatais em 1.626 (38,50%), 31,32 pontos percentuais acima
-- da taxa global, com mais registros que a primeira combinação.
-- A causa é a categoria registrada na ocorrência; esse cruzamento não
-- isola seu efeito. As proporções descrevem a gravidade entre acidentes
-- registrados e não medem o risco por viagem ou por quilômetro percorrido.
