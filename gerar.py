"""Gera a edição estática do manuscrito com a biblioteca padrão do Python."""
from pathlib import Path
from html import escape
import json
import math
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'docs'
BOOK = 'Histórias do Velho Nazim'
SITE = 'https://florencioq.github.io/historias-nazin/'
SOURCE = ROOT / 'Histórias do Nazin.md'
DESCRIPTION = 'Aos 94 anos, o Velho Nazim conta as histórias de sua vida no sertão do Ceará.'
ART = [
    'Casa de telhas vermelhas entre árvores e mandacarus no Cariri',
    'Mãe com seu bebê recém-nascido junto à janela',
    'Uma esfera de luz desce do telhado diante do menino na rede',
    'Retirantes atravessam a terra rachada pela seca',
    'Uma macaúba carregada de frutos no sítio',
    'O jumento baiano junto à cerca',
    'O jovem viajante leva laranjas no trem',
    'Espigas de milho assando no fogo',
    'Uma onça-pintada entre as folhas',
    'Um rapaz se apresenta para o alistamento militar',
    'Padre Cícero abençoa uma mãe e seu filho',
    'O lobisomem no alto do morro em uma noite de luar',
    'Menino aprende a capinar na roça',
    'Zezé Severino com sua bengala perto de uma casa de palha',
    'Jarras de barro expostas na feira',
    'Cavalo preto galopa no campo',
    'Lampião com o chapéu de couro e os óculos redondos',
    'O jumento Roxinho carregado de potes de barro',
    'O jumento descansa no rio com a carga de rapadura',
    'Rapaduras empilhadas no balcão do armazém',
    'Cortejo fúnebre a caminho da capela',
    'Noivos em frente a uma igreja do interior',
    'Homens discutem diante da bodega',
    'Canavial e telhas de barro na propriedade da família',
    'Uma mãe serve um prato de comida ao menino',
    'A feira de Barbalha',
    'Um rato do mato junto à água',
    'Um dos primeiros automóveis a chegar ao sertão',
    'Locomotiva a vapor chega à estação',
]

# Número do capítulo → identificador do vídeo e duração no canal @Nazim-BR.
VIDEOS = {
    1: ('Vr1TTLW2KbE', '2:10'),
    2: ('667CtWt_sic', '6:11'),
    3: ('npTqhVp05eQ', '9:43'),
    4: ('GYFGZicbXRo', '10:46'),
    5: ('PGLmuf89pKI', '9:24'),
    6: ('hnDamb5a3uU', '8:08'),
    7: ('klA2KC1Z4sI', '25:19'),
    8: ('7y5ilRX8gnY', '2:00'),
    9: ('LZqBFeLrfqU', '4:16'),
    10: ('aULFtwUKfNY', '6:43'),
    11: ('N1N1JdSYb94', '4:50'),
    12: ('z5xY0or2KM8', '14:32'),
    13: ('rD9dem1Khhs', '5:22'),
    14: ('kda5E0hCXeQ', '5:21'),
    15: ('jbSVR0VcK_o', '7:20'),
    16: ('xZIbsO78T40', '14:11'),
    17: ('SjINKaDboeE', '9:18'),
    18: ('pBjsuj3nqi0', '4:46'),
    19: ('_YS8nriu1oY', '10:04'),  # Roxinho no rio
    20: ('X5T2BrpK76g', '5:26'),   # A coivara no Brejão
    21: ('x_t74iIUmNs', '7:19'),
    22: ('CZWPfY6FamQ', '7:54'),
    23: ('64M8AiCzDcg', '4:12'),
    24: ('vdnnex4et5g', '1:21'),
    25: ('OTqc0ir0VoE', '3:13'),
    26: ('gQV2fSw3CFI', '8:02'),
    27: ('aUEP2zX2hzk', '8:15'),
    28: ('LRMc9Y1pP-Y', '7:05'),
    29: ('xYwRSR_xsPs', '2:35'),
}

ICONS = {
    'play': '<path fill="currentColor" d="M6 4v16l13-8z"/>',
    'external': '<path d="M6 18 18 6M7 6h11v11"/>',
    'search': '<circle cx="10.5" cy="10.5" r="7.25"/><path d="m16 16 5 5"/>',
    'bookmark': '<path d="M5 4a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v17l-7-4.5L5 21z"/>',
    'right': '<path d="M4 12h16m-7-7 7 7-7 7"/>',
    'left': '<path d="M20 12H4m7-7-7 7 7 7"/>',
    'up': '<path d="M12 20V4m-7 7 7-7 7 7"/>',
    'grid': ''.join(f'<rect x="{x}" y="{y}" width="7" height="7" rx=".8"/>' for x in (3,14) for y in (3,14)),
    'list': '<path d="M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13"/>',
    'book': '<path d="M12 6C9 4 5 4 2 4v15q6-1 10 1 4-2 10-1V4c-3 0-7 0-10 2v14"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'close': '<path d="m5 5 14 14M19 5 5 19"/>',
}

def icon(key):
    return f'<svg class="ico {key}" aria-hidden="true" viewBox="0 0 24 24">{ICONS[key]}</svg>'

