# Defasagem (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Painel de controle de prazos e acionamentos de uma carteira de **negociação de processos em que o banco é réu**. Cada contrato tem um prazo para negociar o acordo, lido do andamento no sistema jurídico. O painel mostra quantos prazos já venceram, há quantos dias estão vencidos (a "defasagem"), quais contratos nunca foram acionados pela equipe e como os acionamentos estão andando.

![Visão Geral](print-1.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/portfolio-lag/)**: duas páginas em HTML com dados 100% fictícios. As segmentações funcionam como no Power BI. Clicar numa fatia, barra ou coluna filtra o resto da página. As tabelas ordenam pelo cabeçalho.

> No original, o amarelo dos destaques acompanha a identidade do banco cliente e o título leva o nome do cliente. Na réplica, o destaque virou âmbar (variável `--destaque` do CSS), o título virou "Banco Exemplo" e os logos viraram marcas fictícias. Clientes, contratos, documentos, usuários e segmentos que citavam produtos do banco são inventados ou genéricos.

## O que resolve

O banco cobra do escritório o cumprimento do prazo de negociação de cada processo, e esse prazo fica escrito em texto livre no andamento do sistema jurídico. Antes do painel, a conferência era manual. O painel junta três fontes:

| Fonte | O que traz |
|---|---|
| Sistema de cobrança (MySQL) | Carteira de contratos (segmento, assunto, código de negociação) e o histórico de acionamentos da equipe |
| Sistema jurídico (MySQL) | O prazo, extraído do texto da tramitação mais recente que traz uma data válida |
| DAX | Junta tudo por contrato e calcula status do prazo, dias de atraso, tempo desde o último acionamento e agrupamento do status |

Com isso ele responde:

- **Visão Geral:** quantos prazos venceram, qual a defasagem média, quantos vencidos nunca tiveram contato e onde eles se concentram por segmento, assunto e negociação.
- **Acionamentos:** quem aciona mais, há quanto tempo cada contrato foi acionado pela última vez, quais tipos de acionamento predominam e o volume mês a mês.

![Acionamentos](print-2.png)

## Modelo

```
Acionamentos_Completos ───────────┐
Acionamentos_Completos_Extendida ─┼──(NMCONT)──► UltimoAcionamento (1 linha por contrato)
BasePrazos ──(NMCONT padronizado)─┘
Tabela Funil: categorias da rosca de prazo
```

Servidores, bancos, o código da carteira, os grupos de trabalho e os logins excluídos viraram parâmetros (`{COD_CARTEIRA}`, `{GRUPOS_TRABALHO}`, `{USUARIOS_INTERNOS}`).

### UltimoAcionamento (sistema de cobrança)

A consulta tem 1 linha por contrato e traz o acionamento mais recente.

