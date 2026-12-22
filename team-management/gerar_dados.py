"""Gera dados.json para a réplica do painel "Gestão da Equipe" (núcleo de contencioso passivo, duas carteiras).

Tudo é fictício: carteiras Alfa e Beta, 27 pessoas com nomes inventados, pastas, tarefas, empurros,
atos, sessões, audiências e produção. As proporções seguem o painel original (dezembro/2026).
Hoje = 21/12/2026 (data da atualização).
"""
import datetime as dt, json, math, random

random.seed(909)
HOJE = dt.date(2026, 12, 21)
ATUALIZACAO = "2026-12-21T10:23"
FERIADOS = {dt.date(2026, 12, 25), dt.date(2027, 1, 1), dt.date(2026, 11, 2), dt.date(2026, 11, 20)}
util = lambda d: d.weekday() < 5 and d not in FERIADOS
CARTEIRAS = ["Alfa", "Beta"]
NATUREZAS = ["Judicial", "Procon"]
ACOMPS = ["Credenciado", "(sem acompanhamento)", "Correspondente"]

# ---------------- pessoas (nome fictício, time, carteira, início) ----------------
PESSOAS = [
    ("Ana Paula S.", "Correspondentes", "Alfa", "2026-01-01"),
    ("Heitor", "Processos judiciais", "Alfa", "2026-01-01"), ("Davi", "Processos judiciais", "Alfa", "2026-01-01"),
    ("João Vitor", "Processos judiciais", "Alfa", "2026-01-01"), ("Jéssica", "Processos judiciais", "Alfa", "2026-01-01"),
    ("Clara", "Processos judiciais", "Alfa", "2026-01-01"), ("Elisa", "Processos judiciais", "Alfa", "2026-11-23"),
    ("Caio", "Processos judiciais", "Alfa", "2026-08-19"), ("Valéria", "Processos judiciais", "Alfa", "2026-01-01"),
    ("Tânia", "Processos judiciais", "Alfa", "2026-01-01"), ("Priscila", "Processos judiciais", "Alfa", "2026-09-10"),
    ("Otávio", "PROCON", "Alfa", "2026-01-01"), ("Lívia", "PROCON", "Alfa", "2026-06-17"), ("Helena", "PROCON", "Alfa", "2026-06-17"),
    ("Débora", "Beta Passivas", "Beta", "2026-01-01"), ("Gabriel", "Beta Passivas", "Beta", "2026-08-12"),
    ("Ana Paula R.", "Beta Passivas", "Beta", "2026-01-01"), ("Bianca", "Beta Passivas", "Beta", "2026-01-01"),
    ("Fábio", "Beta Passivas", "Beta", "2026-01-01"), ("Michele", "Beta Passivas", "Beta", "2026-01-01"),
    ("Ester", "Beta Passivas", "Beta", "2026-08-18"), ("Renata", "Beta Passivas", "Beta", "2026-01-01"),
    ("Lorena", "Beta Passivas", "Beta", "2026-01-01"), ("Nayara", "Beta Passivas", "Beta", "2026-12-08"),
    ("Gisele", "Gestão", "Alfa", None), ("Yara", "Gestão", "Alfa", None), ("Celina", "Gestão", "Alfa", None),
]
NP = len(PESSOAS)
# "força" de cada pessoa (produção relativa) e propensão a empurrar prazos
FORCA = [1.6, 1.0, 1.5, 1.1, 1.5, 1.4, .3, .7, .5, .1, .55, .65, .15, 1.0, .05, .85, 1.5, 1.45, .7, 1.3, .9, .55, .45, .1, 1.2, .9, 0]
EMPURRA = [.2, 1.1, 2.2, .3, 1.9, .9, .2, 1.3, .1, .05, .5, .1, .05, .05, .2, 2.0, .6, 1.2, .1, .9, 1.4, .1, .1, .1, .7, .1, 0]

