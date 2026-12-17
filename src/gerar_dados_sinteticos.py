"""Gera dados sintéticos de operação de provedor de internet.

Todos os dados são fictícios, gerados com semente fixa para o resultado ser
reproduzível. Nenhum dado real de cliente ou de empresa é usado.

Saída: CSVs em data/raw/, um por entidade de origem (filiais, equipes,
planos, clientes, instalações, movimentações de contrato e atendimentos).
A modelagem dimensional acontece depois, no pipeline e no SQL.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEMENTE = 42
PASTA_SAIDA = Path(__file__).resolve().parent.parent / "data" / "raw"

INICIO = pd.Timestamp("2025-01-01")
FIM = pd.Timestamp("2025-12-31")

FILIAIS = [
    (1, "Filial Centro", "Cidade A"),
    (2, "Filial Norte", "Cidade B"),
    (3, "Filial Sul", "Cidade C"),
    (4, "Filial Leste", "Cidade D"),
    (5, "Filial Oeste", "Cidade E"),
    (6, "Filial Serra", "Cidade F"),
]

PLANOS = [
    (1, "Essencial 100", 100, 79.90),
    (2, "Família 300", 300, 99.90),
    (3, "Turbo 600", 600, 129.90),
    (4, "Ultra 1000", 1000, 169.90),
]


def gerar_dimensoes(rng):
    filiais = pd.DataFrame(FILIAIS, columns=["filial_id", "filial", "cidade"])
    planos = pd.DataFrame(
        PLANOS, columns=["plano_id", "plano", "velocidade_mbps", "valor_mensal"]
    )

    # Equipes sem filial: a filial entra só nos fatos, onde o serviço aconteceu.
    equipes = pd.DataFrame(
        {
            "equipe_id": range(1, 13),
            "equipe": [f"Equipe {i:02d}" for i in range(1, 13)],
        }
    )

    # Clientes sintéticos: só identificador, nenhum dado pessoal.
    clientes = pd.DataFrame({"cliente_id": range(1, 3001)})
    return filiais, planos, equipes, clientes


def datas_aleatorias(rng, quantidade):
    dias = (FIM - INICIO).days
    return INICIO + pd.to_timedelta(rng.integers(0, dias + 1, quantidade), unit="D")


def gerar_instalacoes(rng, clientes, filiais, equipes):
    quantidade = 4200
    sucesso = rng.random(quantidade) < 0.93
    return pd.DataFrame(
        {
            "instalacao_id": range(1, quantidade + 1),
            "data": datas_aleatorias(rng, quantidade),
            "cliente_id": rng.choice(clientes["cliente_id"], quantidade),
            "filial_id": rng.choice(filiais["filial_id"], quantidade),
            "equipe_id": rng.choice(equipes["equipe_id"], quantidade),
            "tempo_execucao_min": np.where(
                sucesso, rng.normal(85, 25, quantidade), rng.normal(40, 15, quantidade)
            ).round().clip(min=10).astype(int),
            "sucesso": sucesso.astype(int),
        }
    ).sort_values("data").reset_index(drop=True)


def gerar_contratos(rng, clientes, filiais, planos):
    quantidade = 5200
    tipo = np.where(rng.random(quantidade) < 0.72, "ativacao", "cancelamento")
    plano_id = rng.choice(planos["plano_id"], quantidade)
    valor = planos.set_index("plano_id").loc[plano_id, "valor_mensal"].to_numpy()
    return pd.DataFrame(
        {
            "movimentacao_id": range(1, quantidade + 1),
            "data": datas_aleatorias(rng, quantidade),
            "cliente_id": rng.choice(clientes["cliente_id"], quantidade),
            "filial_id": rng.choice(filiais["filial_id"], quantidade),
            "plano_id": plano_id,
            "tipo": tipo,
            "valor_mensal": valor,
        }
    ).sort_values("data").reset_index(drop=True)


def gerar_atendimentos(rng, clientes, filiais):
    quantidade = 6800
    return pd.DataFrame(
        {
            "atendimento_id": range(1, quantidade + 1),
            "data": datas_aleatorias(rng, quantidade),
            "cliente_id": rng.choice(clientes["cliente_id"], quantidade),
            "filial_id": rng.choice(filiais["filial_id"], quantidade),
            "tempo_espera_min": rng.gamma(2.0, 6.0, quantidade).round().clip(min=0).astype(int),
            "tempo_resolucao_min": rng.gamma(2.5, 18.0, quantidade).round().clip(min=2).astype(int),
        }
    ).sort_values("data").reset_index(drop=True)


def main():
    rng = np.random.default_rng(SEMENTE)
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

    filiais, planos, equipes, clientes = gerar_dimensoes(rng)
    tabelas = {
        "filiais": filiais,
        "planos": planos,
        "equipes": equipes,
        "clientes": clientes,
        "instalacoes": gerar_instalacoes(rng, clientes, filiais, equipes),
        "contratos": gerar_contratos(rng, clientes, filiais, planos),
        "atendimentos": gerar_atendimentos(rng, clientes, filiais),
    }

    for nome, tabela in tabelas.items():
        caminho = PASTA_SAIDA / f"{nome}.csv"
        tabela.to_csv(caminho, index=False)
        print(f"{nome}: {len(tabela)} linhas -> {caminho.name}")


if __name__ == "__main__":
    main()
