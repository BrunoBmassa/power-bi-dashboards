# Painéis Power BI

> **EN:** Interactive HTML replicas, with 100% fictitious data, of Power BI dashboards I built as a data analyst for debt collection and banking litigation. Each folder has the replica, screenshots and the anonymized data model (SQL, Power Query and DAX). **[Open the gallery](https://brunobmassa.github.io/power-bi-dashboards/)**.

**[Abrir a vitrine](https://brunobmassa.github.io/power-bi-dashboards/)**

[![Vitrine dos painéis](assets/vitrine.png)](https://brunobmassa.github.io/power-bi-dashboards/)

Painéis que desenvolvi como analista de dados num escritório de advocacia com operação de cobrança e contencioso bancário. Cada pasta traz uma **réplica interativa em HTML com dados 100% fictícios**, os prints e um README com o modelo de dados: fontes, Power Query/SQL e medidas DAX, anonimizados.

Os arquivos `.pbix` originais não são publicados, porque têm dados reais de clientes. As réplicas refazem o layout e as regras de cálculo dos painéis com dados gerados por script, para mostrar o trabalho sem expor ninguém.

| Painel | Assunto | Páginas | Réplica |
|---|---|---|---|
| [Gestão da Equipe](team-management/) | Gestão de um núcleo de contencioso: carteira, prazos, presença, audiências, produção, ranking e redistribuição. | 11 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/team-management/) |
| [Controle de Acordos](settlement-tracking/) | Acordos de planos econômicos por mês, negociador e frente de trabalho, contra a meta anual. | 4 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/settlement-tracking/) |
| [Recuperação Efetiva](debt-recovery/) | Recuperação mensal de uma carteira em cobrança judicial contra a meta, por regional e faixa de atraso. | 1 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/debt-recovery/) |
| [Qualidade & Performance](quality-performance/) | Monitoria de negociadores: contatos, CPC, erros de registro, assiduidade, cash e produção. | 3 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/quality-performance/) |
| [Eventos Judiciais](legal-events/) | Etapa e idade dos eventos de acordo numa carteira judicial de cooperativas de crédito. | 1 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/legal-events/) |
| [Defasagem](portfolio-lag/) | Prazos de negociação vencidos, contratos nunca acionados e andamento dos acionamentos. | 2 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/portfolio-lag/) |
| [Painel de Averbações](rpa-monitoring/) | Entregas, saúde e pendências de um robô (RPA) que junta comprovantes nos processos. | 3 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/rpa-monitoring/) |
| [Mensuração RCS](rcs-messaging/) | Funil de campanhas de mensagens RCS: enviadas, entregues, lidas e respondidas. | 2 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/rcs-messaging/) |
| [Agendamentos Pendentes](pending-schedules/) | Pendências de agendamento entre negociadores, por faixa de horário, para redistribuir a fila. | 1 | [abrir](https://brunobmassa.github.io/power-bi-dashboards/pending-schedules/) |

## Como rodar

Cada réplica é o `index.html` da pasta e abre direto no navegador, sem servidor. Para gerar de novo a partir dos dados fictícios:

```bash
cd team-management
python montar_html.py
```

Os scripts usam só a biblioteca padrão do Python.

## Ferramentas

Power BI (DAX, Power Query, HTML Content), SQL (MySQL, SQL Server, PostgreSQL) e Python para os geradores de dados e a montagem das réplicas.
