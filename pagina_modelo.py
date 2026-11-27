"""
PÁGINA MODELO DE PRODUTO | Roma Pneus
======================================
Para que serve: mostrar, com um pneu real da vitrine da Goodyear, como a página de produto da Roma
poderia ficar: mais bonita, com SEO melhor e pronta para os marketplaces.

O painel abre esta página numa aba nova do navegador (link "Abrir página modelo" na aba Vitrine Goodyear).
Ela é só um MODELO para discutir com a equipe do site: não vende nada e não muda o site da Roma.

O que tem na página e por quê:
  - Título (H1), breadcrumb e URL pensados para o Google (SEO)
  - Galeria de fotos (o Mercado Livre e a Magalu pedem várias fotos, fundo branco)
  - Preço com os 6% em qualquer forma de pagamento e calculadora do jogo de 2 ou 4 pneus (JavaScript)
  - Selos de confiança: revenda oficial Goodyear, garantia, retirada grátis, 13 lojas
  - "Entenda a medida", ficha técnica e perguntas frequentes (conteúdo que o Google valoriza)
  - Dados estruturados (JSON-LD) de produto, breadcrumb e FAQ: o que faz aparecer preço e estrelas no Google
  - Painel "Checklist SEO e marketplace": o que falta preencher para anunciar no Mercado Livre, Magalu e Amazon
"""

import html
import json
import re

DESCONTO_ROMA = 0.06
PARCELAS_ROMA = 6

# Índice de carga (kg por pneu) e de velocidade (km/h): tabela padrão dos fabricantes
CARGA_KG = {"75": 387, "78": 425, "79": 437, "80": 450, "81": 462, "82": 475, "83": 487, "84": 500, "85": 515,
            "86": 530, "87": 545, "88": 560, "89": 580, "90": 600, "91": 615, "92": 630, "93": 650, "94": 670,
            "95": 690, "96": 710, "97": 730, "98": 750, "99": 775, "100": 800, "101": 825, "102": 850,
            "103": 875, "104": 900, "105": 925, "106": 950, "107": 975, "108": 1000, "109": 1030, "110": 1060,
            "112": 1120, "114": 1180, "116": 1250, "118": 1320}
VELOCIDADE_KMH = {"N": 140, "P": 150, "Q": 160, "R": 170, "S": 180, "T": 190, "U": 200, "H": 210, "V": 240,
                  "W": 270, "Y": 300}

# Texto de exemplo por linha de pneu. Validar com o material oficial da Goodyear antes de publicar.
LINHAS = [
    ("MAXLIFE", "Assurance MaxLife", "Passeio",
     "Linha da Goodyear pensada para durar: indicada para quem roda muito no dia a dia e na estrada.",
     ["Foco em durabilidade e quilometragem", "Rodagem confortável para o uso diário", "Boa aderência no seco e no molhado"]),
    ("EAGLE SPORT", "Eagle Sport 2", "Passeio",
     "Pegada esportiva da Goodyear, com estabilidade em curvas e frenagem segura.",
     ["Estabilidade em curvas", "Frenagem segura", "Visual esportivo"]),
    ("EFFICIENTGRIP SUV", "EfficientGrip SUV", "SUV",
     "Conforto e silêncio para SUVs no asfalto, com aderência para o dia a dia.",
     ["Conforto e baixo ruído", "Aderência no asfalto", "Feito para o peso de SUVs"]),
    ("EFFICIENTGRIP", "EfficientGrip Performance", "Passeio",
     "Frenagem segura no molhado e baixa resistência ao rolamento, que ajuda a economizar combustível.",
     ["Frenagem no molhado", "Ajuda a economizar combustível", "Rodagem silenciosa"]),
    ("EDGE TOURING", "Kelly Edge Touring 2", "Passeio",
     "Kelly, marca do grupo Goodyear, com ótimo custo-benefício para o uso urbano.",
     ["Custo-benefício", "Uso urbano e estrada", "Qualidade do grupo Goodyear"]),
    ("EDGE SPORT", "Kelly Edge Sport 2", "Passeio",
     "Kelly com pegada esportiva e bom custo-benefício, da família Goodyear.",
     ["Pegada esportiva", "Custo-benefício", "Qualidade do grupo Goodyear"]),
    ("WRANGLER", "Wrangler", "SUV / picape",
     "Para SUVs e picapes que alternam asfalto e terra.",
     ["Uso misto: asfalto e terra", "Resistência", "Tração"]),
    ("CARGO", "Cargo Marathon", "Utilitário",
     "Para vans e utilitários que rodam carregados todos os dias.",
     ["Resistência para carga", "Durabilidade", "Uso comercial"]),
]


