# Painel de Averbações (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Painel de acompanhamento de um **robô (RPA) que junta comprovantes de averbação nos processos** do sistema jurídico. O robô lê a fila de tarefas, procura o evento de averbação, baixa os documentos e cria a juntada com os anexos. Cada tentativa fica gravada num banco de logs, e o painel cruza esses logs com o cadastro dos processos para mostrar três visões:

| Página | Pergunta que responde |
|---|---|
| Entregas | Quanto o robô averbou, por dia e por carteira, e qual a taxa de sucesso? |
| Saúde do Robô | Como terminaram as tentativas, quais erros aparecem e como foi cada rodada (máquina, paralelismo, duração)? |
| Pendências | Quais processos estão travados ou falhando de novo, desde quando e com quem? |

![Entregas](print-1.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/rpa-monitoring/)**: as três páginas em HTML com dados 100% fictícios. As setas do topo trocam de página. O período (datas e régua) e as segmentações funcionam como no Power BI. Clicar numa barra filtra a página, e as tabelas ordenam pelo cabeçalho.

> Carteiras (cooperativas), equipes responsáveis, processos, máquinas e mensagens de erro são inventados. Os números CNJ usam o tribunal "8.99", que não existe. A paleta escura é da própria equipe de dados, não de cliente, e foi mantida.

![Saúde do Robô](print-2.png)
![Pendências](print-3.png)

## Modelo

```
                 dim_execucao (rodadas do robô)
                        ▲ execucao_id
anexo ──► fato_juntada (1 linha por tentativa) ──► dim_data
                        │ pj
                        ▼
                 dim_processo ◄── fato_fila_ct47 (tarefas de averbação e tempo até comprovar)
```

| Tabela | Fonte | Conteúdo |
|---|---|---|
| `fato_juntada` | PostgreSQL de logs do robô | Uma linha por tentativa: estado, mensagem, anexos, duração |
| `dim_execucao` | PostgreSQL de logs do robô | Uma linha por rodada: modo (execução ou simulação), máquina, paralelismo, versão, início e fim |
| `anexo` | PostgreSQL de logs do robô | Arquivos de cada juntada (a ordem 0 é a petição) |
| `dim_processo` | MySQL do sistema jurídico | Cadastro do processo: área, responsável, cliente, ação, juízo |
| `fato_fila_ct47` | MySQL do sistema jurídico | Ciclo da tarefa de averbação, do pedido até o comprovante (PAVE) |
| `dim_data` | DAX | Calendário do primeiro ao último dia com tentativa |

Os servidores, os bancos e o schema do robô viraram os parâmetros `ServidorLogs`, `BancoLogs`, `ServidorJuridico` e `BancoJuridico`.

### fato_juntada (SQL nativo no PostgreSQL)

A lógica de negócio fica quase toda nesta consulta.

