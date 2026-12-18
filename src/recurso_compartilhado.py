"""
contador guardado em arquivo (recurso compartilhado)
o sleep entre ler e gravar é de propósito, pq sem exclusão mútua dois processos
lêem o mesmo valor e um sobrescreve o outro
"""
import os
import time
from pathlib import Path


def zerar_contador(caminho):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text("0", encoding="utf-8")


def ler_contador(caminho):
    texto = Path(caminho).read_text(encoding="utf-8").strip()
    return int(texto) if texto else 0


def incrementar_contador(caminho, espera=0.2):
    """lê, espera um pouco e grava valor + 1. devolve (antes, depois)"""
    antes = ler_contador(caminho)
    time.sleep(espera)
    depois = antes + 1
    # grava num arquivo temporário e troca de nome... a troca é atômica, ent
    # ninguém lê um arquivo "pela metade"
    temporario = Path(f"{caminho}.{os.getpid()}.tmp")
    temporario.write_text(str(depois), encoding="utf-8")
    for _ in range(50):
        try:
            os.replace(temporario, caminho)
            break
        except PermissionError:      # windows: o outro está lendo agora
            time.sleep(0.01)
    return antes, depois
