import sys, sqlite3
from pathlib import Path
import numpy as np, pandas as pd
raiz = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(raiz.parent / "comum"))
from estilo_pbi import *

df = pd.read_csv(raiz / "dados" / "despesas_orcado_realizado.csv"); lanc = pd.read_csv(raiz / "dados" / "lancamentos.csv")
con = sqlite3.connect(":memory:"); df.to_sql("despesas", con, index=False)
consultas = [q.strip() for q in (raiz / "sql" / "consultas.sql").read_text().split(";") if "SELECT" in q]
res = [pd.read_sql(q, con) for q in consultas]
for i, r in enumerate(res[:3], 1): print(f"\n--- Consulta {i} ---\n{r.head(10).to_string(index=False)}")
img = raiz / "imagens"
brl = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
orc, rea = df.orcado.sum(), df.realizado.sum()
mes_nome = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
FILTROS = [("Ano", "2025"), ("Mês", "Todos"), ("Unidade", "Todas"), ("Processo", "Todos"), ("Centro de custo", "Todos")]
por_cc = res[0]

# ============ Página 1: visão geral ============
fig = pagina("Despesas de produção · Visão geral · dados fictícios", FILTROS)
for i, (v, r, c) in enumerate([(mi(orc), "ORÇADO", LARANJA), (mi(rea), "REALIZADO", NAVY), (mi(orc - rea), "SALDO (ORÇADO − REALIZADO)", VERM if rea > orc else VERDE_ESC), (f"{rea/orc:.1%}".replace("%", "") + "%", "% DO ORÇADO CONSUMIDO", VERM if rea > orc else VERDE_ESC)]):
    kpi(fig, [0.01 + i * .2475, .78, .2375, .115], v, r, c)

ax = painel(fig, [.01, .44, .98, .30], "Orçado x Realizado por Mês")
m = df.groupby(["mes", "unidade"]).realizado.sum().unstack(); mo = df.groupby("mes").orcado.sum()
x = np.arange(12); base = np.zeros(12)
for un, cor in zip(m.columns, [VERDE, AZUL]):
    ax.bar(x, m[un], .62, bottom=base, color=cor, label=un)
    for i in x: ax.text(i, base[i] + m[un].iloc[i] / 2, f"{m[un].iloc[i]/1e3:,.0f} mil".replace(",", "."), ha="center", va="center", fontsize=7.5, color=TEXTO, bbox=dict(boxstyle="round,pad=.15", fc="#e9efe9", ec="none", alpha=.9))
    base += m[un].values
ax.plot(x, mo, color=LARANJA, marker="o", lw=2, label="Orçado")
for i in x: ax.text(i, max(mo.iloc[i], base[i]) * 1.03, mi(mo.iloc[i]), ha="center", fontsize=7.5, color=LARANJA, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(mes_nome); ax.set_yticks([]); ax.set_ylim(0, max(mo.max(), base.max()) * 1.18)
ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=8, bbox_to_anchor=(0, 1.0))

ax = painel(fig, [.01, .045, .40, .29], "Realizado x Orçado por Unidade")
u = df.groupby("unidade")[["orcado", "realizado"]].sum()
ax.bar(range(2), u.realizado, .5, color=[VERDE, AZUL])
for i, (o, r_) in enumerate(zip(u.orcado, u.realizado)):
    ax.hlines(o, i - .3, i + .3, color=LARANJA, lw=3); ax.text(i, max(o, r_) * 1.04, f"{mi(r_)}  (orç. {mi(o)})", ha="center", fontsize=8.5, fontweight="bold", color=TEXTO)
ax.set_xticks(range(2)); ax.set_xticklabels(u.index); ax.set_yticks([]); ax.set_ylim(0, u.max().max() * 1.2)

ax = painel(fig, [.42, .045, .57, .29], "% do Orçado Consumido por Centro")
c = por_cc.sort_values("pct_consumido", ascending=False)
ax.bar(range(len(c)), c.pct_consumido, .7, color=[VERM if v > 100 else VERDE_ESC for v in c.pct_consumido])
for i, v in enumerate(c.pct_consumido): ax.text(i, v + 2, f"{v:.1f}%", ha="center", fontsize=8, fontweight="bold")
ax.set_xticks(range(len(c))); ax.set_xticklabels([n.replace(" ", "\n", 1) for n in c.centro_custo], fontsize=7.5); ax.set_yticks([]); ax.set_ylim(0, c.pct_consumido.max() * 1.18)
salvar(fig, img / "01_visao_geral.png")

