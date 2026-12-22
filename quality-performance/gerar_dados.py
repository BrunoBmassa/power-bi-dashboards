"""Gera dados.json: monitoria diária fictícia de uma equipe de negociadores (abr a dez/2026).

Cada linha é um negociador num dia útil, como na planilha de resultados diários:
contatos e CPC por voz e digital, apontamentos de erro em dois sistemas, eficiência,
modelo de negócio, acordo fechado (à vista ou parcelado), cash, produção e nota de monitoria.
"""
import datetime as dt, json, random

random.seed(606)
FERIADOS = {dt.date(2026, 4, 3), dt.date(2026, 4, 21), dt.date(2026, 5, 1), dt.date(2026, 6, 4), dt.date(2026, 9, 7),
            dt.date(2026, 10, 12), dt.date(2026, 11, 2), dt.date(2026, 11, 20)}
ERROS = ["sem ocorrência", "sem tratativa", "sem alô", "tabulação incorreta", "sem número", "sem nome"]
EFICIENCIA = ["Negada", "Promessa PGMT", "Expurgada", "Em análise"]
MODELAR = ["Voz - Não Negócio", "Dig - Negócio", "Dig - Não Negócio", "Voz - Negócio"]

# peso de contatos, peso de cash por acordo e peso de produção por acordo de cada negociador
NEG = {"Tainá": (0.09, 2.4, 1.6), "Caio": (0.19, 1.6, 1.05), "Murilo": (0.14, 1.3, 1.0), "Lívia": (0.13, 0.95, 1.05),
       "Wesley": (0.07, 1.2, 0.75), "Otávio": (0.04, 1.9, 0.12), "Rosana": (0.12, 0.6, 0.35), "Yasmin": (0.11, 0.45, 0.33),
       "Helena": (0.11, 0.5, 0.45)}
TODOS = list(NEG)
# mês: (ativos, contatos, CPC, acordos, cash, produção, faltas, nota média, dias até)
MESES = {
    4:  (TODOS, 12100, 690, 6, 0, 0, 4, None, None),
    5:  (TODOS, 11200, 640, 19, 271989.33, 2490941.66, 6, None, None),
    6:  (TODOS, 9300, 560, 14, 228238.40, 3307795.53, 5, None, None),
    7:  (TODOS, 9100, 540, 19, 403103.24, 4695649.74, 7, None, None),
    8:  (TODOS[:5] + TODOS[6:], 7400, 430, 7, 310560.40, 2328883.94, 3, None, None),
    9:  (TODOS, 7200, 420, 21, 687890.86, 4787007.25, 4, None, None),
    10: (["Tainá", "Caio", "Murilo", "Lívia", "Wesley", "Rosana"], 7758, 450, 10, 836913.43, 4105499.86, 41, 96, None),
    11: (["Murilo", "Wesley", "Caio", "Lívia", "Rosana"], 6633, 287, 13, 90754.30, 1512985.47, 0, 64, None),
    12: (["Murilo", "Wesley"], 1203, 56, 0, 0, 0, 3, None, 3),
}


def dias_uteis(mes, ate=None):
    d, out = dt.date(2026, mes, 1), []
    while d.month == mes and (ate is None or d.day <= ate):
        if d.weekday() < 5 and d not in FERIADOS:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def repartir(total, pesos):
    """Divide um inteiro em partes proporcionais aos pesos, somando exatamente o total."""
    s = sum(pesos); partes = [int(total * p / s) for p in pesos]
    for i in random.sample(range(len(pesos)), total - sum(partes)):
        partes[i] += 1
    return partes


