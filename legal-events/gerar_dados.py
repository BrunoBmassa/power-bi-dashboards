"""Gera dados.json: tramitações fictícias de eventos de acordo numa carteira judicial de cooperativas (2026).

Cada linha é um lançamento de evento num processo, como na consulta original:
um processo pode ter vários eventos (CD1, A2, CD2, CD3, RCA) ao longo do ano.
"""
import datetime as dt, json, random

random.seed(707)
INICIO, FIM = dt.date(2026, 1, 2), dt.date(2026, 11, 9)
ATUALIZACAO = "2026-11-09T13:39:55"
EVENTOS = {"CD1": "Cooperativa - Minuta acordo enviada equipe cobrança", "A2": "Redigir Minuta de Acordo",
           "CD2": "Cooperativa - Acordo Cancelado/Suspenso", "CD3": "Cooperativa - Minuta Acordo Recebida",
           "RCA": "Autorizada quebra acordo/prosseguimento feito"}
PESO_EV = [1710, 1662, 1393, 974, 512]
COOPS = ["NÃO IDENTIFICADO", "COOP ALFA", "COOP BETA", "COOP GAMA", "COOP DELTA", "COOP ÉPSILON", "COOP ZETA",
         "COOP ALFA VALE", "COOP ETA", "COOP TETA", "COOP IOTA", "COOP KAPPA", "COOP LAMBDA", "COOP MI", "COOP NI"]
PESO_COOP = [5245, 183, 153, 137, 117, 81, 73, 71, 59, 55, 31, 21, 30, 2, 2]
CIDADES = ["Cidade A", "Cidade B", "Cidade C", "Cidade D", "Cidade E", "Cidade F", "Cidade G", "Cidade H", "Cidade I", "Cidade J"]
PESO_CID = [1455, 955, 633, 377, 353, 313, 296, 168, 140, 120]
ACOES = ["ADC", "EXE", "BEA", "AM", "ORD", "CDS"]
PESO_ACAO = [2685, 2659, 494, 389, 16, 8]
SUBCART = ["Cobrança", "Ações Valores Elevados - Acima R$ 50 mil", "Contra-Cobrança", "Indefinido"]
PESO_SUB = [5835, 376, 35, 5]
# quantos eventos cada processo teve no ano (distribuição da base original)
QTD_EV = {1: 873, 2: 191, 3: 618, 4: 228, 5: 122, 6: 85, 7: 49, 8: 33, 9: 20, 10: 11, 11: 8, 12: 5, 14: 3, 16: 2}
# lançamentos por mês (abril e setembro mais cheios, novembro só até o dia 9)
PESO_MES = [484, 261, 488, 930, 693, 590, 706, 583, 763, 648, 105]
NOMES = ["ADRIANO", "BEATRIZ", "CARLOS", "DAIANE", "EDSON", "FABIANA", "GILMAR", "HELENA", "IVONE", "JOSE", "KATIA", "LUIZ",
         "MARCIA", "NELSON", "OSMAR", "PATRICIA", "ROBERTO", "SANDRA", "TIAGO", "VALDIR", "VANESSA", "ZENAIDE", "ALTAIR", "CLEUSA"]
MEIOS = ["DA SILVA", "DOS SANTOS", "DE SOUZA", "PEREIRA", "DE OLIVA", "MEDEIROS", "DA ROCHA", "FERRAZ", "MOREIRA", "KLEIN", "SCHMIDT", "VOGEL"]
FIMS = ["ALVES", "BECKER", "CORREIA", "DIAS", "FISCHER", "GOMES", "HOFFMANN", "LIMA", "MULLER", "RAMOS", "TEIXEIRA", "WAGNER"]
EMPRESAS = ["COMERCIO DE MADEIRAS", "TRANSPORTES", "CONFECCOES", "METALURGICA", "MATERIAIS DE CONSTRUCAO", "AUTO PECAS", "PANIFICADORA"]


def dv(base, pesos):
    s = sum(int(d) * p for d, p in zip(base, pesos)) % 11
    return "0" if s < 2 else str(11 - s)


def cpf():
    b = "".join(str(random.randint(0, 9)) for _ in range(9)); b += dv(b, range(10, 1, -1)); b += dv(b, range(11, 1, -1))
    return f"{b[:3]}.{b[3:6]}.{b[6:9]}-{b[9:]}"


def cnpj():
    b = "".join(str(random.randint(0, 9)) for _ in range(8)) + "0001"
    b += dv(b, [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]); b += dv(b, [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    return f"{b[:2]}.{b[2:5]}.{b[5:8]}/{b[8:12]}-{b[12:]}"


def numero_cnj(ano):
    # Formato CNJ com tribunal "8.99", que não existe: deixa claro que o número é fictício
    return f"{random.randint(1, 9999999):07d}-{random.randint(10, 99)}.{ano}.8.99.{random.randint(1, 99):04d}"


def data_aleatoria():
    mes = random.choices(range(1, 12), weights=PESO_MES)[0]
    ini = max(INICIO, dt.date(2026, mes, 1))
    fim = min(FIM, dt.date(2026 + (mes == 12), mes % 12 + 1, 1) - dt.timedelta(days=1))
    while True:
        d = ini + dt.timedelta(days=random.randint(0, (fim - ini).days))
        if d.weekday() < 5:
            return d


linhas, ids = [], random.sample(range(30000, 52000), 2248)
qtd = [q for q, n in QTD_EV.items() for _ in range(n)]
random.shuffle(qtd)
for pid, n in zip(sorted(ids), qtd):
    pj = random.random() < .18
    reu = (f"{random.choice(EMPRESAS)} {random.choice(FIMS)} LTDA" if pj else
           f"{random.choice(NOMES)} {random.choice(MEIOS)} {random.choice(FIMS)}")
    proc = {"id": pid, "num": numero_cnj(random.choices([2013, 2014, 2016, 2018, 2020, 2022, 2024, 2025], weights=[2, 2, 3, 4, 5, 6, 6, 4])[0]),
            "reu": reu, "doc": "" if random.random() < .55 else (cnpj() if pj else cpf()),
            "cid": random.choices(CIDADES, weights=PESO_CID)[0], "coop": random.choices(COOPS, weights=PESO_COOP)[0],
            "acao": random.choices(ACOES, weights=PESO_ACAO)[0], "sub": random.choices(SUBCART, weights=PESO_SUB)[0]}
    for d in sorted(data_aleatoria() for _ in range(n)):
        ev = random.choices(list(EVENTOS), weights=PESO_EV)[0]
        linhas.append(dict(proc, d=d.isoformat(), h=f"{random.randint(8, 18):02d}:{random.randint(0, 59):02d}:{random.randint(0, 59):02d}", ev=ev))

saida = {"atualizacao": ATUALIZACAO, "descricoes": EVENTOS, "linhas": linhas}
json.dump(saida, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
filtro = [l for l in linhas if "2026-01-02" <= l["d"] <= "2026-08-03"]
print(len(linhas), "lançamentos,", len(ids), "processos | 02/01–03/08:", len(filtro), "lançamentos,", len({l["id"] for l in filtro}), "processos")
