"""Gera dados.json: agendamentos pendentes fictícios, no formato da consulta do painel."""
import json, random, datetime as dt

random.seed(2026)
PRIMEIROS = ["ANA", "BRUNA", "CARLOS", "DANIELA", "EDUARDO", "FERNANDA", "GABRIEL", "HELENA", "IGOR", "JULIANA",
             "LUCAS", "MARIANA", "NATALIA", "OTAVIO", "PAULA", "RAFAEL", "SABRINA", "TIAGO", "VANESSA", "WILLIAN",
             "LARISSA", "MATEUS", "CAMILA", "RODRIGO", "PATRICIA", "LEONARDO", "BEATRIZ", "VINICIUS"]
MEIOS = ["APARECIDA", "CRISTINA", "HENRIQUE", "LUIZ", "MARIA", "PEREIRA", "SOUZA", "ALVES", "LIMA", "ROCHA", ""]
ULTIMOS = ["DA SILVA", "DOS SANTOS", "OLIVEIRA", "FERREIRA", "RODRIGUES", "ALMEIDA", "COSTA", "GOMES", "MARTINS",
           "ARAUJO", "BARBOSA", "RIBEIRO", "CARVALHO", "MENDES", "TEIXEIRA", "MOREIRA", "CARDOSO", "NUNES"]


def nome():
    m = random.choice(MEIOS)
    return " ".join(p for p in (random.choice(PRIMEIROS), m, random.choice(ULTIMOS)) if p)


negociadores = sorted({nome() for _ in range(40)})[:21]
pesos = sorted([random.paretovariate(1.3) for _ in negociadores], reverse=True)
random.shuffle(negociadores)
empresas = ["COMERCIO", "TRANSPORTES", "ALIMENTOS", "CONSTRUCOES", "SERVICOS", "AGRO", "PIZZARIA", "MOVEIS"]

contratos = [f"{random.randint(1, 2_009_999_999):012d}" for _ in range(719)]
linhas = []
for i in range(739):
    contrato = contratos[i] if i < 719 else random.choice(contratos[:719])
    para = random.choices(negociadores, weights=pesos)[0]
    de = para if random.random() < 0.9 else random.choice(negociadores)
    if random.random() < 0.08:
        cliente = f"{random.randint(1000, 9999)} {random.choice(empresas)} EXEMPLO LTDA"
    else:
        cliente = f"{random.randint(10, 30)} {random.randint(0, 999):03d} {random.randint(0, 999):03d} {nome()}"
    agendado = dt.date(2026, 11, 10) + dt.timedelta(days=random.randint(0, 15))
    pendencia = agendado + dt.timedelta(days=max(0, int(random.gauss(6.5, 4))))
    hora = random.choices(range(7, 20), weights=[84, 96, 93, 109, 85, 77, 28, 30, 35, 56, 21, 19, 6])[0]
    situacao = random.choices(["PENDENTE", "REAGENDADA"], weights=[85, 15])[0]
    linhas.append({"contrato": contrato, "de": de, "para": para, "nome": cliente,
                   "agendado": agendado.isoformat(), "pendencia": pendencia.isoformat(),
                   "hora": hora, "situacao": situacao, "status": "EM ABERTO"})
json.dump(linhas, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False)  # embutido no HTML por montar_html.py
print(len(linhas), "linhas,", len({l['contrato'] for l in linhas}), "contratos,", len({l['de'] for l in linhas}), "negociadores")
