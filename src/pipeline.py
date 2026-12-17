"""Pipeline do datamart: lê os CSVs sintéticos, valida e carrega o banco local.

Fluxo:
1. Lê data/raw/*.csv (gerados por gerar_dados_sinteticos.py).
2. Valida o básico antes de carregar: chaves presentes, datas válidas,
   referências existentes. Se algo falhar, para e mostra o problema.
3. Recria o banco SQLite a partir de sql/01_schema.sql.
4. Carrega dimensões com chaves substitutas e depois os fatos.

Uso: python src/pipeline.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw"
SQL = RAIZ / "sql"
BANCO = RAIZ / "datamart.db"


def ler(nome):
    return pd.read_csv(RAW / f"{nome}.csv")


def validar(tabelas):
    problemas = []
    for nome in ("instalacoes", "contratos", "atendimentos"):
        tabela = tabelas[nome]
        if tabela["data"].isna().any():
            problemas.append(f"{nome}: datas vazias")
        for coluna, dimensao in (
            ("filial_id", "filiais"),
            ("cliente_id", "clientes"),
            ("equipe_id", "equipes"),
            ("plano_id", "planos"),
        ):
            if coluna not in tabela.columns:
                continue
            orfaos = set(tabela[coluna]) - set(tabelas[dimensao][coluna])
            if orfaos:
                problemas.append(f"{nome}: {coluna} sem dimensão: {sorted(orfaos)[:5]}")
    if problemas:
        raise SystemExit("Validação falhou:\n- " + "\n- ".join(problemas))


def carregar_dimensoes(conexao, tabelas):
    todas = pd.concat(
        [pd.to_datetime(tabelas[nome]["data"]) for nome in
         ("instalacoes", "contratos", "atendimentos")]
    )
    datas = pd.date_range(todas.min(), todas.max(), freq="D")
    dim_tempo = pd.DataFrame(
        {
            "tempo_sk": range(1, len(datas) + 1),
            "data": datas.strftime("%Y-%m-%d"),
            "ano": datas.year,
            "trimestre": datas.quarter,
            "mes": datas.month,
            "ano_mes": datas.strftime("%Y-%m"),
            "dia_semana": datas.dayofweek,
        }
    )
    dim_tempo.to_sql("dim_tempo", conexao, if_exists="append", index=False)

    for origem, destino, colunas in (
        ("filiais", "dim_filial", ["filial_id", "filial", "cidade"]),
        ("equipes", "dim_equipe", ["equipe_id", "equipe"]),
        ("planos", "dim_plano", ["plano_id", "plano", "velocidade_mbps"]),
        ("clientes", "dim_cliente", ["cliente_id"]),
    ):
        dimensao = tabelas[origem][colunas].copy()
        dimensao.insert(0, destino.replace("dim_", "") + "_sk", range(1, len(dimensao) + 1))
        dimensao.to_sql(destino, conexao, if_exists="append", index=False)

    return dim_tempo.set_index("data")["tempo_sk"].to_dict()


def mapa_sk(conexao, tabela, coluna_id, coluna_sk):
    linhas = conexao.execute(f"SELECT {coluna_id}, {coluna_sk} FROM {tabela}")
    return dict(linhas)


def carregar_fatos(conexao, tabelas, tempo_por_data):
    filial_sk = mapa_sk(conexao, "dim_filial", "filial_id", "filial_sk")
    equipe_sk = mapa_sk(conexao, "dim_equipe", "equipe_id", "equipe_sk")
    plano_sk = mapa_sk(conexao, "dim_plano", "plano_id", "plano_sk")
    cliente_sk = mapa_sk(conexao, "dim_cliente", "cliente_id", "cliente_sk")

    instalacoes = tabelas["instalacoes"].assign(
        tempo_sk=lambda d: d["data"].map(tempo_por_data),
        filial_sk=lambda d: d["filial_id"].map(filial_sk),
        equipe_sk=lambda d: d["equipe_id"].map(equipe_sk),
        cliente_sk=lambda d: d["cliente_id"].map(cliente_sk),
    )[["instalacao_id", "tempo_sk", "filial_sk", "equipe_sk", "cliente_sk",
       "tempo_execucao_min", "sucesso"]]
    instalacoes.to_sql("fato_instalacoes", conexao, if_exists="append", index=False)

    contratos = tabelas["contratos"].assign(
        tempo_sk=lambda d: d["data"].map(tempo_por_data),
        filial_sk=lambda d: d["filial_id"].map(filial_sk),
        plano_sk=lambda d: d["plano_id"].map(plano_sk),
        cliente_sk=lambda d: d["cliente_id"].map(cliente_sk),
    )[["movimentacao_id", "tempo_sk", "filial_sk", "plano_sk", "cliente_sk",
       "tipo", "valor_mensal"]]
    contratos.to_sql("fato_contratos", conexao, if_exists="append", index=False)

    atendimentos = tabelas["atendimentos"].assign(
        tempo_sk=lambda d: d["data"].map(tempo_por_data),
        filial_sk=lambda d: d["filial_id"].map(filial_sk),
        cliente_sk=lambda d: d["cliente_id"].map(cliente_sk),
    )[["atendimento_id", "tempo_sk", "filial_sk", "cliente_sk",
       "tempo_espera_min", "tempo_resolucao_min"]]
    atendimentos.to_sql("fato_atendimentos", conexao, if_exists="append", index=False)


def main():
    tabelas = {
        nome: ler(nome)
        for nome in ("filiais", "planos", "equipes", "clientes",
                     "instalacoes", "contratos", "atendimentos")
    }
    validar(tabelas)

    if BANCO.exists():
        BANCO.unlink()
    conexao = sqlite3.connect(BANCO)
    conexao.executescript((SQL / "01_schema.sql").read_text(encoding="utf-8"))

    tempo_por_data = carregar_dimensoes(conexao, tabelas)
    carregar_fatos(conexao, tabelas, tempo_por_data)
    conexao.commit()

    for tabela in ("dim_tempo", "dim_filial", "dim_equipe", "dim_plano",
                   "dim_cliente", "fato_instalacoes", "fato_contratos",
                   "fato_atendimentos"):
        total = conexao.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]
        print(f"{tabela}: {total} linhas")
    conexao.close()
    print(f"Banco criado em {BANCO.name}")


if __name__ == "__main__":
    main()