```sql
SELECT
    j.id AS id_juntada, j.pj, j.execucao_id, j.criada_em,
    (j.criada_em AT TIME ZONE 'America/Sao_Paulo')       AS criada_em_local,
    (j.criada_em AT TIME ZONE 'America/Sao_Paulo')::date AS data_juntada,      -- dia em horário de Brasília
    j.estado,
    e.modo                    AS modo_execucao,
    (j.estado = 'ok')         AS sucesso,
    -- uma rodada de simulação que falha grava estado = 'erro', não 'simulado':
    -- a âncora de produção/simulação é execucao.modo, nunca juntada.estado
    (e.modo = 'simulacao')    AS eh_simulacao,
    CASE j.estado
        WHEN 'ok'               THEN 'Averbada'
        WHEN 'ja_juntado'       THEN 'Já juntado'
        WHEN 'sem_evento'       THEN 'Sem evento de averbação'
        WHEN 'sem_documento'    THEN 'Documento ainda não disponível'
        WHEN 'nao_encontrado'   THEN 'PJ não encontrado'
        WHEN 'tarefa_pendente'  THEN 'Tarefa não concluída'
        WHEN 'anexo_incompleto' THEN 'Anexo incompleto'
        WHEN 'erro'             THEN 'Erro'
        WHEN 'simulado'         THEN 'Simulação'
        ELSE j.estado
    END                       AS categoria_estado,
    (e.modo <> 'simulacao')   AS eh_producao,
    -- sem_evento e sem_documento não são falha: não havia trabalho a fazer.
    -- Sem esta coluna eles entrariam em "Não concluídas" e derrubariam a taxa de sucesso.
    (e.modo <> 'simulacao' AND j.estado NOT IN ('sem_evento', 'sem_documento')) AS havia_trabalho,
    -- quem precisa agir: anexo_incompleto não se resolve rodando de novo (a ocorrência já existe incompleta)
    CASE WHEN e.modo = 'simulacao' THEN 'Ninguém'
         ELSE CASE j.estado WHEN 'erro' THEN 'Time técnico' WHEN 'anexo_incompleto' THEN 'Time técnico'
                            WHEN 'nao_encontrado' THEN 'Carteira' WHEN 'tarefa_pendente' THEN 'Operação' ELSE 'Ninguém' END
    END                       AS quem_age,
    (e.modo <> 'simulacao' AND j.estado IN ('erro', 'anexo_incompleto') AND NOT COALESCE(j.tratada, FALSE)) AS eh_pendencia,
    j.id_ocorrencia, j.tarefas_concluidas,
    -- a mensagem traz o id da ocorrência antes dos dois-pontos; aqui cada família de erro vira uma categoria
    CASE WHEN j.estado IN ('erro', 'anexo_incompleto', 'nao_encontrado') THEN
        CASE
            WHEN j.mensagem ILIKE '%GET http%'                THEN 'Falha na API (GET)'
            WHEN j.mensagem ILIKE '%POST http%'               THEN 'Falha na API (POST)'
            WHEN j.mensagem ILIKE '%peti%indispon%'           THEN 'Petição indisponível'
            WHEN j.mensagem ILIKE '%nao encontrado na base%'
              OR j.mensagem ILIKE '%não encontrado na base%'  THEN 'PJ não encontrado na base'
            WHEN j.mensagem ILIKE '%anexo(s)%'                THEN 'Anexos incompletos'
            WHEN j.mensagem ILIKE '%timeout%'                 THEN 'Timeout'
            WHEN j.mensagem ILIKE '%inesperado%'              THEN 'Erro inesperado'
            ELSE 'Outros'
        END
    END                       AS tipo_erro,
    CASE WHEN j.estado IN ('erro', 'anexo_incompleto', 'nao_encontrado')
         THEN NULLIF(btrim(split_part(j.mensagem, ':', 1)), '') END AS tipo_erro_bruto,   -- para investigar o que cai em 'Outros'
    j.mensagem, j.anexos_ok, j.qtd_documentos, j.teve_peticao, j.duracao_segundos,
    j.tratada, (j.tratada_em AT TIME ZONE 'America/Sao_Paulo') AS tratada_em_local, j.tratada_por,
    -- qtd_documentos = comprovantes baixados, sem a petição; anexos_ok = o que entrou na ocorrência, com a petição
    (j.anexos_ok - j.qtd_documentos - CASE WHEN j.teve_peticao THEN 1 ELSE 0 END) AS dif_anexos,
    -- a invariante só faz sentido em estado = 'ok' (em simulação o robô não junta nada)
    CASE WHEN j.estado = 'ok'
         THEN (j.anexos_ok >= j.qtd_documentos + CASE WHEN j.teve_peticao THEN 1 ELSE 0 END) END AS invariante_ok,
    CASE WHEN e.versao_robo IS NULL THEN 'Importado' ELSE 'Robô' END AS origem_dado
FROM robo_averbacoes.juntada  j
JOIN robo_averbacoes.execucao e ON e.id = j.execucao_id
```

`dim_execucao` converte os horários para Brasília e calcula a duração real de cada rodada (`finalizada_em - iniciada_em`). A coluna de duração gravada pelo robô fica marcada como não confiável. Também abre os parâmetros da rodada, que vêm num JSON (`peticao`, `limite`, `sem_ct47`, `importado_de`). Rodada sem versão do robô foi importada de arquivo, e não executada.

`fato_fila_ct47` monta, no sistema jurídico, o ciclo de cada tarefa de averbação (evento CT47). Junta o último passo do workflow, os insumos (eventos de bem AVM/AVV/AVE e os documentos no GED) e a data do comprovante (PAVE). Daí saem `status_robo` (APTO, SEM_INSUMO_ABERTO, CONCLUIDO) e `horas_ct47_ate_pave`.

### Colunas calculadas

