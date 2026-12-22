# Gestão da Equipe (Power BI)

[← Voltar à vitrine](https://brunobmassa.github.io/power-bi-dashboards/) · [Repositório](../)

Painel de gestão de um núcleo de contencioso passivo com duas carteiras. Ele junta, num só lugar, o que a coordenação precisa acompanhar no dia a dia:

- onde estão as pastas e em que fase;
- quais prazos vencem e com quem;
- quem está empurrando prazo;
- quem está presente e produzindo;
- como andam as audiências;
- quanto cada pessoa produziu no mês e quem está sobrecarregado;
- como redistribuir a carga.

É a versão mais completa de uma família de painéis "Gestão da Equipe" feita para várias carteiras. Todos leem do banco do sistema jurídico.

![Visão geral](print-01.png)

**[Abrir a réplica interativa](https://brunobmassa.github.io/power-bi-dashboards/team-management/)**: as 11 páginas em HTML com dados 100% fictícios. As segmentações, os períodos e a busca por PJ funcionam como no Power BI. Passar o mouse mostra os detalhes. Na página Detalhes por hora, clicar numa hora filtra a lista. A sugestão de redistribuição é recalculada a cada filtro.

> Pessoas (27 nomes inventados), carteiras ("Alfa" e "Beta"), times, agendas, tarefas e números são fictícios. O logo do escritório virou texto genérico e o núcleo virou "Núcleo 5". A paleta é a do escritório, não a de cliente, e foi mantida.

## Páginas

| # | Página | O que mostra |
|---|---|---|
| 1 | Visão geral | Pastas ativas, arquivadas, paradas há mais de 60 dias e recebidas no mês. Entradas e saídas de 12 meses, pastas por fase da jornada (com mediana de dias e paradas) e entregas da equipe por tipo nos últimos 7 meses |
| 2 | Mapeamento da carteira | Mapa em grade por UF, maiores praças e pastas por tipo de ação |
| 3 | Mapeamento de prazos | As 11 mil tarefas em aberto por tipo, separadas em prazo vencido, verificação vencida, a vencer e sem data |
| 4 | Empurros | Adiamentos e reagendamentos de prazo: margem que sobrou até o fatal por pessoa, hora do clique, reagendamentos sem autorização e prazos reincidentes |
| 5 | Prazos e produção | Carga de cada pessoa: vencidos, fatais de hoje e faixa de carga (Atenção, Disponível, Ideal, Sobrecarga). Inclui a fila sem dono |
| 6 | Presença e produção | Janela do dia por pessoa (primeiro login ao último logout), alertas de presença e produção da equipe por hora |
| 7 | Detalhes por hora | Matriz de ações por hora (concluiu, reagendou, adiou…) e a lista do que foi feito em cada hora, com busca por PJ |
| 8 | Audiências | Taxa de realização (ATA lançada), audiências por mês, por tipo e por responsável, e as que passaram sem confirmação |
| 9 | Produção mensal | Cumpridos, não cumprimentos, reagendados e encerramentos. Calendário dia a dia e tabela por pessoa |
| 10 | Desempenho | Ranking com pódio: índice = 60% produtividade (pontos ÷ meta) + 40% pontualidade, com faixas de carga e regra de empate técnico |
| 11 | Sugestão de redistribuição | Simula a passagem de prazos de quem está acima da média para quem está abaixo, dentro da mesma carteira e com tolerância de 4 pontos |

![Mapeamento da carteira](print-02.png)
![Mapeamento de prazos](print-03.png)
![Empurros](print-04.png)
![Prazos e produção](print-05.png)
![Presença e produção](print-06.png)
![Detalhes por hora](print-07.png)
![Audiências](print-08.png)
![Produção mensal](print-09.png)
![Desempenho](print-10.png)
![Sugestão de redistribuição](print-11.png)

## Modelo

São 15 consultas SQL nativas no MySQL do sistema jurídico e 16 tabelas calculadas em DAX. As consultas filtram a carteira pelos códigos de contrato e de grupo de trabalho, e as pessoas pelos códigos de cadastro. Esses códigos ficam em parâmetros e não são publicados.

| Tabela | Grão | Para que serve |
|---|---|---|
| `fProcessos` | pasta | Cadastro, status (ativo/arquivado), fase, ação, juízo, UF, último andamento, acompanhamento |
| `fCiclos` | ciclo da pasta | Entradas (recebimento e reaberturas) e saídas (arquivamento) por mês |
| `fJornada` | pasta | Etapa da jornada processual (recebimento → defesa → instrução → sentença → recurso → cumprimento) |
| `fAgendamentos` | tarefa em aberto | Prazo fatal, faixa de prazo, tipo (prazo ou verificação), dono, pontos, bloqueio |
| `fEmpurro` | ação sobre tarefa | Adiou, reagendou e reagendou fatal, com a data anterior e a nova, a folga até o fatal e se o reagendamento estava fora da alçada |
| `fAtos` | ato no sistema | Tudo o que cada pessoa fez (concluiu, editou, criou…), com hora, para produção e detalhes |
| `fSessoes` | sessão de login | Início e fim de cada sessão (o sistema derruba a sessão após 10 min parado) |
| `fPresencaHora` | pessoa × dia × hora | Minutos com sessão aberta em cada hora |
| `fProducaoMes` | tarefa do mês | Situação (cumprido, não cumprimento, reagendado, a vencer), pontualidade e pontos |
| `fTarefasHistorico` | tarefa fechada | Pontos baixados no dia |
| `fAudiencias` | audiência | Tipo, data, data da ATA e status (designada, realizada, sem confirmação) |
| `fCargaDia` | pessoa × dia | Entrada, produção, vencidos e faixa do dia |
| `fEncerramentos`, `fDesfechos`, `fPrazosCarteira` | — | Encerramentos do mês, resultados de sentença e páginas de detalhe para exportar |
| `dResponsavel`, `dPessoa`, `dPessoaSubgrupo` | pessoa | Apelido, time, carteira, data de início (para a meta reduzida no 1º mês) |
| `dPesoEvento` | tipo de tarefa | Sigla, demanda, grupo, minutos e pontos (1 ponto = 15 minutos) |
| `dFaixaCapacidade`, `dPeriodoRanking`, `dCalendario`, `dFeriados`, `dHora` | — | Faixas de carga, períodos do ranking, dias úteis e horas |

### Medidas principais

```dax
Pastas ativas      = CALCULATE ( COUNTROWS ( fProcessos ), fProcessos[status_pasta] = "Ativo" )
Pastas arquivadas  = CALCULATE ( COUNTROWS ( fProcessos ), fProcessos[status_pasta] = "Arquivado" )
Parados +60 dias   =
CALCULATE ( COUNTROWS ( fProcessos ),
    fProcessos[status_pasta] = "Ativo", fProcessos[sem_agendamento_aberto] = 1,
    fProcessos[sem_agt_ativo] = 1, fProcessos[tem_observacao_fixada] = 0,
    FILTER ( fProcessos, DATEDIFF ( fProcessos[ultimo_andamento], TODAY (), DAY ) > 60 ) )
Entradas           = CALCULATE ( COUNTROWS ( fCiclos ), REMOVEFILTERS ( dCalendario ),
                         TREATAS ( VALUES ( dCalendario[Date] ), fCiclos[data_entrada] ) )   -- 1º recebimento + reaberturas
Saidas             = CALCULATE ( COUNTROWS ( fCiclos ), REMOVEFILTERS ( dCalendario ),
                         TREATAS ( VALUES ( dCalendario[Date] ), fCiclos[data_saida] ) )     -- arquivamento que fecha cada ciclo

Prazos atrasados   = CALCULATE ( COUNTROWS ( fAgendamentos ), fAgendamentos[Faixa de prazo] = "1. Vencido" )
Prazos fatais hoje = CALCULATE ( COUNTROWS ( fAgendamentos ), fAgendamentos[Faixa de prazo] = "2. Vence hoje" )
Pontos hoje        = CALCULATE ( SUM ( fAgendamentos[pontos] ), fAgendamentos[Faixa de prazo] IN { "1. Vencido", "2. Vence hoje" } )

Empurroes          = CALCULATE ( COUNTROWS ( fEmpurro ),
                         fEmpurro[acao] IN { "Adiou", "Reagendou", "Reagendou FATAL" }, fEmpurro[parametrizado] = 1 )
Reagendamentos fora da regra = CALCULATE ( COUNTROWS ( fEmpurro ), fEmpurro[reagendamento_irregular] = 1 ) + 0
Prazos reincidentes =
VAR T = ADDCOLUMNS (
            CALCULATETABLE ( VALUES ( fEmpurro[id_workflow_instancia] ),
                fEmpurro[acao] IN { "Adiou", "Reagendou", "Reagendou FATAL" }, fEmpurro[parametrizado] = 1 ),
            "@n", CALCULATE ( [Empurroes], ALL ( dCalendario ), ALL ( dPessoa ) ) )
RETURN COUNTROWS ( FILTER ( T, [@n] >= 4 ) )

Horas de janela    = SUMX ( SUMMARIZE ( fSessoes, fSessoes[id_pessoa], fSessoes[data] ),
                         DIVIDE ( DATEDIFF ( CALCULATE ( MIN ( fSessoes[inicio] ) ), CALCULATE ( MAX ( fSessoes[fim] ) ), MINUTE ), 60 ) )
% da hora com sessao = DIVIDE ( SUM ( fPresencaHora[minutos] ) + 0, 60 * CALCULATE ( [Dias com sessao], ALL ( dHora ) ) )
Producao da equipe = CALCULATE ( COUNTROWS ( fAtos ), fAtos[flag_producao] = 1 )

Audiencias realizadas      = CALCULATE ( COUNTROWS ( fAudiencias ), fAudiencias[status_audiencia] = "2. Realizada (com ata)" ) + 0
Audiencias sem confirmacao = CALCULATE ( COUNTROWS ( fAudiencias ), fAudiencias[status_audiencia] = "3. Sem confirmacao" )
Taxa de realizacao %       = DIVIDE ( [Audiencias realizadas], [Audiencias realizadas] + [Audiencias sem confirmacao] )

Cumpridos mes      = CALCULATE ( COUNTROWS ( fProducaoMes ), fProducaoMes[situacao] = "1. Cumprido" ) + 0
Concluidos         = CALCULATE ( DISTINCTCOUNT ( fProducaoMes[id_workflow] ),
                         fProducaoMes[situacao] = "1. Cumprido", fProducaoMes[passo_automatico] = 0 ) + 0
                     -- passo fechado pelo workflow em menos de 60 s não conta (a baixa conta para quem clicou)
```

### Ranking (página Desempenho)

```dax
Rk meta          = [Media justa dia] * [Rk dias meta]          -- 20 pontos × dias úteis; 50% nos primeiros 30 dias de quem entrou
Rk produtividade = VAR m = [Rk meta] RETURN IF ( m > 0, MIN ( 1, DIVIDE ( [Rk pontos], m ) ) )
Rk pontualidade  =                                              -- atraso justificado conta como no prazo
VAR ok = CALCULATE ( [Concluidos], <período>, fProducaoMes[pontos] > 0, fProducaoMes[classe_pontualidade] = "No prazo" )
VAR j  = CALCULATE ( [Concluidos], <período>, fProducaoMes[pontos] > 0, fProducaoMes[classe_pontualidade] = "Atraso justificado" )
VAR a  = CALCULATE ( [Concluidos], <período>, fProducaoMes[pontos] > 0, fProducaoMes[classe_pontualidade] = "Atraso da advogada" )
RETURN DIVIDE ( ok + j, ok + j + a )
Rk indice        = VAR pr = [Rk produtividade] VAR pt = [Rk pontualidade]
                   RETURN IF ( ISBLANK ( pr ), BLANK (), IF ( ISBLANK ( pt ), 100 * pr, 60 * pr + 40 * pt ) )
Rk no ranking    = IF ( <tipo do período> = "mês", [Rk dias elegiveis] >= 10, [Rk dias elegiveis] > 0 )
```

Faixas por pontos por dia útil (`dFaixaCapacidade`): até 11 é **Atenção**, de 12 a 16 **Disponível**, de 17 a 22 **Ideal** e acima de 22 **Sobrecarga**. A capacidade é de 28 pontos/dia, e a média justa de 20 fica em cerca de 70% dela. O resto é o respiro para leitura, lançamentos e urgências. Há empate técnico quando a diferença é de até 5% do índice. No empate, vence o menor % de atraso, depois quem tem mais pontos.

### Visuais em HTML gerados por DAX

Quase todos os quadros (cartões, mapa em grade, matrizes, calendário, pódio, redistribuição) são do visual **HTML Content**. Cada um é alimentado por uma medida DAX que monta o HTML com os números já calculados: `Cartoes visao geral HTML`, `Fluxo e fases HTML`, `Mapa UF HTML`, `Mapeamento prazos HTML`, `Margem HTML`, `Hora HTML`, `Cartao carga HTML`, `Presenca grade HTML`, `Matriz acoes HTML`, `Audiencias topo HTML`, `Matriz producao HTML`, `Ranking HTML`, `Redistribuicao HTML` e outras. Juntas, elas passam de 400 mil caracteres de DAX e por isso não estão reproduzidas aqui. A réplica refaz a mesma lógica em JavaScript.

## Réplica HTML

| Arquivo | Função |
|---|---|
| `gerar_dados.py` | Gera os dados fictícios com proporções parecidas com as do painel em dezembro/2026: pastas agregadas por carteira, natureza, acompanhamento, UF, ação e fase; cerca de 11,5 mil tarefas em aberto; 5,5 mil empurros; uma semana de atos e sessões; produção diária de novembro e dezembro; audiências por mês |
| `modelo.html` | As 11 páginas na grade do Power BI (1920 × 1080), com as medidas e as regras de ranking, faixa e redistribuição em JavaScript |
| `montar_html.py` | Roda o gerador e embute os dados no HTML final |

```bash
python montar_html.py   # gera gestao-da-equipe.html
```

Diferenças da réplica:
- **"Hoje":** é 21/12/2026, a data da atualização, para os números não mudarem com o dia em que a página é aberta.
- **Presença e Detalhes por hora:** cobrem só a semana de 14 a 18/12.
- **Redistribuição:** abre no time "Processos judiciais", que tem várias pessoas e mostra a simulação funcionando. No print original, o time escolhido tinha uma pessoa só.
- **Botões "abrir e exportar":** no Power BI levam a páginas de detalhe ocultas. Na réplica, só explicam isso ao passar o mouse.

O `.pbix` original não é publicado.