```sql
WITH cte_prioridade AS (            -- contrato pode ter várias pastas: prioriza a jurídica, depois a ativa
  SELECT c.cod_cad, c.nmcont, c.cpfcnpj, c.nomecli, c.infoad2, c.infoad3, c.infoad5, c.infoad10, c.cod_cli, c.stcli,
         ROW_NUMBER() OVER (PARTITION BY c.nmcont
                            ORDER BY CASE WHEN c.stcli = 'JUR' THEN 1 WHEN c.stcli = 'ATI' THEN 2 ELSE 3 END) AS rn
  FROM cadastros_tb c
  WHERE c.cod_cli = {COD_CARTEIRA} AND c.nmcont <> '00000000000000' AND c.stcli <> 'INA'
),
rc    AS (SELECT cod_cli, nmcont, MAX(CAST(obs_cob AS CHAR)) AS obs_cob FROM receber_tb GROUP BY cod_cli, nmcont),
neg_1 AS (SELECT cod_cli, nmcont, MAX(char_7) AS PRAZO, MAX(char_6) AS CHAR_6, MAX(char_5) AS CHAR_5, MAX(char_4) AS CHAR_4,
                 MAX(char_3) AS GARANTIA, MAX(char_1) AS FLAG_LOCALIZ, MAX(char_2) AS VISITA_REALIZADA
          FROM neg_comp_tb GROUP BY cod_cli, nmcont),
todos_cadastros AS (SELECT cod_cli, cod_cad, nmcont FROM cte_prioridade),   -- histórico de todas as pastas do contrato
acionamento_ranked AS (
  SELECT tc.nmcont, ht.data_at, ht.hora_at, ht.descr, pes.descr AS pesquisa_descr, ge.ger_descr,
         CASE WHEN st.dst = 'RETORNAR CONTATO (*)' THEN 'AGENDA' ELSE COALESCE(ge.ger_descr, pes.descr) END AS STATUS_ACIONAMENTO,
         u.nomeusu, u.usuario, st.dst,
         ROW_NUMBER() OVER (PARTITION BY tc.nmcont ORDER BY ht.data_at DESC, ht.hora_at DESC) AS rn  -- hora_at numérica, só para ordenar
  FROM todos_cadastros tc
  JOIN hist_tb ht         ON ht.cod_cli = tc.cod_cad
  LEFT JOIN stcob_tb st   ON ht.ocorr = st.st
  LEFT JOIN pesquisa_tb pes ON pes.cod = ht.numproc
  LEFT JOIN usu_tb u      ON ht.cod_usu = u.cod_usu
  LEFT JOIN geral_tb ge   ON ge.ger_table = 'hist_tb' AND ge.ger_codi = tc.cod_cli AND ge.ger_codv = ht.recep AND ge.ger_campo = pes.stc4
  WHERE (u.usuario IS NULL OR UPPER(u.usuario) NOT IN ({USUARIOS_INTERNOS}))      -- tira usuários de sistema e da equipe de dados
),
acionamento_recente AS (SELECT * FROM acionamento_ranked WHERE rn = 1)
SELECT
  c.cod_cad AS COD_CAD, c.nmcont AS NMCONT, c.cpfcnpj AS CPF_CNPJ, c.nomecli AS NOME_CLIENTE,
  CASE WHEN TRIM(c.infoad2)  IS NULL OR TRIM(c.infoad2)  = '' THEN 'SEM INFORMAÇÃO'
       ELSE REPLACE(TRIM(c.infoad2), 'IMOB Contra CobranÃ§a', 'IMOB Contra Cobrança') END          AS SEGMENTO,   -- corrige mojibake
  CASE WHEN TRIM(c.infoad3)  IS NULL OR TRIM(c.infoad3)  = '' THEN 'SEM INFORMAÇÃO'
       ELSE REPLACE(REPLACE(REPLACE(UPPER(TRIM(c.infoad3)), 'NEGÓCIO', 'NEGOCIO'), 'NEG?CIO', 'NEGOCIO'),
                    'EM CLASSIFICAC?O', 'EM CLASSIFICACAO') END                                       AS ASSUNTO,
  c.infoad5 AS DIVISAO_BASE,
  CASE WHEN TRIM(c.infoad10) IS NULL OR TRIM(c.infoad10) = '' THEN 'SEM INFORMAÇÃO' ELSE TRIM(c.infoad10) END AS NEGOCIACAO,
  c.cod_cli AS CODIGO_CARTEIRA, c.stcli AS FLAG_CLIENTE, rc.obs_cob AS OBSERVACAO,
  CASE WHEN TRIM(n.PRAZO) IS NULL OR TRIM(n.PRAZO) = '' THEN 'SEM PRAZO' ELSE TRIM(n.PRAZO) END AS PRAZO,
  n.CHAR_4 AS VALOR_DA_CAUSA, n.CHAR_5 AS AGRESSOR, n.CHAR_6 AS DANOS_MORAIS,
  n.GARANTIA AS DATA_CONTRAPROPOSTA, n.FLAG_LOCALIZ AS ALCADA_BANCO, n.VISITA_REALIZADA AS CONTRAPROPOSTA_AUTOR,
  ar.data_at AS DATA_ACIONAMENTO,
  -- hora_at vem como decimal "H.MM" (9.58 = 9h58): parte inteira = hora, decimal × 100 = minuto
  CASE WHEN ar.hora_at IS NULL THEN NULL
       ELSE CONCAT(LPAD(CAST(FLOOR(ar.hora_at) AS UNSIGNED), 2, '0'), ':',
                   LPAD(CAST(ROUND((ar.hora_at - FLOOR(ar.hora_at)) * 100) AS UNSIGNED), 2, '0')) END AS HORA_ACIONAMENTO,
  ar.descr AS DESCRICAO_ACIONAMENTO, ar.pesquisa_descr AS PESQUISA_ACIONAMENTO, ar.ger_descr AS COMPLEMENTO_ACIONAMENTO,
  ar.STATUS_ACIONAMENTO, ar.nomeusu AS NOME_USUARIO_ACIONAMENTO, ar.usuario AS USUARIO_ACIONAMENTO, ar.dst AS OCORRENCIA_ACIONAMENTO,
  CURRENT_TIMESTAMP AS DATA_ATUALIZACAO
FROM cte_prioridade c
LEFT JOIN rc                  ON rc.cod_cli = c.cod_cli AND rc.nmcont = c.nmcont
LEFT JOIN neg_1 n             ON n.cod_cli  = c.cod_cli AND n.nmcont  = c.nmcont
LEFT JOIN acionamento_recente ar ON ar.nmcont = c.nmcont
WHERE c.rn = 1;
```

