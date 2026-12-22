# Eventos Judiciais (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Acompanhamento dos eventos de acordo lançados no sistema jurídico para uma carteira judicial de cooperativas de crédito. O painel mostra em que etapa os processos estão (minuta pedida, enviada, recebida, acordo cancelado, quebra autorizada), há quanto tempo o último evento foi lançado e onde os casos se concentram.

![Eventos Judiciais](print.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/legal-events/)**: HTML com dados 100% fictícios. As segmentações e a régua de datas funcionam como no Power BI. Clicar numa fatia da rosca filtra pelo evento, e clicar numa coluna filtra pela faixa de idade. A tabela ordena pelo cabeçalho.

> Os logos do cliente e do escritório viraram marcas fictícias. Cooperativas, cidades, réus, documentos e números de processo são inventados. Os números CNJ usam o tribunal "8.99", que não existe.

## O que resolve

A equipe precisava saber, sem abrir processo por processo, quais acordos estão parados e em qual etapa. O painel lê direto do banco do sistema jurídico e destaca três coisas:

- **Total de processos** com evento de acordo no período.
- **Processo mais antigo:** o que está há mais dias sem novo lançamento.
- **Maior concentração:** a combinação cooperativa → evento → faixa de idade que mais pesa dentro da própria cooperativa, o ponto de atenção para cobrar a cooperativa ou a equipe.

## Eventos acompanhados

| Código | Descrição |
|---|---|
| A2 | Redigir Minuta de Acordo |
| CD1 | Cooperativa - Minuta acordo enviada equipe cobrança |
| CD3 | Cooperativa - Minuta Acordo Recebida |
| CD2 | Cooperativa - Acordo Cancelado/Suspenso |
| RCA | Autorizada quebra acordo/prosseguimento feito |

## Modelo

Uma tabela só, `Eventos`, em modo Import, com uma consulta SQL nativa na base MySQL do sistema jurídico.

### Consulta (Power Query)

O servidor, o banco e os códigos dos grupos de trabalho viram parâmetros.

