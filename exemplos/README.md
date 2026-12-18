# Exemplos de uso

Rode os comandos na pasta raiz do projeto.

## Exemplo 1: 5 processos

```bash
python scripts/executar_demo.py --processos 5 --acessos 10
```

Contador final esperado: **50**.

## Exemplo 2: um processo por terminal

Abra 4 terminais. No primeiro, limpe as saídas anteriores:

```bash
python scripts/limpar.py
```

Em cada um dos outros três, rode um processo (o P1 pede mais vezes que os outros):

```bash
python -m src.processo --id 1 --acessos 15 --config exemplos/config_3_processos.json
python -m src.processo --id 2 --acessos 3  --config exemplos/config_3_processos.json
python -m src.processo --id 3 --acessos 3  --config exemplos/config_3_processos.json
```

Quando os três terminarem, no primeiro terminal:

```bash
python scripts/verificar_log.py --esperado 21
```
