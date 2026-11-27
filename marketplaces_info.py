"""
PESQUISA DE MARKETPLACES | Roma Pneus
=====================================
Para que serve: guardar a pesquisa sobre como os pneus são vendidos nos marketplaces, para a aba
🛒 Marketplaces do painel. A Roma planeja entrar no Mercado Livre em 2027.

Pesquisa feita em 27/11/2026 (dia de Black Friday: alguns preços estão em promoção).
É um arquivo de TEXTO e TABELAS, sem coleta automática: atualize à mão quando descobrir algo novo.

Legenda da matriz "quem vende onde":
  "sim"    = confirmado na pesquisa (página da loja ou do anúncio)
  "indicio"= há sinal, mas não foi possível abrir a página para confirmar
  "nao"    = procurado e não encontrado
  ""       = não verificado (o marketplace bloqueia leitura automática)
"""

DATA_PESQUISA = "27/11/2026"

CANAIS = ["Site próprio", "Mercado Livre", "Magalu", "Amazon", "Casas Bahia / Extra", "Shopee"]

# Quem vende onde
MATRIZ = [
    {"vendedor": "Roma Pneus", "tipo": "Revenda oficial Goodyear (SP)",
     "Site próprio": "sim", "Mercado Livre": "nao", "Magalu": "nao", "Amazon": "nao", "Casas Bahia / Extra": "nao", "Shopee": "nao",
     "obs": "Entrada no Mercado Livre planejada para 2027."},
    {"vendedor": "Pneu Store", "tipo": "E-commerce multimarca (desde 2010)",
     "Site próprio": "sim", "Mercado Livre": "sim", "Magalu": "sim", "Amazon": "", "Casas Bahia / Extra": "indicio", "Shopee": "",
     "obs": "No Magalu vende como 'Pneustore', com kits 'Jogo 2' e 'Jogo 4' e até 10x. Aparece na lista de lojas parceiras do Extra."},
    {"vendedor": "Achei Pneus", "tipo": "E-commerce multimarca",
     "Site próprio": "sim", "Mercado Livre": "sim", "Magalu": "nao", "Amazon": "", "Casas Bahia / Extra": "nao", "Shopee": "",
     "obs": "Loja no Mercado Livre (mercadolivre.com.br/loja/achei-pneus). Não encontrada como vendedora de pneus no Magalu."},
    {"vendedor": "Magalu (estoque próprio)", "tipo": "Varejista vendendo direto",
     "Site próprio": "sim", "Mercado Livre": "", "Magalu": "sim", "Amazon": "", "Casas Bahia / Extra": "nao", "Shopee": "",
     "obs": "Vende Goodyear direto, com milhares de avaliações por pneu (até 7 mil). Página da marca com 25 páginas de produtos."},
    {"vendedor": "Lojas de pneus no Magalu", "tipo": "Pneugreen, Pessotto Pneus, Web Pneus, Zoca Store, Pneus Auto Store, Belmicro",
     "Site próprio": "", "Mercado Livre": "", "Magalu": "sim", "Amazon": "", "Casas Bahia / Extra": "", "Shopee": "",
     "obs": "Vendem Goodyear e outras marcas; algumas com desconto 'de/por' de 19%."},
    {"vendedor": "Lojas de pneus no Mercado Livre", "tipo": "CIA Pneus, Encruzilhada Pneus, Expresso Pneus, Bigim Pneus, Pneu BR, Pompeu Auto Center",
     "Site próprio": "", "Mercado Livre": "sim", "Magalu": "", "Amazon": "", "Casas Bahia / Extra": "", "Shopee": "",
     "obs": "Lojas com página própria no Mercado Livre (mercadolivre.com.br/loja/...)."},
    {"vendedor": "Marcas com loja oficial no ML", "tipo": "Michelin, Roadcross",
     "Site próprio": "sim", "Mercado Livre": "sim", "Magalu": "", "Amazon": "", "Casas Bahia / Extra": "", "Shopee": "",
     "obs": "Fabricantes vendendo direto no Mercado Livre. Não foi encontrada loja oficial da Goodyear no ML."},
]