# ============ Página 2: cascata ============
fig = pagina("Despesas de produção · Cascata orçado x realizado · dados fictícios", FILTROS)
kpi(fig, [.80, .78, .19, .115], mi(orc - rea), "Diferença Orçado x Realizado", VERM if rea > orc else NAVY)
ax = painel(fig, [.01, .07, .98, .67], "Orçado x Realizado: saldo por centro de custo")
c = por_cc.sort_values("saldo", ascending=False); nomes = ["REALIZADO"] + list(c.centro_custo.str.upper()) + ["ORÇADO"]
ax.bar(0, rea, .7, color="#12305f"); ax.text(0, rea * 1.01, mi(rea), ha="center", fontsize=8)
nivel = rea
for i, s in enumerate(c.saldo, 1):
    ax.bar(i, abs(s), .7, bottom=min(nivel, nivel + s), color=VERDE if s >= 0 else VERM); ax.text(i, max(nivel, nivel + s) * 1.004, mi(s, 1), ha="center", fontsize=7.5); nivel += s
ax.bar(len(c) + 1, orc, .7, color="#12305f"); ax.text(len(c) + 1, orc * 1.01, mi(orc), ha="center", fontsize=8)
ax.set_xticks(range(len(nomes))); ax.set_xticklabels([n.replace(" ", "\n", 1) for n in nomes], fontsize=7.5)
ax.set_ylim(rea * .82, max(orc, rea) * 1.05); ax.set_yticks([]); ax.text(.995, .93, "Atenção: o eixo vertical não começa em zero, para destacar as diferenças.", transform=ax.transAxes, ha="right", fontsize=7.5, color="#5b6570")
ax.text(.01, .96, "● Economizado", color=VERDE, transform=ax.transAxes, fontsize=8); ax.text(.11, .96, "● Ultrapassado", color=VERM, transform=ax.transAxes, fontsize=8)
salvar(fig, img / "02_cascata.png")

# ============ Página 3: matriz % consumido ============
fig = pagina("Despesas de produção · % do orçado consumido, Unidade > Centro x Mês · dados fictícios", FILTROS)
ax = painel(fig, [.01, .03, .98, .83], "% do Orçado Consumido: Unidade > Centro x Mês   (verde: até 90%  ·  amarelo: 90 a 100%  ·  vermelho: acima de 100%)")
mp = res[3]; ordem = df[["unidade", "centro_custo"]].drop_duplicates()
linhas, vals, niv = [], [], []
tot_mes = df.groupby("mes")[["orcado", "realizado"]].sum()
for un, g in ordem.groupby("unidade", sort=False):
    d = df[df.unidade == un].groupby("mes")[["orcado", "realizado"]].sum(); linhas.append(un); niv.append(0)
    vals.append(list(100 * d.realizado / d.orcado) + [100 * d.realizado.sum() / d.orcado.sum()])
    for cc in g.centro_custo:
        d = df[df.centro_custo == cc].groupby("mes")[["orcado", "realizado"]].sum(); linhas.append(cc); niv.append(1)
        vals.append(list(100 * d.realizado / d.orcado) + [100 * d.realizado.sum() / d.orcado.sum()])
linhas.append("Total"); niv.append(0); vals.append(list(100 * tot_mes.realizado / tot_mes.orcado) + [100 * rea / orc])
matriz(ax, linhas, mes_nome + ["Total"], vals, nivel=niv)
ax.text(0.005, len(linhas) + 1.8, "Verde: até 90% do orçado  ·  Amarelo: 90% a 100%  ·  Vermelho: acima de 100%", fontsize=8, color="#5b6570")
salvar(fig, img / "03_matriz_consumo.png")

# ============ Página 4: lançamentos ============
cc_foco = por_cc.sort_values("pct_consumido", ascending=False).centro_custo.iloc[0]
fig = pagina("Despesas de produção · Lançamentos individuais · dados fictícios", [("Ano", "2025"), ("Mês", "Todos"), ("Unidade", "Todas"), ("Classe", "Todas"), ("Centro de custo", cc_foco)])
l = lanc[lanc.centro_custo == cc_foco].sort_values("data", ascending=False)
kpi(fig, [.01, .78, .24, .115], mi(l.valor.sum()), "GASTO NO PERÍODO"); kpi(fig, [.26, .78, .24, .115], f"{len(l):,}".replace(",", "."), "LANÇAMENTOS")
ax = painel(fig, [.01, .03, .98, .71], "Cada lançamento (mais recentes primeiro)")
top = l.head(22); fm = lambda s: f"{s[8:10]}/{s[5:7]}/{s[:4]}"
tabela(ax, ["Data", "Centro", "Classe", "Item", "Valor R$"], [[fm(r.data), r.centro_custo, r.classe, r.item, brl(r.valor)] for r in top.itertuples()],
       [.1, .17, .22, .31, .2], ["l", "l", "l", "l", "r"], total=[f"Total ({len(l)} lançamentos)", "", "", "", brl(l.valor.sum())], tam=8.5)
salvar(fig, img / "04_lancamentos.png")
