# Qualidade & Performance (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Painel de monitoria de uma equipe de negociadores de cobrança. Mostra contatos e contatos com a pessoa certa (CPC) por voz e digital, erros de registro nos sistemas, eficiência das negociações, assiduidade, acordos fechados e o resultado financeiro: **cash** recuperado contra **produção** negociada.

![Visão Geral](print-1.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/quality-performance/)**: três páginas em HTML com dados 100% fictícios. O negociador e o período funcionam como no Power BI, tanto pelas datas quanto pela régua. Clicar numa barra de negociador ou de mês filtra o resto da página. As tabelas ordenam pelo cabeçalho.

> No original, o vermelho da faixa e das barras é a cor do banco cliente. Na réplica ele virou azul, e os logos viraram marcas fictícias. As cores ficam nas variáveis `--faixa` e `--barra` do CSS.

## O que resolve

A monitoria preenchia todo dia uma planilha com uma aba por mês: produção de cada negociador, apontamentos de erro feitos na escuta, acordos e valores. A gestão via esses números só em fim de mês, aba por aba. O painel junta todos os meses e responde três perguntas:

- **Visão Geral:** como está a qualidade? Conversão de contato em CPC, taxa de erro por sistema, eficiência, nota de monitoria e assiduidade de cada negociador.
- **Resultado Financeiro:** quem recupera mais? Cash, produção, taxa de recuperação (cash ÷ produção) e cash por contato.
- **Evolução Mensal:** como os mesmos números andam mês a mês?

![Resultado Financeiro](print-2.png)
![Evolução Mensal](print-3.png)

## Modelo

```
Visão Geral - Abril26 ─┐
Visão Geral - Maio26  ─┤
        ...            ├─ UNION ─► Tabela_Unificada ──(Data)──► Calendario
Visão Geral - Dezembro26┘
Funil, Assiduidade, Sistemas: tabelas auxiliares que dão as categorias dos gráficos de barra e de rosca
```

### Power Query: uma consulta por mês

Todas as consultas mensais são iguais. Só mudam as duas variáveis do topo, e a planilha fica numa pasta definida pelo parâmetro `PastaMonitoria`.

```m
let
    // >>> Só altere aqui a cada mês <<<
    Mes = "Novembro",
    Ano = "26",

    Fonte = Excel.Workbook(File.Contents(PastaMonitoria & "\Tabela de Resultados diários.xlsx"), null, true),
    Aba   = Fonte{[Item = "Visão Geral - " & Mes & Ano, Kind = "Sheet"]}[Data],

    // A planilha tem 2 linhas de cabeçalho
    Cabecalho1 = Table.PromoteHeaders(Aba, [PromoteAllScalars = true]),
    Cabecalho2 = Table.PromoteHeaders(Cabecalho1, [PromoteAllScalars = true]),

    // A 1ª coluna vem com o nome do mês -> vira "Data" sempre
    ColunaData     = Table.RenameColumns(Cabecalho2, {{Table.ColumnNames(Cabecalho2){0}, "Data"}}),
    DataConvertida = Table.TransformColumns(ColunaData, {
        {"Data", each try Date.From(if _ is text then Text.Trim(_) else _, "pt-BR") otherwise null, type date}}),

    // Remove linhas sem data (totais, linhas em branco)
    SoComData = Table.SelectRows(DataConvertida, each [Data] <> null),

    // Se a coluna vier como Column9, vira Modelar; se o mês não tiver Nota, cria a coluna vazia
    ColunaModelar = Table.RenameColumns(SoComData, {{"Column9", "Modelar"}}, MissingField.Ignore),
    ColunaNota    = if Table.HasColumns(ColunaModelar, "Nota") then ColunaModelar
                    else Table.AddColumn(ColunaModelar, "Nota", each null, type number),

    Tipos = Table.TransformColumnTypes(ColunaNota, {
        {"Negociador", type text}, {"Discador", type text}, {"Sistema Cobrança", type text},
        {"Total ", Int64.Type}, {"CPC", type text}, {"Total _1", Int64.Type}, {"CPC_2", type text},
        {"Modelar", type text}, {"Eficiência", type text}, {"Acordo", type text},
        {"CASH", type number}, {"PRODUÇÃO", type number}, {"Nota", type number}}),

    // Células com texto em coluna numérica viram null em vez de erro
    SemErros = Table.ReplaceErrorValues(Tipos, {{"Total ", null}, {"Total _1", null}, {"CASH", null}, {"PRODUÇÃO", null}, {"Nota", null}}),

    // Falta ou folga anotada na coluna de apontamentos marca o dia como ausente
    StatusDia = Table.AddColumn(SemErros, "Status Dia", each
        if List.Contains({"faltou", "folgou", "falta", "folga"}, Text.Lower(Text.From([Discador]))) then "Ausente" else "Presente", type text),

    SemEspacos = Table.ReplaceValue(StatusDia, " ", "", Replacer.ReplaceText, {"Negociador"})
in
    SemEspacos
```