def clean(s):
    return re.sub(r"\\([!.])", r"\1", s).strip()

def slug(s):
    ascii_text = unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode()
    return re.sub('[^a-z0-9]+', '-', ascii_text.lower()).strip('-')

def paragraph(block):
    tag = 'blockquote' if block.startswith('> ') else 'p'
    lines = [escape(line.strip()) for line in block.removeprefix('> ').splitlines()]
    content = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', '<br>\n'.join(lines))
    return f'<{tag}>{content}</{tag}>'

def read_book():
    raw = SOURCE.read_text(encoding='utf-8-sig')
    parts = re.split(r'(?m)^(\d+)\. ### (.+?) \{#.+?\}[ \t]*$', raw)[1:]
    stories = []
    for number, heading, content in zip(*[iter(parts)]*3):
        n = int(number)
        assert n == len(stories)+1, 'Confira a sequência dos capítulos'
        title = clean(heading)
        text = clean(re.sub(r'(?m)^###[ \t]*$', '', content))
        stories.append(dict(id=f'{n:02}', title=title, text=text,
                            image=f'assets/{n:02}.webp', thumb=f'assets/mini/{n:02}.webp', alt=ART[n-1],
                            url=f'{n:02}-{slug(title)}.html',
                            minutes=math.ceil(len(text.split())/200)))
    assert len(stories) == len(ART) == len(VIDEOS)
    assert len({video for video, _ in VIDEOS.values()}) == len(stories)
    return stories

def save_button(story):
    return f'<button class="save" data-id="{story["id"]}" aria-label="Salvar {escape(story["title"])}" aria-pressed="false">{icon("bookmark")}</button>'

def frame(page, title, description, body, image='assets/capa.webp?v=3'):
    tab = {'home':'inicio','story':'historias','about':'sobre'}[page]
    def nav(key, label, url):
        current = ' aria-current="page"' if tab == key else ''
        return f'<a id="nav-{key}" href="{url}"{current}>{label}</a>'
    index = '' if page == 'home' else 'index.html'
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:image" content="{SITE}{image}">
<meta name="theme-color" content="#fbf5e7">
<link rel="icon" href="assets/simbolo.svg">
<link rel="preload" href="fontes/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="estilo.css?v=2">
<script defer src="leitura.js?v=2"></script>
</head>
<body class="{page}" id="topo">
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header><div class="wrap mast">
<a class="brand" href="index.html"><img src="assets/simbolo.svg" width="51" height="45" alt="">Velho Nazim</a>
<nav aria-label="Navegação principal">
{nav("inicio","Início",index+"#topo")}
{nav("historias","Histórias",index+"#historias")}
{nav("sobre","Sobre","sobre.html")}
</nav>
<div class="tools">
<button aria-label="Buscar histórias" data-open="search">{icon("search")}<span>Buscar</span></button>
<button aria-label="Histórias salvas" data-open="saved">{icon("bookmark")}<span>Salvas</span></button>
</div></div></header>
<main id="conteudo" class="wrap">{body}</main>
<footer class="wrap"><a class="brand" href="index.html"><img src="assets/simbolo.svg" alt="" width="40" height="34">Velho Nazim</a>
<a href="#topo">Voltar ao topo {icon('up')}</a></footer>
<dialog aria-labelledby="panel-title">
<div class="bar"><h2 id="panel-title">Buscar histórias</h2><button class="close-panel" aria-label="Fechar">{icon('close')}</button></div>
<label class="field">{icon('search')}<input type="search" aria-label="Buscar por título ou trecho" placeholder="Buscar por título ou trecho…" autocomplete="off"></label>
<p class="status" role="status"></p>
<div class="results"></div>
</dialog>
<noscript><style>.tools,.views,.save,.size{{display:none}}</style></noscript>
</body></html>'''

def cover():
    return '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
<filter id="paper" color-interpolation-filters="sRGB">
<feComponentTransfer><feFuncR type="linear" slope="1.04"/><feFuncG type="linear" slope="1.145"/><feFuncB type="linear" slope="1.35"/></feComponentTransfer>
</filter></svg>
<img class="cover" width="1586" height="992" src="assets/capa.webp?v=3" fetchpriority="high" alt="Nazim sorrindo, de barba branca e camisa xadrez, com o sol, os mandacarus e uma casa do Cariri ao fundo">'''

def card(s):
    lazy = 'loading="lazy"' if int(s['id']) > 3 else ''
    return f'''<article class="card">
<a href="{s['url']}"><div class="print"><img {lazy} src="{s['thumb']}" alt="{s['alt']}"></div>
<div class="card-info"><div class="meta"><span>História {s['id']}</span>{icon('clock')}{s['minutes']} min</div>
<h3>{escape(s['title'])}</h3></div></a>{save_button(s)}</article>'''