# Exemplos de anúncios Goodyear no Magalu (27/11/2026, Black Friday) para comparar com a Roma
PRECOS_MAGALU = [
    {"pneu": "175/70R13 Goodyear Direction Touring 82T", "vendedor": "Magalu", "preco_pix": 313.49, "parcelas": "5x", "avaliacoes": 7044},
    {"pneu": "175/65R14 Goodyear Assurance MaxLife 86H", "vendedor": "Magalu", "preco_pix": 346.74, "parcelas": "5x", "avaliacoes": 3497},
    {"pneu": "175/65R14 Goodyear Direction Touring 86H", "vendedor": "Magalu", "preco_pix": 365.74, "parcelas": "5x", "avaliacoes": 4896},
    {"pneu": "185/60R15 Goodyear EfficientGrip Performance 88H", "vendedor": "Magalu", "preco_pix": 493.91, "parcelas": "7x", "avaliacoes": 178},
    {"pneu": "195/55R15 Goodyear EfficientGrip Performance 85H", "vendedor": "Pneustore", "preco_pix": 544.03, "parcelas": "8x", "avaliacoes": 15},
    {"pneu": "195/55R16 Goodyear EfficientGrip Performance 91V XL", "vendedor": "Pneustore", "preco_pix": 564.56, "parcelas": "9x", "avaliacoes": 42},
    {"pneu": "Jogo 4: 175/70R14 Goodyear EfficientGrip Performance 88T XL", "vendedor": "Pneustore", "preco_pix": 2015.61, "parcelas": "10x", "avaliacoes": 2},
    {"pneu": "195/55R16 Goodyear EfficientGrip Performance 91V XL", "vendedor": "Pneugreen", "preco_pix": 580.82, "parcelas": "8x", "avaliacoes": None},
]

# O que se aprende olhando os anúncios
APRENDIZADOS = [
    ("Título com o aro na frente",
     "Os vendedores escrevem 'Pneu Aro 15 Goodyear EfficientGrip Performance 195/55R15 85H': aro, marca, linha, "
     "medida e índices. É assim que o cliente busca e filtra."),
    ("Kits de 2 e 4 pneus como anúncio separado",
     "A Pneu Store cria um anúncio para 'Jogo 2 Pneus' e outro para 'Jogo 4 Pneus' do mesmo modelo, com parcelamento maior (10x)."),
    ("Ficha técnica completa e com a etiqueta do Inmetro",
     "Os melhores anúncios trazem índice de carga e de velocidade, resistência ao rolamento, aderência no molhado, ruído "
     "(dB), número do certificado Inmetro, garantia de 5 anos, peso e medidas da embalagem."),
    ("Avaliações decidem",
     "No Magalu, os pneus vendidos pelo próprio Magalu têm milhares de avaliações; os de lojas parceiras, poucas. "
     "Prova social pesa mais que alguns reais de diferença."),
    ("Linha 'Direction' da Goodyear",
     "Os modelos Goodyear Direction Touring e Direction Sport aparecem muito nos marketplaces (Magalu, Mercado Livre, Amazon) "
     "e não fazem parte do portfólio da Roma. Vale perguntar à Goodyear se a Roma pode trabalhar essa linha."),
    ("Instalação virou parte da compra",
     "O Mercado Livre vende o pneu já com a instalação numa oficina parceira (alinhamento, balanceamento e válvula), "
     "com preço fixo por oficina, independente da medida."),
]

# Mercado Livre: o que saber antes de entrar
MERCADO_LIVRE = [
    ("Tamanho do canal", "21 milhões de buscas por mês e 16 milhões de compradores por ano em autopeças "
     "(Diego Santos, diretor de marketplace do Mercado Livre, nov/2024)."),
    ("Pneus com instalação", "Lançado em nov/2024 na Grande São Paulo, com mais de 100 oficinas parceiras. O pneu vai direto "
     "para a oficina escolhida e o cliente leva o carro com um QR Code. A expansão para o Brasil estava prevista."),
    ("Comissão", "Em autopeças, de 11% a 14% no anúncio Clássico e 16% ou mais no Premium, conforme a subcategoria "
     "(fonte: Anymarket; confirmar na tabela atual do Mercado Livre)."),
    ("Regras do anúncio", "Número do certificado Inmetro na descrição; ficha técnica correta; fotos só do produto; "
     "pneu recauchutado é proibido."),
    ("Loja oficial", "A 'Loja oficial' é dada a marcas e a revendedores autorizados por elas. Como revenda oficial "
     "Goodyear, a Roma pode pedir à Goodyear uma carta de autorização."),
]

