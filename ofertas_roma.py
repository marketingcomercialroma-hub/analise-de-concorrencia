"""
OFERTAS ROMA (pneus Continental) | Roma Pneus
===============================================
Para que serve: acompanhar a aba de ofertas do site da Roma, com os pneus Continental
que precisam girar rápido: quais estão lá, o preço "Por" e o estoque.

Importante: o preço riscado ("de") da página não é usado. Ele não é um preço real de venda,
então calcular desconto em cima dele daria um número enganoso. O preço que vale é o "Por",
e os 6% da Roma NÃO se aplicam nas ofertas.

Como funciona (chamado automaticamente pelo coletor.py a cada coleta):
  A "Ofertas ROMA" é uma ABA (página) do site, não uma categoria de produtos. Por isso o robô:
  1. Abre a página da aba, como um navegador, e pega a LISTA de produtos que aparecem nela
     (nome e link de cada card)
  2. Para cada produto da lista (um "for", porque é uma lista com começo e fim), pergunta à API do
     Magento o código, o preço "Por" e o estoque. Se a API não responder, usa o que a página mostra
  3. Salva ofertas_roma.csv (foto de hoje) e ofertas_roma_historico.csv (todas as coletas)

PARA AJUSTAR:
  - URL_OFERTAS: o endereço da aba de ofertas no site (copie da barra do navegador)
"""

import os
import re
import time
from datetime import datetime

import pandas as pd
from bs4 import BeautifulSoup
from curl_cffi import requests

URL_OFERTAS = "https://romapneus.com.br/ofertas-roma"

ARQUIVO_OFERTAS = "ofertas_roma.csv"
ARQUIVO_HIST_OFERTAS = "ofertas_roma_historico.csv"
RAIZ = "/".join(URL_OFERTAS.split("/")[:3])


def baixar(url, **opcoes):
    for n in range(3):
        try:
            resposta = requests.get(url, impersonate="chrome", timeout=25, **opcoes)
            if resposta.status_code == 200:
                return resposta
        except Exception:
            pass
        time.sleep(2 * (n + 1))
    return None


def para_numero(texto):
    return float(texto.replace(".", "").replace(",", "."))


# ============================================================
# 1. A PÁGINA DA ABA: a lista de produtos que aparece nela
# ============================================================

def produtos_da_pagina():
    """Lê os cards de produto da aba (o Magento usa as classes product-item / product-item-link)."""
    resposta = baixar(URL_OFERTAS)
    if resposta is None:
        return None
    soup = BeautifulSoup(resposta.text, "html.parser")
    produtos, vistos = [], set()
    for card in soup.select(".product-item, .product-item-info"):
        link_tag = card.select_one("a.product-item-link") or card.select_one("a[href]")
        if link_tag is None:
            continue
        link = link_tag["href"].split("?")[0]
        if link in vistos or not link.startswith(RAIZ):
            continue
        vistos.add(link)
        nome = link_tag.get_text(" ", strip=True) or (card.find("img") or {}).get("alt", "")
        # Preço "Por": o Magento guarda o valor final no atributo data-price-amount
        por = card.select_one("[data-price-type='finalPrice'][data-price-amount]")
        preco = float(por["data-price-amount"]) if por else None
        if preco is None:
            valores = re.findall(r"R\$\s*([\d.]+,\d{2})", card.get_text(" ", strip=True))
            preco = para_numero(valores[-1]) if valores else None   # o último é o "Por" (o primeiro é o riscado)
        texto = card.get_text(" ", strip=True).lower()
        sem_estoque = "fora de estoque" in texto or "esgotado" in texto or "indisponível" in texto
        produtos.append({"nome": nome, "link": link, "preco_pagina": preco,
                         "estoque_pagina": "nao" if sem_estoque else "sim"})
    return produtos


# ============================================================
# 2. A API DO MAGENTO: código, preço "Por" e estoque de cada produto da lista
# ============================================================

def detalhes_pela_api(url_keys):
    campos = "items{name sku url_key stock_status only_x_left_in_stock price_range{minimum_price{final_price{value}}}}"
    lista = ",".join(f'"{k}"' for k in url_keys)
    resposta = baixar(RAIZ + "/graphql", params={"query": '{products(filter:{url_key:{in:[%s]}},pageSize:100){%s}}'
                                                          % (lista, campos)})
    try:
        itens = resposta.json()["data"]["products"]["items"]
    except Exception:
        return {}
    return {i["url_key"]: i for i in itens}


# ============================================================
# 3. COLETA
# ============================================================

def coletar_ofertas(data_coleta=None):
    data_coleta = data_coleta or datetime.now().strftime("%Y-%m-%d %H:%M")
    print()
    pagina = produtos_da_pagina()
    if pagina is None:
        print(f"Ofertas ROMA: não consegui abrir {URL_OFERTAS} (site lento ou bloqueado).")
        return pd.DataFrame()
    if not pagina:
        print(f"Ofertas ROMA: abri a página, mas não achei cards de produto em {URL_OFERTAS}. "
              "Me mande a página salva (Ctrl+S) para ajustar o robô.")
        return pd.DataFrame()

    chaves = [p["link"].rstrip("/").split("/")[-1].replace(".html", "") for p in pagina]
    api = detalhes_pela_api(chaves)

    linhas = []
    for produto, chave in zip(pagina, chaves):            # um "for": percorre a lista de produtos da aba
        i = api.get(chave, {})
        preco_api = ((((i.get("price_range") or {}).get("minimum_price") or {}).get("final_price") or {})
                     .get("value"))
        nome = i.get("name") or produto["nome"]
        linhas.append({
            "data_coleta": data_coleta, "nome": nome, "sku": i.get("sku"),
            "marca": "Continental" if "continental" in str(nome).lower() else "Outra",
            "preco_por": preco_api if preco_api is not None else produto["preco_pagina"],
            "estoque": ("sim" if i.get("stock_status") == "IN_STOCK" else "nao") if i else produto["estoque_pagina"],
            "restam": i.get("only_x_left_in_stock"),
            "fonte": "API" if i else "página",
            "link": produto["link"],
        })
    tabela = pd.DataFrame(linhas)
    tabela.to_csv(ARQUIVO_OFERTAS, sep=";", index=False, encoding="utf-8-sig")
    ja_existe = os.path.exists(ARQUIVO_HIST_OFERTAS)
    tabela.to_csv(ARQUIVO_HIST_OFERTAS, sep=";", index=False, mode="a", header=not ja_existe, encoding="utf-8-sig")
    print(f"Ofertas ROMA: {len(tabela)} pneus na aba · {(tabela['estoque'] == 'sim').sum()} com estoque · "
          f"{(tabela['fonte'] == 'API').sum()} confirmados pela API.")
    return tabela


if __name__ == "__main__":
    coletar_ofertas()