Na planilha, `Total ` e `CPC` são os contatos e CPC de voz, e `Total _1` e `CPC_2` os de digital. As colunas `Discador` e `Sistema Cobrança` recebem o apontamento de erro da monitoria em cada sistema. Na planilha original elas têm o nome das ferramentas usadas, trocado aqui por nomes genéricos.

### Tabela unificada e calendário (DAX)

```dax
Tabela_Unificada =
UNION (
    SELECTCOLUMNS ( 'Visão Geral - Abril26',
        "Mês",             "04/2026",
        "Data",            'Visão Geral - Abril26'[Data],
        "Negociador",      'Visão Geral - Abril26'[Negociador],
        "Status Dia",      'Visão Geral - Abril26'[Status Dia],
        "Contato Voz",     IFERROR ( INT ( 'Visão Geral - Abril26'[Total ] ), 0 ),
        "Contato Digital", IFERROR ( INT ( 'Visão Geral - Abril26'[Total _1] ), 0 ),
        "CPC Voz",         IFERROR ( INT ( 'Visão Geral - Abril26'[CPC] ), 0 ),
        "CPC Digital",     IFERROR ( INT ( 'Visão Geral - Abril26'[CPC_2] ), 0 ),
        "Discador",        'Visão Geral - Abril26'[Discador],
        "Sistema Cobrança",'Visão Geral - Abril26'[Sistema Cobrança],
        "Modelar",         'Visão Geral - Abril26'[Modelar],
        "Eficiência",      'Visão Geral - Abril26'[Eficiência],
        "Acordo",          'Visão Geral - Abril26'[Acordo],
        "CASH",            IFERROR ( 'Visão Geral - Abril26'[CASH], 0 ),
        "PRODUÇÃO",        IFERROR ( 'Visão Geral - Abril26'[PRODUÇÃO], 0 ),
        "Nota",            CONVERT ( BLANK (), DOUBLE ) ),      -- meses sem monitoria de nota
    SELECTCOLUMNS ( 'Visão Geral - Maio26', "Mês", "05/2026", ... ),
    -- ... um SELECTCOLUMNS por mês; de outubro em diante "Nota" vem da planilha ...
)

Calendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2026, 4, 1 ), DATE ( 2026, 12, 30 ) ),
    "Ano", YEAR ( [Date] ), "Mês Num", MONTH ( [Date] ),
    "Mês Nome", FORMAT ( [Date], "mmm/yyyy" ), "Ano-Mês", FORMAT ( [Date], "yyyy-mm" ) )

Sistemas = DATATABLE ( "Sistema", STRING, "Ordem", INTEGER, { { "Discador", 1 }, { "Sistema Cobrança", 2 } } )
```

`Funil` (Contatos, CPC total) e `Assiduidade` (Dias Úteis, Faltas) são tabelas de duas linhas criadas no Power Query. Servem de eixo para os gráficos de barra, e uma medida `SWITCH` devolve o valor de cada categoria.

`Mês Ordem` é uma coluna calculada com um `SWITCH` de "01/2026" a "12/2028" que dá a ordem cronológica do texto do mês.

### Medidas principais