`Acionamentos_Completos` usa os mesmos `cte_prioridade` e `todos_cadastros` e os mesmos joins de `hist_tb`, mas sem o `ROW_NUMBER`. Ela traz o histórico inteiro, com a hora já formatada e as mesmas regras de status e de exclusão de usuários.

### BasePrazos (sistema jurídico)

O prazo fica no texto livre do andamento. A consulta extrai a data e valida o formato e a existência.

```sql
WITH tram_candidata AS (
    SELECT t.id_processo, t.id_tramitacao, t.data_hora_lan, t.evento, t.texto,
           CASE
             WHEN t.texto REGEXP 'Prazo fatal [0-9]{2}/[0-9]{2}/[0-9]{4}' THEN SUBSTRING(t.texto, LOCATE('Prazo fatal', t.texto) + 12, 10)
             WHEN t.texto REGEXP 'negociar em [0-9]{2}/[0-9]{2}'           THEN CONCAT(SUBSTRING(t.texto, LOCATE('em ', t.texto) + 3, 5), '/2026')
             WHEN t.texto REGEXP '[0-9]{2}/[0-9]{2}/[0-9]{4}'              THEN SUBSTRING(t.texto, LENGTH(t.texto) - 9, 10)
           END AS data_bruta
    FROM tramitacao t
    WHERE t.evento IN ('ESDA', 'PIL', 'ACS', 'ANL', 'APSR', 'APSP', 'ACSEG', 'ALCD', 'ROTA', 'ACPP', 'ADCAM')
      AND t.data_hora_lan >= '2026-01-01 00:00:00'
      AND t.texto LIKE '%PRAZO%'
),
tram_validada AS (     -- REGEXP garante o formato; STR_TO_DATE garante que a data existe
    SELECT tc.*, CASE WHEN tc.data_bruta REGEXP '^[0-9]{2}/[0-9]{2}/[0-9]{4}$'
                       AND STR_TO_DATE(tc.data_bruta, '%d/%m/%Y') IS NOT NULL THEN tc.data_bruta END AS data_ok
    FROM tram_candidata tc
),
tram_escolhida AS (    -- a tramitação mais recente QUE TEM prazo vence
    SELECT tv.*, ROW_NUMBER() OVER (PARTITION BY tv.id_processo ORDER BY tv.data_hora_lan DESC, tv.id_tramitacao DESC) AS rn
    FROM tram_validada tv
    WHERE tv.data_ok IS NOT NULL
)
SELECT c.primeiro_autor, p.nome, c.numero_integracao, te.data_hora_lan, te.evento, te.texto,
       tgt.descricao AS nome_grupo_trabalho, CURRENT_TIMESTAMP AS data_atualizacao,
       te.data_ok AS data_formatada, STR_TO_DATE(te.data_ok, '%d/%m/%Y') AS data_prazo,
       DATEDIFF(STR_TO_DATE(te.data_ok, '%d/%m/%Y'), CURRENT_DATE) AS dias_restantes
FROM cad_processo c
JOIN tram_escolhida te ON te.id_processo = c.pj AND te.rn = 1
LEFT JOIN cad_pessoa p           ON c.primeiro_autor = p.codigo
LEFT JOIN tab_grupo_trabalho tgt ON c.grupo_trabalho = tgt.codigo
WHERE c.grupo_trabalho IN ({GRUPOS_TRABALHO}) AND c.arquivo = 'N' AND c.incidente = 0;
```

