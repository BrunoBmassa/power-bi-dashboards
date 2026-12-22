# Agendamentos Pendentes (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Painel operacional para a coordenação negocial acompanhar as pendências de agendamento entre negociadores e redistribuir a carga de trabalho. Criado em junho de 2026.

![Painel com dados fictícios](print.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/pending-schedules/)**: reproduz o painel em HTML com dados 100% fictícios. Segmentações, clique nos gráficos para filtrar os demais visuais e ordenação da tabela funcionam como no Power BI.

## O que resolve

Mostra quem está com pendências em aberto, em que faixa de horário elas se concentram e há quanto tempo estão pendentes. Com isso, a coordenação equilibra a fila entre negociadores e ataca primeiro as pendências mais antigas.

## Tela

| Bloco | Conteúdo |
|---|---|
| Segmentações | De (negociador), Para (negociador), Agendado em, Data da pendência, Situação |
| Cartões | Total de agendamentos, Total de contratos, Negociadores com pendências, Horário de pico, Prazo médio em dias |
| Barras | Pendências por negociador de destino, da maior para a menor |
| Colunas | Pendências por faixa de horário (07h às 20h) |
| Tabela | Detalhe por contrato: de, para, cliente, datas, hora e status do dado |

## Modelo

Tabela única (`Consulta1`), carregada em modo Import por uma consulta SQL ao sistema de cobrança.

### Consulta de origem

```sql
SELECT
    c.nmcont       AS "CONTRATO",
    c.nomecli      AS "NOME",
    a.data_p       AS "DATA PENDENCIA",
    a.hora_p       AS "HORA PENDENCIA",
    u.nomeusu      AS "DE",
    u2.nomeusu     AS "PARA",
    a.data_f       AS "DATA FINALIZADO",
    a.hora_f       AS "HORA FINALIZADO",
    a.stpen        AS "SITUACAO PENDENCIA",
    a.data_at      AS "DATA ATUALIZACAO",
    CASE
        WHEN a.data_f IS NULL THEN 'EM ABERTO'
        WHEN a.data_p > a.data_f THEN 'INCONSISTENTE'
        ELSE 'OK'
    END AS "STATUS DADO"
FROM atend_tb a
LEFT JOIN usu_tb u        ON a.cod_usu = u.cod_usu
LEFT JOIN usu_tb u2       ON a.para    = u2.cod_usu
LEFT JOIN cadastros_tb c  ON a.cod_cli = c.cod_cad
WHERE c.cod_cli = {COD_CARTEIRA}
  AND u.stusu  = 'A'      -- só usuários ativos
  AND a.stpen  = 'P'      -- só pendências
  AND c.stcli <> 'INA';   -- sem cadastros inativos
```

No Power Query, a fonte é `MySQL.Database(Servidor, Banco, [Query = ...])`, com servidor e banco como parâmetros. Uma etapa troca o nome de um usuário de teste pelo do negociador real.

### Colunas calculadas

```dax
Faixa Horaria =
VAR Hora = INT ( Consulta1[HORA PENDENCIA] )
RETURN FORMAT ( Hora, "00" ) & "h às " & FORMAT ( Hora + 1, "00" ) & "h"

Faixa Horaria Ordem = INT ( Consulta1[HORA PENDENCIA] )   -- ordena o eixo do gráfico de colunas
```

### Medidas principais

```dax
Total Agendamentos     = COUNTROWS ( Consulta1 )
Contratos Distintos    = DISTINCTCOUNT ( Consulta1[CONTRATO] )
Negociadores Distintos = DISTINCTCOUNT ( Consulta1[DE] )

Horário de Pico =
VAR TabelaHoras =
    ADDCOLUMNS ( VALUES ( Consulta1[HORA PENDENCIA] ), "Total", CALCULATE ( COUNTROWS ( Consulta1 ) ) )
VAR HoraPico =
    MAXX ( TOPN ( 1, TabelaHoras, [Total], DESC ), Consulta1[HORA PENDENCIA] )
RETURN FORMAT ( HoraPico, "0" ) & "h às " & FORMAT ( HoraPico + 1, "0" ) & "h"

Média Dias Até Agendamento =
AVERAGEX ( Consulta1, DATEDIFF ( Consulta1[DATA ATUALIZACAO], Consulta1[DATA PENDENCIA], DAY ) )
```

O modelo tem também medidas de apoio para acompanhamento da qualidade do dado: `Pendentes em Aberto`, `Finalizados`, `% Conclusao`, `Contratos com Múltiplos Agendamentos`, `Pendencia Mais Antiga` e a contagem por `STATUS DADO` (em aberto, inconsistente, OK).

## Arquivos

| Arquivo | O que é |
|---|---|
| `index.html` | Réplica interativa, autocontida (abre direto no navegador) |
| `modelo.html` | O mesmo HTML sem os dados embutidos |
| `gerar_dados.py`, `montar_html.py` | Geram os dados fictícios e montam o HTML |
| `print.png` | Captura da réplica |

O arquivo `.pbix` original não é publicado, porque contém os dados reais da carteira.
