# Mensuração de Campanhas RCS (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Relatório de performance das campanhas de mensageria RCS de cobrança, do disparo até a resposta do cooperado, segmentado por fase, cooperativa e faixa de atraso.

![Resumo dos Resultados](print-1.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/rcs-messaging/)**: duas páginas em HTML, com dados 100% fictícios. As segmentações e a navegação entre páginas funcionam como no Power BI, e o funil mostra os percentuais ao passar o mouse.

## O que resolve

Mede a eficácia das campanhas RCS: quantas mensagens foram disparadas, enviadas, entregues, lidas e respondidas, e em qual etapa o funil perde força. Com isso, dá para comparar campanhas, cooperativas e faixas de atraso e ajustar a estratégia de disparo.

## Páginas

| Página | Conteúdo |
|---|---|
| Resumo dos Resultados | Funil de cinco etapas (Disparadas → Enviadas → Entregues → Lidas → Respondidas) e três taxas de conversão. Filtros: Fase, Cooperativa, Faixa de atraso, Data |
| Rastreio de Interações | Tabela linha a linha por cooperado: contrato, telefone, cooperativa, faixa, fase, situação, status, tipo de interação, mensagem e hora. Filtros: Situação, Fase, Cooperativa, Data, Faixa de atraso, Tipo de interação, Status |

![Rastreio de Interações](print-2.png)

## Modelo

Tabela única (`Base_Analitico`), em modo Import, a partir de um CSV consolidado com o histórico de disparos exportado da plataforma de mensageria e cruzado com a carteira.

### Power Query

1. Lê o CSV (UTF-8, separador `;`) e promove os cabeçalhos.
2. Remove as colunas vazias que vêm na exportação.
3. Extrai a hora do disparo (`DATA/HORA DISPARO` → `HORA DISPARO`).
4. Padroniza o status. A plataforma exporta o texto com acentuação quebrada (`NÃƒO ENTREGUE`, `INVÃLIDO`), e o passo normaliza todas as variações para um conjunto fechado: ENVIADO, ENTREGUE, LIDO, RESPONDIDO, NÃO ENTREGUE, INVÁLIDO, LISTA NEGRA, SEM SALDO, PROCESSADO.

### Colunas calculadas

```dax
FaseCorrigida =
SWITCH ( TRUE (),
    Base_Analitico[Fase] = "Extra",   "Extrajudicial",
    Base_Analitico[Fase] = "Judi",    "Judicial",
    Base_Analitico[Fase] = "Colchao", "Colchão",
    Base_Analitico[Fase] )

SituacaoCorrigida = IF ( Base_Analitico[Situação] = "Prejuizo", "Prejuízo", Base_Analitico[Situação] )

FaixaAtrasoCorrigida =      -- "0 a 180" -> "0 a 180 dias", e assim por diante
SWITCH ( TRUE (),
    Base_Analitico[Faixa de atraso] = "0 a 180",   "0 a 180 dias",
    Base_Analitico[Faixa de atraso] = "181 a 360", "181 a 360 dias",
    -- ... demais faixas ...
    Base_Analitico[Faixa de atraso] )
```

### Medidas

Cada etapa conta **números de telefone distintos** que chegaram pelo menos até ela. Um número lido também foi entregue e enviado, então os status posteriores entram nas etapas anteriores:

```dax
Total_ENVIADO  = CALCULATE ( DISTINCTCOUNT ( Base_Analitico[NUMERO] ),
                    Base_Analitico[STATUS] IN { "ENVIADO", "ENTREGUE", "LIDO", "RESPONDIDO" } )
Total_ENTREGUE = CALCULATE ( DISTINCTCOUNT ( Base_Analitico[NUMERO] ),
                    Base_Analitico[STATUS] IN { "ENTREGUE", "LIDO", "RESPONDIDO" } )
Total_LIDO     = CALCULATE ( DISTINCTCOUNT ( Base_Analitico[NUMERO] ),
                    Base_Analitico[STATUS] IN { "LIDO", "RESPONDIDO" } )
Total_RESPONDIDO      = CALCULATE ( COUNTROWS ( Base_Analitico ), Base_Analitico[STATUS] = "RESPONDIDO" )
Total_Msg_Respondidas =
    VAR Resultado = CALCULATE ( DISTINCTCOUNT ( Base_Analitico[NUMERO] ), Base_Analitico[STATUS] = "RESPONDIDO" )
    RETURN IF ( ISBLANK ( Resultado ), 0, Resultado )

Taxa_Entrega_Analitico  = DIVIDE ( [Total_ENTREGUE], [Total_ENVIADO], 0 )
Taxa_Leitura_Analitico  = DIVIDE ( [Total_LIDO], [Total_ENTREGUE], 0 )
Taxa_Resposta_Analitico = DIVIDE ( [Total_Msg_Respondidas], [Total_LIDO], 0 )
Taxa_Rejeicao_Analitico = DIVIDE ( [Total_EXCECAO], [Total_Distintos_Numero], 0 )
```

No funil, "Respondidas" conta linhas (`Total_RESPONDIDO`), porque cada resposta do cooperado é uma linha. Já a taxa de resposta usa números distintos (`Total_Msg_Respondidas`), para medir quantas pessoas responderam, e não quantas mensagens elas mandaram.

## Arquivos

| Arquivo | O que é |
|---|---|
| `index.html` | Réplica interativa, autocontida (fonte e dados embutidos) |
| `modelo.html`, `montar_html.py`, `gerar_dados.py` | Fonte da réplica e gerador dos dados fictícios |
| `fontes/` | Barlow (OFL), usada como substituta da DIN do tema |
| `print-1.png`, `print-2.png` | Capturas da réplica |

O `.pbix` original não é publicado, porque contém os dados reais.
