"""
gera as linhas do tempo do relatório, com e sem o algoritmo
precisa do matplotlib (pip install matplotlib)
"""
import argparse
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    sys.exit("Instale o matplotlib antes: pip install matplotlib")

from scripts.executar_demo import main as executar
from scripts.verificar_log import ler_log, montar_acessos

CORES = ["#2a6fdb", "#e07b39", "#3a9a5b", "#b5487a", "#7a5cc7", "#8a8a2a"]


def linha_do_tempo(caminho_log, titulo, destino):
    acessos = montar_acessos(ler_log(caminho_log))
    t0 = min(a["inicio"] for a in acessos)
    processos = sorted({a["processo"] for a in acessos})
    fig, ax = plt.subplots(figsize=(10, 0.6 * len(processos) + 1.6))
    for a in acessos:
        ini = (a["inicio"] - t0).total_seconds()
        dur = (a["fim"] - a["inicio"]).total_seconds()
        ax.barh(a["processo"], dur, left=ini, height=0.6,
                color=CORES[(a["processo"] - 1) % len(CORES)], edgecolor="white")
    ax.set_yticks(processos)
    ax.set_yticklabels([f"P{p}" for p in processos])
    ax.invert_yaxis()
    ax.set_xlabel("tempo desde o primeiro acesso (s)")
    ax.set_title(titulo)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(destino, dpi=150)
    plt.close(fig)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--processos", type=int, default=5)
    p.add_argument("--acessos", type=int, default=5)
    args = p.parse_args(argv)
    esperado = args.processos * args.acessos
    imagens = RAIZ / "docs" / "imagens"
    imagens.mkdir(parents=True, exist_ok=True)

    finais = {}
    for modo, extra, porta in (("com", [], 5101), ("sem", ["--sem-exclusao"], 5201)):
        pasta = RAIZ / "resultados" / modo
        executar(["--processos", str(args.processos), "--acessos", str(args.acessos),
                  "--porta-base", str(porta), "--pasta-saida", str(pasta), *extra])
        finais[modo] = int((pasta / "dados" / "contador.txt").read_text().strip())
        titulo = ("Com Ricart-Agrawala: um processo por vez" if modo == "com"
                  else "Sem exclusão mútua: processos ao mesmo tempo")
        linha_do_tempo(pasta / "logs" / "acessos.csv", titulo,
                       imagens / f"linha_do_tempo_{modo}.png")

    print(f"\nGráficos salvos em {imagens}")
    print(f"Contador final: esperado {esperado}, com {finais['com']}, sem {finais['sem']}")


if __name__ == "__main__":
    main()
