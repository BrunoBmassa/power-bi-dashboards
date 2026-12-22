"""Gera dados.json: estoque mensal fictício de uma carteira de recuperação de crédito, com meta e valor recuperado."""
import json, random

random.seed(404)
MESES = [f"{a}-{m:02d}" for a, m in [(2025, 8), (2025, 9), (2025, 10), (2025, 11), (2025, 12), (2026, 1),
                                       (2026, 2), (2026, 3), (2026, 4), (2026, 5), (2026, 6), (2026, 7)]]
# peso de cada mês na recuperação (desenha a curva do gráfico mensal)
PESO_MES = [0.8, 5.5, 3.8, 1.8, 3.1, 1.4, 0.5, 1.3, 2.6, 1.4, 4.5, 1.2]
REGIONAIS = ["REGIONAL CENTRO", "REGIONAL NORTE", "REGIONAL SUL", "REGIONAL LESTE", "REGIONAL OESTE",
             "REGIONAL SERRA", "REGIONAL LITORAL", "REGIONAL VALE", "G.R. EMPRESAS"]
PESO_REG = [16, 17, 15, 13, 9, 8, 7, 5, 10]
CARTEIRAS = ["COMERCIAL", "IMOBILIÁRIO", "RURAL", "VEÍCULOS"]
FAIXAS = ["01.0001-0060", "02.0061-0360", "03.0361-0720", "04.0721-1080", "05.03 a 05 ANOS", "06.05 a 10 ANOS"]
PRIMEIROS = ["ADRIANA", "BENEDITO", "CELSO", "DENISE", "EVANDRO", "FLAVIA", "GERALDO", "HELOISA", "IVO", "JANAINA",
             "LAURO", "MIRIAM", "NILTON", "ODETE", "RUBENS", "SONIA", "VALTER", "ZILDA"]
ULTIMOS = ["ANDRADE", "BORGES", "CAMPOS", "DUARTE", "FONSECA", "GUIMARAES", "LOPES", "MACHADO", "NOGUEIRA", "PEIXOTO",
           "QUEIROZ", "SAMPAIO", "TAVARES", "VIEIRA"]
RAMOS = ["COMERCIO DE CEREAIS", "TRANSPORTES RODOVIARIOS", "INDUSTRIA METALURGICA", "AGROPECUARIA", "CONSTRUTORA",
         "DISTRIBUIDORA DE ALIMENTOS", "COMERCIO DE MAQUINAS", "SERVICOS LOGISTICOS"]


def cliente():
    if random.random() < 0.4:
        return f"{random.choice(RAMOS)} EXEMPLO {random.choice(['LTDA', 'S/A', 'EIRELI'])}"
    return f"{random.choice(PRIMEIROS)} {random.choice(ULTIMOS)} {random.choice(ULTIMOS)}"


linhas = []
total_peso = sum(PESO_MES)
for mes, peso in zip(MESES, PESO_MES):
    alvo = 28_200_000 * peso / total_peso
    acordos = max(6, round(274 * peso / total_peso * 0.6 + random.randint(8, 14)))
    valores = [random.lognormvariate(0, 1.1) for _ in range(acordos)]
    soma = sum(valores)
    for i in range(140):
        rec = round(alvo * valores[i] / soma, -1) if i < acordos else 0
        estoque = round(random.lognormvariate(11.8, 1.0), 2) if random.random() > 0.15 else None
        linhas.append({
            "mes": mes, "carteira": random.choices(CARTEIRAS, weights=[70, 12, 10, 8])[0], "cliente": cliente(),
            "contrato": str(random.choice([random.randint(100000, 9999999), random.randint(2_500_000_000, 2_500_099_999)])),
            "ncart": random.choice(["038", "083", "385", "CPR", "112", "210"]), "agencia": str(random.randint(1000, 3999)),
            "rec": rec, "regional": random.choices(REGIONAIS, weights=PESO_REG)[0], "estoque": estoque,
            "faixa": random.choices(FAIXAS, weights=[25, 30, 20, 10, 10, 5])[0],
            "meta": round(22_950_000 / 12 / 140 * random.uniform(0.3, 1.7), 2)})
json.dump(linhas, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(linhas), "linhas,", sum(1 for l in linhas if l["rec"] >= 1), "acordos, recuperado",
      round(sum(l["rec"] for l in linhas)), "meta", round(sum(l["meta"] for l in linhas)))
