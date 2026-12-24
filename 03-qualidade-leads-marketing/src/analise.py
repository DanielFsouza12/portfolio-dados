import sys, sqlite3
from pathlib import Path
import numpy as np, pandas as pd
raiz = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(raiz.parent / "comum"))
from estilo_pbi import *

camp = pd.read_csv(raiz / "dados" / "campanhas.csv"); leads = pd.read_csv(raiz / "dados" / "leads.csv")
con = sqlite3.connect(":memory:"); camp.to_sql("campanhas", con, index=False); leads.to_sql("leads", con, index=False)
consultas = [q.strip() for q in (raiz / "sql" / "consultas.sql").read_text().split(";") if "SELECT" in q]
res = [pd.read_sql(q, con) for q in consultas]
for i, r in enumerate(res, 1): print(f"\n--- Consulta {i} ---\n{r.to_string(index=False)}")
img = raiz / "imagens"
brl = lambda v: f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
leads["q"] = leads.nota_qualidade >= 70
inv, n_leads, nq = camp.investimento.sum(), camp.leads.sum(), leads.q.sum()
FILTROS = [("Período", "Jul–Dez 2025"), ("Nicho", "Todos"), ("Público", "Todos"), ("Criativo", "Todos"), ("Nota", "Todas")]

# ============ Página 1: visão geral ============
fig = pagina("Qualidade de leads · Visão geral · dados fictícios", FILTROS)
for i, (v, r, c) in enumerate([(mi(inv), "INVESTIMENTO", NAVY), (brl(inv / n_leads), "CPL", NAVY), (brl(inv / nq), f"CPL QUALIFICADO ({inv/nq/(inv/n_leads):.1f}x o CPL)".replace(".", ","), LARANJA), (f"{nq/len(leads):.0%}", "% DE LEADS NOTA A (≥ 70)", VERDE_ESC)]):
    kpi(fig, [0.01 + i * .2475, .78, .2375, .115], v, r, c)

ax = painel(fig, [.01, .44, .53, .30], "CPL x CPL Qualificado por Nicho")
q = leads.groupby("nicho").q.sum(); i_ = camp.groupby("nicho").investimento.sum(); l_ = camp.groupby("nicho").leads.sum(); x = np.arange(3)
ax.bar(x - .2, i_ / l_, .38, color=CINZA, label="CPL"); ax.bar(x + .2, i_ / q, .38, color=NAVY, label="CPL qualificado")
for k, (a, b) in enumerate(zip(i_ / l_, i_ / q)): ax.text(k - .2, a + .6, brl(a), ha="center", fontsize=8); ax.text(k + .2, b + .6, brl(b), ha="center", fontsize=8, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels([n.replace(" e ", "\ne ", 1) for n in i_.index]); ax.set_yticks([]); ax.set_ylim(0, (i_ / q).max() * 1.25); ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=8)

ax = painel(fig, [.675, .44, .315, .30], "Cartão de Qualidade: Nota por Nicho")
d = res[2].set_index("nicho"); y = np.arange(3)
ax.barh(y, d.pct_A, color=VERDE, label="A (≥ 70)", height=.6); ax.barh(y, d.pct_B, left=d.pct_A, color=AMAR, label="B (50 a 69)", height=.6); ax.barh(y, d.pct_C, left=d.pct_A + d.pct_B, color=CINZA, label="C (< 50)", height=.6)
for k, (a, b, c_) in enumerate(zip(d.pct_A, d.pct_B, d.pct_C)):
    for pos, v in ((a / 2, a), (a + b / 2, b), (a + b + c_ / 2, c_)): ax.text(pos, k, f"{v:.0f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=9)
ax.set_yticks(y); ax.set_yticklabels([f"{k.replace(' e ', ' e ', 1)}\nnota média {v:.0f}" for k, v in d.nota_media.items()], fontsize=8); ax.invert_yaxis(); ax.set_xticks([]); ax.set_xlim(0, 100)
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.5, -.02), fontsize=8)

ax = painel(fig, [.01, .045, .46, .29], "CPL Qualificado por Público")
pv = res[3].pivot(index="nicho", columns="publico", values="cpl_qualificado"); x = np.arange(3)
ax.bar(x - .2, pv["Interesses amplos"], .38, color=CINZA, label="Interesses amplos"); ax.bar(x + .2, pv["Lookalike de compradores"], .38, color=NAVY, label="Lookalike de compradores")
for k in range(3):
    a, b = pv["Interesses amplos"].iloc[k], pv["Lookalike de compradores"].iloc[k]; ax.text(k - .2, a + .8, brl(a), ha="center", fontsize=8); ax.text(k + .2, b + .8, brl(b), ha="center", fontsize=8, fontweight="bold"); ax.text(k + .2, b + 5.5, f"{b/a-1:.0%}".replace("-", "−"), ha="center", fontweight="bold", color=VERDE_ESC, fontsize=9)
ax.set_xticks(x); ax.set_xticklabels([n.replace(" e ", "\ne ", 1) for n in pv.index]); ax.set_yticks([]); ax.set_ylim(0, pv.values.max() * 1.3); ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=8)

