# Exclusão Mútua Distribuída com Ricart–Agrawala

Trabalho final de Sistemas Distribuídos (UFU, 2026/2).

Vários processos independentes, cada um com sua porta TCP, disputam um contador gravado em arquivo. Para que só um processo por vez entre na seção crítica, eles usam o algoritmo exigido no trabalho, **Ricart–Agrawala** com **relógios de Lamport**, trocando mensagens `REQUEST` e `REPLY` em JSON. Cada entrada e saída é registrada em `logs/acessos.csv`, e um verificador confere no log se a exclusividade de acesso da seção crítica foi respeitada.

##  1. Como rodar

É preciso apenas Python 3.10+, já que o trabalho utiliza apenas a biblioteca padrão.

```bash
git clone https://github.com/AmerAraujo/exclusao-mutua-distribuida.git
cd exclusao-mutua-distribuida
python scripts/executar_demo.py
```

Aqui, sobe-se 3 processos, cada um entra 5 vezes na seção crítica, e no final aparece:

```
Contador final ...........: 15 (esperado 15)
OK: exclusão mútua respeitada (nenhuma sobreposição, nenhum incremento perdido)
```

| Comando | O que faz |
|---|---|
| `python scripts/executar_demo.py --processos 5 --acessos 10` | 5 processos, 10 acessos cada |
| `python scripts/demo_sem_exclusao.py` | Mesmos processos sem o algoritmo: o contador sai errado e o verificador mostra `FALHA` |
| `python scripts/verificar_log.py` | Verifica o último log |
| `python scripts/gerar_graficos.py` | Gera as linhas do tempo (precisa de `matplotlib`) |

Para rodar um processo por terminal, colocamos referências em [`exemplos/`](exemplos/README.md).

##  2. Testes

```bash
pip install pytest
python -m pytest -v
```

Conduzimos testes unitários (relógio, prioridade, regras do algoritmo com uma rede falsa em memória, verificador) e também de integração (sobe processos reais por TCP e confere o log).

##  3. Estrutura

```
src/        relogio_lamport.py, comunicacao.py, ricart_agrawala.py,
            recurso_compartilhado.py, registro.py, processo.py,
            comunicacao_memoria.py (rede falsa para os testes)
scripts/    executar_demo.py, verificar_log.py, demo_sem_exclusao.py,
            gerar_graficos.py, limpar.py
tests/      testes com pytest
exemplos/   exemplos de uso
docs/       relatorio.pdf, imagens/ e evidencias/ (saídas das execuções)
```

## 4. Integrantes

| Integrante | Matrícula | Parte |
|---|---|---|
| Alexander Di Marcus Silva | 12411BSI212 | Comunicação TCP, relógio de Lamport e processo |
| Amer Luis de Araújo Florêncio | 12411BSI343 | Algoritmo Ricart–Agrawala |
| Eduardo Souza Rocha | 12411BSI235 | Contador, log de acessos e verificação |
| Heitor Teixeira de Menezes | 12411BSI245 | Testes e exemplos |
| Patrick Ramos Barbosa | 12411BSI234 | Script de execução, README e relatório |
