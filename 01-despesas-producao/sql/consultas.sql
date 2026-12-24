-- Tabela: despesas(mes, unidade, processo, centro_custo, classe, orcado, realizado)

-- 1) Orçado x realizado e % consumido por centro de custo
SELECT unidade, centro_custo,
       ROUND(SUM(orcado), 0)                                          AS orcado,
       ROUND(SUM(realizado), 0)                                       AS realizado,
       ROUND(SUM(orcado) - SUM(realizado), 0)                         AS saldo,
       ROUND(100.0 * SUM(realizado) / SUM(orcado), 1)                 AS pct_consumido
FROM despesas
GROUP BY unidade, centro_custo
ORDER BY pct_consumido DESC;

-- 2) Top 5 combinações centro x classe que mais estouraram o orçamento
SELECT centro_custo, classe,
       ROUND(SUM(realizado) - SUM(orcado), 0)                         AS estouro,
       ROUND(100.0 * (SUM(realizado) - SUM(orcado)) / SUM(orcado), 1) AS estouro_pct
FROM despesas
GROUP BY centro_custo, classe
ORDER BY estouro DESC
LIMIT 5;

-- 3) Acumulado do ano (realizado acumulado x orçado acumulado)
SELECT mes,
       ROUND(SUM(SUM(orcado))    OVER (ORDER BY mes), 0) AS orcado_acum,
       ROUND(SUM(SUM(realizado)) OVER (ORDER BY mes), 0) AS realizado_acum
FROM despesas
GROUP BY mes
ORDER BY mes;

-- 4) % consumido por centro e mês (base da matriz com formatação condicional)
SELECT unidade, centro_custo, mes,
       ROUND(100.0 * SUM(realizado) / SUM(orcado), 1) AS pct_consumido
FROM despesas
GROUP BY unidade, centro_custo, mes
ORDER BY unidade, centro_custo, mes;
