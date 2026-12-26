"""
Identidade visual da Meia Ponte nos gráficos do README.

Guarda as cores, as fontes e a moldura (marca, fundo e cartão branco) que o
painel usa. O notebook chama quadro() para abrir a figura e salvar()
para gravar, e assim toda imagem do repositório sai com a mesma aparência.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle

PASTA = Path(__file__).resolve().parent
IMAGENS = PASTA.parent / "imagens"
IMAGENS.mkdir(exist_ok=True)

# Ameixa para o resultado, lilás para o ano anterior e o que fica em segundo plano, coral só para alerta
AMEIXA, LILAS, CORAL = "#7B3A78", "#C9BACB", "#E2553D"
FAIXA, FUNDO, TEXTO, APOIO, BORDA, GRADE = "#3B1538", "#F3EFF4", "#2B1A2B", "#6B5A6C", "#E6DEE7", "#EFE9F0"

for arquivo in (PASTA / "marca").glob("*.ttf"):
    font_manager.fontManager.addfont(arquivo)
FONTE_TITULO = "Fira Sans SemiBold"

plt.rcParams.update({
    "font.family": "Open Sans", "font.size": 10.5, "text.color": TEXTO,
    "axes.labelcolor": APOIO, "xtick.color": APOIO, "ytick.color": APOIO, "xtick.major.size": 0, "ytick.major.size": 0,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": BORDA,
    "axes.grid": True, "grid.color": GRADE, "axes.axisbelow": True, "legend.frameon": False,
})


def br(valor, casas=1):
    """Número no padrão brasileiro: 1.234,5"""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def retangulo(fundo, x, y, largura, altura, cor, **opcoes):
    fundo.add_patch(Rectangle((x, y), largura, altura, **{"facecolor": cor, "lw": 0, **opcoes}))


def cartao(fundo, x, y, largura, altura, raio):
    fundo.add_patch(FancyBboxPatch((x, y), largura, altura, boxstyle=f"round,pad=0,rounding_size={raio}",
                                   facecolor="white", edgecolor=BORDA, lw=0.8))


def marca(fundo, x, y, largura=40):
    fundo.imshow(plt.imread(PASTA / "marca" / "marca.png"), extent=(x, x + largura, y + largura * 0.75, y), aspect="auto", zorder=3)


def moldura(fundo, altura, titulo, subtitulo):
    """Desenha a parte fixa e devolve a área do gráfico: esquerda, topo, direita e base."""
    retangulo(fundo, 0, 0, 960, altura, FUNDO)
    retangulo(fundo, 0, 0, 960, 126, FAIXA)
    for arco in range(8):  # a borda da faixa repete os arcos de uma ponte
        fundo.add_patch(Ellipse((60 + arco * 120, 126), 106, 28, facecolor=FUNDO, lw=0))
    retangulo(fundo, 0, 126, 960, 20, FUNDO)
    retangulo(fundo, 0, 46, 960, 1, "#54264F")
    marca(fundo, 22, 9, largura=38)
    fundo.text(70, 18, "Meia Ponte", color="white", fontsize=12.5, fontfamily=FONTE_TITULO, fontweight=600, va="center")
    fundo.text(70, 34, "Serviços Terceirizados", color="#DCC8DB", fontsize=8, va="center")
    fundo.text(22, 68, titulo, color="white", fontsize=16, fontfamily=FONTE_TITULO, fontweight=600, va="center")
    fundo.text(22, 92, subtitulo, color="#DCC8DB", fontsize=10, va="center")
    cartao(fundo, 20, 136, 920, altura - 156, raio=10)
    return 36, 150, 926, altura - 32


def quadro(titulo, subtitulo, altura=5.4, colunas=1, **opcoes):
    """Abre uma figura de 960 pontos de largura já com a moldura da empresa."""
    fig, eixos = plt.subplots(1, colunas, figsize=(9.6, altura), layout="constrained", **opcoes)
    fundo = fig.add_axes((0, 0, 1, 1), zorder=-1)
    fundo.axis("off")
    pontos = altura * 100
    esquerda, topo, direita, base = moldura(fundo, pontos, titulo, subtitulo)
    fundo.set(xlim=(0, 960), ylim=(pontos, 0))
    fig.get_layout_engine().set(rect=(esquerda / 960, 1 - base / pontos, (direita - esquerda) / 960, (base - topo) / pontos))
    return fig, eixos


def salvar(fig, nome):
    fig.savefig(IMAGENS / nome, dpi=200)