Os códigos de evento são os tipos de negociação do sistema jurídico. São os mesmos que aparecem na coluna `NEGOCIACAO` do sistema de cobrança.

### Colunas calculadas principais

```dax
-- BasePrazos: chave igual à do sistema de cobrança (14 dígitos com zeros à esquerda)
NMCONT (Padronizado)    = RIGHT ( REPT ( "0", 14 ) & TRIM ( 'BasePrazos'[numero_integracao] ), 14 )
Data Prazo (Convertida) = IF ( ISBLANK ( 'BasePrazos'[data_formatada] ), BLANK (), DATEVALUE ( 'BasePrazos'[data_formatada] ) )

-- UltimoAcionamento: prazo do lançamento mais recente do processo
Prazo Mais Recente (BasePrazos) =
VAR TabelaRelacionada   = RELATEDTABLE ( 'BasePrazos' )
VAR DataHoraMaisRecente = MAXX ( TabelaRelacionada, 'BasePrazos'[data_hora_lan] )
RETURN CALCULATE ( MAX ( 'BasePrazos'[Data Prazo (Convertida)] ), 'BasePrazos'[data_hora_lan] = DataHoraMaisRecente )

Data Prazo (Parseada)          = 'UltimoAcionamento'[Prazo Mais Recente (BasePrazos)]
Dias Atraso (Prazo) - Numerico = IF ( ISBLANK ( [Data Prazo (Parseada)] ), BLANK (), DATEDIFF ( [Data Prazo (Parseada)], TODAY (), DAY ) )

Status Prazo =
VAR d = 'UltimoAcionamento'[Dias Atraso (Prazo) - Numerico]
RETURN SWITCH ( TRUE (), ISBLANK ( d ), "Indefinido", d > 0, "Vencido", d < 0, "A vencer", "Vence hoje" )

Tempo Desde Último Acionamento =
VAR Dias = DATEDIFF ( 'UltimoAcionamento'[DATA_ACIONAMENTO], TODAY (), DAY )
RETURN SWITCH ( TRUE (),
    ISBLANK ( 'UltimoAcionamento'[DATA_ACIONAMENTO] ), "Nunca acionado",
    Dias <= 7, "Até 7 dias", Dias <= 30, "8-30 dias", Dias <= 90, "31-90 dias", "Mais de 90 dias" )

Status Acionamento Agrupado =
SWITCH ( TRUE (),
    ISBLANK ( [DATA_ACIONAMENTO] ), "Nunca acionado",
    [STATUS_ACIONAMENTO] IN { "AGUARDANDO RETORNO DA MINUTA ASSINADA", "ENCAMINHADO PARA ELABORAÇÃO DA MINUTA",
                              "TERMO DE ACORDO ENCAMINHADO AO ADVOGADO", "TERMO DE ACORDO RECIBIDO ASSINADO" }, "Acordo",
    [STATUS_ACIONAMENTO] IN { "PROPOSTA ENVIADA", "CONTRAPROPOSTA AUTOR", "CONTRAPROPOSTA CADASTRADA NO PJUR" }, "Proposta",
    [STATUS_ACIONAMENTO] IN { "SEM INTERESSE", "ACORDO NEGADO (SEM CONTRA, PREFERE AGUARDAR DECISÃO)", "MAJORAÇÃO REPROVADA" }, "CPC",
    [STATUS_ACIONAMENTO] = "TENTATIVA INEXITOSA", "Tentativa",
    [STATUS_ACIONAMENTO] = "Aguardando retorno da parte adversa", "Em negociação",
    [STATUS_ACIONAMENTO] = "AGENDA", "Agenda (retorno)",
    [STATUS_ACIONAMENTO] IN { "ADVOGADO", "AUTOR", "TERCEIROS" }, "Tabulação Incompleta",
    [STATUS_ACIONAMENTO] IN { "DECISÃO DESFAVORÁVEL", "DECISÃO FAVORÁVEL", "DEMAIS SITUAÇÕES", "ORIENTAÇÃO BANCO" }, "Inapto",
    [STATUS_ACIONAMENTO] = "REPORTE PA", "Reporte PA",
    ISBLANK ( [STATUS_ACIONAMENTO] ), "Tabulação Incompleta",
    "Outros" )
```

