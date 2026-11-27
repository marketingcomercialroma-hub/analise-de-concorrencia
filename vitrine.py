"""
VITRINE GOODYEAR DA PNEU STORE | Roma Pneus
============================================
Para que serve: ver como a Pneu Store vende a Goodyear na página da marca
(https://www.pneustore.com.br/marca/goodyear) e comparar com o site da Roma.

O que faz (chamado automaticamente pelo coletor.py a cada coleta):
  1. Lê a página da marca na Pneu Store: os pneus em destaque (nome, preço "de", à vista,
     parcelas, avaliações, frete grátis) e como a página é montada (títulos, banners, seções)
  2. Lê o catálogo do site da Roma pela API do Magento (nome, preço e estoque) e completa com a
     lista monitorada (produtos_monitorados.csv), que funciona mesmo se o site da Roma não responder
  3. Procura cada pneu da vitrine na Roma: mesmo modelo, só a mesma medida, ou não tem
  4. Salva:
       - vitrine_goodyear.csv   -> os pneus da vitrine comparados com a Roma (foto de hoje)
       - vitrine_estrutura.csv  -> títulos, banners e seções da página (para as ideias do site)
       - vitrine_historico.csv  -> todas as coletas (para ver o que entrou e saiu da vitrine)

Se a Pneu Store mudar o layout e vier 0 pneus, a coleta de preços continua normal.
"""

import os
import re
import time
from datetime import datetime

import pandas as pd
from bs4 import BeautifulSoup
from curl_cffi import requests

URL_VITRINE = "https://www.pneustore.com.br/marca/goodyear"
RAIZ_PNEUSTORE = "https://www.pneustore.com.br"
RAIZ_ROMA = "https://romapneus.com.br"
DESCONTO_ROMA = 0.06

ARQUIVO_VITRINE = "vitrine_goodyear.csv"
ARQUIVO_ESTRUTURA = "vitrine_estrutura.csv"
ARQUIVO_HIST_VITRINE = "vitrine_historico.csv"

# Palavras que identificam a linha do pneu (para achar o mesmo modelo nos dois sites)
LINHAS = ["EDGE", "TOURING", "SPORT", "EAGLE", "EFFICIENTGRIP", "PERFORMANCE", "SUV", "MAXLIFE", "ASSURANCE",
          "WRANGLER", "TERRITORY", "FORTITUDE", "CARGO", "MARATHON", "DIRECTION", "F1", "ASYMMETRIC",
          "DURAPLUS", "EVOLUTION", "CTT", "KMAX", "G32", "REGIONAL", "ARMORTRAC", "AT", "HT", "MT"]


def para_numero(texto):
    return float(texto.replace(".", "").replace(",", "."))


def normalizar(nome):
    """Deixa os nomes dos dois sites comparáveis (abreviações da Roma, acentos e hífens)."""
    t = str(nome).upper().replace("-", " ").replace("EFFIGRIP", "EFFICIENTGRIP").replace("EFFICIENT GRIP", "EFFICIENTGRIP")
    t = re.sub(r"\bPERF\b", "PERFORMANCE", t)
    t = re.sub(r"\bMARAT\b|\bMARA\b", "MARATHON", t)
    t = re.sub(r"\bWRL\b", "WRANGLER", t)
    return t


def medida(texto):
    """'185/65R15' a partir de qualquer jeito de escrever (185 65 R15, 185/65 R 15...)."""
    m = re.search(r"(\d{3})\s*[/\- ]?\s*(\d{2})\s*[\- ]?Z?R\s*[\- ]?(\d{2}(?:[.,]5)?)", str(texto).upper())
    return f"{m.group(1)}/{m.group(2)}R{m.group(3).replace(',', '.')}" if m else None


def linha(texto):
    t = normalizar(texto)
    return {p for p in LINHAS if re.search(rf"\b{p}\b", t)}


