"""
Testes do algoritmo usando uma comunicação "falsa" (sem rede de verdade).

- Testes de regra: uma função enviar() que só anota o que foi enviado.
- Teste de concorrência: 5 processos em threads, trocando mensagens por uma
  rede em memória com atrasos aleatórios, disputando a seção crítica.
"""
import threading
import time

import pytest

from src.comunicacao_memoria import RedeMemoria
from src.relogio_lamport import RelogioLamport
from src.ricart_agrawala import Estado, RicartAgrawala


class EnvioFalso:
    """Guarda as mensagens enviadas numa lista, em vez de mandar pela rede."""
    def __init__(self):
        self.enviadas = []

    def __call__(self, destino, msg):
        self.enviadas.append((destino, msg))

    def do_tipo(self, tipo):
        return [(d, m) for d, m in self.enviadas if m["tipo"] == tipo]


def novo(meu_id=1, outros=(2, 3)):
    envio = EnvioFalso()
    return RicartAgrawala(meu_id, list(outros), RelogioLamport(), envio), envio


def pedir_em_thread(ra):
    t = threading.Thread(target=ra.pedir_acesso, kwargs={"timeout": 5})
    t.start()
    for _ in range(100):                     # espera o pedido ser enviado
        if ra.estado == Estado.QUERENDO:
            break
        time.sleep(0.01)
    return t


def test_responde_na_hora_quando_liberado():
    ra, envio = novo()
    ra.ao_receber({"tipo": "REQUEST", "remetente": 2, "timestamp": 5})
    assert envio.do_tipo("REPLY")[0][0] == 2
    assert ra.fila_adiada == []


def test_adia_resposta_quando_esta_dentro():
    ra, envio = novo(outros=())
    ra.pedir_acesso()                         # sozinho: entra direto
    assert ra.estado == Estado.DENTRO
    ra.ao_receber({"tipo": "REQUEST", "remetente": 2, "timestamp": 1})
    assert envio.do_tipo("REPLY") == []
    assert ra.fila_adiada == [2]


def test_ao_liberar_responde_a_fila_adiada():
    ra, envio = novo(outros=())
    ra.pedir_acesso()
    ra.ao_receber({"tipo": "REQUEST", "remetente": 2, "timestamp": 1})
    ra.ao_receber({"tipo": "REQUEST", "remetente": 3, "timestamp": 2})
    ra.liberar_acesso()
    assert [d for d, _ in envio.do_tipo("REPLY")] == [2, 3]
    assert ra.estado == Estado.LIBERADO and ra.fila_adiada == []


def test_pedir_manda_request_para_todos_e_espera_todos():
    ra, envio = novo(outros=(2, 3))
    t = pedir_em_thread(ra)
    assert sorted(d for d, _ in envio.do_tipo("REQUEST")) == [2, 3]
    ra.ao_receber({"tipo": "REPLY", "remetente": 2, "timestamp": 9})
    time.sleep(0.05)
    assert ra.estado == Estado.QUERENDO      # ainda falta o 3
    ra.ao_receber({"tipo": "REPLY", "remetente": 3, "timestamp": 9})
    t.join(timeout=2)
    assert ra.estado == Estado.DENTRO


def test_querendo_adia_pedido_com_menos_prioridade():
    ra, envio = novo(meu_id=1)
    t = pedir_em_thread(ra)                   # meu pedido tem timestamp 1
    ra.ao_receber({"tipo": "REQUEST", "remetente": 2, "timestamp": 5})
    assert envio.do_tipo("REPLY") == []       # (1,1) < (5,2): eu tenho prioridade
    assert ra.fila_adiada == [2]
    for i in (2, 3):
        ra.ao_receber({"tipo": "REPLY", "remetente": i, "timestamp": 6})
    t.join(timeout=2)


def test_querendo_responde_pedido_com_mais_prioridade():
    ra, envio = novo(meu_id=3)
    ra.relogio.atualizar(9)                    # meu pedido vai sair com ts 11
    t = pedir_em_thread(ra)
    ra.ao_receber({"tipo": "REQUEST", "remetente": 2, "timestamp": 4})
    assert [d for d, _ in envio.do_tipo("REPLY")] == [2]
    for i in (1, 2):
        ra.ao_receber({"tipo": "REPLY", "remetente": i, "timestamp": 20})
    t.join(timeout=2)


def test_empate_de_timestamp_menor_id_ganha():
    ra, envio = novo(meu_id=2, outros=(1, 3))
    t = pedir_em_thread(ra)                    # meu pedido: (1, 2)
    ra.ao_receber({"tipo": "REQUEST", "remetente": 1, "timestamp": 1})
    ra.ao_receber({"tipo": "REQUEST", "remetente": 3, "timestamp": 1})
    assert [d for d, _ in envio.do_tipo("REPLY")] == [1]   # (1,1) ganha de mim
    assert ra.fila_adiada == [3]                           # (1,3) perde de mim
    for i in (1, 3):
        ra.ao_receber({"tipo": "REPLY", "remetente": i, "timestamp": 5})
    t.join(timeout=2)


def test_recebimento_atualiza_relogio_de_lamport():
    ra, _ = novo()
    ra.ao_receber({"tipo": "REQUEST", "remetente": 2, "timestamp": 40})
    assert ra.relogio.valor >= 41


def test_liberar_sem_estar_dentro_da_erro():
    ra, _ = novo()
    with pytest.raises(RuntimeError):
        ra.liberar_acesso()


def test_timeout_quando_alguem_nao_responde():
    ra, _ = novo(outros=(2,))
    with pytest.raises(TimeoutError):
        ra.pedir_acesso(timeout=0.2)


@pytest.mark.parametrize("n_processos", [2, 3, 5])
def test_concorrencia_nunca_dois_dentro(n_processos):
    """Vários processos (threads) disputando; conta quantos estão dentro."""
    rede = RedeMemoria(atraso_max=0.01, semente=42)
    ids = list(range(1, n_processos + 1))
    algoritmos = {}
    for i in ids:
        algoritmos[i] = RicartAgrawala(i, ids, RelogioLamport(), rede.enviar)
        rede.registrar(i, algoritmos[i].ao_receber)

    trava = threading.Lock()
    estado = {"dentro": 0, "maximo": 0, "contador": 0}
    acessos = 8

    def trabalhar(i):
        for _ in range(acessos):
            with algoritmos[i].secao_critica(timeout=10):
                with trava:
                    estado["dentro"] += 1
                    estado["maximo"] = max(estado["maximo"], estado["dentro"])
                valor = estado["contador"]      # leitura -> pausa -> escrita
                time.sleep(0.002)
                estado["contador"] = valor + 1
                with trava:
                    estado["dentro"] -= 1

    threads = [threading.Thread(target=trabalhar, args=(i,)) for i in ids]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60)
    rede.encerrar()

    assert estado["maximo"] == 1                       # nunca dois ao mesmo tempo
    assert estado["contador"] == n_processos * acessos  # nada se perdeu
    # 2(N-1) mensagens por acesso: N-1 REQUEST + N-1 REPLY
    assert rede.mensagens_enviadas == n_processos * acessos * 2 * (n_processos - 1)