No original, o agrupamento usa uma cadeia de `||`; aqui foi escrito com `IN`, que dá o mesmo resultado. Em `Acionamentos_Completos` existe a mesma coluna, em caixa alta e sem o "Nunca acionado".

`Acionamentos_Completos_Extendida` é uma `UNION` do histórico com uma linha "NUNCA ACIONADO" para cada contrato sem acionamento. É o que permite a tabela da página Acionamentos listar também quem nunca foi contatado.

### Medidas

```dax
Total Contratos                = COUNTROWS ( 'UltimoAcionamento' )
Defasagem Média Prazo (dias)   = AVERAGE ( 'UltimoAcionamento'[Dias Atraso (Prazo) - Numerico] )
Contratos com Prazo Vencido    = CALCULATE ( COUNTROWS ( 'UltimoAcionamento' ), 'UltimoAcionamento'[Status Prazo] = "Vencido" )
Contratos com Prazo Indefinido = CALCULATE ( COUNTROWS ( 'UltimoAcionamento' ), 'UltimoAcionamento'[Status Prazo] = "Indefinido" )
Contratos Vencendo Hoje        = CALCULATE ( COUNTROWS ( 'UltimoAcionamento' ), 'UltimoAcionamento'[Status Prazo] = "Vence hoje" )
Maior Atraso (dias)            = CALCULATE ( MAX ( 'UltimoAcionamento'[Dias Atraso (Prazo) - Numerico] ), 'UltimoAcionamento'[Status Prazo] = "Vencido" )
Vencidos Sem Contato           = CALCULATE ( COUNTROWS ( 'UltimoAcionamento' ),
                                     'UltimoAcionamento'[Status Prazo] = "Vencido",
                                     'UltimoAcionamento'[Status Acionamento Agrupado] = "Nunca acionado" )
Vencidos Sem Contato (Rótulo)  = FORMAT ( COALESCE ( [Vencidos Sem Contato], 0 ), "0" ) & " / "
                                 & FORMAT ( COALESCE ( [Contratos com Prazo Vencido], 0 ), "0" ) & " vencidos"

Em Andamento (Valor)           = CALCULATE ( COUNTROWS ( 'UltimoAcionamento' ),
                                     'UltimoAcionamento'[Status Acionamento Agrupado] IN { "Alô", "Tentativa", "Agenda (retorno)", "Em negociação", "Outros" } )
Contato Produtivo (Valor)      = CALCULATE ( COUNTROWS ( 'UltimoAcionamento' ), 'UltimoAcionamento'[Status Acionamento Agrupado] IN { "CPC", "Proposta", "Acordo" } )
Em Negociação Avançada (Valor) = CALCULATE ( COUNTROWS ( 'UltimoAcionamento' ), 'UltimoAcionamento'[Status Acionamento Agrupado] IN { "Proposta", "Acordo" } )
Sem Retorno 30+ dias (Valor)   = CALCULATE ( COUNTROWS ( 'UltimoAcionamento' ),
                                     'UltimoAcionamento'[Status Acionamento Agrupado] <> "Nunca acionado",
                                     DATEDIFF ( 'UltimoAcionamento'[DATA_ACIONAMENTO], TODAY (), DAY ) > 30 )

Valor Funil  = SWITCH ( SELECTEDVALUE ( 'Tabela Funil'[Etapa] ),
                   "A Vencer", [Contratos com Prazo a Vencer], "Indefinido", [Contratos com Prazo Indefinido],
                   "Vencido", [Contratos com Prazo Vencido], "Vencendo Hoje", [Contratos Vencendo Hoje] )
Rótulo Funil = FORMAT ( DIVIDE ( [Valor Funil], [Total Contratos] ), "0%" )

Total Acionamentos = COUNTROWS ( 'Acionamentos_Completos' )
Top 1 Acionador =
VAR TabelaRank =
    ADDCOLUMNS ( FILTER ( VALUES ( 'Acionamentos_Completos'[NOME_USUARIO_ACIONAMENTO] ),
                          NOT ISBLANK ( 'Acionamentos_Completos'[NOME_USUARIO_ACIONAMENTO] ) ),
                 "@Total", CALCULATE ( [Total Acionamentos] ) )
VAR TabelaComRank = ADDCOLUMNS ( TabelaRank, "@Rank", RANKX ( TabelaRank, [@Total], , DESC, DENSE ) )
VAR LinhaTop = FILTER ( TabelaComRank, [@Rank] = 1 )
RETURN IF ( NOT ISBLANK ( MAXX ( LinhaTop, [NOME_USUARIO_ACIONAMENTO] ) ),
           "🥇 " & MAXX ( LinhaTop, [NOME_USUARIO_ACIONAMENTO] ) & " — " & FORMAT ( MAXX ( LinhaTop, [@Total] ), "#,##0" ) )
-- Top 2 e Top 3: iguais, com [@Rank] = 2 / 3 e 🥈 / 🥉
```