```dax
Total Contatos Unificado = SUM ( Tabela_Unificada[Contato Voz] ) + SUM ( Tabela_Unificada[Contato Digital] )
Total CPC Unificado      = SUM ( Tabela_Unificada[CPC Voz] ) + SUM ( Tabela_Unificada[CPC Digital] )
TaxaConversaoCPCVoz Unificado     = DIVIDE ( SUM ( Tabela_Unificada[CPC Voz] ), SUM ( Tabela_Unificada[Contato Voz] ), 0 )
TaxaConversaoCPCDigital Unificado = DIVIDE ( SUM ( Tabela_Unificada[CPC Digital] ), SUM ( Tabela_Unificada[Contato Digital] ), 0 )

Erros Discador Unificado =
CALCULATE ( COUNTROWS ( Tabela_Unificada ),
    Tabela_Unificada[Discador] IN { "sem ocorrência", "sem tratativa", "sem alô", "tabulação incorreta", "sem número", "sem nome" } )
Erros Cobrança Unificado =                       -- mesma lista, na outra coluna
CALCULATE ( COUNTROWS ( Tabela_Unificada ),
    Tabela_Unificada[Sistema Cobrança] IN { "sem ocorrência", "sem tratativa", "sem alô", "tabulação incorreta", "sem número", "sem nome" } )
Total Erros Unificado = [Erros Discador Unificado] + [Erros Cobrança Unificado]
Taxa Erros Unificado  = DIVIDE ( [Total Erros Unificado], [Total Contatos Unificado], 0 )

Dias Úteis Unificado  = DISTINCTCOUNT ( Tabela_Unificada[Data] )
Faltas Unificado      = CALCULATE ( COUNTROWS ( Tabela_Unificada ), Tabela_Unificada[Status Dia] = "Ausente" )
Assiduidade Unificado = DIVIDE ( [Dias Úteis Unificado] - [Faltas Unificado], [Dias Úteis Unificado], 0 )

AVista Unificado    = CALCULATE ( COUNTROWS ( Tabela_Unificada ), Tabela_Unificada[Acordo] = "À vista" )
Parcelado Unificado = CALCULATE ( COUNTROWS ( Tabela_Unificada ), Tabela_Unificada[Acordo] = "Parcelado" )
Total Acordos       = CALCULATE ( COUNTROWS ( Tabela_Unificada ), Tabela_Unificada[Acordo] IN { "À vista", "Parcelado" } )

Total CASH          = SUM ( Tabela_Unificada[CASH] )
Total PRODUÇÃO      = SUM ( Tabela_Unificada[PRODUÇÃO] )
Taxa de Recuperação = DIVIDE ( [Total CASH], [Total PRODUÇÃO], 0 )
CASH por Contato    = DIVIDE ( [Total CASH], [Total Contatos Unificado], 0 )
Média Nota          = AVERAGE ( Tabela_Unificada[Nota] )

-- valores dos gráficos com tabela auxiliar
Valor Funil Unificado =
SWITCH ( SELECTEDVALUE ( 'Funil'[Etapa] ),
    "Contatos",  [Total Contatos Unificado],
    "CPC total", [Total CPC Unificado] )
Valor Erros Unificado =
SWITCH ( SELECTEDVALUE ( 'Sistemas'[Sistema] ),
    "Discador",         [Erros Discador Unificado],
    "Sistema Cobrança", [Erros Cobrança Unificado],
    [Erros Discador Unificado] + [Erros Cobrança Unificado] )
Valor Assiduidade Unificada =
SWITCH ( SELECTEDVALUE ( 'Assiduidade'[Status] ),
    "Dias Úteis", [Dias Úteis Unificado],
    "Faltas",     [Faltas Unificado] )
```

O `.pbix` também guarda as medidas da primeira versão, antes da tabela unificada. Eram as mesmas contas feitas sobre uma única aba mensal, e os visuais não as usam mais.

## Réplica HTML

| Arquivo | Função |
|---|---|
| `gerar_dados.py` | Gera a monitoria diária de abr a dez/2026 para 9 negociadores fictícios. Os totais mensais seguem os do painel original: contatos, CPC, acordos, cash, produção, faltas e nota |
| `modelo.html` | Layout das três páginas na grade do Power BI (1280 × 720), com as medidas reescritas em JavaScript |
| `montar_html.py` | Roda o gerador e embute os dados e a fonte Barlow (OFL, pasta `fontes/`) no HTML final |

```bash
python montar_html.py   # gera qualidade-performance.html
```

Os negociadores, as datas e os valores são todos fictícios. O `.pbix` original não é publicado.
