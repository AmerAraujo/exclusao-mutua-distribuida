"""
Algoritmo de Ricart-Agrawala para exclusão mútua.
O processo pede permissão a todos e só entra na seção crítica quando todos responderem.
"""

import threading
from contextlib import contextmanager
from enum import Enum


class Estado(Enum):
    LIBERADO = "LIBERADO"   
    QUERENDO = "QUERENDO"   
    DENTRO = "DENTRO"       


class RicartAgrawala:
    def __init__(self, meu_id, ids_outros, relogio, enviar):
        """
        meu_id      -> número deste processo (ex.: 2)
        ids_outros  -> ids de TODOS os outros processos (ex.: [1, 3])
        relogio     -> objeto RelogioLamport (tick() e atualizar() devolvem o valor)
        enviar      -> função enviar(id_destino, dicionario_mensagem)
        """
        self.meu_id = meu_id
        self.ids_outros = [i for i in ids_outros if i != meu_id]
        self.relogio = relogio
        self.enviar = enviar

        self.estado = Estado.LIBERADO
        self.timestamp_pedido = None       
        self.respostas_recebidas = set()   
        self.fila_adiada = []              
        self._cond = threading.Condition()

    # Regra de prioridade

    @staticmethod
    def tem_prioridade(ts_a, id_a, ts_b, id_b):
        """True se o pedido A é mais antigo que o B.

        Compara primeiro o timestamp; em caso de empate, ganha o menor id.
        """
        return (ts_a, id_a) < (ts_b, id_b)

    # 1) Pedir acesso

    def pedir_acesso(self, timeout=None):
        """Bloqueia até este processo poder entrar na seção crítica."""
        with self._cond:
            if self.estado != Estado.LIBERADO:
                raise RuntimeError("Já pedi ou já estou dentro da seção crítica")
            self.estado = Estado.QUERENDO
            self.timestamp_pedido = self.relogio.tick()
            self.respostas_recebidas = set()
            ts = self.timestamp_pedido

        for destino in self.ids_outros:
            self.enviar(destino, {"tipo": "REQUEST", "remetente": self.meu_id,
                                  "timestamp": ts})

        with self._cond:
            ok = self._cond.wait_for(
                lambda: self.respostas_recebidas >= set(self.ids_outros),
                timeout=timeout)
            if not ok:
                raise TimeoutError(
                    f"Processo {self.meu_id}: faltaram respostas de "
                    f"{set(self.ids_outros) - self.respostas_recebidas}")
            self.estado = Estado.DENTRO
            return self.timestamp_pedido

    # 2) Liberar acesso
   
    def liberar_acesso(self):
        """Sai da seção crítica e responde quem estava esperando."""
        with self._cond:
            if self.estado != Estado.DENTRO:
                raise RuntimeError("Só pode liberar quem está DENTRO")
            self.estado = Estado.LIBERADO
            self.timestamp_pedido = None
            adiados, self.fila_adiada = self.fila_adiada, []
        for destino in adiados:
            self._responder(destino)

    @contextmanager
    def secao_critica(self, timeout=None):
        """Pede o acesso, executa e libera no final. """
        self.pedir_acesso(timeout=timeout)
        try:
            yield
        finally:
            self.liberar_acesso()

    # 3) Tratamento das mensagens que chegam pela rede
    def ao_receber(self, msg):
        """Ponto de entrada chamado pela camada de comunicação."""
        self.relogio.atualizar(msg["timestamp"])  # regra do relógio de Lamport
        if msg["tipo"] == "REQUEST":
            self.ao_receber_request(msg)
        elif msg["tipo"] == "REPLY":
            self.ao_receber_reply(msg)

    def ao_receber_request(self, msg):
        quem, ts_dele = msg["remetente"], msg["timestamp"]
        with self._cond:
            adiar = (
                self.estado == Estado.DENTRO
                or (self.estado == Estado.QUERENDO
                    and self.tem_prioridade(self.timestamp_pedido, self.meu_id,
                                            ts_dele, quem))
            )
            if adiar:
                self.fila_adiada.append(quem)
        if not adiar:
            self._responder(quem)

    def ao_receber_reply(self, msg):
        with self._cond:
            if self.estado == Estado.QUERENDO:
                self.respostas_recebidas.add(msg["remetente"])
                self._cond.notify_all()   # acorda quem está em pedir_acesso()

    def _responder(self, destino):
        self.enviar(destino, {"tipo": "REPLY", "remetente": self.meu_id,
                              "timestamp": self.relogio.tick()})
