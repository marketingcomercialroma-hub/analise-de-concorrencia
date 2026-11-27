"""
TESTE DA API DE ANÚNCIOS DA META | Roma Pneus
==============================================
Para que serve: conferir se o token da Meta funciona, ANTES de ligarmos a Meta ao painel.
Ele só LÊ dados (gasto, cliques e resultados dos últimos 7 dias). Não muda nada nas campanhas.

Antes de rodar, crie dois arquivos de texto na pasta C:\\chaves (a mesma da chave do GA4):
  - meta_token.txt  -> só o token, numa linha (o que você gerou no usuário do sistema)
  - meta_conta.txt  -> só o número da conta de anúncios, ex.: act_1234567890

Como rodar: abra este arquivo no VS Code e aperte ▶.
NUNCA cole o token aqui no código, no chat ou no GitHub: ele dá acesso à conta de anúncios.
"""

import json
import urllib.error
import urllib.parse
import urllib.request

VERSAO = "v26.0"                        # versão atual da API (se a Meta avisar que expirou, troque aqui)
PASTA_CHAVES = r"C:\chaves"


def ler(nome):
    with open(fr"{PASTA_CHAVES}\{nome}", encoding="utf-8") as arquivo:
        return arquivo.read().strip()


def chamar(caminho, parametros):
    url = f"https://graph.facebook.com/{VERSAO}/{caminho}?" + urllib.parse.urlencode(parametros)
    try:
        with urllib.request.urlopen(url, timeout=30) as resposta:
            return json.loads(resposta.read())
    except urllib.error.HTTPError as erro:
        detalhe = json.loads(erro.read()).get("error", {})
        print(f"A Meta recusou: {detalhe.get('message')} (código {detalhe.get('code')})")
        print("   Me mande esta mensagem (sem o token) que eu te digo o que ajustar.")
        raise SystemExit(1)


token, conta = ler("meta_token.txt"), ler("meta_conta.txt")
if not conta.startswith("act_"):
    conta = "act_" + conta

# 1. A conta de anúncios responde?
info = chamar(conta, {"fields": "name,currency,account_status", "access_token": token})
print(f"Conta: {info.get('name')} · moeda {info.get('currency')} · status {info.get('account_status')} (1 = ativa)")

# 2. Gasto, cliques e resultados dos últimos 7 dias, por campanha
dados = chamar(f"{conta}/insights", {
    "level": "campaign", "date_preset": "last_7d", "access_token": token,
    "fields": "campaign_name,spend,impressions,clicks,inline_link_clicks,actions",
})
print(f"\nÚltimos 7 dias: {len(dados.get('data', []))} campanha(s) com dados")
for c in dados.get("data", []):
    acoes = {a["action_type"]: a["value"] for a in c.get("actions", [])}
    print(f"- {c['campaign_name']}: gasto R$ {c['spend']} · {c.get('clicks', 0)} cliques · "
          f"{c.get('inline_link_clicks', 0)} cliques no link")
    for tipo, valor in sorted(acoes.items()):
        print(f"     {tipo}: {valor}")
print("\nFuncionou! Me mande este resultado (pode tirar os nomes das campanhas, se preferir).")
