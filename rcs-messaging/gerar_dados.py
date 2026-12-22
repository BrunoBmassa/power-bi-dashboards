"""Gera dados.json: disparos fictícios de uma campanha de mensageria RCS, no formato da base do painel."""
import json, random, datetime as dt

random.seed(1202)
PRIMEIROS = ["ANA", "BRUNO", "CARLA", "DIEGO", "ELISA", "FABIO", "GISELE", "HUGO", "ISABELA", "JOAO", "KARINA",
             "LEANDRO", "MARCIA", "NELSON", "OLIVIA", "PEDRO", "RENATA", "SERGIO", "TATIANA", "VITOR", "LUANA",
             "ROBERTO", "SIMONE", "MAURICIO", "ALINE", "EDSON", "PRISCILA", "GUSTAVO"]
MEIOS = ["APARECIDA", "CRISTINA", "HENRIQUE", "LUIZ", "MARIA", "AUGUSTO", "JOSE", "", "", ""]
ULTIMOS = ["DA SILVA", "DOS SANTOS", "OLIVEIRA", "FERREIRA", "RODRIGUES", "ALMEIDA", "COSTA", "GOMES", "MARTINS",
           "ARAUJO", "BARBOSA", "RIBEIRO", "CARVALHO", "MENDES", "TEIXEIRA", "MOREIRA", "CARDOSO", "NUNES", "PINTO"]
COOPS = ["COOP ALFA", "COOP BETA", "COOP GAMA", "COOP DELTA", "COOP SIGMA"]
FAIXAS = ["0 a 180", "181 a 360", "361 a 540", "541 a 720", "721 a 1080", "1081 a 1800", "Acima de 1800"]
RESPOSTAS = ["Quero negociar", "Já paguei", "Pode me ligar?", "Não reconheço a dívida", "Qual o valor?",
             "Prefiro boleto", "Amanhã eu vejo", "Sim"]


def nome():
    if random.random() < 0.05:
        return f"{random.randint(1, 9)} {random.choice(['COMERCIO', 'TEXTIL', 'TRANSPORTES', 'ALIMENTOS'])} EXEMPLO LTDA"
    partes = [random.choice(PRIMEIROS), random.choice(MEIOS), random.choice(ULTIMOS)]
    return f"{random.randint(10, 49)} {random.randint(0, 999):03d} {random.randint(0, 999):03d} " + " ".join(p for p in partes if p)


linhas = []
for dia in range(1, 18):
    data = dt.date(2026, 12, dia)
    if data.weekday() >= 5:
        continue
    hora = random.choice(["09:30:00", "10:15:00", "12:01:00", "14:00:00", "16:30:00"])
    for _ in range(random.randint(330, 430)):
        numero = f"00{random.randint(900000000, 999999999)}"
        fase = random.choices(["Judicial", "Extrajudicial", "Colchao"], weights=[55, 35, 10])[0]
        situacao = random.choices(["Ativo", "Prejuizo"], weights=[40, 60])[0]
        status = random.choices(["NÃO ENTREGUE", "ENVIADO", "ENTREGUE", "LIDO", "RESPONDIDO", "INVÁLIDO"],
                                weights=[22, 12, 46, 13, 3.3, 4])[0]
        base = {"data": data.isoformat(), "nome": nome(), "contrato": str(random.randint(100000000, 129999999)),
                "numero": numero, "coop": random.choice(COOPS), "faixa": random.choices(FAIXAS, weights=[18, 20, 20, 18, 12, 8, 4])[0],
                "fase": fase, "situacao": situacao, "status": status, "tipo": "Sem interação",
                "mensagem": "mensagem resposta", "hora": hora}
        linhas.append(base)
        if status == "RESPONDIDO":
            # cada resposta do cooperado entra como mais uma linha RESPONDIDO do mesmo número
            for k in range(random.choices([0, 1, 2], weights=[55, 30, 15])[0]):
                h = (dt.datetime.combine(data, dt.time.fromisoformat(hora)) + dt.timedelta(minutes=random.randint(3, 240))).time()
                linhas.append({**base, "tipo": random.choice(["Resposta", "Clique no botão"]),
                               "mensagem": random.choice(RESPOSTAS), "hora": h.strftime("%H:%M:%S")})
json.dump(linhas, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(linhas), "linhas")