# Ideias para a entrada da Roma no Mercado Livre em 2027
IDEIAS_2027 = [
    ("Alta", "Ser oficina parceira do 'Pneus com instalação'",
     "As 13 lojas da Roma ficam na Grande São Paulo, exatamente onde o serviço começou. Mesmo antes de vender pneus no ML, "
     "a Roma pode receber clientes para instalação e ganhar movimento nas lojas."),
    ("Alta", "Começar pelos pneus em que a Roma já é mais barata",
     "Usar o painel para escolher 10 a 20 medidas em que a Roma tem o melhor preço e estoque, e lançar só elas no começo, "
     "para construir reputação com vendas boas."),
    ("Alta", "Pedir à Goodyear a autorização para Loja oficial",
     "O selo 'Loja oficial' dá confiança e destaque. A Roma já é revenda oficial: falta o documento da marca para o ML."),
    ("Média", "Anúncio de kit 2 e kit 4 para cada medida",
     "Igual à Pneu Store: o kit aumenta o ticket e permite parcelamento maior sem mexer no preço unitário."),
    ("Média", "Padronizar títulos e fichas antes de publicar",
     "Montar uma planilha de cadastro com título no padrão do marketplace, EAN, Inmetro, etiqueta (rolamento, aderência, "
     "ruído), garantia e 4 a 6 fotos. A página modelo da aba Vitrine Goodyear já mostra o checklist."),
    ("Média", "Precificar contando comissão e frete",
     "Com 11% a 16% de comissão mais o frete, o preço no ML tende a ficar acima do site. Definir uma regra de preço por canal "
     "para não canibalizar o site e não vender com prejuízo."),
    ("Média", "Entrega rápida em São Paulo com estoque das lojas",
     "Avaliar o Mercado Envios Flex (entrega pela própria loja, no mesmo dia ou no dia seguinte na região) usando o estoque "
     "das 13 lojas, em vez de mandar pneu volumoso para o Full."),
    ("Baixa", "Pedir avaliação depois da entrega",
     "Mensagem pós-venda pedindo avaliação. No começo, cada avaliação conta muito para a reputação."),
    ("Baixa", "Mercado Ads nas medidas campeãs",
     "Anúncios patrocinados só nos pneus mais vendidos e mais baratos, com orçamento pequeno, medindo o custo por venda."),
]

FONTES = [
    ("Mercado Livre lança serviço de instalação de pneus (Reparação Automotiva, 27/11/2024)",
     "https://reparacaoautomotiva.com.br/2024/11/27/mercado-livre-lanca-servico-de-instalacao-de-pneus-automotivos-em-sao-paulo/"),
    ("Vender autopeças no Mercado Livre: comissões e regras (Anymarket)",
     "https://marketplace.anymarket.com.br/marketplaces/vender-auto-pecas-no-mercado-livre"),
    ("Loja da Achei Pneus no Mercado Livre", "https://www.mercadolivre.com.br/loja/achei-pneus"),
    ("Página da Goodyear no Magalu", "https://www.magazineluiza.com.br/marcas/goodyear/"),
    ("Busca 'pneu efficientgrip performance' no Magalu (vendedor Pneustore)",
     "https://www.magazineluiza.com.br/busca/pneu+efficientgrip+performance/"),
    ("Anúncio Goodyear Direction Touring 2 no Magalu (ficha técnica)",
     "https://www.magazineluiza.com.br/pneu-aro-14-goodyear-direction-touring-2-175-65r14-86h-goodyear-do-brasil/p/fkj8874dce/au/pine/"),
    ("Pneus Goodyear Assurance MaxLife no Extra", "https://www.extra.com.br/pneu-goodyear-assurance-maxlife/b"),
    ("Pneu Store: canais e avaliação (pneus.org)", "https://www.pneus.org/loja/pneu-store"),
    ("Sites para comprar pneus (Descontos Top)", "https://descontostop.com/dicas/melhores-sites-para-comprar-pneus/"),
]
