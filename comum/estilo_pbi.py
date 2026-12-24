"""Estilo visual de painéis (inspirado no formato de relatórios do Power BI).
Funções para montar páginas com barra de filtros, cartões de indicadores, painéis brancos e matrizes com cores condicionais."""
import re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.text import Text
from matplotlib.ticker import ScalarFormatter, FuncFormatter

NAVY, VERDE, VERDE_ESC, AMAR, VERM = "#0f4c5c", "#2a9d8f", "#14665c", "#e9c46a", "#d1495b"
ESCURO = "#16212b"
LARANJA, AZUL, CINZA, FUNDO, TEXTO = "#f4845f", "#4361a8", "#a9b4bd", "#eef1f4", "#1b2733"
plt.rcParams.update({"text.parse_math": False, "font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#d5d9de", "axes.titleweight": "bold", "axes.titlesize": 12, "axes.titlelocation": "left",
                     "axes.titlecolor": NAVY, "axes.labelcolor": "#444"})


def mi(v, casas=1):
    """R$ 33,8 Mi / R$ 927,5 Mil"""
    s = f"{abs(v)/1e6:,.{casas}f}"
    if abs(v) >= 1e6: txt = f"R$ {abs(v)/1e6:.{casas}f} Mi"
    else: txt = f"R$ {abs(v)/1e3:.{casas}f} Mil"
    txt = txt.replace(".", ",")
    return ("-" if v < 0 else "") + txt


def pagina(titulo, filtros, marca="ESTUDO DE CASO · DADOS FICTÍCIOS", figsize=(14, 7.9)):
    """Barra superior escura com título e filtros em formato de pílula."""
    fig = plt.figure(figsize=figsize, facecolor=FUNDO)
    ax = fig.add_axes([0, 0.905, 1, 0.095]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.add_patch(Rectangle((0, 0), 1, 1, fc=ESCURO, ec="none"))
    ax.add_patch(Rectangle((0, 0), 0.006, 1, fc=LARANJA, ec="none"))
    ax.text(0.02, 0.66, titulo.split(" · ")[0], fontsize=13, fontweight="bold", color="white", va="center")
    ax.text(0.02, 0.27, " · ".join(titulo.split(" · ")[1:]) or marca, fontsize=8, color="#9fb0bf", va="center")
    n = len(filtros); x0, larg = 0.36, 0.63 / n
    for i, (rot, val) in enumerate(filtros):
        x = x0 + i * larg
        ax.text(x + 0.004, 0.80, rot.upper(), fontsize=6.8, fontweight="bold", color="#9fb0bf", va="center")
        ax.add_patch(FancyBboxPatch((x + 0.004, 0.18), larg - 0.016, 0.44, boxstyle="round,pad=0,rounding_size=0.06", mutation_aspect=0.012, fc="#243645", ec="#3a4f61", lw=.8))
        ax.text(x + 0.004 + (larg - 0.016) / 2, 0.40, f"{val}  ▾", fontsize=8.5 if len(val) < 12 else 7, color="white", ha="center", va="center", fontweight="bold")
    return fig


def _sombra(fig, rect):
    x, y, w, h = rect
    fig.add_artist(FancyBboxPatch((x + 0.0015, y - 0.003), w, h, boxstyle="round,pad=0,rounding_size=0.004", transform=fig.transFigure, fc="#c9ced4", ec="none", zorder=-2, alpha=.7))


def painel(fig, rect, titulo=None):
    _sombra(fig, rect)
    ax = fig.add_axes(rect); ax.set_facecolor("white")
    if titulo: ax.set_title(titulo, pad=8)
    for s in ax.spines.values(): s.set_visible(False)
    ax.spines["bottom"].set_visible(True); ax.tick_params(length=0)
    return ax


def kpi(fig, rect, valor, rotulo, cor=NAVY):
    _sombra(fig, rect)
    ax = fig.add_axes(rect); ax.axis("off"); ax.add_patch(Rectangle((0, 0), 1, 1, fc="white", ec="none", transform=ax.transAxes)); ax.add_patch(Rectangle((0, 0.94), 1, 0.06, fc=cor, ec="none", transform=ax.transAxes))
    ax.text(0.5, 0.60, valor, ha="center", va="center", fontsize=21, fontweight="bold", color=cor, transform=ax.transAxes)
    ax.text(0.5, 0.20, rotulo, ha="center", va="center", fontsize=9.5, color=NAVY, fontweight="bold", transform=ax.transAxes)
    return ax


def cor_consumo(v):
    """Formatação condicional: verde escuro até 90%, âmbar de 90 a 100%, vermelho acima de 100%."""
    if v is None or np.isnan(v): return "white", TEXTO
    if v > 100: return VERM, "white"
    if v >= 90: return AMAR, TEXTO
    return VERDE_ESC, "white"


def matriz(ax, linhas, colunas, valores, fmt=lambda v: f"{v:.1f}%", cor_fn=cor_consumo, nivel=None, larg_rot=0.17):
    """Matriz com formatação condicional. linhas: rótulos; nivel[i]=0 grupo (linha em negrito, sem cor) ou 1 filho (colorido)."""
    ax.axis("off"); ax.add_patch(Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="white", ec="none", zorder=-1)); ax.set_xlim(0, 1); n, m = len(linhas), len(colunas); ax.set_ylim(n + 1, 0)
    nivel = nivel or [1] * n; cw = (1 - larg_rot) / m
    for j, c in enumerate(colunas): ax.text(larg_rot + cw * (j + .5), .5, c, ha="center", va="center", fontweight="bold", color=NAVY, fontsize=8.5)
    ax.plot([0, 1], [1, 1], color="#4a90d9", lw=1)
    for i, r in enumerate(linhas):
        y = i + 1
        ax.text(0.005 + (0.02 if nivel[i] else 0), y + .5, r, va="center", ha="left", fontsize=8.3, fontweight="bold" if nivel[i] == 0 else "normal", color=TEXTO)
        for j in range(m):
            v = valores[i][j]
            if nivel[i] == 1 and v is not None and not (isinstance(v, float) and np.isnan(v)):
                fc, tc = cor_fn(v, i, j) if cor_fn.__code__.co_argcount == 3 else cor_fn(v); ax.add_patch(Rectangle((larg_rot + cw * j + .002, y + .04), cw - .004, .92, fc=fc, ec="none")); ax.text(larg_rot + cw * (j + .5), y + .5, fmt(v, j) if fmt.__code__.co_argcount == 2 else fmt(v), ha="center", va="center", color=tc, fontsize=7.6, fontweight="bold")
            elif v is not None and not (isinstance(v, float) and np.isnan(v)):
                ax.text(larg_rot + cw * (j + .5), y + .5, fmt(v, j) if fmt.__code__.co_argcount == 2 else fmt(v), ha="center", va="center", color=TEXTO, fontsize=7.8, fontweight="bold")


