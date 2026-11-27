"""
CLIENTES NOVOS E RECORRENTES | Roma Pneus
==========================================
Para que serve: dar ao painel os números de CLIENTES que as métricas de marketing precisam
(CAC, recompra e LTV), SEM levar nenhum dado pessoal para fora da sua máquina.

Como funciona (chamado automaticamente pelo coletor.py, logo depois do vendas.py):
  1. Abre o mesmo Excel de vendas que o vendas.py usa (o caminho vem do vendas.py)
  2. Usa o NOME DO CLIENTE só na memória, para saber se é a primeira compra ou uma recompra
  3. Salva apenas CONTAGENS, sem nome e sem código de cliente:
       - clientes_dia.csv     -> por dia: pedidos, clientes, clientes novos, receita e receita de novos
       - clientes_resumo.csv  -> uma linha: total de clientes, recompra e receita média por cliente (LTV)

LGPD: nenhum nome, CPF ou identificador sai deste script. O que sobe para o GitHub são só números.
Atenção: o cliente é reconhecido pelo nome escrito no Excel. Nomes digitados de jeitos diferentes
contam como clientes diferentes (e homônimos como o mesmo).
"""

import os
import unicodedata

import pandas as pd

import vendas as vendas_mod

ARQ_CLIENTES_DIA = "clientes_dia.csv"
ARQ_CLIENTES_RESUMO = "clientes_resumo.csv"


def sem_acento(texto):
    return unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().lower().strip()


def caminho_do_excel():
    caminho = vendas_mod.CAMINHO_EXCEL
    if not os.path.exists(caminho) and hasattr(vendas_mod, "procurar_excel"):
        caminho = vendas_mod.procurar_excel() or caminho
    return caminho


def coletar_clientes():
    caminho = caminho_do_excel()
    if not caminho or not os.path.exists(caminho):
        print("Clientes: Excel de vendas não encontrado; CAC e LTV seguem com os números da última coleta.")
        return None
    bruto = pd.read_excel(caminho)
    colunas = {sem_acento(c): c for c in bruto.columns}
    achar = lambda *palavras: next((c for s, c in colunas.items() if all(p in s for p in palavras)), None)
    col_nome, col_data = achar("nome", "cliente") or achar("cliente"), achar("data")
    col_pedido, col_valor = achar("pedido"), achar("valor", "liquido") or achar("valor")
    if not all([col_nome, col_data, col_pedido, col_valor]):
        print("Clientes: não achei as colunas de cliente, data, pedido e valor no Excel.")
        return None

    t = pd.DataFrame({
        "cliente": bruto[col_nome].map(lambda n: " ".join(sem_acento(n).split()) if pd.notna(n) else None),
        "data": pd.to_datetime(bruto[col_data], errors="coerce", dayfirst=True),
        "pedido": bruto[col_pedido],
        "valor": pd.to_numeric(bruto[col_valor], errors="coerce").fillna(0.0),
    }).dropna(subset=["cliente", "data", "pedido"])

    # Um pedido = uma linha (o Excel tem uma linha por item)
    pedidos = t.groupby("pedido", as_index=False).agg(cliente=("cliente", "first"), data=("data", "min"),
                                                       valor=("valor", "sum"))
    primeira = pedidos.groupby("cliente")["data"].min()
    pedidos["novo"] = pedidos["data"].values == pedidos["cliente"].map(primeira).values

    dia = pedidos.groupby("data").agg(
        pedidos=("pedido", "nunique"), clientes=("cliente", "nunique"),
        receita=("valor", "sum")).reset_index()
    novos = pedidos[pedidos["novo"]].groupby("data").agg(clientes_novos=("cliente", "nunique"),
                                                         receita_novos=("valor", "sum")).reset_index()
    dia = dia.merge(novos, on="data", how="left").fillna({"clientes_novos": 0, "receita_novos": 0.0})
    dia["clientes_novos"] = dia["clientes_novos"].astype(int)
    dia[["receita", "receita_novos"]] = dia[["receita", "receita_novos"]].round(2)
    dia.to_csv(ARQ_CLIENTES_DIA, sep=";", index=False, encoding="utf-8-sig")

    por_cliente = pedidos.groupby("cliente").agg(pedidos=("pedido", "nunique"), dias=("data", "nunique"),
                                                 receita=("valor", "sum"))
    resumo = pd.DataFrame([{
        "desde": pedidos["data"].min().date(), "ate": pedidos["data"].max().date(),
        "clientes": len(por_cliente), "pedidos": int(por_cliente["pedidos"].sum()),
        "receita": round(por_cliente["receita"].sum(), 2),
        "recompra_pct": round((por_cliente["dias"] >= 2).mean(), 4),
        "pedidos_por_cliente": round(por_cliente["pedidos"].mean(), 3),
        "ltv": round(por_cliente["receita"].mean(), 2),
    }])
    resumo.to_csv(ARQ_CLIENTES_RESUMO, sep=";", index=False, encoding="utf-8-sig")

    r = resumo.iloc[0]
    print(f"Clientes: {r['clientes']} clientes desde {r['desde']:%d/%m/%Y} · recompra {r['recompra_pct']:.1%} · "
          f"receita média por cliente R$ {r['ltv']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    return resumo


if __name__ == "__main__":
    coletar_clientes()