ax = painel(fig, [.49, .045, .50, .29], "Leads por Mês (todos x nota A)")
mm = camp.groupby("mes").agg(i=("investimento", "sum"), l=("leads", "sum")); mq = leads.groupby("mes").q.sum(); x = np.arange(len(mm))
ax.bar(x - .2, mm.l, .38, color=CINZA, label="Leads"); ax.bar(x + .2, mq, .38, color=VERDE, label="Leads nota A")
for k in x: ax.text(k - .2, mm.l.iloc[k], f"{mm.l.iloc[k]/1e3:.1f} mil".replace(".", ","), ha="center", va="bottom", fontsize=7.5); ax.text(k + .2, mq.iloc[k], f"{mq.iloc[k]/1e3:.1f} mil".replace(".", ","), ha="center", va="bottom", fontsize=7.5, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(["Jul", "Ago", "Set", "Out", "Nov", "Dez"]); ax.set_yticks([]); ax.set_ylim(0, mm.l.max() * 1.18); ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=8)
salvar(fig, img / "01_visao_geral.png")

# ============ Página 2: matriz de indicadores ============
fig = pagina("Qualidade de leads · Indicadores por Nicho > Criativo · dados fictícios", FILTROS)
ax = painel(fig, [.01, .03, .98, .83], "Indicadores do Funil e da Qualidade: Nicho > Criativo   (dentro de cada nicho: verde = melhor criativo, amarelo = meio, vermelho = pior)")
colunas = ["Invest. (R$ mil)", "CPM (R$)", "CTR (%)", "Carregam. (%)", "Conv. página (%)", "CPL (R$)", "CPL qualif. (R$)", "Nota média"]
melhor_baixo = {1, 5, 6}
def linha(c_, l_):
    return [c_.investimento.sum() / 1e3, 1000 * c_.investimento.sum() / c_.impressoes.sum(), 100 * c_.cliques.sum() / c_.impressoes.sum(), 100 * c_.visitas_pagina.sum() / c_.cliques.sum(),
            100 * c_.leads.sum() / c_.visitas_pagina.sum(), c_.investimento.sum() / c_.leads.sum(), c_.investimento.sum() / max(l_.q.sum(), 1), l_.nota_qualidade.mean()]
rot, vals, niv = [], [], []
for nicho, g in camp.groupby("nicho"):
    rot.append(nicho); niv.append(0); vals.append(linha(g, leads[leads.nicho == nicho]))
    for cri in ["Vídeo depoimento", "Imagem direta", "Carrossel"]:
        rot.append(cri); niv.append(1); vals.append(linha(g[g.criativo == cri], leads[(leads.nicho == nicho) & (leads.criativo == cri)]))
rot.append("Total"); niv.append(0); vals.append(linha(camp, leads))
V = np.array(vals); filhos = [i for i, n in enumerate(niv) if n == 1]
def cor_rel(v, i, j):
    if j == 0: return "#f3f5f7", TEXTO  # investimento é decisão de verba, não "bom" ou "ruim"
    # dentro de cada nicho (3 criativos), verde escuro = melhor, vermelho = pior, âmbar = meio
    grupo = [k for k in filhos if k // 4 == i // 4]; col = V[grupo, j]; ordem = np.argsort(col if j in melhor_baixo else -col)
    pos = list(np.array(grupo)[ordem]).index(i)
    return [(VERDE_ESC, "white"), (AMAR, TEXTO), (VERM, "white")][pos]
def fmt(v, j): return f"{v:,.0f}".replace(",", ".") if j == 0 else (f"{v:.2f}".replace(".", ",") if j in (2, 5, 6) else f"{v:.1f}".replace(".", ","))
matriz(ax, rot, colunas, vals, fmt=fmt, cor_fn=cor_rel, nivel=niv, larg_rot=.17)
ax.text(0.005, len(rot) + 1.8, "Dentro de cada nicho: verde = melhor criativo no indicador, amarelo = intermediário, vermelho = pior.", fontsize=8, color="#5b6570")
salvar(fig, img / "02_matriz_indicadores.png")

# ============ Página 3: leads individuais ============
fig = pagina("Qualidade de leads · Leads individuais · dados fictícios", [("Período", "Dez 2025"), ("Nicho", "Saúde e bem-estar"), ("Público", "Todos"), ("Criativo", "Todos"), ("Nota", "A")])
l = leads[(leads.mes == "2025-12") & (leads.nicho == "Saúde e bem-estar") & (leads.q)].sort_values("nota_qualidade", ascending=False)
kpi(fig, [.01, .78, .24, .115], f"{len(l):,}".replace(",", "."), "LEADS NOTA A NO PERÍODO"); kpi(fig, [.26, .78, .24, .115], f"{l.nota_qualidade.mean():.1f}".replace(".", ","), "NOTA MÉDIA")
ax = painel(fig, [.01, .03, .98, .72], "Leads com as maiores notas do período")
tabela(ax, ["Lead", "Mês", "Público", "Criativo", "Faixa de renda", "Fit", "Intenção", "Nota"],
       [[f"#{r.lead_id}", r.mes, r.publico, r.criativo, r.faixa_renda, f"{r.fit_perfil:.0f}", f"{r.intencao:.0f}", f"{r.nota_qualidade:.1f}".replace(".", ",")] for r in l.head(22).itertuples()],
       [.08, .09, .19, .16, .17, .07, .09, .15], ["l", "l", "l", "l", "l", "r", "r", "r"], tam=8.5)
salvar(fig, img / "03_leads.png")
