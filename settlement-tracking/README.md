# Controle de Acordos (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Painel de acompanhamento dos acordos fechados numa carteira de **planos econômicos**: volume e valor por mês, desempenho de cada negociador, frentes de trabalho que mais geram acordo e a relação linha a linha, comparados com a meta anual.

![Panorama Geral](print-1.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/settlement-tracking/)**: quatro páginas em HTML com dados 100% fictícios. As segmentações funcionam como no Power BI. Clicar numa coluna filtra os cartões. Na faixa de meses, um clique seleciona o mês e Ctrl+clique soma outros meses. A tabela ordena pelo cabeçalho.

> No original, laranja e azul são as cores do banco cliente. Na réplica, as duas foram trocadas por verde e azul-marinho, e os logos por marcas fictícias. As cores ficam nas variáveis `--destaque`, `--painel` e `--escuro` do CSS.

## O que resolve

O controle de acordos era uma planilha preenchida à mão pela equipe, com grafias diferentes para o mesmo negociador, frentes com erro de digitação e valores em texto. O painel limpa essa planilha no Power Query e mostra para a gestão o andamento da meta anual de acordos, quem está produzindo e quais frentes rendem mais.

## Páginas

| Página | Conteúdo |
|---|---|
| Panorama Geral | Cartões de valor total, acordos por pasta, quantidade e % da meta anual. Colunas com os acordos de cada mês e uma linha de referência na meta mensal (200). Filtros: Negociador, Ano |
| Visão Geral Negociadores | Mesmos cartões e colunas por negociador, com cor em gradiente do menor para o maior. Filtros: Mês, Ano |
| Acordos por Frente | Barras com os acordos de cada frente de trabalho. Filtros: Negociador, Ano e faixa de meses |
| Relação de Acordos | Tabela com nº do acordo, data, frente, valor e negociador. Filtros: Negociador, Ano e faixa de meses |

![Visão Geral Negociadores](print-2.png)
![Acordos por Frente](print-3.png)
![Relação de Acordos](print-4.png)

## Modelo

Duas consultas no Power Query, ambas em modo Import:

- **`Controle - Mensal`**: lê a aba de controle da planilha interna de acordos (`Excel.Workbook`). As colunas chegam sem cabeçalho (`Column1` … `Column8`), porque a planilha tem blocos mensais com o cabeçalho repetido no meio.
- **`ControleMensal - Tratamento`**: parte da consulta anterior e faz toda a limpeza. É a única tabela usada pelos visuais.

### Power Query (tratamento)

```m
let
    Fonte = #"Controle - Mensal",

    // Nº do acordo: só números, com pelo menos 10 dígitos. Linhas de cabeçalho repetido e datas soltas viram null.
    #"ID Texto"  = Table.AddColumn(Fonte, "Acordo_ID_Text", each Text.From([Column1])),
    #"ID Limpo"  = Table.AddColumn(#"ID Texto", "Acordo_ID", each
        let v = Text.From([Acordo_ID_Text]) in
        if v = null or Text.Contains(v, "/") or Text.Select(v, {"0".."9"}) <> v or Text.Length(v) < 10
        then null else v),

    // Encerra pasta (SIM/NÃO), duplicidade e poupador, sem acento e em maiúsculas
    #"Encerra"   = Table.AddColumn(#"ID Limpo", "Encerra_Pasta", each
        let t = RemoverAcentos(Text.Upper(Text.Trim(Text.From([Column2])))) in
        if t = "SIM" then "SIM" else if t = "NAO" then "NÃO" else null),
    #"Duplic"    = Table.AddColumn(#"Encerra", "Duplicidade", each
        let v = Text.Upper(Text.Trim(Text.From([Column3]))) in
        if List.Contains({"DUPLICADO", "NÃO DUPLICADO", "NAO DUPLICADO"}, v) then v else null),

    // Frente: sem acento, corrige erros de digitação recorrentes e descarta o cabeçalho repetido
    #"Frente"    = Table.AddColumn(#"Duplic", "Tratamento_Palavras_Frente", each
        let t = RemoverAcentos(Text.Upper(Text.From([Column5]))),
            c = Text.Replace(Text.Replace(t, "LIBERDA", "LIBERADA"), "PETICONAMENTO", "PETICIONAMENTO")
        in if c = "FRENTE" then null else c),

    // Valor: texto "1.234,56" -> número com 2 casas
    #"Valor"     = Table.AddColumn(#"Frente", "Valores_Tratados", each
        let txt = if [Column6] = null then "0" else Text.Trim(Text.From([Column6]))
        in Number.Round(try Number.FromText(Text.Replace(txt, ".", "")) otherwise 0, 2), type number),

    // Data, mês por extenso e ano
    #"Data"      = Table.AddColumn(#"Valor", "Data", each
        let v = Text.From([Column7]) in try Date.From(if v = "Data" then null else v) otherwise null),
    #"Mês"       = Table.AddColumn(#"Data", "Mês", each
        {"Janeiro","Fevereiro","Março","Abril","Maio","Junho","Julho","Agosto",
         "Setembro","Outubro","Novembro","Dezembro"}{Date.Month([Data]) - 1}),
    #"Ano"       = Table.AddColumn(#"Mês", "Ano", each if [Data] = null then null else Date.Year([Data])),

    // Negociador: sem acento; acordos em dupla ("ANA / JOÃO") viram Negociador1 e Negociador2
    #"Neg"       = Table.AddColumn(#"Ano", "Tratamentos_Negociador", each
        let t = RemoverAcentos(Text.Upper(Text.Trim(Text.From([Column8])))) in if t = "NEGOCIADOR" then null else t),
    #"Neg1"      = Table.AddColumn(#"Neg", "Negociador1", each
        if [Tratamentos_Negociador] = null then null else Text.Trim(Text.BeforeDelimiter([Tratamentos_Negociador], "/"))),
    #"Neg2"      = Table.AddColumn(#"Neg1", "Negociador2", each
        let d = if [Tratamentos_Negociador] = null then null else Text.Trim(Text.AfterDelimiter([Tratamentos_Negociador], "/"))
        in if d = "" then null else d)
in
    #"Neg2"
```

