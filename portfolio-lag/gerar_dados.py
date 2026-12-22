"""Gera dados.json: carteira fictícia de contratos em negociação judicial, com prazo e histórico de acionamentos (2026).

contratos: um por contrato (equivale à tabela UltimoAcionamento sem as colunas do último acionamento,
           que a réplica recalcula a partir do histórico)
acionamentos: histórico completo de acionamentos (tabela Acionamentos_Completos)
"""
import datetime as dt, json, random

random.seed(808)
HOJE = dt.date(2026, 11, 11)
ATUALIZACAO = "2026-11-11T11:22:28"
SEGMENTOS = {"Serviços Bancários": 88, "Crédito Contra Cobrança": 81, "Seguros": 59, "Consignado Parceiro": 54, "Cartões Parceiro": 47,
             "Fraudes e Ilícitos": 17, "DCR PF Contra Cobrança": 9, "IMOB Contra Cobrança": 5, "Cartão de Crédito": 1, "Grandes Causas": 1}
ASSUNTOS = {"VIDA": 52, "CONTRATO NAO RECONHECIDO": 33, "CARTAO DE CREDITO LANCAMENTO DE DESPESA": 31, "PRODUTOS E SERVICOS NAO SOLICITADOS": 27,
            "FRAUDE - CONTRATACAO NAO RECONHECIDA": 25, "CONTRATO NAO RECONHECIDO - PRINCIPAL,": 19, "SEGURO": 13,
            "PRODUTOS E SERVICOS NAO SOLICITADOS ,": 11, "GRAVAME - QUITACAO SEM BAIXA DE GRAVAME": 8, "SEGURO ,": 8,
            "TRANSFERENCIA-VENDEDOR-AUSENCIA DE TRANS": 7, "PAGAMENTO - PAGAMENTO NAO PROCESSADO - P": 7,
            "OPERACAO DE CREDITO CONSIGNADO INSS ,": 7, "OPERACAO DE CREDITO CONSIGNADO INSS": 6, "TARIFAS BANCARIAS": 18,
            "SEM INFORMAÇÃO": 15, "EM CLASSIFICACAO": 14, "NEGOCIO JURIDICO": 21}
NEGOCIACOES = {"ADCAM": 192, "ACSEG": 58, "APSR": 54, "APSP": 26, "PIL": 20, "ESDA": 10, "ANL": 2}
# status do acionamento (vem do complemento ou da pesquisa do atendimento) e peso no histórico
STATUS = {"AGENDA": 1177, "REPORTE PA": 683, "Aguardando retorno da parte adversa": 389, None: 368, "PROPOSTA ENVIADA": 154,
          "SEM INTERESSE": 109, "DEMAIS SITUAÇÕES": 76, "INFORMAÇÕES/OUTROS": 68, "CONTRAPROPOSTA AUTOR": 66, "TENTATIVA INEXITOSA": 59,
          "CONTRAPROPOSTA CADASTRADA NO PJUR": 33, "ADVOGADO": 17, "ENCAMINHADO PARA ELABORAÇÃO DA MINUTA": 14, "ORIENTAÇÃO BANCO": 11,
          "TERCEIROS": 6, "TERMO DE ACORDO ENCAMINHADO AO ADVOGADO": 5, "MAJORAÇÃO REPROVADA": 5, "AUTOR": 4,
          "AGUARDANDO RETORNO DA MINUTA ASSINADA": 4, "TERMO DE ACORDO RECIBIDO ASSINADO": 3,
          "ACORDO NEGADO (SEM CONTRA, PREFERE AGUARDAR DECISÃO)": 3, "ALÇADA MAJORADA": 2}
OCORRENCIAS = {"ATUALIZAÇÕES BANCO": 884, "WHATSAPP": 598, "E-MAIL": 146, "DISCAGEM AUTOMATICA": 137, "ATUALIZAÇÃO DE TELEFONE": 74,
               "TELEFONE ATIVO": 73, "TROCA USUARIO": 68, "INAPTO": 44, "DISCAGEM AUTOMATICA FALHOU": 27, "ACORDO REALIZADO": 24, "TELEFONE RECEPTIVO": 5}
PESQUISAS = {"INFORMAÇÕES/OUTROS": 844, "ADVOGADO": 778, "AUTOR": 41, "DEMAIS SITUAÇÕES": 23, "TERCEIROS": 15, "ORIENTAÇÃO BANCO": 11}
USUARIOS = {"PAULA REGINA MOTA": 832, "ANA CLARA FONTES": 551, "FERNANDA ROCHA DIAS": 495, "JULIANA BRITO NEVES": 469,
            "LEANDRO MARTINS PRADO": 390, "DANIEL LUZ ARAGAO": 187, "ROSANA DE PAULA CRUZ": 158, "MARINA CARDOSO": 62,
            "JESSICA RAMOS PINTO": 42, "MIRELA AMARAL COSTA": 35, "MARIA DO CARMO VIEIRA": 27, "TALITA BRAGA LEAL": 9}
