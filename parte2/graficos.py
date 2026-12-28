"""Lê a saída do IOZone em parte2/resultados, calcula média e desvio das repetições e gera o gráfico EXT4 x NTFS."""

import csv
import re
import statistics
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PASTA = Path(__file__).resolve().parent
RESULTADOS = PASTA / "resultados"
FIGURAS = PASTA.parent / "figuras"
SAIDA_CSV = RESULTADOS / "resumo.csv"

SISTEMAS = {"ext4": ("EXT4", "#4d7cfe"), "ntfs": ("NTFS", "#ff6b5b")}
# (arquivo, relatório do IOZone, rótulo no gráfico, painel)
TESTES = [
    ("sequencial", "Writer report", "Escrita", 0),
    ("sequencial", "Reader report", "Leitura", 0),
    ("aleatorio", "Random write report", "Escrita", 1),
    ("aleatorio", "Random read report", "Leitura", 1),
]
PAINEIS = ["Sequencial, blocos de 1 MB", "Aleatório, blocos de 4 KB"]


def ler_relatorio(arquivo: Path, relatorio: str) -> float:
    """Devolve a vazão em MB/s do relatório pedido (o IOZone grava em KB/s)."""
    texto = arquivo.read_text()
    achado = re.search(rf'"{relatorio}"\s*\n\s*"\d+"\s*\n"\d+"\s+(\d+)', texto)
    if not achado:
        sys.exit(f"Relatório '{relatorio}' não encontrado em {arquivo.name}")
    return int(achado.group(1)) / 1024


def resumir() -> list[dict]:
    linhas = []
    for fs in SISTEMAS:
        for tipo, relatorio, rotulo, painel in TESTES:
            valores = [
                ler_relatorio(arq, relatorio)
                for arq in sorted(RESULTADOS.glob(f"{fs}-{tipo}-*.txt"))
            ]
            if not valores:
                sys.exit(f"Sem arquivos {fs}-{tipo}-*.txt em {RESULTADOS}")
            linhas.append(
                {
                    "sistema": fs,
                    "teste": f"{rotulo} ({PAINEIS[painel]})",
                    "painel": painel,
                    "rotulo": rotulo,
                    "repeticoes": len(valores),
                    "media_mb_s": statistics.mean(valores),
                    "desvio_mb_s": (
                        statistics.stdev(valores) if len(valores) > 1 else 0.0
                    ),
                    "valores_mb_s": " ".join(f"{v:.1f}" for v in valores),
                }
            )
    return linhas


def salvar_csv(linhas: list[dict]) -> None:
    campos = ["sistema", "teste", "repeticoes", "media_mb_s", "desvio_mb_s"]
    campos.append("valores_mb_s")
    with SAIDA_CSV.open("w", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow(
                {
                    **linha,
                    "media_mb_s": f"{linha['media_mb_s']:.1f}",
                    "desvio_mb_s": f"{linha['desvio_mb_s']:.1f}",
                }
            )


def desenhar(linhas: list[dict], arquivo: Path, largura_polegadas: float) -> None:
    """Desenha os dois painéis. Uma figura mais estreita deixa a letra maior em relação ao gráfico."""
    plt.rcParams.update({"font.size": 15, "axes.edgecolor": "#1f1a2e"})
    fig, eixos = plt.subplots(
        1,
        2,
        figsize=(largura_polegadas, largura_polegadas * 0.475),
        dpi=1600 / largura_polegadas,
    )
    largura = 0.38
    for painel, eixo in enumerate(eixos):
        rotulos = ["Escrita", "Leitura"]
        for i, (fs, (nome, cor)) in enumerate(SISTEMAS.items()):
            dados = [
                next(
                    linha
                    for linha in linhas
                    if linha["sistema"] == fs
                    and linha["painel"] == painel
                    and linha["rotulo"] == rotulo
                )
                for rotulo in rotulos
            ]
            xs = [x + (i - 0.5) * (largura + 0.02) for x in range(len(rotulos))]
            medias = [d["media_mb_s"] for d in dados]
            barras = eixo.bar(
                xs,
                medias,
                largura,
                yerr=[d["desvio_mb_s"] for d in dados],
                color=cor,
                edgecolor="#1f1a2e",
                linewidth=2,
                capsize=6,
                label=nome,
            )
            # Escrevendo a média acima da barra de erro, para o número não cruzar a linha do desvio
            for barra, dado in zip(barras, dados):
                eixo.annotate(
                    f"{dado['media_mb_s']:.0f}",
                    (
                        barra.get_x() + barra.get_width() / 2,
                        dado["media_mb_s"] + dado["desvio_mb_s"],
                    ),
                    xytext=(0, 6),
                    textcoords="offset points",
                    ha="center",
                    fontsize=15,
                    color="#1f1a2e",
                )
        eixo.set_xticks(range(len(rotulos)), rotulos, fontsize=16)
        eixo.set_title(PAINEIS[painel], fontsize=18, fontweight="bold", pad=14)
        eixo.set_ylabel("Vazão (MB/s)")
        eixo.margins(y=0.15)
        eixo.grid(axis="y", color="#e2dccf", linewidth=1)
        eixo.set_axisbelow(True)
        for lado in ("top", "right"):
            eixo.spines[lado].set_visible(False)
        eixo.legend(frameon=False, fontsize=15)
    fig.tight_layout(w_pad=4)
    fig.savefig(arquivo, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    resumo = resumir()
    salvar_csv(resumo)
    # Gerando uma versão para o texto e outra, com letra maior, para o slide
    desenhar(resumo, FIGURAS / "fig5-iozone.png", 16)
    desenhar(resumo, FIGURAS / "fig5-iozone-slide.png", 11)
    for linha in resumo:
        print(
            f"{linha['sistema']:5} {linha['teste']:38} "
            f"{linha['media_mb_s']:8.1f} ± {linha['desvio_mb_s']:6.1f} MB/s "
            f"[{linha['valores_mb_s']}]"
        )