def real(valor):
    if valor is None or valor != valor:
        return "—"
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def perfil_do_pneu(nome):
    t = str(nome).upper().replace("-", " ").replace("EFFIGRIP", "EFFICIENTGRIP")
    for chave, linha, tipo, frase, beneficios in LINHAS:
        if chave in t:
            return linha, tipo, frase, beneficios
    return "Goodyear", "Passeio", "Pneu Goodyear com a qualidade de fábrica da marca.", \
        ["Qualidade Goodyear", "Garantia de fábrica", "Revenda oficial"]


def decompor(nome, medida):
    """Largura, perfil, aro, índice de carga e de velocidade a partir do nome (ex.: 185/65R15 88H)."""
    m = re.match(r"(\d{3})/(\d{2})R(\d{2})", medida or "")
    largura, perfil, aro = (m.groups() if m else ("", "", ""))
    indice = re.search(r"\b(\d{2,3})(?:/\d{2,3})?\s?([A-Z])\b", str(nome).upper().split(medida or "@")[-1])
    carga, vel = (indice.group(1), indice.group(2)) if indice else ("", "")
    return largura, perfil, aro, carga, vel


def montar_pagina(p):
    """p = uma linha da vitrine_goodyear.csv (dicionário). Devolve o HTML completo da página modelo."""
    nome_ps = str(p.get("nome") or "")
    medida = str(p.get("medida") or "")
    linha, tipo, frase, beneficios = perfil_do_pneu(nome_ps)
    largura, perfil, aro, carga, vel = decompor(nome_ps, medida)
    marca = "Kelly" if "KELLY" in nome_ps.upper() else "Goodyear"
    titulo_seo = f"Pneu {marca} {linha.replace('Kelly ', '')} {medida} {carga}{vel} | Aro {aro}".replace("  ", " ")
    titulo_ml = f"Pneu {marca} Aro {aro} {medida} {carga}{vel} {linha.replace('Kelly ', '')}"[:60]
    slug = re.sub(r"[^a-z0-9]+", "-", f"pneu {marca} {linha} {medida} {carga}{vel}".lower()).strip("-")
    descricao_meta = (f"{titulo_seo.split(' | ')[0]} com 6% de desconto em qualquer forma de pagamento. "
                      "Revenda oficial Goodyear, retire grátis em 3 dias úteis em uma das 13 lojas em SP.")[:158]

    preco_roma = p.get("roma_preco")
    tem_roma = preco_roma is not None and preco_roma == preco_roma
    preco_cheio = float(preco_roma) if tem_roma else float(p.get("preco_vista") or 0)
    fonte_preco = "Preço do site da Roma" if tem_roma else "Preço de referência (Pneu Store): a Roma ainda não vende este pneu"
    pix = round(preco_cheio * (1 - DESCONTO_ROMA), 2)
    imagem = p.get("imagem") or ""
    carga_txt = f"{carga} ({CARGA_KG.get(carga, '?')} kg por pneu)" if carga else "Preencher"
    vel_txt = f"{vel} (até {VELOCIDADE_KMH.get(vel, '?')} km/h)" if vel else "Preencher"

    faq = [
        ("Este pneu serve no meu carro?",
         f"Confira a medida na lateral do pneu atual ou no manual: ela deve ser {medida}. "
         "Na dúvida, fale com a gente pelo WhatsApp com o modelo e o ano do carro."),
        ("Posso retirar na loja?", "Sim. A retirada é grátis em 3 dias úteis, em uma das 13 lojas da Roma em São Paulo."),
        ("Os 6% de desconto valem no cartão?", f"Sim. Os 6% valem em qualquer forma de pagamento, inclusive em até {PARCELAS_ROMA}x sem juros."),
        ("Qual é a garantia?", "Garantia de fábrica Goodyear contra defeitos de fabricação. A Roma é revenda oficial da marca."),
        ("Vocês fazem a montagem?", "A montagem é feita nas lojas Roma para pneus de passeio. Consulte a loja mais próxima."),
    ]
    json_ld = [
        {"@context": "https://schema.org", "@type": "Product", "name": titulo_seo.split(" | ")[0],
         "brand": {"@type": "Brand", "name": marca}, "image": [imagem] if imagem else [],
         "description": frase, "sku": "PREENCHER", "gtin13": "PREENCHER_EAN",
         "additionalProperty": [{"@type": "PropertyValue", "name": "Medida", "value": medida},
                                {"@type": "PropertyValue", "name": "Aro", "value": aro},
                                {"@type": "PropertyValue", "name": "Índice de carga", "value": carga},
                                {"@type": "PropertyValue", "name": "Índice de velocidade", "value": vel}],
         "offers": {"@type": "Offer", "priceCurrency": "BRL", "price": f"{pix:.2f}",
                    "availability": "https://schema.org/InStock", "seller": {"@type": "Organization", "name": "Roma Pneus"}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n} for i, n in
            enumerate(["Início", "Pneus", marca, f"Aro {aro}", titulo_seo.split(' | ')[0]])]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]},
    ]

    checklist = [
        (True, "Título (H1) com marca, linha, medida e índices", titulo_seo.split(" | ")[0]),
        (len(titulo_ml) <= 60, "Título para o Mercado Livre (até 60 caracteres)", f"{titulo_ml} · {len(titulo_ml)} caracteres"),
        (True, "Meta description (até 160 caracteres)", f"{len(descricao_meta)} caracteres"),
        (True, "URL amigável", f"romapneus.com.br/{slug}"),
        (bool(imagem), "Foto principal em fundo branco (mín. 1200 px)", "Usar a foto oficial Goodyear" if imagem else "Falta foto"),
        (False, "Mais 3 fotos: banda de rodagem, lateral e detalhe", "Marketplaces pedem de 4 a 6 fotos"),
        (False, "Código EAN (GTIN) do pneu", "Obrigatório no Mercado Livre, Magalu e Amazon"),
        (bool(carga and vel), "Índice de carga e de velocidade", f"{carga}{vel}" if carga else "Preencher"),
        (True, "Dados estruturados (JSON-LD) de produto, breadcrumb e FAQ", "Já incluídos nesta página"),
        (False, "Avaliações de clientes", "Pedir avaliação por e-mail (Brevo) após a compra"),
        (True, "Texto alternativo (alt) da imagem", titulo_seo.split(" | ")[0]),
        (False, "Atributos do marketplace: tipo de veículo, construção (radial), run flat", "Preencher na planilha de cadastro"),
    ]

    e = html.escape
    beneficios_html = "".join(f"<li>{e(b)}</li>" for b in beneficios)
    faq_html = "".join(f'<details><summary>{e(q)}</summary><p>{e(r)}</p></details>' for q, r in faq)
    check_html = "".join(
        f'<li class="{"ok" if ok else "falta"}"><span>{"✔" if ok else "!"}</span><div><b>{e(t)}</b><small>{e(d)}</small></div></li>'
        for ok, t, d in checklist)
    ps_avaliacoes = p.get("avaliacoes")
    ps_avaliacoes = "sem avaliações" if ps_avaliacoes is None or ps_avaliacoes != ps_avaliacoes else f"{int(ps_avaliacoes)} avaliações"
    ps_parcela = (f"{int(p['n_parcelas'])}x de {real(p.get('valor_parcela'))}"
                  if p.get("n_parcelas") == p.get("n_parcelas") and p.get("n_parcelas") else "—")
    foto = (f'<img id="foto" src="{e(imagem)}" alt="{e(titulo_seo.split(" | ")[0])}">' if imagem
            else '<div class="sem-foto">Foto oficial Goodyear<br>(fundo branco, 1200 px)</div>')

    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo_seo)} | Roma Pneus</title>
