"""Gera dados.json: execuções fictícias de um robô (RPA) que junta comprovantes de averbação nos processos
do sistema jurídico, entre 17/08 e 12/11/2026.

execucoes: uma linha por rodada do robô (dim_execucao)
juntadas:  uma linha por tentativa de juntada num processo (fato_juntada)
processos: cadastro dos processos tocados (dim_processo, só as colunas usadas)
ciclo:     horas entre a abertura da tarefa de averbação e a comprovação, por processo (fato_fila_ct47)
"""
import datetime as dt, json, random

random.seed(1010)
INICIO, FIM = dt.datetime(2026, 8, 17, 20, 54), dt.datetime(2026, 11, 12, 6, 30)
CARTEIRAS = {"COOP A": (0.62, "Publicações Coop A"), "COOP B": (0.17, "Publicações Coop B"), "COOP C": (0.11, "Publicações Coop C"),
             "COOP D BASE": (0.07, "Publicações Coop D"), "COOP D CENTRAL": (0.03, "Publicações Coop D")}
MAQUINAS = {"VM-RPA-01": 28, "VM-RPA-02": 30, "VM-RPA-03": 28, "VM-RPA-04": 23, "VM-RPA-05": 28, "VM-RPA-06": 22,
            "VM-RPA-07": 17, "VM-RPA-08": 10, "ESTACAO-01": 62, "importado": 8, "VM-DEV-01": 1}
# estados de produção e o que significam (o robô lê a tarefa, procura o evento, junta os anexos)
ESTADOS_PROD = {"ok": 2428, "ja_juntado": 1500, "erro": 1523, "sem_evento": 520, "anexo_incompleto": 95, "nao_encontrado": 7, "sem_documento": 2}
CATEGORIA = {"ok": "Averbada", "ja_juntado": "Já juntado", "erro": "Erro", "simulado": "Simulação", "sem_evento": "Sem evento de averbação",
             "anexo_incompleto": "Anexo incompleto", "nao_encontrado": "PJ não encontrado", "sem_documento": "Documento ainda não disponível"}
TIPOS_ERRO = {"Outros": 933, "Falha na API (POST)": 246, "Petição indisponível": 189, "Falha na API (GET)": 179, "Erro inesperado": 1}
MENSAGENS = {
    "ok": "juntada concluída: {n} anexo(s) e {t} tarefa(s) de averbação concluída(s)",
    "ja_juntado": "já juntado: ocorrência {oc} com {n} anexo(s) e {t} tarefa(s) de averbação concluída(s) — nada a fazer",
    "sem_evento": "nenhum evento de averbação no processo",
    "sem_documento": "documento da averbação ainda não disponível no sistema",
    "anexo_incompleto": "anexos incompletos: esperados {n}, encontrados {m}",
    "nao_encontrado": "processo não encontrado na base do sistema jurídico",
    "simulado": "SIMULAÇÃO: juntada já feita (ocorrência {oc}, {n} anexo(s)); concluiria {t} tarefa(s) pendente(s)",
    "Outros": "falha ao concluir a tarefa de averbação: resposta sem identificador",
    "Falha na API (POST)": "falha na API (POST /juntadas): HTTP 500",
    "Falha na API (GET)": "falha na API (GET /processos): tempo esgotado",
    "Petição indisponível": "petição de averbação indisponível no GED",
    "Erro inesperado": "erro inesperado: KeyError 'documentos'"}


def escolhe(d):
    return random.choices(list(d), weights=list(d.values()))[0]


def hexver():
    return "".join(random.choice("0123456789abcdef") for _ in range(7))


# ---------- processos ----------
pjs = random.sample(range(600000, 990000), 2034)
processos = {}
for pj in pjs:
    cart = random.choices(list(CARTEIRAS), weights=[v[0] for v in CARTEIRAS.values()])[0]
    equipe = CARTEIRAS[cart][1] + (f" {random.randint(1, 4):02d}" if cart == "COOP A" else " - Equipe Ativas")
    processos[pj] = {"pj": pj, "cnj": f"{random.randint(5000000, 5199999)}-{random.randint(10, 99)}.2026.8.99.{random.randint(1, 999):04d}",
                     "cart": cart, "resp": equipe}
