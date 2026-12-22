# Recuperação Efetiva (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Acompanhamento mensal da recuperação de uma carteira de crédito em cobrança judicial: quanto foi recuperado, quantos acordos fecharam e quanto isso representa da meta do mês, por regional, faixa de atraso e carteira.

![Recuperação Efetiva](print.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/debt-recovery/)**: HTML com dados 100% fictícios. As segmentações funcionam como no Power BI. Clicar numa barra filtra pela regional, clicar num ponto do gráfico mensal filtra pelo mês, e um clique no cabeçalho da tabela muda a ordenação.

> No original, a cor de destaque é a do banco cliente. Na réplica ela foi trocada por um azul neutro, e os logos por marcas fictícias. A cor fica na variável `--cor` do CSS.

## O que resolve

O banco cobra o escritório pela **meta de recuperação** de cada mês. Antes do painel, o atingimento era conferido planilha a planilha, uma por mês. O painel junta os 12 meses, mostra o atingimento acumulado e aponta quais regionais e faixas de atraso puxam o resultado.

## Visuais

| Visual | Conteúdo |
|---|---|
| Segmentações | Carteira, Mês, Faixa, Regional |
| Cartões | Nº Acordos, Total Recuperado, Meta, Atingimento |
| Recuperação por Regional | Barras com a soma recuperada por regional, em R$ milhões |
| Nº acordos por Regional | Barras com a quantidade de contratos com recuperação |
| Recuperação Mensal | Área com a recuperação de cada um dos 12 meses |
| Tabela | Contratos com recuperação: mês, carteira, cliente, contrato, nº da carteira, agência, valor recuperado, regional, estoque e faixa |

## Modelo

### Fontes

O banco envia todo mês uma planilha de estoque e meta (`META_ESTOQUE_AAAAMM.xlsx`, aba `ESTOQUE`), com um contrato por linha. Cada mês vira uma tabela no Power Query (`AGOSTO2025` … `JULHO2026`), lida de uma pasta da rede:

```m
let
    Fonte = Excel.Workbook(File.Contents(PastaBase & "\202509\META_ESTOQUE_202509.xlsx"), null, true),
    ESTOQUE_Sheet = Fonte{[Item = "ESTOQUE", Kind = "Sheet"]}[Data],
    #"Cabeçalhos Promovidos" = Table.PromoteHeaders(ESTOQUE_Sheet, [PromoteAllScalars = true]),
    #"Tipo Alterado" = Table.TransformColumnTypes(#"Cabeçalhos Promovidos", {
        {"PROCADV_AGENCIA", Int64.Type}, {"PROCADV_CART", type any}, {"PROCADV_CONTRATO", Int64.Type},
        {"PROCADV_NOME_CLIENTE", type text}, {"ESTOQUE", type number}, {"META", type number},
        {"CLASSIFICACAO_GRUPO", type text}, {"FAIXA_ATRASO", type text}, {"GER_REG_NEW", type text}
        -- ... demais colunas da planilha ...
    })
in
    #"Tipo Alterado"
```

`PastaBase` é um parâmetro com o caminho da pasta de cada mês.

### Tabela unificada

Uma tabela calculada empilha os 12 meses com os mesmos nomes de coluna e grava o mês como texto:

```dax
Tabela_Unificada =
UNION (
    SELECTCOLUMNS ( AGOSTO2025,
        "Regional",    AGOSTO2025[REGIONAL CONSOLIDADA],
        "Recuperação", AGOSTO2025[Vlr Recuperado (Vlr que Conta para Meta)],
        "Meta",        AGOSTO2025[META],
        "Mês",         "08/2025",
        "Cliente",     AGOSTO2025[PROCADV_NOME_CLIENTE],
        "Carteira",    AGOSTO2025[CLASSIFICACAO_GRUPO],
        "Estoque",     AGOSTO2025[ESTOQUE],
        "Agência",     AGOSTO2025[PROCADV_AGENCIA],
        "Contrato",    AGOSTO2025[PROCADV_CONTRATO],
        "Nº Carteira", AGOSTO2025[PROCADV_CART],
        "Faixa",       AGOSTO2025[FAIXA_ATRASO],
        "ID",          AGOSTO2025[EST_ID] ),
    SELECTCOLUMNS ( SETEMBRO2025, ... "Mês", "09/2025", ... ),
    -- ... um SELECTCOLUMNS por mês, até JULHO2026 ...
)
```

### Colunas calculadas

```dax
-- O nome da regional muda de grafia entre as planilhas; a coluna unifica as variações.
Regional_Padronizada =
VAR Texto = UPPER ( Tabela_Unificada[Regional] )
RETURN
SWITCH ( TRUE (),
    CONTAINSSTRING ( Texto, "CIDADE A" ),       "REGIONAL CIDADE A",
    CONTAINSSTRING ( Texto, "CIDADE B NORTE" ), "REGIONAL CIDADE B NORTE",
    CONTAINSSTRING ( Texto, "CIDADE B SUL" ),   "REGIONAL CIDADE B SUL",
    CONTAINSSTRING ( Texto, "CIDADE B" ),       "REGIONAL CIDADE B NORTE",   -- sem sufixo cai na Norte
    -- ... uma linha por regional ...
    Tabela_Unificada[Regional] )

-- Agrupa os códigos de faixa do banco em cinco faixas de leitura.
Faixa de Atraso =
SWITCH ( TRUE (),
    Tabela_Unificada[Faixa] IN { "01.0001-0060", "02.0061-0360", "03.0181-0360", "02.0081-0180" }, "Até 1 ano",
    Tabela_Unificada[Faixa] IN { "03.0361-0720" },                                     "01 a 03 anos",
    Tabela_Unificada[Faixa] IN { "04.0361-1080", "04.0721-1080" },                     "03 a 05 anos",
    Tabela_Unificada[Faixa] IN { "05.03 a 05 ANOS", "06.05 a 10 ANOS", "07. > 10 ANOS" }, "Acima de 05 anos",
    "Sem Faixa Designada" )
```

### Medidas

```dax
Qtd Recuperação Medida = CALCULATE ( COUNTROWS ( Tabela_Unificada ), Tabela_Unificada[Recuperação] >= 1 )
Total Recuperado       = SUM ( Tabela_Unificada[Recuperação] )
Total Meta             = SUM ( Tabela_Unificada[Meta] )
Atingimento            = DIVIDE ( [Total Recuperado], [Total Meta], 0 )
```

Um acordo é um contrato com pelo menos R$ 1 recuperado no mês. A meta vem por contrato na planilha do banco, então a soma respeita qualquer filtro.

## Réplica HTML

| Arquivo | Função |
|---|---|
| `gerar_dados.py` | Gera 12 meses de estoque fictício (1.680 contratos, cerca de 280 acordos) com clientes, regionais e contratos inventados |
| `modelo.html` | Layout do painel na mesma grade do Power BI (1280 × 720), com as medidas reescritas em JavaScript |
| `montar_html.py` | Roda o gerador e embute os dados no HTML final |

```bash
python montar_html.py   # gera recuperacao-efetiva.html
```

Os nomes de clientes, regionais, contratos e valores são todos fictícios. O `.pbix` original não é publicado.