### Pontos conhecidos

- `Em Andamento (Valor)` lista "Alô", mas nenhuma regra do agrupamento gera esse status, então ele nunca conta.
- As relações saem das três tabelas de acionamento e de prazo para `UltimoAcionamento`, com filtro em direção única. Por isso as segmentações de **Mês/Ano Acionamento** e **Usuário Acionamento** filtram os gráficos de acionamento, mas não mexem nos cartões por contrato nem na tabela da página. A réplica reproduz esse comportamento.

## Réplica HTML

| Arquivo | Função |
|---|---|
| `gerar_dados.py` | Gera 362 contratos fictícios com prazos e cerca de 3.200 acionamentos entre janeiro e 11/11/2026. Seguem a distribuição da base original: segmentos, assuntos, status, ocorrências e volume mensal |
| `modelo.html` | Layout das duas páginas na grade do Power BI (1280 × 720), com as colunas calculadas e as medidas reescritas em JavaScript |
| `montar_html.py` | Roda o gerador e embute os dados no HTML final |

```bash
python montar_html.py   # gera defasagem.html
```

No Power BI, os dias contam até `TODAY()`. Na réplica, contam até a data da última atualização (11/11/2026), para os números não mudarem com o dia em que a página é aberta. As tabelas mostram as primeiras 400 linhas da ordenação escolhida. O `.pbix` original não é publicado.