# ---------------- tipos de tarefa (sigla, demanda, grupo do quadro, pontos, carteira) ----------------
TIPOS = [
    ("PUB", "Publicação", "Publicações", 1, None), ("ITP9", "Prazos intermediários (Beta)", "Peças", 2, "Beta"),
    ("IRDR", "Suspenso pelo IRDR – acompanhar decisão", "Acompanhamento", 0, None),
    ("AGT", "Aguardando trânsito em julgado (Alfa)", "Acompanhamento", 0, "Alfa"),
    ("AGC", "Contestação (Alfa)", "Peças", 6, "Alfa"), ("IRCON", "IRDR – contestação (Beta)", "Peças", 6, "Beta"),
    ("ITP18", "Tratativas de encerramento (Beta)", "Acompanhamento", 1, "Beta"),
    ("ITP5", "Preparar elaboração da contestação (Beta)", "Peças", 6, "Beta"),
    ("ITP25", "Acompanhar citação válida (Beta)", "Acompanhamento", 0, "Beta"), ("P16", "Contrarrazões (Alfa)", "Peças", 4, "Alfa"),
    ("ITP11", "Elaborar contrarrazões (Beta)", "Peças", 4, "Beta"), ("P9", "Especificação de provas (Alfa)", "Peças", 2, "Alfa"),
    ("P22", "Manifestação intermediária (Alfa)", "Peças", 2, "Alfa"), ("AGR", "Recurso 2ª instância (Alfa)", "Peças", 8, "Alfa"),
    ("RAUD", "Retorno da audiência", "Audiências", 1, None), ("ITP7", "Envio de peça para revisão (Beta)", "Peças", 1, "Beta"),
    ("DCA", "Dar ciência do agendamento no sistema do cliente", "Audiências", 1, None),
    ("OUT", "Outras tarefas", "Acompanhamento", 1, None),
]
QTD_TIPO = [204, 445, 3523, 2704, 330, 909, 640, 252, 313, 132, 52, 130, 66, 76, 174, 127, 31, 1360]
# por tipo: (prazos vencidos, verificações vencidas, sem data)
VENC_TIPO = [(111, 0, 0), (16, 0, 0), (0, 2, 31), (3, 71, 0), (13, 0, 0), (0, 0, 0), (0, 2, 0), (6, 1, 0), (0, 0, 0), (2, 0, 0),
             (0, 0, 0), (1, 0, 0), (8, 0, 0), (1, 0, 0), (0, 4, 0), (0, 0, 0), (0, 16, 0), (17, 32, 8)]
FAIXA_TIPO = {"PUB": (-27, 0), "ITP9": (-311, 1484), "IRDR": (-199, 1823), "AGT": (-1750, 1027)}

def pessoas_da(cart, time=None):
    return [i for i, p in enumerate(PESSOAS) if p[2] == cart and p[1] not in ("Gestão",) and (time is None or p[1] == time)]

def escolhe_pessoa(cart):
    if random.random() < .11:
        return -1  # fora da equipe (agenda / sem atribuição)
    cand = pessoas_da(cart)
    return random.choices(cand, weights=[max(.05, FORCA[i]) for i in cand])[0]

tarefas = []   # [cart, nat, acomp, tipo, pessoa, status, dias_ate_fatal, dias_ate_verif]
for ti, ((sig, dem, grp, pts, cart_tipo), n, (pv, vv, sd)) in enumerate(zip(TIPOS, QTD_TIPO, VENC_TIPO)):
    for k in range(n):
        cart = cart_tipo or random.choice(CARTEIRAS)
        nat = 1 if (cart == "Alfa" and random.random() < .03) else 0
        ac = random.choices([0, 1, 2], weights=[58, 30, 12])[0]
        if k < pv: st, dd = 0, -random.randint(1, 40)
        elif k < pv + vv: st, dd = 1, random.randint(1, 300)
        elif k < pv + vv + sd: st, dd = 3, None
        else:
            st = 2
            lo, hi = FAIXA_TIPO.get(sig, (0, 900))
            r = random.random()
            dd = 0 if r < .02 else random.randint(1, 7) if r < .05 else random.randint(8, 30) if r < .13 else random.randint(31, max(32, hi))
        tarefas.append([CARTEIRAS.index(cart), nat, ac, ti, escolhe_pessoa(cart), st, dd])

