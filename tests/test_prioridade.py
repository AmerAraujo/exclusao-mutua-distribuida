"""Testes da regra de prioridade: menor timestamp ganha; empate, menor id."""
from src.ricart_agrawala import RicartAgrawala

prioridade = RicartAgrawala.tem_prioridade


def test_menor_timestamp_ganha_mesmo_com_id_maior():
    assert prioridade(2, 5, 3, 1)          # (ts=2, id=5) ganha de (ts=3, id=1)
    assert not prioridade(3, 1, 2, 5)


def test_empate_decide_pelo_menor_id():
    assert prioridade(2, 1, 2, 4)          # (ts=2, id=1) ganha de (ts=2, id=4)
    assert not prioridade(2, 4, 2, 1)


def test_pedido_nao_tem_prioridade_sobre_ele_mesmo():
    assert not prioridade(7, 3, 7, 3)
