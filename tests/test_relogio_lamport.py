"""Testes unitários do relógio de Lamport."""
import threading

from src.relogio_lamport import RelogioLamport


def test_comeca_em_zero():
    assert RelogioLamport().valor == 0


def test_tick_soma_um():
    r = RelogioLamport()
    assert r.tick() == 1
    assert r.tick() == 2
    assert r.valor == 2


def test_atualizar_pega_o_maior_mais_um():
    r = RelogioLamport(3)
    assert r.atualizar(10) == 11      # max(3, 10) + 1


def test_atualizar_com_valor_menor_ainda_soma_um():
    r = RelogioLamport(20)
    assert r.atualizar(5) == 21       # max(20, 5) + 1


def test_tick_e_seguro_com_varias_threads():
    r = RelogioLamport()
    threads = [threading.Thread(target=lambda: [r.tick() for _ in range(1000)])
               for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert r.valor == 8000            # nenhum tick se perdeu