# ---------------- pastas (cubos agregados) ----------------
UFS = {"SP": 10399, "PR": 4141, "SC": 1131, "BA": 882, "RJ": 693, "RS": 525, "AM": 368, "MG": 296, "GO": 228, "MT": 133, "RN": 126,
       "CE": 96, "AL": 89, "PE": 86, "PI": 63, "SE": 52, "MA": 48, "DF": 47, "PA": 46, "PB": 43, "MS": 38, "ES": 34, "AC": 29,
       "TO": 21, "RO": 6, "AP": 6, "RR": 3}
PRACAS = {"SP": [("São Paulo", 5484), ("Araçatuba", 442), ("São José do Rio Preto", 296), ("Campinas", 210), ("Santos", 180)],
          "PR": [("Curitiba", 2162), ("Umuarama", 380), ("Londrina", 240), ("Maringá", 220)], "BA": [("Salvador", 635)],
          "AM": [("Manaus", 348)], "RJ": [("Rio de Janeiro", 312), ("Niterói", 80)], "SC": [("Florianópolis", 160), ("Joinville", 150)],
          "RS": [("Porto Alegre", 170)], "MG": [("Belo Horizonte", 120)], "GO": [("Goiânia", 110)]}
ACOES = [("Ação Indenizatória", 12633), ("Reclamação Procon", 5837), ("Ação por Danos Morais", 1054), ("Ação Condenatória", 32),
         ("(sem ação no cadastro)", 12), ("Ação Ordinária", 12), ("Habilitação de Crédito", 12), ("Agravo de Instrumento", 9),
         ("Cumprimento de Sentença", 8), ("Ação Declaratória", 5), ("Busca e Apreensão", 5), ("Processo Administrativo", 5),
         ("Reclamação Juizado Especial", 5)] + [(n, 2) for n in ["Ação Monitória", "Ação Revisional", "Ação de Cobrança", "Embargos à Execução", "Ação Rescisória", "Mandado de Segurança", "Ação Cautelar", "Exibição de Documentos", "Obrigação de Fazer", "Execução de Título", "Consignação em Pagamento", "Ação Civil Pública", "Ação Possessória", "Notificação Judicial", "Produção Antecipada de Provas", "Tutela Antecipada Antecedente", "Recurso Inominado", "Carta Precatória", "Restituição de Valores"]]
FASES = [("Recebimento", 762, 359, 0), ("Defesa", 6145, 504, .76), ("Instrução", 1297, 539, .67), ("Sentença", 1746, 97, .27),
         ("Recurso", 1939, 165, .48), ("Cumprimento e encerramento", 1013, 518, .69), ("Sem evento", 9, 0, 0)]
geo, acao_c, fase_c, kpi, fluxo, entregas = {}, {}, {}, {}, {}, {}
def add(d, k, v=1):
    d[k] = d.get(k, 0) + v

def cidade_de(uf):
    lst = PRACAS.get(uf)
    if lst and random.random() < sum(c for _, c in lst) / UFS[uf]:
        return random.choices([c for c, _ in lst], weights=[c for _, c in lst])[0]
    return f"Cidade {uf}-{random.randint(1, max(2, UFS[uf] // 18)):02d}"

