-- Indicadores do datamart.
-- Taxas são calculadas aqui, a partir dos componentes, nunca gravadas prontas.

-- 1. Instalações por filial e mês, com taxa de sucesso.
SELECT
    t.ano_mes,
    f.filial,
    COUNT(*) AS instalacoes,
    SUM(i.sucesso) AS instalacoes_sucesso,
    ROUND(100.0 * SUM(i.sucesso) / COUNT(*), 1) AS taxa_sucesso_pct,
    ROUND(AVG(i.tempo_execucao_min), 1) AS tempo_medio_execucao_min
FROM fato_instalacoes i
JOIN dim_tempo t ON t.tempo_sk = i.tempo_sk
JOIN dim_filial f ON f.filial_sk = i.filial_sk
GROUP BY t.ano_mes, f.filial
ORDER BY t.ano_mes, f.filial;

-- 2. Produtividade por equipe no ano, com posição no ranking.
WITH por_equipe AS (
    SELECT
        e.equipe,
        COUNT(*) AS instalacoes,
        SUM(i.sucesso) AS instalacoes_sucesso,
        ROUND(100.0 * SUM(i.sucesso) / COUNT(*), 1) AS taxa_sucesso_pct
    FROM fato_instalacoes i
    JOIN dim_equipe e ON e.equipe_sk = i.equipe_sk
    GROUP BY e.equipe
)
SELECT
    equipe,
    instalacoes,
    instalacoes_sucesso,
    taxa_sucesso_pct,
    RANK() OVER (ORDER BY instalacoes_sucesso DESC) AS posicao
FROM por_equipe
ORDER BY posicao;

-- 3. Ativações, cancelamentos e saldo por mês e plano.
SELECT
    t.ano_mes,
    p.plano,
    SUM(CASE WHEN c.tipo = 'ativacao' THEN 1 ELSE 0 END) AS ativacoes,
    SUM(CASE WHEN c.tipo = 'cancelamento' THEN 1 ELSE 0 END) AS cancelamentos,
    SUM(CASE WHEN c.tipo = 'ativacao' THEN 1 ELSE -1 END) AS saldo_contratos,
    ROUND(SUM(CASE WHEN c.tipo = 'ativacao' THEN c.valor_mensal ELSE -c.valor_mensal END), 2)
        AS saldo_receita_mensal
FROM fato_contratos c
JOIN dim_tempo t ON t.tempo_sk = c.tempo_sk
JOIN dim_plano p ON p.plano_sk = c.plano_sk
GROUP BY t.ano_mes, p.plano
ORDER BY t.ano_mes, p.plano;

-- 4. Cancelamentos por filial, com participação no total do ano.
WITH por_filial AS (
    SELECT
        f.filial,
        COUNT(*) AS cancelamentos
    FROM fato_contratos c
    JOIN dim_filial f ON f.filial_sk = c.filial_sk
    WHERE c.tipo = 'cancelamento'
    GROUP BY f.filial
)
SELECT
    filial,
    cancelamentos,
    ROUND(100.0 * cancelamentos / SUM(cancelamentos) OVER (), 1) AS participacao_pct
FROM por_filial
ORDER BY cancelamentos DESC;

-- 5. Atendimento por filial: espera e resolução médias por trimestre.
SELECT
    t.ano,
    t.trimestre,
    f.filial,
    COUNT(*) AS atendimentos,
    ROUND(AVG(a.tempo_espera_min), 1) AS espera_media_min,
    ROUND(AVG(a.tempo_resolucao_min), 1) AS resolucao_media_min
FROM fato_atendimentos a
JOIN dim_tempo t ON t.tempo_sk = a.tempo_sk
JOIN dim_filial f ON f.filial_sk = a.filial_sk
GROUP BY t.ano, t.trimestre, f.filial
ORDER BY t.ano, t.trimestre, f.filial;