def homepage(stories):
    items = '\n'.join(map(card, stories))
    body = f'''
<section class="hero"><div class="intro">
<p class="eyebrow">Memórias do Cariri</p>
<h1>Histórias do<br><span>Velho Nazim</span></h1>
<p class="summary">{DESCRIPTION}</p>
<a class="cta" href="{stories[0]["url"]}">{icon("book")}Começar a ler{icon("right")}</a></div>
{cover()}</section>
<section id="historias" aria-labelledby="collection">
<div class="bar library"><h2 id="collection">Todas as histórias</h2><div class="rule"></div>
<div class="views" role="group" aria-label="Visualização">
<button aria-pressed="true" aria-label="Em grade" title="Em grade" data-view="grid">{icon("grid")}</button>
<button aria-pressed="false" aria-label="Em lista" title="Em lista" data-view="list">{icon("list")}</button>
</div></div><div class="cards">{items}</div></section>'''
    return frame('home', BOOK, DESCRIPTION, body)

def recording(s):
    video, duration = VIDEOS[int(s['id'])]
    assert re.fullmatch(r'[A-Za-z0-9_-]{11}', video)
    assert re.fullmatch(r'\d+:[0-5]\d', duration)
    return f'''<figure class="recording">
<div class="player">
<img class="scene" src="{s['image']}" alt="{s['alt']}">
<button class="watch" hidden>{icon('play')} Assistir ao vídeo <span>{duration}</span></button>
<template>
<iframe src="https://www.youtube-nocookie.com/embed/{video}?autoplay=1&amp;playsinline=1"
 title="{escape(s['title'])} — Histórias do Nazim"
 allow="autoplay; encrypted-media; picture-in-picture; fullscreen"
 referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
</template>
</div>
<figcaption>
<a class="channel" href="https://www.youtube.com/@Nazim-BR/videos" target="_blank" rel="noopener">Histórias do Nazim</a>
<button class="restore" hidden>{icon("left")} Ver ilustração</button>
<a href="https://www.youtube.com/watch?v={video}" target="_blank" rel="noopener">Abrir no YouTube {icon("external")}</a>
</figcaption>
</figure>'''

def chapter(stories, idx):
    s = stories[idx]
    paragraphs = '\n'.join(paragraph(b) for b in re.split(r'\n\s*\n', s['text']))
    def link(step, label, arrow):
        if 0 <= idx + step < len(stories):
            other = stories[idx+step]
            return f'<a href="{other["url"]}"><span>{icon(arrow)}{label}</span>{escape(other["title"])}</a>'
        return '<a href="index.html#historias"><span>Todas as histórias</span></a>'
    body = f'''
<article class="reader"><div class="bar controls">
<a href="index.html#historias">{icon("left")}Todas as histórias</a>
<div class="size"><button aria-label="Diminuir letra" data-size="-1">A−</button><button aria-label="Aumentar letra" data-size="1">A+</button></div>
{save_button(s)}</div>
<p class="eyebrow">História {s['id']} de {len(stories)}</p>
<h1>{escape(s['title'])}</h1>
<div class="time">{icon('clock')} {s['minutes']} min de leitura</div>
{recording(s)}
<div class="prose">{paragraphs}</div>
<nav class="more" aria-label="Outras histórias">{link(-1,'Anterior','left')}{link(1,'Próxima','right')}</nav>
</article>'''
    return frame('story', s['title']+' · '+BOOK, s['text'][:155].rsplit(' ',1)[0]+'…', body, s['image'])

def about():
    body = f'''<article class="reader about-text">
<p class="eyebrow">Sobre a coleção</p><h1>{BOOK}</h1>{cover()}
<div class="prose">
<p>Aos 94 anos, a pedido dos filhos, netos e bisnetos, Nazim começou a contar sua história. Caçula de uma família do sítio Buriti, em Barbalha, no Cariri cearense, ele nasceu em fevereiro de 1929.</p>
<blockquote>“Não quero apenas guardar essas lembranças comigo; quero compartilhá-las.”</blockquote>
<p>Da infância na roça à viagem de trem para Fortaleza, os relatos misturam lembranças de família, costumes do sertão e causos que Nazim ouviu dos mais velhos.</p>
<h2>Esta edição</h2>
<p>As 29 histórias seguem a ordem do manuscrito, incluindo a introdução. “O Ladrão” e “A Fome” estão incompletas no original.</p>
<p>As ilustrações foram criadas com inteligência artificial a partir dos relatos, com inspiração na xilogravura de cordel. O retrato da capa foi inspirado em uma fotografia de Nazim.</p>
<a class="cta" href="index.html#historias">Ver as histórias {icon("right")}</a></div></article>'''
    return frame('about', 'Sobre · '+BOOK, DESCRIPTION, body)

if __name__ == '__main__':
    stories = read_book()
    def write(file, html):
        (OUT / file).write_text(html+'\n', encoding='utf-8')
    write('index.html', homepage(stories))
    write('sobre.html', about())
    for i, story in enumerate(stories):
        write(story['url'], chapter(stories, i))
    index = [{k:s[k] for k in ('id','title','url','thumb','text')} for s in stories]
    write('acervo.js', 'window.acervo = '+json.dumps(index, ensure_ascii=False)+';')
    (OUT / '.nojekyll').touch()