uf_lista, uf_peso = list(UFS), list(UFS.values())
for i in range(19667):
    nat = 1 if random.random() < 5837 / 19667 else 0
    cart = 0 if random.random() < (12911 / 19667) else 1
    ac = random.choices([0, 1, 2], weights=[57, 31, 12])[0]
    uf = random.choices(uf_lista, weights=uf_peso)[0] if random.random() > .002 else "--"
    cid = cidade_de(uf) if uf != "--" else "(sem comarca)"
    add(geo, (cart, nat, ac, uf, cid))
    acao = "Reclamação Procon" if nat else random.choices([a for a, _ in ACOES if a != "Reclamação Procon"], weights=[c for a, c in ACOES if a != "Reclamação Procon"])[0]
    add(acao_c, (cart, nat, ac, acao))
    fi = random.choices(range(7), weights=[f[1] for f in FASES])[0]
    nome, _, med, ppar = FASES[fi]
    dias = 0 if fi == 6 else max(1, int(random.lognormvariate(math.log(max(med, 5)), .8)))
    parado = 1 if random.random() < ppar * (.85 if cart == 0 else .6) else 0
    susp = 1 if random.random() < .105 else 0
    add(fase_c, (cart, nat, ac, fi, min(dias // 30, 60), parado, susp))
    add(kpi, (cart, nat, ac, "ativas"))
    if parado and dias > 60: add(kpi, (cart, nat, ac, "parados"))
for i in range(24000):
    add(kpi, (0 if random.random() < 16691 / 24000 else 1, 1 if random.random() < .2 else 0, random.choices([0, 1, 2], weights=[57, 31, 12])[0], "arquivadas"))
ENT = [353, 329, 430, 399, 424, 412, 518, 433, 472, 417, 249, 274]
SAI = [234, 264, 245, 274, 141, 237, 2363, 254, 34, 494, 318, 6]
for m in range(12):
    for tipo, n in (("e", ENT[m]), ("s", SAI[m])):
        for _ in range(int(n * 1.45)):
            add(fluxo, (0 if random.random() < .69 else 1, 1 if random.random() < .3 else 0, random.choices([0, 1, 2], weights=[57, 31, 12])[0], m, tipo))
ENTREGAS = {"Peças": [757, 824, 816, 819, 837, 853, 513], "Publicações": [2667, 2861, 2411, 2825, 3219, 2702, 1798],
            "Acompanhamento": [820, 772, 1004, 1343, 1297, 1093, 951], "Audiências": [330, 258, 400, 354, 440, 342, 215]}
for tipo, vals in ENTREGAS.items():
    for m, n in enumerate(vals):
        for _ in range(int(n * 1.5)):
            add(entregas, (0 if random.random() < .67 else 1, 1 if random.random() < .04 else 0, random.choices([0, 1, 2], weights=[57, 31, 12])[0], tipo, m))
for c in range(2):
    for n in range(2):
        for a in range(3):
            add(kpi, (c, n, a, "recebidas"), random.randint(20, 60) if c == 0 else random.randint(8, 25))

# ---------------- empurros (26/10 a 21/12) ----------------
dias_emp = [HOJE - dt.timedelta(days=i) for i in range(0, 57)]
dias_emp = [d for d in dias_emp if util(d) or random.random() < .15]
HORAS = [0, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]
PESO_H = [2, 2, 5, 5, 23, 318, 690, 631, 395, 165, 186, 397, 417, 588, 757, 386, 210, 190, 120, 58]
empurros = []
SOMA_E = sum(EMPURRA)
POOL = [max(8, int(5545 * e / SOMA_E / random.uniform(2.4, 6))) for e in EMPURRA]
for k in range(5545):
    cand = [i for i in range(NP) if EMPURRA[i] > 0]
    p = random.choices(cand, weights=[EMPURRA[i] for i in cand])[0]
    d = random.choice(dias_emp)
    h = random.choices(HORAS, weights=PESO_H)[0]
    fx = random.choices(range(5), weights=[1, 21, 18, 18, 42])[0] if k < 3551 else 4
    empurros.append([p, CARTEIRAS.index(PESSOAS[p][2]), 1 if random.random() < .02 else 0, (HOJE - d).days, h, random.randint(0, 59), fx,
                     1 if random.random() < .297 else 0, p * 1000 + random.randint(1, POOL[p]), 1 if k < 3551 else 0])

# ---------------- atos, sessões e presença (14 a 18/12) ----------------
ACOES_ATO = ["Concluiu", "Reagendou", "Adiou", "Ajustes", "Não cumpriu", "Editou", "Criou", "Outros"]
PESO_ATO = [474, 174, 453, 47, 8, 377, 414, 6]
TAREFAS_ATO = ["Audiência Virtual Designada", "Audiência de Conciliação Designada", "Aguardando trânsito em julgado", "Ata audiência",
               "Alfa - Dar ciência no sistema do cliente de Agendamento", "Beta - Tratativa relatório análise recorribilidade",
               "Petição Comprovando Pagamento Condenação", "Contestação", "Publicação", "Contrarrazões", "Especificação de provas",
               "Prazos intermediários", "Manifestação intermediária", "Recurso 2ª instância", "Retorno da audiência"]
H_ATO = [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]
P_H_ATO = [1, 19, 149, 224, 178, 93, 384, 217, 117, 135, 154, 36, 29, 120, 93, 5]
dias_semana = [dt.date(2026, 12, d) for d in (14, 15, 16, 17, 18)]
atos, sessoes = [], []
ativos = [i for i in range(NP) if FORCA[i] > 0 and PESSOAS[i][1] != "Gestão" or PESSOAS[i][0] in ("Gisele", "Yara")]
for d in dias_semana:
    fator = random.uniform(.85, 1.15)
    for p in ativos:
        if random.random() < .06: continue
        ini = random.choice([random.randint(7 * 60 + 30, 9 * 60 + 15)] * 4 + [random.randint(10 * 60 + 5, 10 * 60 + 40)])
        jan = int(random.choice([random.randint(5 * 60, 9 * 60)] * 3 + [random.randint(10 * 60, 14 * 60)] + [random.randint(25, 4 * 60)]))
        fim = min(23 * 60 + 50, ini + jan)
        n = int(max(0, random.gauss(75 * FORCA[p] * fator, 15)))
        sem_prod = random.random() < .08
        for _ in range(0 if sem_prod else n):
            h = random.choices(H_ATO, weights=P_H_ATO)[0]
            mi = max(ini, min(fim, h * 60 + random.randint(0, 59)))
            a = random.choices(range(8), weights=PESO_ATO)[0]
            atos.append([(d - HOJE).days, mi, p, a, random.randrange(len(TAREFAS_ATO)), random.randint(840000, 1009000), CARTEIRAS.index(PESSOAS[p][2])])
        gap = random.choice([0, 0, 0, random.randint(125, 200), random.randint(200, 520)])
        sem_alt = random.random() < .18
        mins = [0] * 24
        for h in range(24):
            a, b = max(ini, h * 60), min(fim, h * 60 + 60)
            if b > a: mins[h] = int((b - a) * random.uniform(.35, .95))
        sessoes.append([(d - HOJE).days, p, ini, fim, gap, 1 if sem_alt else 0, 1 if sem_prod else 0, mins])

# ---------------- produção do mês (novembro e dezembro, por pessoa e dia) ----------------
producao = []   # [dia_offset, pessoa, cart, cumpridos, nao_cumpridos, reagendados, pontos, no_prazo, atraso_adv, justif]
for d0 in range((dt.date(2026, 11, 1) - HOJE).days, 1):
    d = HOJE + dt.timedelta(days=d0)
    if not util(d) and random.random() > .05: continue
    for p in range(NP):
        if FORCA[p] == 0 or PESSOAS[p][1] == "Gestão" and PESSOAS[p][0] != "Gisele": continue
        ini = PESSOAS[p][3]
        if ini and d < dt.date.fromisoformat(ini): continue
        base = 16 * FORCA[p] * random.uniform(.6, 1.4) * (0.35 if d == HOJE else 1)
        c = max(0, int(random.gauss(base, 3)))
        if not util(d): c = random.randint(0, 2)
        nc = round(c * random.uniform(0, .055))
        rg = max(0, int(random.gauss(EMPURRA[p] * 4, 2)))
        pts = round(c * random.uniform(.9, 1.6)) if PESSOAS[p][1] != "Processos judiciais" else round(c * random.uniform(1.1, 2.0))
        npz = int(c * random.uniform(.4, .75))
        adv = int((c - npz) * random.uniform(.6, 1))
        producao.append([d0, p, CARTEIRAS.index(PESSOAS[p][2]), c, nc, rg, pts, npz, adv, c - npz - adv])

# ---------------- audiências (agregado) e últimas sem confirmação ----------------
RESP_AUD = ["TRATATIVAS DE AUDIÊNCIAS - ALFA", "AGENDA BETA - AUDIÊNCIAS", "Davi", "Renata", "Fábio", "(sem atribuição ou fora da equipe)", "Ana Paula R.", "Celina"]
aud = {}   # (cart, resp, tipo, mes, status) -> n   status: 0 realizada 1 sem conf 2 designada
MESES_AUD = ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12", "2027-01", "2027-02", "2027-03"]
TOT_MES = [361, 296, 306, 281, 303, 150, 137, 167, 90]
for mi, (m, tot) in enumerate(zip(MESES_AUD, TOT_MES)):
    for _ in range(tot):
        cart = 0 if random.random() < .56 else 1
        resp = (0 if cart == 0 else 1) if random.random() < .985 else random.randint(2, 7)
        tipo = random.choices(["Virtual", "Conciliação", "Instrução"], weights=[72, 27, 1.5])[0]
        if mi >= 6: st = 2
        elif mi == 5: st = random.choices([0, 1], weights=[70, 30])[0]
        else: st = random.choices([0, 1], weights=[85 if cart == 0 else 72, 15 if cart == 0 else 28])[0]
        add(aud, (cart, resp, tipo, mi, st))
sem_conf = []
for k in range(40):
    d = HOJE - dt.timedelta(days=3 + k // 6)
    cart = 1 if random.random() < .8 else 0
    sem_conf.append([(d - HOJE).days, random.choice(["Virtual", "Virtual", "Conciliação"]), cart,
                     "N/" + random.choice("ABCDEFGHIJKL") + random.choice("ABCDEFGHIJKL") + f"{random.randint(1000, 9999)}"])

saida = {
    "atualizacao": ATUALIZACAO, "hoje": HOJE.isoformat(),
    "pessoas": [{"n": p[0], "t": p[1], "c": p[2], "ini": p[3]} for p in PESSOAS],
    "tipos": [{"s": t[0], "d": t[1], "g": t[2], "p": t[3]} for t in TIPOS],
    "tarefas": tarefas,
    "geo": [list(k) + [v] for k, v in geo.items()], "acoes": [list(k) + [v] for k, v in acao_c.items()],
    "fases": [list(k) + [v] for k, v in fase_c.items()], "faseNomes": [f[0] for f in FASES],
    "kpi": [list(k) + [v] for k, v in kpi.items()], "fluxo": [list(k) + [v] for k, v in fluxo.items()],
    "entregas": [list(k) + [v] for k, v in entregas.items()],
    "empurros": empurros, "atos": atos, "acoesAto": ACOES_ATO, "tarefasAto": TAREFAS_ATO, "sessoes": sessoes,
    "producao": producao, "aud": [list(k) + [v] for k, v in aud.items()], "audResp": RESP_AUD, "audMeses": MESES_AUD, "semConf": sem_conf,
}
json.dump(saida, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
import os
print(f"{len(tarefas)} tarefas, {len(empurros)} empurros, {len(atos)} atos, {len(sessoes)} sessões, {len(producao)} linhas de produção · {os.path.getsize('dados.json')/1e6:.2f} MB")
