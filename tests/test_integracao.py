"""
Teste de integração: sobe processos DE VERDADE (programas separados,
conversando por TCP) e confere o log no final.
"""
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
# Garante saída em UTF-8 (acentos) também no Windows, onde o padrão é cp1252.
AMBIENTE = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def rodar_demo(tmp_path, *extras):
    porta = random.randint(20000, 40000)
    comando = [sys.executable, "scripts/executar_demo.py", "--processos", "3",
               "--acessos", "4", "--espera", "0.05", "--pausa-max", "0.05",
               "--porta-base", str(porta), "--pasta-saida", str(tmp_path), *extras]
    return subprocess.run(comando, cwd=RAIZ, capture_output=True, text=True,
                          encoding="utf-8", timeout=180, env=AMBIENTE)


def test_tres_processos_com_ricart_agrawala(tmp_path):
    r = rodar_demo(tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "OK: exclusão mútua respeitada" in r.stdout
    assert (tmp_path / "dados" / "contador.txt").read_text().strip() == "12"


@pytest.mark.parametrize("n", [5])
def test_cinco_processos(tmp_path, n):
    porta = random.randint(20000, 40000)
    r = subprocess.run([sys.executable, "scripts/executar_demo.py", "--processos", str(n),
                        "--acessos", "3", "--espera", "0.05", "--pausa-max", "0.05",
                        "--porta-base", str(porta), "--pasta-saida", str(tmp_path)],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=180, env=AMBIENTE)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / "dados" / "contador.txt").read_text().strip() == str(n * 3)


def test_sem_exclusao_o_verificador_acusa_erro(tmp_path):
    porta = random.randint(20000, 40000)
    r = subprocess.run([sys.executable, "scripts/executar_demo.py", "--processos", "3",
                        "--acessos", "4", "--espera", "0.2", "--pausa-max", "0.0",
                        "--porta-base", str(porta), "--pasta-saida", str(tmp_path),
                        "--sem-exclusao"],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", timeout=180, env=AMBIENTE)
    assert r.returncode == 1
    assert "FALHA" in r.stdout
