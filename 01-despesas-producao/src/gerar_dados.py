"""Gera dados 100% FICTÍCIOS de despesas de uma indústria inventada ("Indústria Alfa").
Nenhum dado, nome, código ou estrutura de empresa real é usado."""
import numpy as np, pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
saida = Path(__file__).resolve().parents[1] / "dados"

# (unidade, processo, centro de custo, orçamento mensal médio em R$ mil)
centros = [("Unidade Norte", "Produção", "Linha 1", 260), ("Unidade Norte", "Produção", "Linha 2", 240), ("Unidade Norte", "Produção", "Linha 3", 200),
           ("Unidade Norte", "Apoio", "Manutenção Norte", 230), ("Unidade Norte", "Apoio", "Qualidade Norte", 90),
           ("Unidade Sul", "Produção", "Linha 4", 250), ("Unidade Sul", "Produção", "Linha 5", 210),
           ("Unidade Sul", "Apoio", "Manutenção Sul", 200), ("Unidade Sul", "Apoio", "Logística", 120), ("Unidade Sul", "Apoio", "Administrativo", 80)]
classes = ["Insumos", "Consumíveis", "Peças de reposição", "Serviços externos", "Utilidades"]
partilha = {"Produção": [.45, .15, .12, .18, .10], "Apoio": [.10, .12, .28, .35, .15]}
sazonal = [.92, .90, 1.0, 1.0, 1.02, 1.05, 1.10, 1.10, 1.05, 1.0, .95, .94]
# desvios plantados de propósito (centro, classe) -> % acima/abaixo do orçado
tend = {("Manutenção Norte", "Serviços externos"): .20, ("Linha 2", "Consumíveis"): .14, ("Linha 3", "Insumos"): -.08,
        ("Logística", "Utilidades"): .10, ("Linha 5", "Peças de reposição"): .12}
itens = {"Insumos": ["Matéria-prima lote", "Embalagem primária", "Rótulo impresso", "Solvente industrial"],
         "Consumíveis": ["Luva nitrílica", "Fita adesiva industrial", "Pano de limpeza", "Protetor auricular"],
         "Peças de reposição": ["Rolamento 6205", "Correia dentada", "Filtro de ar", "Sensor indutivo"],
         "Serviços externos": ["Serviço de usinagem", "Calibração de instrumentos", "Manutenção terceirizada", "Transporte especial"],
         "Utilidades": ["Energia elétrica", "Água industrial", "Ar comprimido", "Vapor"]}

# itens coerentes com o tipo de centro (apoio não compra matéria-prima)
itens_cc = {
    ("Manutenção Norte", "Insumos"): ["Lubrificante industrial", "Graxa", "Eletrodo de solda", "Tinta de sinalização"],
    ("Manutenção Sul", "Insumos"): ["Lubrificante industrial", "Graxa", "Eletrodo de solda", "Tinta de sinalização"],
    ("Qualidade Norte", "Insumos"): ["Reagente de laboratório", "Padrão de calibração", "Placa de cultura", "Vidraria"],
    ("Qualidade Norte", "Peças de reposição"): ["Lâmpada de espectrofotômetro", "Eletrodo de pH", "Balança (peça)", "Bomba de vácuo (peça)"],
    ("Qualidade Norte", "Serviços externos"): ["Calibração de instrumentos", "Ensaio em laboratório externo", "Auditoria de certificação", "Transporte de amostras"],
    ("Logística", "Insumos"): ["Palete", "Filme stretch", "Etiqueta de expedição", "Cinta de amarração"],
    ("Logística", "Peças de reposição"): ["Bateria de empilhadeira", "Pneu de empilhadeira", "Garfo de empilhadeira", "Roda de transpalete"],
    ("Logística", "Serviços externos"): ["Frete", "Armazenagem terceirizada", "Manutenção de empilhadeira", "Seguro de carga"],
    ("Administrativo", "Insumos"): ["Papel e impressão", "Material de escritório", "Café e copa", "Material de limpeza"],
    ("Administrativo", "Consumíveis"): ["Toner", "Cartucho de tinta", "Pilhas", "Cabo e adaptador"],
    ("Administrativo", "Peças de reposição"): ["Lâmpada predial", "Fechadura", "Peça de ar-condicionado", "Torneira"],
    ("Administrativo", "Serviços externos"): ["Consultoria", "Auditoria contábil", "Segurança patrimonial", "Serviço de limpeza"],
    ("Administrativo", "Utilidades"): ["Energia elétrica", "Água e esgoto", "Internet", "Telefonia"],
    ("Logística", "Utilidades"): ["Energia elétrica", "Água e esgoto", "Combustível", "Gás"],
    ("Manutenção Norte", "Serviços externos"): ["Serviço de usinagem", "Calibração de instrumentos", "Manutenção terceirizada", "Locação de guindaste"],
    ("Manutenção Sul", "Serviços externos"): ["Serviço de usinagem", "Calibração de instrumentos", "Manutenção terceirizada", "Locação de guindaste"],
}

linhas, lanc = [], []
for mi, mes in enumerate(pd.period_range("2025-01", "2025-12", freq="M")):
    for un, proc, cc, base in centros:
        ruido_centro = rng.normal(0, 0.07)       # o centro todo sobe ou desce no mês
        for k, cl in enumerate(classes):
            orcado = base * 1000 * partilha[proc][k] * sazonal[mi]
            desv = tend.get((cc, cl), 0.0) + ruido_centro + rng.normal(0, 0.07)
            if cc == "Administrativo": desv -= .12
            if cc == "Manutenção Norte" and cl == "Serviços externos" and mes.month in (6, 7, 8): desv += .25  # parada programada fictícia
            realizado = max(orcado * (1 + desv), 0)
            linhas.append((str(mes), un, proc, cc, cl, round(orcado, 2), round(realizado, 2)))
            n = int(rng.integers(3, 7)); pesos = rng.dirichlet(np.ones(n))
            for p in pesos:
                lanc.append((f"{mes}-{int(rng.integers(1, 28)):02d}", un, cc, cl, rng.choice(itens_cc.get((cc, cl), itens[cl])), round(realizado * p, 2)))

pd.DataFrame(linhas, columns=["mes", "unidade", "processo", "centro_custo", "classe", "orcado", "realizado"]).to_csv(saida / "despesas_orcado_realizado.csv", index=False)
lanc_df = pd.DataFrame(lanc, columns=["data", "unidade", "centro_custo", "classe", "item", "valor"])
d = pd.to_datetime(lanc_df.data)
lanc_df["data"] = (d + pd.to_timedelta((d.dt.dayofweek == 6).astype(int), unit="D")).dt.strftime("%Y-%m-%d")  # lançamentos não caem em domingo
lanc_df.to_csv(saida / "lancamentos.csv", index=False)
print(len(linhas), "linhas orçado x realizado;", len(lanc), "lançamentos")