def baixar(url, **opcoes):
    for n in range(3):
        try:
            resposta = requests.get(url, impersonate="chrome", timeout=25, **opcoes)
            if resposta.status_code == 200:
                return resposta
        except Exception:
            pass
        time.sleep(3 * (n + 1))
    return None


# ============================================================
# 1. PÁGINA DA GOODYEAR NA PNEU STORE
# ============================================================

def ler_card(texto):
    """Tira preços, parcelas, avaliações e frete grátis do texto de um card de produto."""
    t = re.sub(r"\s+", " ", texto)
    card = {"preco_de": None, "preco_vista": None, "n_parcelas": None, "valor_parcela": None,
            "avaliacoes": None, "frete_gratis": "frete grátis" in t.lower() or "frete gratis" in t.lower()}
    parcela = re.search(r"(\d{1,2})\s*x\s*de\s*R\$\s*([\d.]+,\d{2})", t, re.I)
    if parcela:
        card["n_parcelas"], card["valor_parcela"] = int(parcela.group(1)), para_numero(parcela.group(2))
    vista = re.search(r"R\$\s*([\d.]+,\d{2})\s*(?:à|a)\s*vista|R\$\s*([\d.]+,\d{2})\s*no\s*pix", t, re.I)
    if vista:
        card["preco_vista"] = para_numero(vista.group(1) or vista.group(2))
    valores = [para_numero(v) for v in re.findall(r"R\$\s*([\d.]+,\d{2})", t)]
    outros = [v for v in valores if v not in (card["preco_vista"], card["valor_parcela"])]
    if outros:
        card["preco_de"] = max(outros)
    if card["preco_vista"] is None and outros:
        card["preco_vista"] = min(outros)
    avaliacoes = re.search(r"\((\d{1,4})\)", t)
    if avaliacoes:
        card["avaliacoes"] = int(avaliacoes.group(1))
    return card


def vitrine_pneustore():
    """Devolve (pneus da vitrine, estrutura da página)."""
    resposta = baixar(URL_VITRINE)
    if resposta is None:
        print("   Vitrine Goodyear: não consegui abrir a página da Pneu Store.")
        return [], []
    soup = BeautifulSoup(resposta.text, "html.parser")

    # Pneus: cada link de produto termina com o código numérico (ex.: ...-91v-16015388)
    pneus, vistos = [], set()
    for a in soup.find_all("a", href=re.compile(r"-\d{6,}/?$")):
        link = a["href"] if a["href"].startswith("http") else RAIZ_PNEUSTORE + a["href"]
        if link in vistos:
            continue
        # O card é o primeiro "pai" do link que já mostra preço
        card = a
        for _ in range(6):
            if card.parent is None or "R$" in card.get_text(" ", strip=True):
                break
            card = card.parent
        texto = card.get_text(" ", strip=True)
        if "R$" not in texto:
            continue
        img = a.find("img") or card.find("img")
        nome = (a.get("title") or (img.get("alt") if img else "") or a.get_text(" ", strip=True) or "").strip()
        if "goodyear" not in (nome + " " + link).lower() and "kelly" not in (nome + " " + link).lower():
            continue
        vistos.add(link)
        imagem = ""
        if img is not None:
            imagem = img.get("src") or img.get("data-src") or ""
            if (not imagem or imagem.startswith("data:")) and img.get("srcset"):
                imagem = img["srcset"].split(",")[-1].split()[0]        # a maior versão da foto
            if imagem.startswith("/"):
                imagem = RAIZ_PNEUSTORE + imagem
        pneus.append({"nome": nome, "medida": medida(nome) or medida(link), "link": link, "imagem": imagem,
                      **ler_card(texto)})

    # Estrutura da página: títulos, banners e textos de destaque
    estrutura = []
    for tag in soup.find_all(["h1", "h2", "h3"]):
        texto = tag.get_text(" ", strip=True)
        if texto and len(texto) < 120:
            estrutura.append({"tipo": f"Título ({tag.name.upper()})", "texto": texto, "link": ""})
    for img in soup.find_all("img"):
        alt = (img.get("alt") or "").strip()
        pai = img.find_parent("a")
        if alt and len(alt) > 3 and not re.search(r"-\d{6,}/?$", (pai.get("href") if pai else "") or ""):
            estrutura.append({"tipo": "Imagem / banner", "texto": alt[:120],
                              "link": (pai.get("href") if pai else "") or ""})
    for iframe in soup.find_all("iframe"):
        estrutura.append({"tipo": "Vídeo", "texto": iframe.get("title") or "Vídeo incorporado",
                          "link": iframe.get("src") or ""})
    estrutura = pd.DataFrame(estrutura).drop_duplicates().to_dict("records") if estrutura else []
    return pneus, estrutura


