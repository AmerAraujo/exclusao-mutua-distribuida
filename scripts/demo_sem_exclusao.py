"""
mesma demo, mas sem o ricart-agrawala, p/ mostrar a condição de corrida
o contador termina menor do q devia e o verificador dá FALHA (é o esperado aqui)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.executar_demo import main

if __name__ == "__main__":
    argumentos = sys.argv[1:] or ["--processos", "3", "--acessos", "5"]
    main(argumentos + ["--sem-exclusao"])
    print("\n(aqui o FALHA é o esperado, sem exclusão mútua dá condição de corrida)")
    sys.exit(0)
