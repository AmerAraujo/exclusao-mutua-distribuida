"""
Rede simulada em memória, usada nos testes no lugar do TCP.
Tem um atraso aleatório para as mensagens chegarem fora de ordem.
"""
import queue
import random
import threading
import time


class RedeMemoria:
    def __init__(self, atraso_max=0.0, semente=None):
        self.atraso_max = atraso_max
        self._aleatorio = random.Random(semente)
        self._caixas = {}
        self.mensagens_enviadas = 0
        self._trava = threading.Lock()

    def registrar(self, id_processo, ao_receber):
        caixa = queue.Queue()
        self._caixas[id_processo] = caixa

        def entregador():
            while True:
                msg = caixa.get()
                if msg is None:
                    return
                ao_receber(msg)

        threading.Thread(target=entregador, daemon=True).start()

    def enviar(self, id_destino, msg):
        with self._trava:
            self.mensagens_enviadas += 1
            atraso = self._aleatorio.uniform(0, self.atraso_max)
        caixa = self._caixas[id_destino]
        copia = dict(msg)  
        if atraso:
            threading.Timer(atraso, caixa.put, args=(copia,)).start()
        else:
            caixa.put(copia)

    def encerrar(self):
        for caixa in self._caixas.values():
            caixa.put(None)