# ============================================================
# 2. CATÁLOGO DA ROMA (API do Magento)
# ============================================================

def catalogo_roma_api():
    """Todos os produtos do site da Roma pela API do Magento (pode falhar se o site bloquear)."""
    campos = ("total_count items{name sku url_key stock_status "
              "price_range{minimum_price{regular_price{value} final_price{value}}}}")
    itens, pagina = [], 1
    while pagina <= 10:
        consulta = '{products(search:"pneu",pageSize:100,currentPage:%d){%s}}' % (pagina, campos)
        resposta = baixar(RAIZ_ROMA + "/graphql", params={"query": consulta})
        try:
            dados = resposta.json()["data"]["products"]
        except Exception:
            break
        itens += dados.get("items") or []
        if len(itens) >= (dados.get("total_count") or 0) or not dados.get("items"):
            break
        pagina += 1
        time.sleep(1)
    linhas = []
    for i in itens:
        preco = (((i.get("price_range") or {}).get("minimum_price") or {}).get("final_price") or {}).get("value")
        linhas.append({"roma_nome": i.get("name"), "roma_sku": str(i.get("sku")),
                       "medida": medida(i.get("name")) or medida(i.get("url_key")),
                       "roma_preco": preco, "roma_estoque": "sim" if i.get("stock_status") == "IN_STOCK" else "nao",
                       "roma_link": f"{RAIZ_ROMA}/{i.get('url_key')}" if i.get("url_key") else ""})
    return pd.DataFrame(linhas)


def catalogo_roma_lista():
    """Os pneus da lista monitorada (produtos_monitorados.csv), com o preço da Roma da última coleta.
    Garante a comparação mesmo quando a API do site da Roma não responde."""
    if not os.path.exists("produtos_monitorados.csv"):
        return pd.DataFrame()
    lista = pd.read_csv("produtos_monitorados.csv", sep=";", dtype=str)
    lista = lista[lista.get("no_site_roma", pd.Series("Sim", index=lista.index)).fillna("Sim") == "Sim"]
    precos = pd.DataFrame()
    if os.path.exists("base_concorrencia.xlsx"):
        precos = (pd.read_excel("base_concorrencia.xlsx").groupby("item", as_index=False)
                  [["roma_preco_cheio", "roma_disponivel"]].first())
        precos["item"] = precos["item"].astype(str)
        lista = lista.merge(precos, on="item", how="left", suffixes=("_lista", ""))
    linhas = []
    for _, l in lista.iterrows():
        preco = l.get("roma_preco_cheio")
        linhas.append({"roma_nome": f"{l['medida']} {l['modelo']}", "roma_sku": str(l.get("sku_roma") or "").replace(".0", ""),
                       "medida": medida(l["medida"]), "roma_preco": float(preco) if pd.notna(preco) else None,
                       "roma_estoque": l.get("roma_disponivel"), "roma_link": l.get("url_roma") or ""})
    return pd.DataFrame(linhas)


def catalogo_roma():
    """Junta as duas fontes: a API do site (catálogo completo) e a lista monitorada (sempre disponível)."""
    api, lista = catalogo_roma_api(), catalogo_roma_lista()
    if api.empty:
        return lista
    if lista.empty:
        return api
    return pd.concat([api, lista[~lista["roma_sku"].isin(api["roma_sku"])]], ignore_index=True)


