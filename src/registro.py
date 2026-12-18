"""
log de quem entrou e saiu da seção crítica (logs/acessos.csv)
formato: processo,evento,timestamp_lamport,hora_real,valor_contador
"""
from datetime import datetime
from pathlib import Path

CABECALHO = "processo,evento,timestamp_lamport,hora_real,valor_contador\n"


def preparar_log(caminho):
    """cria o log (ou limpa se já existir) só com o cabeçalho"""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(CABECALHO, encoding="utf-8")


def registrar(caminho, processo, evento, timestamp_lamport, valor_contador):
    """escreve uma linha no fim do log, modo "a" p/ não apagar o q os outros escreveram"""
    hora = datetime.now().isoformat(timespec="milliseconds")
    linha = f"{processo},{evento},{timestamp_lamport},{hora},{valor_contador}\n"
    with open(caminho, "a", encoding="utf-8") as f:
        f.write(linha)
        f.flush()
    return linha
