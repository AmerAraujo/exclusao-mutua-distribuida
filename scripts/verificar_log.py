"""
lê o log e confere se a exclusão mútua foi respeitada
uso: python scripts/verificar_log.py  (ou com --esperado 25, por ex)
"""
import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def ler_log(caminho):
    with open(caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def montar_acessos(linhas):
    """junta cada ENTRADA com a SAIDA seguinte do mesmo processo"""
    abertos, acessos = {}, []
    for i, l in enumerate(linhas):
        p = int(l["processo"])
        if l["evento"] == "ENTRADA":
            abertos[p] = (i, l)
        elif l["evento"] == "SAIDA" and p in abertos:
            i0, e = abertos.pop(p)
            acessos.append({
                "processo": p,
                "linha_entrada": i0, "linha_saida": i,
                "ts_entrada": int(e["timestamp_lamport"]),
                "inicio": datetime.fromisoformat(e["hora_real"]),
                "fim": datetime.fromisoformat(l["hora_real"]),
                "valor": int(l["valor_contador"]),
            })
    acessos.sort(key=lambda a: a["linha_entrada"])
    return acessos


def verificar(caminho_log, caminho_contador=None, esperado=None):
    """devolve (ok, problemas, resumo)"""
    linhas = ler_log(caminho_log)
    problemas = []

    # 1) ordem das linhas: não pode ter ENTRADA antes da SAIDA do anterior
    dentro = None
    for n, l in enumerate(linhas, start=2):  # começa em 2 pq a linha 1 é o cabeçalho
        p = l["processo"]
        if l["evento"] == "ENTRADA":
            if dentro is not None:
                problemas.append(f"linha {n}: P{p} entrou enquanto P{dentro} ainda estava dentro")
            dentro = p
        elif l["evento"] == "SAIDA":
            if dentro == p:
                dentro = None
    acessos = montar_acessos(linhas)

    # 2) pela hora real, os intervalos não podem se sobrepor
    ordenados = sorted(acessos, key=lambda a: a["inicio"])
    def hora(t):
        return t.strftime("%H:%M:%S.%f")[:-3]  # corta p/ ficar só com os milissegundos

    for a, b in zip(ordenados, ordenados[1:]):
        if b["inicio"] < a["fim"]:
            problemas.append(
                f"sobreposição de horário: P{a['processo']} ({hora(a['inicio'])}-{hora(a['fim'])}) "
                f"e P{b['processo']} ({hora(b['inicio'])}-{hora(b['fim'])})")

    # 3) incremento perdido: o contador tem q subir de 1 em 1
    valores = [a["valor"] for a in sorted(acessos, key=lambda a: a["fim"])]
    for anterior, atual in zip([0] + valores, valores):
        if atual != anterior + 1:
            problemas.append(f"atualização perdida: valor foi de {anterior} para {atual}")
            break

    # 4) contador final tem q bater com o nº de acessos
    final = None
    if caminho_contador and Path(caminho_contador).exists():
        final = int(Path(caminho_contador).read_text(encoding="utf-8").strip() or 0)
    if esperado is None:
        esperado = len(acessos)
    if final is not None and final != esperado:
        problemas.append(f"contador final = {final}, mas o esperado era {esperado} "
                         f"({esperado - final} incrementos perdidos)")

    # 5) só informativo: se entraram na ordem (lamport, id)
    chaves = [(a["ts_entrada"], a["processo"]) for a in acessos]
    ordem_lamport = all(x < y for x, y in zip(chaves, chaves[1:]))

    resumo = {"acessos": len(acessos), "esperado": esperado, "contador_final": final,
              "ordem_lamport": ordem_lamport,
              "ordem": [a["processo"] for a in acessos]}
    return (not problemas), problemas, resumo


def main(argv=None):
    p = argparse.ArgumentParser(description="Verifica o log de acessos")
    p.add_argument("--log", default=str(RAIZ / "logs" / "acessos.csv"))
    p.add_argument("--contador", default=str(RAIZ / "dados" / "contador.txt"))
    p.add_argument("--esperado", type=int, default=None)
    args = p.parse_args(argv)

    ok, problemas, r = verificar(args.log, args.contador, args.esperado)
    print("=" * 60)
    print("VERIFICAÇÃO DO LOG DE ACESSOS")
    print("=" * 60)
    print(f"Acessos registrados ......: {r['acessos']}")
    print(f"Contador final ...........: {r['contador_final']} (esperado {r['esperado']})")
    print(f"Ordem de acesso ..........: " + " ".join(f"P{x}" for x in r["ordem"]))
    print(f"Entradas em ordem (Lamport, id): {'sim' if r['ordem_lamport'] else 'não'}")
    if ok:
        print("\nOK: exclusão mútua respeitada (nenhuma sobreposição, nenhum incremento perdido)")
    else:
        print(f"\nFALHA: {len(problemas)} problema(s) encontrado(s):")
        for x in problemas[:15]:
            print("  -", x)
        if len(problemas) > 15:
            print(f"  ... e mais {len(problemas) - 15}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