PESO_MES = [81, 169, 249, 376, 237, 342, 280, 445, 307, 444, 327]
NOMES = ["ADEMIR", "ALZIRA", "BENEDITA", "CLAUDIONOR", "DIRCE", "EDNA", "FRANCISCO", "GENI", "HERCILIO", "IRACEMA", "JANDIRA", "JOAO",
         "LAURINDA", "MANOEL", "NAIR", "ODAIR", "PEDRINA", "RAIMUNDO", "SEBASTIANA", "TEREZINHA", "VALDOMIRO", "ZULEIDE", "Wagner", "Cintia"]
SOBRENOMES = ["ALVES", "BARBOSA", "CARDOSO", "DUARTE", "ESTEVES", "FARIAS", "GUEDES", "HONORATO", "JUSTINO", "LEMOS", "MACEDO",
              "NOGUEIRA", "PAIXAO", "QUEIROZ", "RIBEIRO", "SIQUEIRA", "TAVARES", "VASCONCELOS", "Souza", "Mendes"]


def escolhe(d):
    return random.choices(list(d), weights=list(d.values()))[0]


def data_mes():
    mes = random.choices(range(1, 12), weights=PESO_MES)[0]
    ult = (dt.date(2026, mes + 1, 1) - dt.timedelta(days=1)).day if mes < 12 else 31
    d = dt.date(2026, mes, random.randint(1, ult if mes < 11 else HOJE.day))
    return d if d.weekday() < 5 else d - dt.timedelta(days=d.weekday() - 4)


contratos, acionamentos = [], []
qtd_ac = [max(1, min(72, round(random.lognormvariate(2.2, .85)))) for _ in range(254)]
ajuste = 3257 / sum(qtd_ac); qtd_ac = [max(1, round(q * ajuste)) for q in qtd_ac]
com_acion = set(random.sample(range(362), 254))
it = iter(qtd_ac)
for i in range(362):
    nm = f"00{random.choice(['19', '23', '25', '26'])}0{random.randint(10, 99)}{random.randint(10**6, 10**7 - 1)}"
    nome = f"{random.choice(NOMES)} {random.choice(SOBRENOMES)} {random.choice(SOBRENOMES)}"
    nome = nome.title() if nome.split()[0][1:].islower() else nome
    # 109 contratos sem prazo extraído; os demais com prazo entre fevereiro e o fim de novembro
    if i % 10 < 3 and len([c for c in contratos if c["prazo"] is None]) < 109:
        prazo = None
    else:
        r = random.random()
        prazo = (HOJE - dt.timedelta(days=int(random.triangular(1, 282, 8))) if r < .62 else
                 HOJE if r < .64 else HOJE + dt.timedelta(days=random.randint(1, 19)))
        prazo = prazo.isoformat()
    c = {"nm": nm, "nome": nome, "doc": "000" + "".join(str(random.randint(0, 9)) for _ in range(11)),
         "seg": escolhe(SEGMENTOS), "ass": escolhe(ASSUNTOS), "neg": escolhe(NEGOCIACOES), "prazo": prazo}
    contratos.append(c)
    if i in com_acion:
        datas = sorted(data_mes() for _ in range(next(it)))
        for d in datas:
            st = escolhe(STATUS)
            acionamentos.append({"nm": nm, "d": d.isoformat(), "h": f"{random.randint(8, 18):02d}:{random.randint(0, 59):02d}",
                                 "usu": escolhe(USUARIOS), "oc": "RETORNAR CONTATO (*)" if st == "AGENDA" else escolhe(OCORRENCIAS),
                                 "st": st, "pes": escolhe(PESQUISAS)})

# alguns contratos com último acionamento recente (hoje e nos últimos dias), como numa base viva
for a in random.sample(acionamentos, 25):
    a["d"] = (HOJE - dt.timedelta(days=random.choice([0, 0, 1, 2, 5, 6]))).isoformat()
saida = {"atualizacao": ATUALIZACAO, "contratos": contratos, "acionamentos": acionamentos}
json.dump(saida, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(contratos), "contratos,", sum(1 for c in contratos if c["prazo"] is None), "sem prazo,", len(acionamentos), "acionamentos em",
      len({a["nm"] for a in acionamentos}), "contratos")
