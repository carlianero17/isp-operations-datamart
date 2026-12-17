-- Checagens de qualidade dos dados.
-- Cada consulta devolve só o que está errado, resultado vazio é o esperado.
-- Mesmo espírito das auditorias operacionais: divergência visível, por filial,
-- para a equipe local saber exatamente o que corrigir.

-- 1. Fatos sem dimensão correspondente (órfãos).
SELECT 'instalacoes sem filial' AS problema, COUNT(*) AS registros
FROM fato_instalacoes i
LEFT JOIN dim_filial f ON f.filial_sk = i.filial_sk
WHERE f.filial_sk IS NULL
UNION ALL
SELECT 'contratos sem plano', COUNT(*)
FROM fato_contratos c
LEFT JOIN dim_plano p ON p.plano_sk = c.plano_sk
WHERE p.plano_sk IS NULL
UNION ALL
SELECT 'atendimentos sem cliente', COUNT(*)
FROM fato_atendimentos a
LEFT JOIN dim_cliente cl ON cl.cliente_sk = a.cliente_sk
WHERE cl.cliente_sk IS NULL;

-- 2. Valores fora do esperado.
SELECT 'instalacao com tempo nao positivo' AS problema, COUNT(*) AS registros
FROM fato_instalacoes
WHERE tempo_execucao_min <= 0
UNION ALL
SELECT 'contrato com valor nao positivo', COUNT(*)
FROM fato_contratos
WHERE valor_mensal <= 0
UNION ALL
SELECT 'atendimento com tempo negativo', COUNT(*)
FROM fato_atendimentos
WHERE tempo_espera_min < 0 OR tempo_resolucao_min < 0;

-- 3. Duplicidade de movimentação: mesmo cliente, mesmo dia, mesmo tipo.
SELECT
    cl.cliente_id,
    t.data,
    c.tipo,
    COUNT(*) AS movimentacoes_no_dia
FROM fato_contratos c
JOIN dim_cliente cl ON cl.cliente_sk = c.cliente_sk
JOIN dim_tempo t ON t.tempo_sk = c.tempo_sk
GROUP BY cl.cliente_id, t.data, c.tipo
HAVING COUNT(*) > 1
ORDER BY movimentacoes_no_dia DESC;

-- 4. Clientes com cancelamento sem nenhuma ativação registrada no período.
-- Pode ser contrato antigo, anterior à janela, ou erro de cadastro:
-- a checagem separa o que investigar, não afirma erro sozinha.
WITH ativacoes AS (
    SELECT DISTINCT cliente_sk FROM fato_contratos WHERE tipo = 'ativacao'
)
SELECT
    f.filial,
    COUNT(DISTINCT c.cliente_sk) AS clientes_cancelamento_sem_ativacao
FROM fato_contratos c
JOIN dim_filial f ON f.filial_sk = c.filial_sk
LEFT JOIN ativacoes a ON a.cliente_sk = c.cliente_sk
WHERE c.tipo = 'cancelamento' AND a.cliente_sk IS NULL
GROUP BY f.filial
ORDER BY clientes_cancelamento_sem_ativacao DESC;