def tabela(ax, colunas, linhas, larguras, alinha=None, total=None, tam=8):
    """Tabela simples. larguras: frações que somam 1. alinha: 'l' ou 'r' por coluna."""
    ax.axis("off"); ax.add_patch(Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="white", ec="none", zorder=-1)); ax.set_xlim(0, 1); n = len(linhas) + (2 if total else 1); ax.set_ylim(n, 0)
    alinha = alinha or ["l"] * len(colunas); xs = np.concatenate([[0], np.cumsum(larguras)])
    def txt(j, y, s, **k):
        x = xs[j] + 0.005 if alinha[j] == "l" else xs[j + 1] - 0.008
        ax.text(x, y, s, ha="left" if alinha[j] == "l" else "right", va="center", fontsize=tam, color=TEXTO, **k)
    for j, c in enumerate(colunas): txt(j, .5, c, fontweight="bold")
    ax.plot([0, 1], [1, 1], color="#4a90d9", lw=1)
    for i, lin in enumerate(linhas):
        for j, v in enumerate(lin): txt(j, i + 1.5, str(v))
        ax.plot([0, 1], [i + 2, i + 2], color="#eceff2", lw=.6)
    if total:
        ax.add_patch(Rectangle((0, n - 1), 1, 1, fc="#f2f3f5", ec="none"))
        for j, v in enumerate(total): txt(j, n - .5, str(v), fontweight="bold")


def ptbr(fig):
    """Decimais com vírgula nos textos e eixos."""
    for ax in fig.axes:
        for eixo in (ax.xaxis, ax.yaxis):
            if isinstance(eixo.get_major_formatter(), ScalarFormatter):
                eixo.set_major_formatter(FuncFormatter(lambda v, p: ("%g" % v).replace(".", ",").replace("-", "\u2212")))
    for t in fig.findobj(Text):
        s = t.get_text()
        if s: t.set_text(re.sub(r"(\d)\.(\d{1,2})(?!\d)", r"\1,\2", s))


def salvar(fig, caminho):
    ptbr(fig); fig.savefig(caminho, dpi=150, facecolor=FUNDO); plt.close(fig)
