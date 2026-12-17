# Datamart de Operação de Provedor de Internet

Projeto de portfólio em modelagem dimensional, SQL e pipeline de dados, usando um domínio que conheço na prática: a operação de um provedor de internet com várias filiais.

**Todos os dados são sintéticos**, gerados por script com semente fixa. Nenhum dado real de cliente ou de empresa é usado aqui. É um projeto de estudo e demonstração, não um sistema em produção.

## Problema

Em um provedor com várias filiais, as perguntas de gestão se repetem: quantas instalações cada equipe fez no mês, onde os cancelamentos estão concentrados, qual filial demora mais para atender. Quando os dados vivem só no sistema operacional, cada pergunta vira uma consulta nova, com critérios diferentes a cada vez, e os números deixam de ser comparáveis.

Este projeto organiza uma base analítica pequena e reproduzível para responder a essas perguntas com critério único: um modelo dimensional em estrela, consultas SQL dos indicadores e checagens de qualidade dos dados.

## Modelo

Três tabelas fato, cada uma com granularidade declarada:

- `fato_instalacoes` — uma linha por instalação realizada.
- `fato_contratos` — uma linha por movimentação de contrato (ativação ou cancelamento).
- `fato_atendimentos` — uma linha por atendimento registrado.

Dimensões compartilhadas: `dim_tempo`, `dim_filial`, `dim_equipe`, `dim_plano` e `dim_cliente` (sintético, sem dado pessoal).

As decisões de modelagem, incluindo por que cada granularidade foi escolhida, estão em [docs/modelo-dimensional.md](docs/modelo-dimensional.md).

## Indicadores

As consultas em `sql/02_indicadores.sql` respondem, entre outras:

- Instalações por filial, equipe e mês, com taxa de sucesso.
- Ativações e cancelamentos por período e plano.
- Tempo médio de espera e de resolução de atendimentos por filial.

## Qualidade de dados

`sql/03_qualidade.sql` traz checagens de integridade e divergência, no mesmo espírito das auditorias que faço no trabalho: registros sem dimensão correspondente, valores fora do esperado e duplicidades.

## Como rodar

Requer Python 3 com pandas e numpy.

```bash
pip install -r requirements.txt
python src/gerar_dados_sinteticos.py
python src/pipeline.py
```

Isso gera os CSVs em `data/raw/`, valida e cria o banco local `datamart.db`. As consultas de `sql/02_indicadores.sql` e `sql/03_qualidade.sql` rodam sobre esse banco em qualquer cliente SQLite.

## Resultados de exemplo

Com a semente fixa do gerador: 4.200 instalações, 5.200 movimentações de contrato e 6.800 atendimentos em 2025, distribuídos entre 6 filiais e 12 equipes. A taxa de sucesso das instalações fica entre 91% e 98% por filial e mês, e as checagens de qualidade encontram, por exemplo, ativações duplicadas no mesmo dia para investigar. São números do dado sintético, úteis para demonstrar as consultas, não para concluir nada sobre uma operação real.

## Limitações e próximos passos

- Volume pequeno e sintético: serve para demonstrar modelo e consultas, não performance em escala.
- Banco local leve para reproduzir em qualquer máquina; em um ambiente real, a mesma modelagem iria para um data warehouse.
- Evolução planejada como estudo: orquestração e processamento em nuvem (por exemplo, Databricks e dbt), que ainda não são meu domínio e por isso não são afirmados aqui.

## Sobre mim

Carliane Batista, Analista de Dados. SQL Server e MySQL, Python com pandas, Power BI e Power Query, com experiência em migração de ERP, qualidade de dados e dashboards operacionais.

- LinkedIn: https://www.linkedin.com/in/carliane-batista-dados-ti/
- GitHub: https://github.com/carlianero17
