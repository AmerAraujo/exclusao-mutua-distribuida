# Exemplos de uso

Ó, é preciso rodar os comandos na pasta raiz do projeto.

## Exemplo 1: 5 processos

```bash
python scripts/executar_demo.py --processos 5 --acessos 10
```

O contador final esperado, aqui, é de 50.

## Exemplo 2: um processo por terminal

Aqui, abre 4 terminais, e, no primeiro, limpe as saídas anteriores, como abaixo:

```bash
python scripts/limpar.py
```

Em cada um dos outros três, você roda um processo (o P1 pede mais vezes que os outros, aliás):

```bash
python -m src.processo --id 1 --acessos 15 --config exemplos/config_3_processos.json
python -m src.processo --id 2 --acessos 3  --config exemplos/config_3_processos.json
python -m src.processo --id 3 --acessos 3  --config exemplos/config_3_processos.json
```

Quando os três terminarem, faz no primeiro terminal o seguinte procedimento:

```bash
python scripts/verificar_log.py --esperado 21
```