`RemoverAcentos` é um `List.Accumulate` que troca Á/À/Ã/Â, É/Ê, Í, Ó/Ô/Õ, Ú/Ü e Ç pela letra sem acento. No original ela é repetida dentro de cada passo; aqui aparece só uma vez para facilitar a leitura.

### Coluna calculada

Uma versão numérica do valor para quando a coluna chega como texto com "R$":

```dax
Valores_Tratados_Num =
VAR txt         = TRIM ( 'ControleMensal - Tratamento'[Valores_Tratados] )
VAR semR        = SUBSTITUTE ( SUBSTITUTE ( txt, "R$ ", "" ), "R$", "" )
VAR parteInt    = SUBSTITUTE ( PATHITEMREVERSE ( SUBSTITUTE ( semR, ",", "|" ), 2 ), ".", "" )
VAR parteDec    = PATHITEMREVERSE ( SUBSTITUTE ( semR, ",", "|" ), 1 )
RETURN VALUE ( parteInt & "." & parteDec )
```

### Medidas

```dax
TotalAcordos             = SUM ( 'ControleMensal - Tratamento'[Valores_Tratados] )
Qtd_Acordos_Distintos    = DISTINCTCOUNT ( 'ControleMensal - Tratamento'[Acordo_ID] )   -- "Acordos por pastas"
Qtd_Acordos_Total        = COUNTROWS ( 'ControleMensal - Tratamento' )                  -- "Quantidade Acordos"
Acordos_Realizados       = COUNTROWS ( 'ControleMensal - Tratamento' )
Meta_Anual               = 2400
Percentual_Meta_Atingida = DIVIDE ( [Acordos_Realizados], CALCULATE ( [Meta_Anual], REMOVEFILTERS () ) )
```

Cada linha da planilha é um acordo. Uma pasta pode ter mais de um acordo (parcelas ou poupadores diferentes), por isso "Acordos por pastas" conta os números distintos e "Quantidade Acordos" conta as linhas. O % da meta é sempre contra a meta do ano inteiro, então filtrar um mês mostra quanto aquele mês contribuiu para os 2.400.

## Réplica HTML

| Arquivo | Função |
|---|---|
| `gerar_dados.py` | Gera 2025 e 2026 de acordos fictícios (negociadores, frentes, números de acordo e valores inventados), com o volume mensal do gráfico original |
| `modelo.html` | Layout das quatro páginas na grade do Power BI (1280 × 720), com as medidas reescritas em JavaScript |
| `montar_html.py` | Roda o gerador e embute os dados e a fonte Barlow (OFL, pasta `fontes/`) no HTML final |

```bash
python montar_html.py   # gera controle-de-acordos.html
```

O original usa a fonte DIN nos títulos. A réplica usa a Barlow, que tem desenho parecido e licença livre. O `.pbix` original não é publicado.