```m
let
    Fonte = MySQL.Database(Servidor, BancoJuridico, [ReturnSingleDatabase = true, Query = "
SELECT PRIMEIRO_AUTOR, COOPERATIVA, CPF_CNPJ_AUTOR, NUMERO_INTEGRACAO, ID_PROCESSO, NUMERO_PROCESSO,
       ACAO, PROC_OPERACAO, CIDADE_JUIZO, DATA_HORA_LAN, EVENTO, TEXTO, NOME_GRUPO_TRABALHO,
       REU, CPF_CNPJ_REU, DESCRICAO_EVENTO, DATA_ATUALIZACAO
FROM (
    SELECT
        c.primeiro_autor     AS PRIMEIRO_AUTOR,
        p.nome               AS COOPERATIVA,
        p.cpf_cnpj           AS CPF_CNPJ_AUTOR,
        c.numero_integracao  AS NUMERO_INTEGRACAO,
        c.pj                 AS ID_PROCESSO,
        c.numero_processo    AS NUMERO_PROCESSO,
        c.acao               AS ACAO,
        -- a sub carteira fica num campo de variáveis separado por CHAR(1): pega o valor que começa com 'B'
        SUBSTRING_INDEX(SUBSTRING_INDEX(
            CONCAT('|', TRIM(BOTH '|' FROM REPLACE(REPLACE(REPLACE(REPLACE(c.variavel, CHAR(1), '|'), CHAR(30), ''), CHAR(13), ''), CHAR(10), '')), '|'),
            '|B', -1), '|', 1) AS PROC_OPERACAO,
        tz.cidade            AS CIDADE_JUIZO,
        t.data_hora_lan      AS DATA_HORA_LAN,
        t.evento             AS EVENTO,
        t.texto              AS TEXTO,
        tgt.descricao        AS NOME_GRUPO_TRABALHO,
        p2.nome              AS REU,
        p2.cpf_cnpj          AS CPF_CNPJ_REU,
        te.descricao         AS DESCRICAO_EVENTO,
        CURRENT_TIMESTAMP    AS DATA_ATUALIZACAO,
        ROW_NUMBER() OVER (PARTITION BY c.pj ORDER BY t.data_hora_lan DESC, t.evento ASC) AS RN
    FROM cad_processo c
    LEFT JOIN cad_pessoa p          ON c.primeiro_autor = p.codigo
    LEFT JOIN cad_pessoa p2         ON c.primeiro_reu   = p2.codigo
    LEFT JOIN tab_grupo_trabalho tgt ON c.grupo_trabalho = tgt.codigo
    LEFT JOIN tab_juizo tz          ON tz.sigla = c.juizo
    INNER JOIN tramitacao t         ON c.pj = t.id_processo
    LEFT JOIN tab_evento te         ON t.evento = te.sigla
    WHERE c.grupo_trabalho IN ({GRUPOS_TRABALHO})
      AND c.arquivo = 'N'
      AND c.incidente = 0
      AND t.evento IN ('A2', 'CD1', 'CD2', 'CD3', 'RCA')
      AND t.data_hora_lan >= '2026-01-01 00:00:00'
) x"]),

    // O nome da cooperativa vem como razão social; a coluna padronizada pega o nome curto pelo começo do texto
    #"Cooperativa Padronizada" = Table.AddColumn(Fonte, "COOPERATIVA_PADRONIZADA", each
        let Texto = try Text.Lower(Text.Trim([COOPERATIVA])) otherwise "",
            Lista = {"COOP ALFA VALE", "COOP ALFA", "COOP BETA", "COOP GAMA", "COOP DELTA", "COOP ÉPSILON", "COOP ZETA",
                     "COOP ETA", "COOP TETA", "COOP IOTA", "COOP KAPPA", "COOP LAMBDA", "COOP MI", "COOP NI"},
            Encontrado = List.Select(Lista, each Text.StartsWith(Texto, Text.Lower(_)))
        in if List.IsEmpty(Encontrado) then "NÃO IDENTIFICADO" else List.First(Encontrado)),

    #"Hora Inserida"  = Table.AddColumn(#"Cooperativa Padronizada", "Hora", each Time.From([DATA_HORA_LAN]), type time),
    #"Renomeadas"     = Table.RenameColumns(#"Hora Inserida", {{"DATA_HORA_LAN", "DATA_LANÇAMENTO"}, {"Hora", "HORA_LANÇAMENTO"}}),
    #"Tipo Alterado"  = Table.TransformColumnTypes(#"Renomeadas", {{"DATA_LANÇAMENTO", type date}}),
    #"Sub Carteira"   = Table.TransformColumns(#"Tipo Alterado", {{"PROC_OPERACAO", each if _ = null or Text.Trim(_) = "" then "Indefinido" else _, type text}})
in
    #"Sub Carteira"
```

Na lista de cooperativas, a variante mais longa vem antes da mais curta ("ALFA VALE" antes de "ALFA"). Como a busca usa `Text.StartsWith`, a ordem inversa mandaria as duas para a mesma cooperativa.

### Colunas calculadas

```dax
FAIXA_ATRASO =
VAR _dias = DATEDIFF ( Eventos[DATA_LANÇAMENTO], TODAY (), DAY )
RETURN
SWITCH ( TRUE (),
    _dias <= 30, "0-30 DIAS",
    _dias <= 60, "31-60 DIAS",
    _dias <= 90, "61-90 DIAS",
    "90+ DIAS" )

FAIXA_ATRASO_ORDEM =      -- mesma régua, 1 a 4, para ordenar o eixo
VAR _dias = DATEDIFF ( Eventos[DATA_LANÇAMENTO], TODAY (), DAY )
RETURN SWITCH ( TRUE (), _dias <= 30, 1, _dias <= 60, 2, _dias <= 90, 3, 4 )
```

