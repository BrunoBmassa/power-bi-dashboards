"""Gera dados.json: controle fictício de acordos de uma carteira de planos econômicos (2025 e 2026)."""
import datetime as dt, json, random

random.seed(505)
# acordos por mês em 2026 (desenha o gráfico da página Panorama Geral) e em 2025
POR_MES = {2026: [203, 253, 322, 260, 341, 358, 314, 352, 316, 265, 232, 123],
           2025: [148, 171, 199, 186, 214, 240, 228, 251, 233, 209, 197, 162]}
NEGOCIADORES = ["LETICIA", "RAFAELA", "GUSTAVO", "BEATRIZ", "OUTROS", "CAMILA", "BRUNA", "LETICIA SOUZA", "DIEGO"]
PESO_NEG = [30, 26, 13, 9, 7, 5, 4, 3, 3]
FRENTES = ["APTOS ADESAO", "PETICIONAMENTO", "DESISTENCIA SEM ONUS", "AUTOMACAO", "ASSOCIACAO POUPADORES",
           "FRENTE FRENTE AUTOMACAO", "PORTAL", "FRENTE AUTOMACAO", "DESAFIO DE MAIO", "AGENDA ESPECIAL",
           "MUTIRAO TRIBUNAL", "4ªONDA", "AUDIENCIA"]
PESO_FRE = [560, 104, 55, 20, 19, 17, 11, 9, 5, 4, 3, 2, 1.5, 1]
PESO_FRE = PESO_FRE[:len(FRENTES)]

linhas, ids = [], []
for ano, meses in POR_MES.items():
    for mes, qtd in enumerate(meses, 1):
        ult = (dt.date(ano + (mes == 12), mes % 12 + 1, 1) - dt.timedelta(days=1)).day
        for _ in range(qtd):
            # cerca de 26% das linhas são parcelas extras de um acordo já lançado (mesma pasta)
            if ids and random.random() < 0.26:
                aid, neg, fre, dia = random.choice(ids[-25:])
            else:
                aid = str(random.choice([random.randint(70_200_000_000, 70_209_999_999), random.randint(78_100_000_000, 78_119_999_999),
                                         random.randint(90_200_000_000, 90_209_999_999), random.randint(240_200_000_000, 240_209_999_999)]))
                neg = random.choices(NEGOCIADORES, weights=PESO_NEG)[0]
                if random.random() < 0.04:
                    neg = f"{neg} / {random.choice([n for n in NEGOCIADORES if n not in (neg, 'OUTROS')])}"
                fre = random.choices(FRENTES, weights=PESO_FRE)[0]
                dia = random.randint(1, ult)
                ids.append((aid, neg, fre, dia))
            valor = round(min(random.lognormvariate(8.82, 1.15), 400_000), 2)
            linhas.append({"id": aid, "data": f"{ano}-{mes:02d}-{min(dia, ult):02d}", "frente": fre, "valor": valor,
                           "neg1": neg.split(" / ")[0], "neg2": neg.split(" / ")[1] if " / " in neg else None})
json.dump(linhas, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
l26 = [l for l in linhas if l["data"].startswith("2026")]
print(len(linhas), "linhas; 2026:", len(l26), "acordos,", len({l["id"] for l in l26}), "pastas, R$", round(sum(l["valor"] for l in l26)))
