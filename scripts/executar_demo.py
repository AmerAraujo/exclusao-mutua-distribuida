import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from scripts.verificar_log import main as verificar_main  
from src.recurso_compartilhado import zerar_contador  
from src.registro import preparar_log  


def main(argv=None):
    p = argparse.ArgumentParser(description="Demonstração da exclusão mútua distribuída")
    p.add_argument("--processos", type=int, default=3)
    p.add_argument("--acessos", type=int, default=5, help="acessos por processo")
    p.add_argument("--espera", type=float, default=0.2, help="segundos dentro da seção crítica")
    p.add_argument("--pausa-max", type=float, default=0.3)
    p.add_argument("--porta-base", type=int, default=5001)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--sem-exclusao", action="store_true")
    p.add_argument("--pasta-saida", default=str(RAIZ),
                   help="onde criar logs/ e dados/ (padrão: raiz do projeto)")
    args = p.parse_args(argv)

    saida = Path(args.pasta_saida)
    log = saida / "logs" / "acessos.csv"
    contador = saida / "dados" / "contador.txt"
    config = saida / "logs" / "config_demo.json"
    preparar_log(log)
    zerar_contador(contador)
    config.write_text(json.dumps({"processos": [
        {"id": i, "host": args.host, "porta": args.porta_base + i - 1}
        for i in range(1, args.processos + 1)]}, indent=2), encoding="utf-8")

    modo = "SEM exclusão mútua" if args.sem_exclusao else "COM Ricart–Agrawala"
    print(f"Subindo {args.processos} processos, {args.acessos} acessos cada ({modo})\n", flush=True)

    inicio = time.time() + 1.5   # todos começam a disputar no mesmo instante
    processos = []
    for i in range(1, args.processos + 1):
        comando = [sys.executable, "-m", "src.processo", "--id", str(i),
                   "--config", str(config), "--acessos", str(args.acessos),
                   "--espera", str(args.espera), "--pausa-max", str(args.pausa_max),
                   "--contador", str(contador), "--log", str(log),
                   "--inicio", str(inicio)]
        if args.sem_exclusao:
            comando.append("--sem-exclusao")
        processos.append(subprocess.Popen(comando, cwd=RAIZ))

    t0 = time.time()
    erros = sum(1 for pr in processos if pr.wait(timeout=600) != 0)
    print(f"\nTodos os processos terminaram em {time.time() - t0:.1f} s "
          f"({erros} com erro)\n", flush=True)

    resultado = verificar_main(["--log", str(log), "--contador", str(contador),
                                "--esperado", str(args.processos * args.acessos)])
    return 1 if erros else resultado


if __name__ == "__main__":
    sys.exit(main())
