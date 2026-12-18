import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.recurso_compartilhado import zerar_contador  
from src.registro import preparar_log  

if __name__ == "__main__":
    zerar_contador(RAIZ / "dados" / "contador.txt")
    preparar_log(RAIZ / "logs" / "acessos.csv")
    print("Contador zerado (dados/contador.txt) e log limpo (logs/acessos.csv).")