reincidentes = random.sample(pjs, 240)   # processos que concentram os erros

# ---------- execuções ----------
versoes = [hexver() for _ in range(9)] + ["26e0535"]
total_seg = (FIM - INICIO).total_seconds()
inicios = sorted(INICIO + dt.timedelta(seconds=total_seg * (random.random() ** 0.55)) for _ in range(255)) + [dt.datetime(2026, 11, 11, 17, 40, 15)]
inicios = sorted(inicios[:-1] + [inicios[-1]]) + [FIM]
inicios[0] = INICIO
execucoes = []
for i, ini in enumerate(inicios, 1):
    modo = "simulacao" if random.random() < 0.2 and i < 250 else "execucao"
    versao = versoes[min(len(versoes) - 1, int(i / 257 * len(versoes)))]
    previstos = max(4, int(random.lognormvariate(3.3, .7)))
    execucoes.append({"id": i, "ini": ini.strftime("%Y-%m-%dT%H:%M:%S"), "maq": escolhe(MAQUINAS), "modo": modo,
                      "par": random.choices([4, 6, 1, 14], weights=[212, 36, 8, 1])[0], "prev": previstos, "ver": versao})
# ajusta o total de tentativas para 7.295 (cerca de 1.254 em simulação)
tot = sum(e["prev"] for e in execucoes)
for e in execucoes:
    e["prev"] = max(1, round(e["prev"] * 7295 / tot))

# ---------- juntadas ----------
estados_prod = [k for k, n in ESTADOS_PROD.items() for _ in range(n)]
random.shuffle(estados_prod)
it_prod = iter(estados_prod)
juntadas, sucesso_pj = [], set()
for e in execucoes:
    ini = dt.datetime.fromisoformat(e["ini"]); t = ini; dur = []
    for _ in range(e["prev"]):
        if e["modo"] == "simulacao":
            est = random.choices(["simulado", "ja_juntado", "sem_evento"], weights=[1022, 89, 109])[0]
        else:
            est = next(it_prod, random.choice(["ja_juntado", "ok", "erro"]))
        if est in ("erro", "anexo_incompleto", "nao_encontrado") and random.random() < .9:
            pj = random.choice(reincidentes)
        elif est == "ok" and random.random() < .18:
            pj = random.choice(reincidentes)   # a maioria dos processos com erro acaba averbada depois
        else:
            pj = random.choice(pjs)
        tipo = (escolhe(TIPOS_ERRO) if est == "erro" else "Anexos incompletos" if est == "anexo_incompleto"
                else "PJ não encontrado na base" if est == "nao_encontrado" else None)
        seg = round(random.lognormvariate(3.0, .5) if est == "ok" else random.lognormvariate(1.75, .45), 1)
        t += dt.timedelta(seconds=seg / e["par"] * random.uniform(.8, 1.3))
        n = random.randint(1, 5)
        msg = MENSAGENS[tipo if est == "erro" else est].format(n=n, m=max(0, n - random.randint(1, n)), t=random.randint(1, 2), oc=random.randint(48000000, 49999999))
        if est == "ok":
            sucesso_pj.add(pj)
        juntadas.append({"exe": e["id"], "pj": pj, "em": t.strftime("%Y-%m-%dT%H:%M:%S"), "est": est, "tipo": tipo, "seg": seg,
                         "prod": e["modo"] == "execucao", "msg": msg})
        dur.append(seg)
    e["dur"] = max(5, round((t - ini).total_seconds() + random.uniform(8, 30)))
    e["fim"] = (ini + dt.timedelta(seconds=e["dur"])).strftime("%Y-%m-%dT%H:%M:%S")

# ---------- ciclo da tarefa até a comprovação (horas) ----------
ciclo = [{"pj": pj, "h": round(random.lognormvariate(4.64, .75))} for pj in pjs if pj in sucesso_pj or random.random() < .2]

saida = {"execucoes": execucoes, "juntadas": juntadas, "processos": list(processos.values()), "ciclo": ciclo}
json.dump(saida, open("dados.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
prod = [j for j in juntadas if j["prod"]]
print(len(execucoes), "execuções,", len(juntadas), "tentativas,", len(prod), "de produção,", sum(j["est"] == "ok" for j in prod), "averbadas")