def procurar_na_roma(pneu, roma):
    """'mesmo modelo', 'só a medida' (a Roma tem a medida em outra linha) ou 'não tem'."""
    vazio = {"roma_tem": "não tem", "roma_nome": None, "roma_preco": None, "roma_estoque": None, "roma_link": None}
    if roma.empty or not pneu["medida"]:
        return vazio
    mesma = roma[roma["medida"] == pneu["medida"]]
    if mesma.empty:
        return vazio
    alvo = linha(pneu["nome"])
    mesma = mesma.assign(acertos=mesma["roma_nome"].map(lambda n: len(alvo & linha(n))))
    melhor = mesma.sort_values("acertos", ascending=False).iloc[0]
    situacao = "mesmo modelo" if alvo and melhor["acertos"] >= max(1, len(alvo) - 1) else "só a medida"
    return {"roma_tem": situacao, "roma_nome": melhor["roma_nome"], "roma_preco": melhor["roma_preco"],
            "roma_estoque": melhor["roma_estoque"], "roma_link": melhor["roma_link"]}


# ============================================================
# 3. COLETA
# ============================================================

def coletar_vitrine(data_coleta=None):
    data_coleta = data_coleta or datetime.now().strftime("%Y-%m-%d %H:%M")
    pneus, estrutura = vitrine_pneustore()
    roma = catalogo_roma()

    tabela = pd.DataFrame([{**p, **procurar_na_roma(p, roma)} for p in pneus])
    if not tabela.empty:
        tabela["aro"] = tabela["medida"].str.extract(r"R(\d{2})")[0]
        tabela["roma_pix"] = (tabela["roma_preco"] * (1 - DESCONTO_ROMA)).round(2)
        tabela["dif_pix_pct"] = tabela["roma_pix"] / tabela["preco_vista"] - 1
        tabela.loc[tabela["roma_tem"] != "mesmo modelo", "dif_pix_pct"] = None
        tabela.insert(0, "data_coleta", data_coleta)
        tabela.to_csv(ARQUIVO_VITRINE, sep=";", index=False, encoding="utf-8-sig")
        ja_existe = os.path.exists(ARQUIVO_HIST_VITRINE)
        tabela.to_csv(ARQUIVO_HIST_VITRINE, sep=";", index=False, mode="a", header=not ja_existe,
                      encoding="utf-8-sig")
    if estrutura:
        pd.DataFrame(estrutura).assign(data_coleta=data_coleta).to_csv(
            ARQUIVO_ESTRUTURA, sep=";", index=False, encoding="utf-8-sig")

    print()
    if tabela.empty:
        print("Vitrine Goodyear: nenhum pneu lido na página da Pneu Store (o layout pode ter mudado).")
    else:
        resumo = tabela["roma_tem"].value_counts()
        print(f"Vitrine Goodyear: {len(tabela)} pneus na página da Pneu Store · "
              f"Roma tem o mesmo modelo em {resumo.get('mesmo modelo', 0)}, "
              f"só a medida em {resumo.get('só a medida', 0)}, não tem {resumo.get('não tem', 0)}.")
        if roma.empty:
            print("   Atenção: não consegui ler o catálogo da Roma; a comparação ficou vazia.")
        elif resumo.get("não tem", 0) == len(tabela):
            # Nenhum pneu encontrado: mostra exemplos dos dois lados para achar o motivo
            print(f"   Diagnóstico: catálogo da Roma com {len(roma)} produtos, "
                  f"{roma['medida'].notna().sum()} com medida reconhecida.")
            for _, l in tabela.head(3).iterrows():
                print(f"   Pneu Store: {l['medida']} | {str(l['nome'])[:70]}")
            for _, l in roma.head(3).iterrows():
                print(f"   Roma:       {l['medida']} | {str(l['roma_nome'])[:70]}")
    return tabela


if __name__ == "__main__":
    coletar_vitrine()
