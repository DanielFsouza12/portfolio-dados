import sys, sqlite3
from pathlib import Path
import numpy as np, pandas as pd
raiz = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(raiz.parent / "comum"))
from estilo_pbi import *

prod = pd.read_csv(raiz / "dados" / "producao_turno.csv"); par = pd.read_csv(raiz / "dados" / "paradas.csv")
con = sqlite3.connect(":memory:"); prod.to_sql("producao", con, index=False); par.to_sql("paradas", con, index=False)
consultas = [q.strip() for q in (raiz / "sql" / "consultas.sql").read_text().split(";") if "SELECT" in q]
res = [pd.read_sql(q, con) for q in consultas]
for i, r in enumerate(res, 1): print(f"\n--- Consulta {i} ---\n{r.head(8).to_string(index=False)}")
img = raiz / "imagens"
prod["disp"] = 1 - prod.tempo_parado_min / prod.tempo_planejado_min; prod["oee"] = prod.disp * prod.performance * prod.qualidade
prod["mes"] = prod.data.str[:7]; mes_nome = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
FILTROS = [("Ano", "2025"), ("Mês", "Todos"), ("Linha", "Todas"), ("Turno", "Todos"), ("Causa", "Todas")]
horas = par.minutos_parados.sum() / 60
KPIS = [(f"{prod.oee.mean():.1%}", "OEE", LARANJA), (f"{prod.disp.mean():.1%}", "DISPONIBILIDADE", NAVY), (f"{prod.performance.mean():.1%}", "PERFORMANCE", NAVY), (f"{prod.qualidade.mean():.1%}", "QUALIDADE", NAVY)]

# ============ Página 1: visão geral ============
fig = pagina("Paradas de linha e OEE · Visão geral · dados fictícios", FILTROS)
for i, (v, r, c) in enumerate(KPIS): kpi(fig, [0.01 + i * .2475, .78, .2375, .115], v, r, c)

ax = painel(fig, [.045, .44, .545, .30], "OEE por Mês e Linha (meta de referência 85%)")
m = prod.groupby(["mes", "linha"]).oee.mean().unstack() * 100; cores = [NAVY, VERDE, AZUL, LARANJA]
for c_, ln in zip(cores, m.columns): ax.plot(range(12), m[ln], color=c_, lw=2, marker="o", ms=4, label=ln)
ax.axhline(85, color=VERM, ls="--", lw=1.2); ax.text(11.4, 85.5, "meta 85%", color=VERM, fontsize=8, ha="right")
ax.set_xticks(range(12)); ax.set_xticklabels(mes_nome); ax.set_ylim(60, 90); ax.legend(frameon=False, ncol=4, loc="lower center", fontsize=8)

