-- Schema do datamart de operação de provedor de internet.
-- Modelo em estrela: dimensões desnormalizadas, fatos por processo,
-- granularidade declarada em docs/modelo-dimensional.md.
-- Banco local SQLite para reproduzir em qualquer máquina.

CREATE TABLE dim_tempo (
    tempo_sk     INTEGER PRIMARY KEY,
    data         TEXT NOT NULL UNIQUE,
    ano          INTEGER NOT NULL,
    trimestre    INTEGER NOT NULL,
    mes          INTEGER NOT NULL,
    ano_mes      TEXT NOT NULL,
    dia_semana   INTEGER NOT NULL
);

CREATE TABLE dim_filial (
    filial_sk    INTEGER PRIMARY KEY,
    filial_id    INTEGER NOT NULL UNIQUE,
    filial       TEXT NOT NULL,
    cidade       TEXT NOT NULL
);

-- Equipe sem filial: a filial entra só nos fatos, onde o serviço aconteceu.
CREATE TABLE dim_equipe (
    equipe_sk    INTEGER PRIMARY KEY,
    equipe_id    INTEGER NOT NULL UNIQUE,
    equipe       TEXT NOT NULL
);

CREATE TABLE dim_plano (
    plano_sk         INTEGER PRIMARY KEY,
    plano_id         INTEGER NOT NULL UNIQUE,
    plano            TEXT NOT NULL,
    velocidade_mbps  INTEGER NOT NULL
);

-- Cliente sintético: só identificador, nenhum dado pessoal, nenhuma filial.
CREATE TABLE dim_cliente (
    cliente_sk   INTEGER PRIMARY KEY,
    cliente_id   INTEGER NOT NULL UNIQUE
);

-- Granularidade: uma linha por instalação.
CREATE TABLE fato_instalacoes (
    instalacao_id       INTEGER PRIMARY KEY,
    tempo_sk            INTEGER NOT NULL REFERENCES dim_tempo (tempo_sk),
    filial_sk           INTEGER NOT NULL REFERENCES dim_filial (filial_sk),
    equipe_sk           INTEGER NOT NULL REFERENCES dim_equipe (equipe_sk),
    cliente_sk          INTEGER NOT NULL REFERENCES dim_cliente (cliente_sk),
    tempo_execucao_min  INTEGER NOT NULL,
    sucesso             INTEGER NOT NULL CHECK (sucesso IN (0, 1))
);

-- Granularidade: uma linha por movimentação de contrato (ativação ou cancelamento).
CREATE TABLE fato_contratos (
    movimentacao_id  INTEGER PRIMARY KEY,
    tempo_sk         INTEGER NOT NULL REFERENCES dim_tempo (tempo_sk),
    filial_sk        INTEGER NOT NULL REFERENCES dim_filial (filial_sk),
    plano_sk         INTEGER NOT NULL REFERENCES dim_plano (plano_sk),
    cliente_sk       INTEGER NOT NULL REFERENCES dim_cliente (cliente_sk),
    tipo             TEXT NOT NULL CHECK (tipo IN ('ativacao', 'cancelamento')),
    valor_mensal     REAL NOT NULL
);

-- Granularidade: uma linha por atendimento.
CREATE TABLE fato_atendimentos (
    atendimento_id       INTEGER PRIMARY KEY,
    tempo_sk             INTEGER NOT NULL REFERENCES dim_tempo (tempo_sk),
    filial_sk            INTEGER NOT NULL REFERENCES dim_filial (filial_sk),
    cliente_sk           INTEGER NOT NULL REFERENCES dim_cliente (cliente_sk),
    tempo_espera_min     INTEGER NOT NULL,
    tempo_resolucao_min  INTEGER NOT NULL
);