<meta name="description" content="{e(descricao_meta)}">
<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>
<style>
:root {{ --roma:#C40000; --roma-escuro:#8E0000; --gy:#004EA8; --tinta:#1A1A1A; --cinza:#5F6368; --linha:#E6E8EB; --fundo:#F6F7F9; --verde:#0B7A3B; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:Inter, "Segoe UI", Arial, sans-serif; color:var(--tinta); background:var(--fundo); }}
.aviso {{ background:#FFF4D6; color:#7A4B00; border-bottom:1px solid #F2C14E; padding:8px 16px; font-size:13px; text-align:center; }}
.topo {{ background:var(--roma); color:#fff; font-size:13px; display:flex; gap:28px; justify-content:center; flex-wrap:wrap; padding:8px 16px; font-weight:600; }}
.cab {{ background:#fff; border-bottom:1px solid var(--linha); padding:14px 24px; display:flex; align-items:center; justify-content:space-between; gap:16px; flex-wrap:wrap; }}
.logo {{ font-weight:900; font-style:italic; font-size:28px; color:var(--roma); letter-spacing:-1px; }}
.logo small {{ font-size:12px; color:var(--gy); font-style:normal; letter-spacing:0; margin-left:6px; }}
.busca {{ display:flex; gap:6px; flex:1; max-width:520px; }}
.busca input {{ flex:1; border:1px solid var(--linha); border-radius:8px; padding:10px 12px; font-size:14px; }}
.busca button {{ background:var(--roma); color:#fff; border:0; border-radius:8px; padding:0 16px; font-weight:700; }}
main {{ max-width:1180px; margin:0 auto; padding:18px 16px 60px; }}
.migalha {{ font-size:13px; color:var(--cinza); margin-bottom:12px; }}
.migalha a {{ color:var(--cinza); text-decoration:none; }}
.produto {{ display:grid; grid-template-columns: 1.1fr 1fr; gap:24px; }}
.galeria, .compra, .bloco {{ background:#fff; border:1px solid var(--linha); border-radius:14px; padding:20px; }}
.galeria {{ display:flex; flex-direction:column; align-items:center; gap:12px; }}
#foto, .sem-foto {{ width:100%; max-width:420px; aspect-ratio:1/1; object-fit:contain; border-radius:10px; background:#fff; }}
.sem-foto {{ display:flex; align-items:center; justify-content:center; text-align:center; color:var(--cinza); border:2px dashed var(--linha); }}
.miniaturas {{ display:flex; gap:8px; }}
.miniaturas div {{ width:64px; height:64px; border:1px solid var(--linha); border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:10px; color:var(--cinza); text-align:center; cursor:pointer; background:#fff; }}
.miniaturas div.ativa {{ border:2px solid var(--roma); }}
.selos {{ display:flex; gap:8px; flex-wrap:wrap; margin:10px 0 4px; }}
.selo {{ font-size:12px; font-weight:700; border-radius:999px; padding:5px 10px; background:#EEF4FC; color:var(--gy); }}
.selo.verm {{ background:#FDECEC; color:var(--roma-escuro); }}
h1 {{ font-size:24px; line-height:1.25; margin:6px 0 4px; }}
.sub {{ color:var(--cinza); font-size:14px; margin:0 0 12px; }}
.preco-de {{ color:var(--cinza); font-size:14px; }}
.preco {{ font-size:34px; font-weight:900; color:var(--roma); margin:2px 0; }}
.preco small {{ font-size:14px; color:var(--tinta); font-weight:600; }}
.parcela {{ font-size:15px; margin-bottom:14px; }}
.fonte {{ font-size:12px; color:var(--cinza); margin-bottom:14px; }}
.kit {{ display:flex; gap:8px; margin:6px 0 10px; }}
.kit button {{ flex:1; padding:10px 0; border:1px solid var(--linha); background:#fff; border-radius:10px; font-weight:700; cursor:pointer; }}
.kit button.ativo {{ border:2px solid var(--roma); color:var(--roma); background:#FFF6F6; }}
.total {{ background:var(--fundo); border-radius:10px; padding:12px; font-size:14px; line-height:1.6; }}
.botoes {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:14px; }}
.btn {{ border:0; border-radius:10px; padding:14px; font-weight:800; font-size:15px; cursor:pointer; }}
.btn.comprar {{ background:var(--roma); color:#fff; grid-column:1 / -1; }}
.btn.loja {{ background:#fff; color:var(--roma); border:2px solid var(--roma); }}
.btn.zap {{ background:#1FAF38; color:#fff; }}
.cep {{ display:flex; gap:6px; margin-top:12px; }}
.cep input {{ flex:1; border:1px solid var(--linha); border-radius:8px; padding:10px; }}
.cep button {{ border:1px solid var(--tinta); background:#fff; border-radius:8px; padding:0 14px; font-weight:700; }}
.grade {{ display:grid; grid-template-columns:1fr 1fr; gap:24px; margin-top:24px; }}
.bloco h2 {{ font-size:18px; margin:0 0 12px; border-left:4px solid var(--roma); padding-left:10px; }}
.bloco ul {{ margin:0; padding-left:18px; line-height:1.8; }}
table {{ width:100%; border-collapse:collapse; font-size:14px; }}
td {{ padding:9px 6px; border-bottom:1px solid var(--linha); }}
td:first-child {{ color:var(--cinza); width:45%; }}
.medida-explicada {{ display:flex; justify-content:center; gap:4px; font-size:30px; font-weight:900; margin:4px 0 12px; flex-wrap:wrap; }}
.medida-explicada span {{ padding:4px 8px; border-radius:8px; cursor:help; }}
.m1 {{ background:#FDECEC; }} .m2 {{ background:#EEF4FC; }} .m3 {{ background:#E9F6EE; }} .m4 {{ background:#FFF4D6; }}
.legenda {{ font-size:13px; color:var(--cinza); line-height:1.7; }}
details {{ border-bottom:1px solid var(--linha); padding:10px 0; }}
summary {{ font-weight:700; cursor:pointer; }}
details p {{ color:var(--cinza); margin:8px 0 0; font-size:14px; }}
.lateral {{ position:fixed; right:16px; top:120px; width:330px; max-height:72vh; overflow:auto; background:#fff; border:2px solid var(--gy); border-radius:14px; padding:14px; box-shadow:0 10px 30px rgba(0,0,0,.12); font-size:13px; z-index:5; }}
.lateral h3 {{ margin:0 0 4px; color:var(--gy); font-size:15px; }}
.lateral ul {{ list-style:none; padding:0; margin:8px 0 0; }}
.lateral li {{ display:flex; gap:8px; padding:7px 0; border-bottom:1px solid var(--linha); }}
.lateral li span {{ width:20px; height:20px; border-radius:50%; flex:none; display:flex; align-items:center; justify-content:center; font-weight:900; font-size:11px; color:#fff; }}
.lateral li.ok span {{ background:var(--verde); }} .lateral li.falta span {{ background:#E08A00; }}
.lateral small {{ display:block; color:var(--cinza); word-break:break-all; }}
.lateral .fechar {{ float:right; border:0; background:none; font-size:18px; cursor:pointer; }}
.abrir-check {{ position:fixed; right:16px; bottom:16px; background:var(--gy); color:#fff; border:0; border-radius:999px; padding:12px 16px; font-weight:800; cursor:pointer; display:none; z-index:5; }}
.comparar {{ font-size:13px; line-height:1.7; }}
.comparar b {{ color:var(--tinta); }}
.barra {{ position:sticky; bottom:0; background:#fff; border-top:1px solid var(--linha); padding:10px 16px; display:none; justify-content:space-between; align-items:center; }}
@media (max-width: 1500px) {{ .lateral {{ position:static; width:auto; max-height:none; margin-top:24px; box-shadow:none; }} }}
@media (max-width: 820px) {{ .produto, .grade {{ grid-template-columns:1fr; }} .barra {{ display:flex; }} h1 {{ font-size:20px; }} }}
</style></head>
<body>
<div class="aviso">🧪 <b>Página modelo</b> gerada pelo painel para discutir melhorias no site da Roma. Não é o site real.</div>
<div class="topo"><span>✔ Revenda oficial Goodyear</span><span>💳 6% em qualquer forma de pagamento</span><span>🏬 Retire grátis em 3 dias úteis</span><span>📍 13 lojas em São Paulo</span></div>
<div class="cab"><div class="logo">ROMA<small>PNEUS · Goodyear</small></div>
<div class="busca"><input placeholder="Busque por medida (ex.: 185/65 R15), veículo ou placa"><button>Buscar</button></div></div>
<main>
<nav class="migalha"><a href="#">Início</a> › <a href="#">Pneus</a> › <a href="#">{e(marca)}</a> › <a href="#">Aro {e(aro)}</a> › {e(linha)} {e(medida)}</nav>
<section class="produto">
  <div class="galeria">
    {foto}
    <div class="miniaturas"><div class="ativa">Foto<br>principal</div><div>Banda de<br>rodagem</div><div>Lateral</div><div>Detalhe<br>do sulco</div></div>
  </div>
  <div class="compra">
    <div class="selos"><span class="selo">{e(marca)}</span><span class="selo">{e(tipo)}</span><span class="selo verm">Aro {e(aro)}</span></div>
    <h1>{e(titulo_seo.split(' | ')[0])}</h1>
    <p class="sub">{e(frase)}</p>
    <div class="preco-de">Preço cheio: {real(preco_cheio)}</div>
    <div class="preco" id="preco">{real(pix)} <small>com 6% de desconto</small></div>
    <div class="parcela">ou {PARCELAS_ROMA}x de <b>{real(pix / PARCELAS_ROMA)}</b> sem juros · 6% também no cartão</div>
    <div class="fonte">{e(fonte_preco)}</div>
    <b>Quantos pneus?</b>
    <div class="kit"><button data-q="1">1 pneu</button><button data-q="2">Jogo de 2</button><button data-q="4" class="ativo">Jogo de 4</button></div>
    <div class="total" id="total"></div>
    <div class="botoes"><button class="btn comprar">Comprar</button><button class="btn loja">Retirar na loja</button><button class="btn zap">WhatsApp</button></div>
    <div class="cep"><input placeholder="Digite seu CEP"><button>Ver loja mais perto</button></div>
  </div>
</section>
<section class="grade">
  <div class="bloco"><h2>Por que escolher este pneu</h2><ul>{beneficios_html}</ul></div>
  <div class="bloco"><h2>Entenda a medida</h2>
    <div class="medida-explicada"><span class="m1" title="Largura em milímetros">{e(largura)}</span>/<span class="m2" title="Altura da lateral em % da largura">{e(perfil)}</span><span class="m3" title="Aro em polegadas">R{e(aro)}</span><span class="m4" title="Índice de carga e de velocidade">{e(carga)}{e(vel)}</span></div>
    <div class="legenda"><b>{e(largura)}</b> mm de largura · lateral com <b>{e(perfil)}%</b> da largura · aro <b>{e(aro)}</b> polegadas · índice de carga <b>{e(carga_txt)}</b> · velocidade <b>{e(vel_txt)}</b></div>
  </div>
  <div class="bloco"><h2>Ficha técnica</h2><table>
    <tr><td>Marca</td><td>{e(marca)}</td></tr><tr><td>Linha</td><td>{e(linha)}</td></tr>
    <tr><td>Medida</td><td>{e(medida)}</td></tr><tr><td>Aro</td><td>{e(aro)}</td></tr>
    <tr><td>Índice de carga</td><td>{e(carga_txt)}</td></tr><tr><td>Índice de velocidade</td><td>{e(vel_txt)}</td></tr>
    <tr><td>Tipo de veículo</td><td>{e(tipo)}</td></tr><tr><td>Construção</td><td>Radial</td></tr>
    <tr><td>Código EAN</td><td style="color:#E08A00">Preencher</td></tr><tr><td>Garantia</td><td>De fábrica Goodyear</td></tr>
  </table></div>
  <div class="bloco"><h2>Perguntas frequentes</h2>{faq_html}</div>
  <div class="bloco"><h2>Como a Pneu Store mostra este pneu</h2><div class="comparar">
    <b>Título:</b> {e(nome_ps)}<br><b>Preço "de":</b> {real(p.get('preco_de'))} · <b>À vista:</b> {real(p.get('preco_vista'))} · <b>Cartão:</b> {e(ps_parcela)}<br>
    <b>Prova social:</b> {e(ps_avaliacoes)} · <b>Frete grátis:</b> {"sim" if str(p.get('frete_gratis')) == "True" else "não"}<br>
    <a href="{e(str(p.get('link') or '#'))}" target="_blank">Abrir na Pneu Store ↗</a></div></div>
  <div class="bloco"><h2>O que esta página melhora no Google</h2><ul>
    <li>Título e URL com a medida escrita como o cliente busca</li><li>Dados estruturados: preço e perguntas aparecem direto na busca</li>
    <li>Conteúdo próprio (medida explicada, FAQ) em vez de só a ficha</li><li>Fotos com texto alternativo descritivo</li></ul></div>
</section>
<aside class="lateral" id="check"><button class="fechar" onclick="fecharCheck()">×</button>
  <h3>Checklist SEO e marketplace</h3><small>O que esta página já tem (✔) e o que falta (!) para o Google e para anunciar no Mercado Livre, Magalu e Amazon.</small>
  <ul>{check_html}</ul></aside>
<button class="abrir-check" id="abrirCheck" onclick="abrirCheck()">✔ Checklist</button>
</main>
<div class="barra"><b id="barraPreco">{real(pix)}</b><button class="btn comprar" style="padding:10px 18px">Comprar</button></div>
<script>
const PIX = {pix}, CHEIO = {preco_cheio}, PARC = {PARCELAS_ROMA};
const brl = v => v.toLocaleString('pt-BR', {{style:'currency', currency:'BRL'}});
function mostrarKit(q) {{
  document.querySelectorAll('.kit button').forEach(b => b.classList.toggle('ativo', +b.dataset.q === q));
  const total = PIX * q, economia = (CHEIO - PIX) * q;
  document.getElementById('total').innerHTML =
    `<b>${{q}} pneu${{q > 1 ? 's' : ''}}: ${{brl(total)}}</b><br>ou ${{PARC}}x de ${{brl(total / PARC)}} sem juros<br>` +
    `<span style="color:var(--verde);font-weight:700">Você economiza ${{brl(economia)}} com os 6%</span>`;
  document.getElementById('barraPreco').textContent = brl(total) + (q > 1 ? ` (${{q}} pneus)` : '');
}}
document.querySelectorAll('.kit button').forEach(b => b.addEventListener('click', () => mostrarKit(+b.dataset.q)));
document.querySelectorAll('.miniaturas div').forEach(m => m.addEventListener('click', () => {{
  document.querySelectorAll('.miniaturas div').forEach(x => x.classList.remove('ativa')); m.classList.add('ativa'); }}));
function fecharCheck() {{ document.getElementById('check').style.display = 'none'; document.getElementById('abrirCheck').style.display = 'block'; }}
function abrirCheck() {{ document.getElementById('check').style.display = 'block'; document.getElementById('abrirCheck').style.display = 'none'; }}
mostrarKit(4);
</script>
</body></html>"""


def escolher_por_aro(vitrine, aros=range(13, 20)):
    """Um pneu por aro: de preferência um que a Roma também vende; depois o com mais avaliações."""
    escolhidos = {}
    if vitrine.empty:
        return escolhidos
    v = vitrine.copy()
    v["aro_n"] = v["medida"].astype(str).str.extract(r"R(\d{2})")[0]
    v["prioridade"] = (v["roma_tem"] == "mesmo modelo").astype(int) * 2 + (v["roma_tem"] == "só a medida").astype(int)
    for aro in aros:
        g = v[v["aro_n"] == str(aro)]
        if not g.empty:
            escolhidos[aro] = g.sort_values(["prioridade", "avaliacoes"], ascending=False,
                                            na_position="last").iloc[0].to_dict()
    return escolhidos