ax = painel(fig, [.61, .44, .38, .30], "Horas Paradas por Causa (Pareto)")
p = res[1]; x = np.arange(len(p)); ax.bar(x, p.minutos / 60, .65, color=[NAVY if a <= 80 else CINZA for a in p.pct_acum.shift(1).fillna(0)])
for i, v in enumerate(p.minutos / 60): ax.text(i, v + 8, f"{v:,.0f} h".replace(",", "."), ha="center", fontsize=7.5, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels([__import__("textwrap").fill(c.replace(" / ", " "), 10) for c in p.causa], fontsize=6.8); ax.set_yticks([]); ax.set_ylim(0, (p.minutos / 60).max() * 1.15)

ax = painel(fig, [.01, .045, .40, .29], "Disponibilidade e OEE por Linha")
g = prod.groupby("linha").agg(d=("disp", "mean"), o=("oee", "mean")) * 100; x = np.arange(len(g))
ax.bar(x - .2, g.d, .38, color=VERDE, label="Disponibilidade"); ax.bar(x + .2, g.o, .38, color=NAVY, label="OEE")
for i, (a, b) in enumerate(zip(g.d, g.o)): ax.text(i - .2, a + 1.5, f"{a:.1f}%", ha="center", fontsize=8); ax.text(i + .2, b + 1.5, f"{b:.1f}%", ha="center", fontsize=8, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(g.index); ax.set_yticks([]); ax.set_ylim(0, 108); ax.legend(frameon=False, ncol=2, loc="upper center", fontsize=8, bbox_to_anchor=(.5, 1.0))

ax = painel(fig, [.475, .10, .515, .235], "% do Tempo Parado por Linha e Causa")
pl = par.groupby(["linha", "causa"]).minutos_parados.sum().unstack(); pl = pl.div(pl.sum(axis=1), axis=0) * 100; pl = pl[p.causa]
bot = np.zeros(len(pl)); paleta = [NAVY, AZUL, VERDE, AMAR, LARANJA, CINZA, "#7b5ea7"]
for c_, cor in zip(pl.columns, paleta):
    ax.barh(range(len(pl)), pl[c_], left=bot, color=cor, label=c_, height=.62)
    for i, v in enumerate(pl[c_]): ax.text(bot[i] + v / 2, i, f"{v:.0f}", ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")
    bot += pl[c_].values
ax.set_yticks(range(len(pl))); ax.set_yticklabels(pl.index); ax.invert_yaxis(); ax.set_xticks([]); ax.set_xlim(0, 100)
ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(.45, -.04), fontsize=6.8)
salvar(fig, img / "01_visao_geral.png")

# ============ Página 2: causas e rotina ============
fig = pagina("Paradas de linha e OEE · Causas e rotina · dados fictícios", FILTROS)
ax = painel(fig, [.01, .45, .60, .40], "Pareto das causas de parada (horas e % acumulado)")
p = res[1]; x = np.arange(len(p)); h = p.minutos / 60
ax.bar(x, h, .62, color=[NAVY if a < 80 else CINZA for a in p.pct_acum.shift(1).fillna(0)])
for i, v in enumerate(h): ax.text(i, v + 12, f"{v:,.0f} h".replace(",", "."), ha="center", fontsize=8, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels([__import__("textwrap").fill(c.replace(" / ", " "), 12) for c in p.causa], fontsize=7.5); ax.set_yticks([]); ax.set_ylim(0, h.max() * 1.2)
a2 = ax.twinx(); a2.plot(x, p.pct_acum, color=LARANJA, marker="o", lw=2); a2.set_ylim(0, 112); a2.set_yticks([]); a2.spines["right"].set_visible(False)
for i, v in enumerate(p.pct_acum): a2.text(i, v + 4, f"{v:.0f}%", ha="center", color=LARANJA, fontsize=8, fontweight="bold")
ax = painel(fig, [.63, .45, .36, .40], "Quem concentra as paradas")
ph = par.groupby("linha").minutos_parados.sum() / 60; pt = par.groupby("turno").minutos_parados.sum() / 60
ax.axis("off"); ax.set_facecolor("white")
from matplotlib.patches import Rectangle as _R
ax.add_patch(_R((0, 0), 1, 1, transform=ax.transAxes, fc="white", ec="none", zorder=-1))
def rosca(rect, valores, rotulos, cores, titulo):
    a = fig.add_axes(rect); a.pie(valores, colors=cores, startangle=90, counterclock=False, wedgeprops=dict(width=.38, edgecolor="white"))
    for k, (v, r_) in enumerate(zip(valores, rotulos)): pass
    a.text(0, 0, titulo, ha="center", va="center", fontsize=8, fontweight="bold", color=NAVY)
    a.legend([f"{r_}  {v/sum(valores):.0%}" for r_, v in zip(rotulos, valores)], frameon=False, loc="center left", bbox_to_anchor=(1.0, .5), fontsize=8)
rosca([.64, .62, .13, .19], ph.values, ph.index, [NAVY, VERDE, AZUL, LARANJA], "Linha")
rosca([.64, .49, .13, .11], pt.values, [f"Turno {t}" for t in pt.index], [NAVY, LARANJA], "Turno")
ax = painel(fig, [.01, .045, .98, .27], "Minutos parados por dia em dezembro (todas as linhas)")
d = par[par.data.str[:7] == "2025-12"].groupby("data").minutos_parados.sum(); xs = [int(k[8:]) for k in d.index]
ax.bar(xs, d.values, .7, color=NAVY); ax.axhline(d.mean(), color=LARANJA, ls="--", lw=1.4); ax.text(31.6, d.mean() + 25, f"média {d.mean():,.0f} min/dia".replace(",", "."), color=LARANJA, fontsize=8, ha="right", bbox=dict(fc="white", ec="none", pad=1.5))
ax.set_xticks(xs); ax.set_yticks([]); ax.set_xlim(0, 32)
salvar(fig, img / "02_causas.png")

# ============ Página 3: matriz de disponibilidade ============
def cor_disp(v):
    if v < 80: return VERM, "white"
    if v < 88: return AMAR, TEXTO
    return VERDE_ESC, "white"
fig = pagina("Paradas de linha e OEE · Disponibilidade, Linha > Turno x Mês · dados fictícios", FILTROS)
ax = painel(fig, [.01, .03, .98, .83], "Disponibilidade (%): Linha > Turno x Mês   (verde: 88% ou mais  ·  amarelo: 80 a 88%  ·  vermelho: abaixo de 80%)")
linhas, vals, niv = [], [], []
def serie(d): return list(100 * d.groupby("mes").disp.mean()) + [100 * d.disp.mean()]
for ln in sorted(prod.linha.unique()):
    linhas.append(ln); niv.append(0); vals.append(serie(prod[prod.linha == ln]))
    for t in (1, 2): linhas.append(f"Turno {t}"); niv.append(1); vals.append(serie(prod[(prod.linha == ln) & (prod.turno == t)]))
linhas.append("Total"); niv.append(0); vals.append(serie(prod))
matriz(ax, linhas, mes_nome + ["Total"], vals, cor_fn=cor_disp, nivel=niv)
ax.text(0.005, len(linhas) + 1.8, "Verde: 88% ou mais  ·  Amarelo: 80% a 88%  ·  Vermelho: abaixo de 80%", fontsize=8, color="#5b6570")
salvar(fig, img / "03_matriz_disponibilidade.png")

# ============ Página 4: eventos de parada ============
fig = pagina("Paradas de linha e OEE · Eventos de parada · dados fictícios", [("Ano", "2025"), ("Mês", "Dez"), ("Linha", "Linha C"), ("Turno", "Todos"), ("Causa", "Todas")])
e = par[(par.linha == "Linha C") & (par.data.str[:7] == "2025-12")].sort_values(["data", "turno"], ascending=False)
kpi(fig, [.01, .78, .24, .115], f"{e.minutos_parados.sum()/60:,.1f} h".replace(".", ","), "TEMPO PARADO NO PERÍODO"); kpi(fig, [.26, .78, .24, .115], f"{len(e)}", "EVENTOS DE PARADA")
ax = painel(fig, [.01, .03, .98, .72], "Cada evento de parada (mais recentes primeiro)")
fm = lambda s: f"{s[8:10]}/{s[5:7]}/{s[:4]}"
tabela(ax, ["Data", "Linha", "Turno", "Causa", "Minutos"], [[fm(r.data), r.linha, r.turno, r.causa, f"{r.minutos_parados:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")] for r in e.head(22).itertuples()],
       [.12, .15, .1, .45, .18], ["l", "l", "l", "l", "r"], total=[f"Total ({len(e)} eventos)", "", "", "", f"{e.minutos_parados.sum():,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")], tam=8.5)
salvar(fig, img / "04_eventos.png")