### Medidas

```dax
Processo Mais Antigo =
VAR _maxDias = MAXX ( Eventos, DATEDIFF ( Eventos[DATA_LANÇAMENTO], TODAY (), DAY ) )
VAR _top1 =
    TOPN ( 1, Eventos,
        DATEDIFF ( Eventos[DATA_LANÇAMENTO], TODAY (), DAY ), DESC,
        Eventos[NUMERO_PROCESSO], ASC )
RETURN
CONCATENATEX ( _top1, "Nº " & Eventos[NUMERO_PROCESSO] & " — " & _maxDias & " dias" )

Ponto de Atencao =
VAR _base = SUMMARIZE ( Eventos, Eventos[COOPERATIVA_PADRONIZADA], Eventos[EVENTO], Eventos[FAIXA_ATRASO] )
VAR _comContagens =
    ADDCOLUMNS ( _base,
        "@Qtd",     CALCULATE ( COUNTROWS ( Eventos ) ),
        "@QtdCoop", CALCULATE ( COUNTROWS ( Eventos ), ALLEXCEPT ( Eventos, Eventos[COOPERATIVA_PADRONIZADA] ) ) )
VAR _comPct   = ADDCOLUMNS ( _comContagens, "@Pct", DIVIDE ( [@Qtd], [@QtdCoop] ) )
VAR _filtrado = FILTER ( _comPct, [@QtdCoop] >= 20 )          -- ignora cooperativas com pouco volume
VAR _top1 =
    TOPN ( 1, _filtrado, [@Pct], DESC,
        Eventos[COOPERATIVA_PADRONIZADA], ASC, Eventos[EVENTO], ASC, Eventos[FAIXA_ATRASO], ASC )
RETURN
CONCATENATEX ( _top1,
    Eventos[COOPERATIVA_PADRONIZADA] & " → " & Eventos[EVENTO] & " → " & Eventos[FAIXA_ATRASO]
        & " (" & FORMAT ( [@Pct], "0%" ) & ")", ", " )
```

Os demais visuais usam agregações implícitas. **Total de processos** é a contagem distinta de `ID_PROCESSO`. A rosca e as colunas contam `ID_PROCESSO`, ou seja, uma linha por lançamento. **Última Atualização** é o mínimo de `DATA_ATUALIZACAO`.

### Pontos conhecidos

- A consulta calcula `RN` (o lançamento mais recente de cada processo) mas não filtra `RN = 1`. Por isso a rosca "Estado atual do processo por evento" conta todos os lançamentos do período, não só o último de cada processo. Com `WHERE RN = 1` no `SELECT` externo, a rosca passaria a mostrar de fato o estado atual.
- Em `Processo Mais Antigo`, o `TOPN` devolve todos os empatados na maior idade, e o `CONCATENATEX` cola um no outro sem separador. É por isso que o cartão aparece cortado com "…". A réplica mantém esse comportamento.

## Réplica HTML

| Arquivo | Função |
|---|---|
| `gerar_dados.py` | Gera 2.248 processos fictícios com cerca de 6.300 lançamentos entre 02/01 e 09/11/2026. Seguem a distribuição da base original: eventos por processo, eventos por mês, cooperativas, cidades, ações e sub carteiras |
| `modelo.html` | Layout do painel na grade do Power BI (1280 × 720), com as medidas reescritas em JavaScript |
| `montar_html.py` | Roda o gerador e embute os dados no HTML final |

```bash
python montar_html.py   # gera eventos-judiciais.html
```

No Power BI, as idades contam até `TODAY()`. Na réplica, contam até a data da última atualização dos dados (09/11/2026), para os números não mudarem conforme o dia em que a página é aberta. A tabela mostra os primeiros 500 lançamentos da ordenação escolhida. O `.pbix` original não é publicado.
