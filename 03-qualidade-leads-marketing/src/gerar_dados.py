"""Dados 100% FICTÍCIOS de campanhas de captação de leads em três nichos genéricos.
Nenhum cliente, marca, especialista ou número real foi usado."""
import numpy as np, pandas as pd
from pathlib import Path
rng = np.random.default_rng(11)
saida = Path(__file__).resolve().parents[1] / "dados"

# Cada nicho tem público diferente -> a "nota de qualidade" pesa os critérios de forma diferente
nichos = {
    "Idiomas":            dict(cpm=(28, 38),  ctr=(0.011, 0.017), carreg=(0.78, 0.9), conv=(0.30, 0.42), renda_p=[.30, .35, .22, .13], pesos=(0.30, 0.30, 0.40)),
    "Saúde e bem-estar":  dict(cpm=(45, 62),  ctr=(0.008, 0.012), carreg=(0.80, 0.92), conv=(0.24, 0.34), renda_p=[.12, .23, .35, .30], pesos=(0.45, 0.25, 0.30)),
    "Agro e vida no campo": dict(cpm=(22, 32), ctr=(0.012, 0.019), carreg=(0.70, 0.86), conv=(0.26, 0.38), renda_p=[.22, .38, .28, .12], pesos=(0.25, 0.40, 0.35)),
}
publicos = ["Interesses amplos", "Lookalike de compradores"]
criativos = ["Vídeo depoimento", "Imagem direta", "Carrossel"]
renda_pts = {"Até 2 SM": 25, "2 a 5 SM": 55, "5 a 10 SM": 80, "Acima de 10 SM": 100}

camp, leads = [], []
lead_id = 1
for nicho, p in nichos.items():
    for pub in publicos:
        for cri in criativos:
            for mes in pd.period_range("2025-07", "2025-12", freq="M"):
                invest = float(rng.uniform(2500, 7000))
                cpm = rng.uniform(*p["cpm"]) * (0.92 if pub == publicos[1] else 1.0)
                impr = int(invest / cpm * 1000)
                bonus = {"Vídeo depoimento": 1.10, "Imagem direta": 0.95, "Carrossel": 1.0}[cri]
                ctr = rng.uniform(*p["ctr"]) * bonus
                cliques = int(impr * ctr)
                visitas = int(cliques * rng.uniform(*p["carreg"]))
                n_leads = int(visitas * rng.uniform(*p["conv"]) * (1.12 if pub == publicos[1] else 1.0))
                camp.append((str(mes), nicho, pub, cri, round(invest, 2), impr, cliques, visitas, n_leads))
                # leads individuais com atributos de qualidade
                shift = 0.12 if pub == publicos[1] else 0.0
                probs = np.array(p["renda_p"]) + np.array([-shift, -shift / 3, shift / 3, shift]) ; probs = np.clip(probs, 0.01, None); probs /= probs.sum()
                for _ in range(n_leads):
                    renda = rng.choice(list(renda_pts), p=probs)
                    fit = float(np.clip(rng.normal(60 + (8 if pub == publicos[1] else 0), 20), 0, 100))
                    intencao = float(np.clip(rng.normal(55 + (6 if cri == "Vídeo depoimento" else 0), 22), 0, 100))
                    w = p["pesos"]
                    nota = w[0] * renda_pts[renda] + w[1] * fit + w[2] * intencao
                    leads.append((lead_id, str(mes), nicho, pub, cri, renda, round(fit, 1), round(intencao, 1), round(nota, 1)))
                    lead_id += 1
pd.DataFrame(camp, columns=["mes", "nicho", "publico", "criativo", "investimento", "impressoes", "cliques", "visitas_pagina", "leads"]).to_csv(saida / "campanhas.csv", index=False)
pd.DataFrame(leads, columns=["lead_id", "mes", "nicho", "publico", "criativo", "faixa_renda", "fit_perfil", "intencao", "nota_qualidade"]).to_csv(saida / "leads.csv", index=False)
print(len(camp), "linhas de campanha;", len(leads), "leads")