```dax
-- dim_processo: nome curto da carteira a partir da área do sistema
Carteira =
VAR SemPrefixo = SUBSTITUTE ( dim_processo[area], "NUCLEO 3 - ", "" )
RETURN TRIM ( SUBSTITUTE ( SemPrefixo, " - Responsável", "" ) )

-- fato_juntada: quantas falhas de produção o processo acumula (na tabela toda)
Falhas do PJ =
IF ( fato_juntada[estado] IN { "erro", "anexo_incompleto", "nao_encontrado" } && fato_juntada[eh_producao] = TRUE (),
    CALCULATE ( COUNTROWS ( fato_juntada ),
        ALLEXCEPT ( fato_juntada, fato_juntada[pj] ),
        fato_juntada[estado] IN { "erro", "anexo_incompleto", "nao_encontrado" },
        fato_juntada[eh_producao] = TRUE () ) )

Padrao de falha =
VAR Tipos =
    CALCULATE ( DISTINCTCOUNT ( fato_juntada[tipo_erro] ),
        ALLEXCEPT ( fato_juntada, fato_juntada[pj] ),
        fato_juntada[estado] IN { "erro", "anexo_incompleto", "nao_encontrado" },
        fato_juntada[eh_producao] = TRUE () )
RETURN
IF ( fato_juntada[estado] IN { "erro", "anexo_incompleto", "nao_encontrado" } && fato_juntada[eh_producao] = TRUE (),
    SWITCH ( TRUE (),
        fato_juntada[Falhas do PJ] = 1, "Falha isolada",
        Tipos = 1, "Reincidente · mesmo erro",
        "Reincidente · erros variados" ) )

Situacao do processo =             -- a falha virou averbação depois?
VAR TeveSucesso = CALCULATE ( COUNTROWS ( fato_juntada ), ALLEXCEPT ( fato_juntada, fato_juntada[pj] ), fato_juntada[sucesso] = TRUE () )
RETURN
IF ( fato_juntada[eh_producao] = TRUE () && fato_juntada[estado] IN { "erro", "anexo_incompleto", "nao_encontrado" },
    IF ( ISBLANK ( TeveSucesso ), "Travado", "Recuperado" ) )
```

### Medidas

