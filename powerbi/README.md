# Camada Power BI do datamart

Camada de BI sobre o modelo em estrela deste repositório, com dados 100% sintéticos. Nenhum dado real de cliente, contrato ou filial é usado.

## Modelo semântico
- Fatos: instalações, movimentações de contrato e atendimentos.
- Dimensões: tempo, filial, equipe, plano e cliente.
- Filial vive somente nos fatos, onde o serviço aconteceu. Equipe e cliente não carregam filial na dimensão, para evitar ambiguidade de critério quando uma equipe atende mais de uma filial ou um cliente muda de filial.
- Relacionamentos de dimensão para fato em direção única, para o filtro fluir da dimensão para o fato sem criar caminhos ambíguos entre fatos.

## Medidas DAX
As medidas em `medidas.dax` reproduzem os indicadores de `sql/02_indicadores.sql`, para a mesma regra de negócio existir nas duas linguagens e poder ser conferida uma contra a outra.

## Dashboard
Página única de operação com: instalações por mês e filial, tempo médio de instalação, atendimentos por equipe, churn de contratos e receita recorrente por plano. Todos os visuais leem das medidas DAX, sem cálculo escondido em visual.
