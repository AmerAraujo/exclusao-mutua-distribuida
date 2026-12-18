"""Faz o pytest enxergar a pasta raiz do projeto (para 'import src...')."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
