-- Tabelas: producao(data, linha, turno, tempo_planejado_min, tempo_parado_min, performance, qualidade)
--          paradas(data, linha, turno, causa, minutos_parados)

-- 1) Disponibilidade e OEE por linha
SELECT linha,
       ROUND(100.0 * (1 - SUM(tempo_parado_min) / SUM(tempo_planejado_min)), 1) AS disponibilidade_pct,
       ROUND(100.0 * AVG((1 - tempo_parado_min / tempo_planejado_min) * performance * qualidade), 1) AS oee_pct
FROM producao
GROUP BY linha
ORDER BY oee_pct;

-- 2) Pareto das causas de parada (minutos e % acumulado)
WITH t AS (
  SELECT causa, SUM(minutos_parados) AS minutos FROM paradas GROUP BY causa
)
SELECT causa, ROUND(minutos, 0) AS minutos,
       ROUND(100.0 * minutos / (SELECT SUM(minutos) FROM t), 1) AS pct,
       ROUND(100.0 * SUM(minutos) OVER (ORDER BY minutos DESC) / (SELECT SUM(minutos) FROM t), 1) AS pct_acum
FROM t
ORDER BY minutos DESC;

-- 3) OEE mensal
SELECT SUBSTR(data, 1, 7) AS mes,
       ROUND(100.0 * AVG((1 - tempo_parado_min / tempo_planejado_min) * performance * qualidade), 1) AS oee_pct
FROM producao
GROUP BY mes
ORDER BY mes;

-- 4) Linha x turno com menor disponibilidade
SELECT linha, turno,
       ROUND(100.0 * (1 - SUM(tempo_parado_min) / SUM(tempo_planejado_min)), 1) AS disponibilidade_pct
FROM producao
GROUP BY linha, turno
ORDER BY disponibilidade_pct
LIMIT 3;
