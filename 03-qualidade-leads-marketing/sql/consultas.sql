-- Tabelas: campanhas(mes, nicho, publico, criativo, investimento, impressoes, cliques, visitas_pagina, leads)
--          leads(lead_id, mes, nicho, publico, criativo, faixa_renda, fit_perfil, intencao, nota_qualidade)

-- 1) Funil e custos por nicho
SELECT nicho,
       ROUND(SUM(investimento), 0)                                  AS investimento,
       ROUND(1000.0 * SUM(investimento) / SUM(impressoes), 1)       AS cpm,
       ROUND(100.0 * SUM(cliques) / SUM(impressoes), 2)             AS ctr_pct,
       ROUND(100.0 * SUM(visitas_pagina) / SUM(cliques), 1)         AS taxa_carregamento_pct,
       ROUND(100.0 * SUM(leads) / SUM(visitas_pagina), 1)           AS conv_pagina_pct,
       ROUND(SUM(investimento) / SUM(leads), 2)                     AS cpl
FROM campanhas
GROUP BY nicho;

-- 2) CPL x CPL qualificado (lead qualificado = nota >= 70) por nicho e criativo
WITH inv AS (
  SELECT nicho, criativo, SUM(investimento) AS investimento, SUM(leads) AS leads FROM campanhas GROUP BY nicho, criativo
), q AS (
  SELECT nicho, criativo, SUM(CASE WHEN nota_qualidade >= 70 THEN 1 ELSE 0 END) AS leads_qualificados,
         ROUND(AVG(nota_qualidade), 1) AS nota_media
  FROM leads GROUP BY nicho, criativo
)
SELECT inv.nicho, inv.criativo,
       ROUND(inv.investimento / inv.leads, 2)               AS cpl,
       ROUND(inv.investimento / q.leads_qualificados, 2)    AS cpl_qualificado,
       q.nota_media
FROM inv JOIN q USING (nicho, criativo)
ORDER BY inv.nicho, cpl_qualificado;

-- 3) Distribuição da nota (A >= 70, B 50-69, C < 50) por nicho
SELECT nicho,
       ROUND(100.0 * SUM(CASE WHEN nota_qualidade >= 70 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_A,
       ROUND(100.0 * SUM(CASE WHEN nota_qualidade >= 50 AND nota_qualidade < 70 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_B,
       ROUND(100.0 * SUM(CASE WHEN nota_qualidade < 50 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_C,
       ROUND(AVG(nota_qualidade), 1) AS nota_media
FROM leads
GROUP BY nicho;

-- 4) Público que gera mais leads qualificados por real investido
WITH inv AS (SELECT nicho, publico, SUM(investimento) AS investimento FROM campanhas GROUP BY nicho, publico),
     q   AS (SELECT nicho, publico, SUM(CASE WHEN nota_qualidade >= 70 THEN 1 ELSE 0 END) AS qualificados FROM leads GROUP BY nicho, publico)
SELECT inv.nicho, inv.publico, ROUND(inv.investimento / q.qualificados, 2) AS cpl_qualificado
FROM inv JOIN q USING (nicho, publico)
ORDER BY inv.nicho, cpl_qualificado;
