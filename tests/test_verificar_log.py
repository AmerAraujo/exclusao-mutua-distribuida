"""Testes do verificador de log com logs montados à mão."""
from scripts.verificar_log import verificar

CAB = "processo,evento,timestamp_lamport,hora_real,valor_contador\n"


def escrever(tmp_path, linhas, contador):
    log = tmp_path / "acessos.csv"
    log.write_text(CAB + "".join(l + "\n" for l in linhas), encoding="utf-8")
    c = tmp_path / "contador.txt"
    c.write_text(str(contador), encoding="utf-8")
    return log, c


def test_log_correto_passa(tmp_path):
    log, c = escrever(tmp_path, [
        "1,ENTRADA,1,2026-12-17T10:00:00.000,",
        "1,SAIDA,3,2026-12-17T10:00:00.200,1",
        "2,ENTRADA,2,2026-12-17T10:00:00.210,",
        "2,SAIDA,6,2026-12-17T10:00:00.410,2",
    ], 2)
    ok, problemas, resumo = verificar(log, c, 2)
    assert ok, problemas
    assert resumo["ordem"] == [1, 2]
    assert resumo["ordem_lamport"]


def test_detecta_dois_dentro_ao_mesmo_tempo(tmp_path):
    log, c = escrever(tmp_path, [
        "1,ENTRADA,1,2026-12-17T10:00:00.000,",
        "2,ENTRADA,1,2026-12-17T10:00:00.050,",
        "1,SAIDA,2,2026-12-17T10:00:00.200,1",
        "2,SAIDA,2,2026-12-17T10:00:00.250,1",
    ], 1)
    ok, problemas, _ = verificar(log, c, 2)
    assert not ok
    assert any("entrou enquanto" in p for p in problemas)
    assert any("sobreposição" in p for p in problemas)
    assert any("contador final" in p for p in problemas)


def test_detecta_contador_errado(tmp_path):
    log, c = escrever(tmp_path, [
        "1,ENTRADA,1,2026-12-17T10:00:00.000,",
        "1,SAIDA,2,2026-12-17T10:00:00.200,1",
    ], 1)
    ok, problemas, _ = verificar(log, c, 5)
    assert not ok