```dax
Tentativas(Todas)        = COUNTROWS ( fato_juntada )
Tentativas de Produção   = CALCULATE ( COUNTROWS ( fato_juntada ), fato_juntada[havia_trabalho] = TRUE () )
Averbações concluídas    = CALCULATE ( COUNTROWS ( fato_juntada ), fato_juntada[sucesso] = TRUE () )
Não concluídas           = CALCULATE ( COUNTROWS ( fato_juntada ), fato_juntada[sucesso] = FALSE (), fato_juntada[havia_trabalho] = TRUE () )
Sem trabalho a fazer     = CALCULATE ( COUNTROWS ( fato_juntada ), fato_juntada[estado] IN { "sem_evento", "sem_documento" }, fato_juntada[eh_producao] = TRUE () )
Taxa de sucesso          = DIVIDE ( [Averbações concluídas], [Tentativas de Produção] )
Processos averbados      = CALCULATE ( DISTINCTCOUNT ( fato_juntada[pj] ), fato_juntada[sucesso] = TRUE () )
Simulações               = CALCULATE ( COUNTROWS ( fato_juntada ), fato_juntada[eh_simulacao] = TRUE () )
Tempo mediano (s)        = CALCULATE ( MEDIAN ( fato_juntada[duracao_segundos] ), fato_juntada[eh_producao] = TRUE () )
Dias com execução        = CALCULATE ( DISTINCTCOUNT ( fato_juntada[data_juntada] ), fato_juntada[eh_producao] = TRUE () )
Resumo do período        = FORMAT ( [Averbações concluídas], "#,##0" ) & " averbações em " & [Dias com execução] & " dias com execução"
Violações da invariante  = CALCULATE ( COUNTROWS ( fato_juntada ),
                               FILTER ( fato_juntada, fato_juntada[sucesso] = TRUE () && NOT ISBLANK ( fato_juntada[invariante_ok] )
                                                      && fato_juntada[invariante_ok] = FALSE () ) )

-- na tabela de rodadas, simulação não tem averbada nem taxa
Averbadas (tabela)       = IF ( SELECTEDVALUE ( dim_execucao[modo] ) = "simulacao", BLANK (), COALESCE ( [Averbações concluídas], 0 ) )
Sucesso (tabela)         = IF ( SELECTEDVALUE ( dim_execucao[modo] ) = "simulacao", BLANK (), COALESCE ( [Taxa de sucesso], 0 ) )

-- cabeçalho: ignoram os filtros
Última execução          = FORMAT ( CALCULATE ( MAX ( dim_execucao[finalizada_em] ), ALL ( dim_execucao ) ), "dd/mm hh:nn" )
Versão do robô =
VAR UltRodada = CALCULATE ( MAX ( dim_execucao[iniciada_em] ), FILTER ( ALL ( dim_execucao ), NOT ISBLANK ( dim_execucao[versao_robo] ) ) )
RETURN CALCULATE ( MAX ( dim_execucao[versao_robo] ), FILTER ( ALL ( dim_execucao ), dim_execucao[iniciada_em] = UltRodada ) )

-- pendências
Erros                    = CALCULATE ( COUNTROWS ( fato_juntada ), fato_juntada[estado] = "erro", fato_juntada[eh_producao] = TRUE () )
Processos com retrabalho = CALCULATE ( DISTINCTCOUNT ( fato_juntada[pj] ), fato_juntada[estado] = "erro", fato_juntada[eh_producao] = TRUE () )
Processos travados =
VAR ComProblema = CALCULATETABLE ( VALUES ( fato_juntada[pj] ),
                      fato_juntada[estado] IN { "erro", "anexo_incompleto", "nao_encontrado" }, fato_juntada[eh_producao] = TRUE () )
VAR ComSucesso  = CALCULATETABLE ( VALUES ( fato_juntada[pj] ), REMOVEFILTERS ( fato_juntada ), fato_juntada[sucesso] = TRUE () )
RETURN COALESCE ( COUNTROWS ( EXCEPT ( ComProblema, ComSucesso ) ), 0 )
Erro mais antigo (dias)  =
VAR MaisAntigo = CALCULATE ( MIN ( fato_juntada[data_juntada] ), fato_juntada[estado] = "erro", fato_juntada[eh_producao] = TRUE () )
RETURN DATEDIFF ( MaisAntigo, TODAY (), DAY )
PJ sem cadastro no sistema = CALCULATE ( DISTINCTCOUNT ( fato_juntada[pj] ),
                                 FILTER ( ALL ( fato_juntada ), ISBLANK ( RELATED ( dim_processo[pj] ) ) ), REMOVEFILTERS ( dim_processo ) )
Ciclo CT47→PAVE (dias)   = DIVIDE ( MEDIANX ( fato_fila_ct47, fato_fila_ct47[horas_ct47_ate_pave] ), 24 )
Processos reincidentes   = CALCULATE ( DISTINCTCOUNT ( fato_juntada[pj] ),
                               fato_juntada[estado] IN { "erro", "anexo_incompleto", "nao_encontrado" },
                               fato_juntada[eh_producao] = TRUE (), fato_juntada[Falhas do PJ] >= 2 )
Reincidentes (texto) =
VAR n = [Processos reincidentes]
RETURN SWITCH ( TRUE (), ISBLANK ( n ) || n = 0, "nenhum processo reincidente", n = 1, "1 processo reincidente",
                FORMAT ( n, "#,##0" ) & " processos reincidentes" )
```

Os cartões não mostram o nome técnico das medidas. Na página **Entregas**, que tem filtro de página `eh_producao = verdadeiro`, "Tentativas(Produção)" é `Tentativas(Todas)` e "Nada a averbar" é `Sem trabalho a fazer`. Na página **Pendências**, "Tentativas perdidas" é `Erros` e "Dias até comprovar" é `Ciclo CT47→PAVE (dias)`.

## Réplica HTML

| Arquivo | Função |
|---|---|
| `gerar_dados.py` | Gera 257 rodadas fictícias entre 17/08 e 12/11/2026, com cerca de 7.300 tentativas em 2.034 processos. Segue a distribuição de estados, erros, simulações e reincidência da base original, e gera também o ciclo até a comprovação |
| `modelo.html` | Layout das três páginas na grade do Power BI (1280 × 720), com as colunas calculadas e as medidas reescritas em JavaScript |
| `montar_html.py` | Roda o gerador e embute os dados no HTML final |

```bash
python montar_html.py   # gera averbacoes.html
```

No Power BI, "Erro mais antigo" conta até `TODAY()`. Na réplica, conta até o dia da última execução, para o número não mudar com o dia em que a página é aberta. As tabelas mostram as primeiras 400 linhas da ordenação escolhida. O `.pbix` original não é publicado.
