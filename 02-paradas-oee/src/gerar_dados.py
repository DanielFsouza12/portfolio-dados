"""Dados 100% FICTÍCIOS de paradas de linha e OEE de uma indústria inventada."""
import numpy as np, pandas as pd
from pathlib import Path
rng = np.random.default_rng(7)
saida = Path(__file__).resolve().parents[1] / "dados"
linhas = {"Linha A": 0.92, "Linha B": 0.88, "Linha C": 0.84, "Linha D": 0.90}   # disponibilidade-alvo média
causas = {"Quebra mecânica": 0.26, "Setup / troca de produto": 0.22, "Falta de material": 0.16, "Ajuste de qualidade": 0.12,
          "Falha de utilidades (ar/vapor)": 0.10, "Falta de operador": 0.08, "Falha elétrica": 0.06}
prod_rows, par_rows = [], []
for dia in pd.date_range("2025-01-01", "2025-12-31", freq="D"):
    if dia.weekday() == 6:  # domingo sem produção
        continue
    for ln, disp_alvo in linhas.items():
        for turno in (1, 2):
            planejado = 480.0
            disp = float(np.clip(rng.normal(disp_alvo - (0.04 if turno == 2 else 0), 0.05), 0.55, 0.99))
            parado = planejado * (1 - disp)
            # divide o tempo parado em eventos
            n = max(1, int(rng.poisson(3)))
            pesos = rng.dirichlet(np.ones(n))
            for p in pesos:
                causa = rng.choice(list(causas), p=list(causas.values()))
                par_rows.append((dia.date(), ln, turno, causa, round(parado * p, 1)))
            perf = float(np.clip(rng.normal(0.90, 0.04), 0.7, 1.0))
            qual = float(np.clip(rng.normal(0.975, 0.01), 0.92, 1.0))
            prod_rows.append((dia.date(), ln, turno, planejado, round(parado, 1), round(perf, 3), round(qual, 3)))
pd.DataFrame(prod_rows, columns=["data", "linha", "turno", "tempo_planejado_min", "tempo_parado_min", "performance", "qualidade"]).to_csv(saida / "producao_turno.csv", index=False)
pd.DataFrame(par_rows, columns=["data", "linha", "turno", "causa", "minutos_parados"]).to_csv(saida / "paradas.csv", index=False)
print(len(prod_rows), "turnos;", len(par_rows), "paradas")
