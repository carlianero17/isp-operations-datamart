# Modelo dimensional

## Perguntas que o modelo precisa responder

1. Quantas instalações cada filial e cada equipe fizeram por mês, e com que taxa de sucesso?
2. Onde os cancelamentos estão concentrados, por filial, plano e período?
3. Qual filial demora mais para atender e resolver?

O modelo foi desenhado a partir dessas perguntas, não a partir das tabelas do sistema operacional. É a diferença entre uma base para operar e uma base para analisar.

## Fatos e granularidade

### fato_instalacoes
- **Granularidade:** uma linha por instalação.
- **Medidas:** tempo de execução em minutos, indicador de sucesso.
- **Por quê essa granularidade:** a gestão compara equipes e filiais, mas também precisa investigar instalações que falharam. Se eu agregasse por dia, perderia a capacidade de descer ao caso. Agregar é fácil a partir do detalhe; o contrário é impossível.

### fato_contratos
- **Granularidade:** uma linha por movimentação de contrato, ativação ou cancelamento.
- **Medidas:** valor mensal do plano no momento da movimentação.
- **Por quê:** cancelamento é evento, não estado. Guardar o evento permite analisar churn por período, plano e filial sem depender de uma foto atual da base, que apaga o histórico.

### fato_atendimentos
- **Granularidade:** uma linha por atendimento.
- **Medidas:** tempo de espera e tempo de resolução em minutos.
- **Por quê:** médias escondem filas. Com o atendimento individual, dá para calcular média, mediana e percentis por filial e período.

## Dimensões

- `dim_tempo` — data, mês, trimestre, ano, dia da semana. Dimensão própria, em vez de extrair partes da data em cada consulta, para o critério de período ser único.
- `dim_filial` — filial e cidade. A filial entra só nos fatos, representando onde o serviço aconteceu.
- `dim_equipe` — apenas a equipe, sem filial.
- `dim_plano` — plano e faixa de velocidade.
- `dim_cliente` — cliente sintético, apenas identificador; nenhum dado pessoal e nenhuma filial.

Cada dimensão usa chave substituta numérica, separada do identificador de origem. Isso protege o modelo se o sistema operacional mudar códigos e permite tratar registros sem correspondência de forma explícita nas checagens de qualidade.

## Decisões e trade-offs

- **Estrela, não floco de neve:** dimensões desnormalizadas porque o volume é pequeno e a leitura das consultas importa mais que economizar espaço. Quem lê o SQL entende o caminho sem atravessar cinco joins.
- **Fatos separados por processo:** instalação, contrato e atendimento são processos diferentes, com granularidades diferentes. Juntar tudo numa tabela só criaria linhas sem sentido e medidas vazias.
- **Medidas aditivas onde possível:** contagens e tempos somam entre filiais e períodos. Taxas, como sucesso e churn, são calculadas na consulta a partir dos componentes, nunca gravadas prontas, para não somar percentuais por engano.
- **Filial só no fato:** equipe e cliente não carregam filial na dimensão. Se uma equipe atender fora da filial de origem, o indicador por filial usa onde o serviço aconteceu, sem ambiguidade entre duas fontes para o mesmo critério.
- **Histórico de dimensão simplificado:** nesta versão, as dimensões refletem o estado atual. Em um data warehouse real, mudanças de equipe ao longo do tempo pediriam dimensão de variação lenta; registro isso como limitação conhecida, não como esquecimento.

## Como isso apoia decisão

Com critério único de período, filial e equipe, os indicadores deixam de depender de quem montou a consulta. A gestão compara filiais no mesmo mês, enxerga onde o cancelamento concentra e onde o atendimento demora, e prioriza correção onde o impacto é maior. É o mesmo raciocínio das auditorias e dashboards que mantenho no trabalho, aqui demonstrado com dados sintéticos e código aberto.