linhas = []
for mes, (ativos, contatos, cpc, acordos, cash, prod, faltas, nota, ate) in MESES.items():
    dias = dias_uteis(mes, ate)
    mlin = [{"d": d.isoformat(), "n": n, "cv": 0, "cd": 0, "pv": 0, "pd": 0, "disc": "", "cob": "", "mod": "", "ef": "",
             "ac": "", "cash": 0, "prod": 0, "nota": None, "aus": 0} for d in dias for n in ativos]
    # faltas: o dia fica sem produção e a coluna do discador recebe "faltou"/"folgou"
    for r in random.sample(mlin, faltas):
        r["aus"], r["disc"] = 1, random.choice(["faltou", "folgou"])
    pres = [r for r in mlin if not r["aus"]]
    pesos = [NEG[r["n"]][0] * random.uniform(.6, 1.4) for r in pres]
    tot_cv = round(contatos * (0.808 if mes != 11 else 5362 / 6633))
    cpc_v = round(cpc * (0.857 if mes != 11 else 246 / 287))
    for campo, total in (("cv", tot_cv), ("cd", contatos - tot_cv), ("pv", cpc_v), ("pd", cpc - cpc_v)):
        for r, v in zip(pres, repartir(total, pesos)):
            r[campo] = v

    def livre(campo, fonte=None):
        """Linha do mês com o campo vazio; se não houver, cria uma linha extra no mesmo dia (como na planilha)."""
        fonte = fonte or pres
        cand = [r for r in fonte if not r[campo]]
        if cand and random.random() < .85:
            return random.choice(cand)
        base = random.choice(fonte); extra = dict(base, cv=0, cd=0, pv=0, pd=0, disc="", cob="", mod="", ef="", ac="", cash=0, prod=0, nota=None)
        mlin.append(extra); return extra

    # acordos com cash e produção que fecham o total do mês
    if acordos:
        quem = [random.choices(ativos, weights=[NEG[n][0] * (NEG[n][1] + NEG[n][2]) for n in ativos])[0] for _ in range(acordos)]
        wc = [NEG[n][1] * random.lognormvariate(0, .55) for n in quem]
        wp = [NEG[n][2] * random.lognormvariate(0, .45) for n in quem]
        for i, n in enumerate(quem):
            r = livre("ac", [x for x in pres if x["n"] == n])
            r["ac"] = "À vista" if random.random() < .52 else "Parcelado"
            r["cash"] = round(cash * wc[i] / sum(wc), 2); r["prod"] = round(prod * wp[i] / sum(wp), 2)
        dif_c = round(cash - sum(x["cash"] for x in mlin), 2); dif_p = round(prod - sum(x["prod"] for x in mlin), 2)
        ult = [x for x in mlin if x["ac"]][-1]; ult["cash"] = round(ult["cash"] + dif_c, 2); ult["prod"] = round(ult["prod"] + dif_p, 2)
    # apontamentos de erro (cerca de 0,32% dos contatos, 70% no discador)
    erros = 21 if mes == 11 else round(contatos * random.uniform(.0026, .0038))
    ev = 15 if mes == 11 else round(erros * .7)
    for _ in range(ev):
        livre("disc")["disc"] = random.choice(ERROS)
    for _ in range(erros - ev):
        livre("cob")["cob"] = random.choice(ERROS)
    # eficiência das negociações e modelo de negócio
    for ef, q in zip(EFICIENCIA, [10, 7, 5, 2] if mes == 11 else repartir(round(cpc * .08), [42, 29, 21, 8])):
        for _ in range(q):
            livre("ef")["ef"] = ef
    for md, q in zip(MODELAR, [5, 4, 1, 0] if mes == 11 else repartir(round(cpc * .035), [45, 30, 15, 10])):
        for _ in range(q):
            livre("mod")["mod"] = md
    # nota de monitoria: algumas avaliações por negociador no mês
    if nota:
        aval = random.sample(pres, 3 * len(ativos))
        notas = [max(0, min(100, random.gauss(nota, 12))) for _ in aval]
        ajuste = nota - sum(notas) / len(notas)
        for r, v in zip(aval, notas):
            r["nota"] = round(max(0, min(100, v + ajuste)), 1)
    linhas += mlin

json.dump(linhas, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
nov = [r for r in linhas if r["d"].startswith("2026-11")]
print(len(linhas), "linhas | nov: contatos", sum(r["cv"] + r["cd"] for r in nov), "CPC", sum(r["pv"] + r["pd"] for r in nov),
      "acordos", sum(1 for r in nov if r["ac"]), "dias", len({r["d"] for r in nov}))
