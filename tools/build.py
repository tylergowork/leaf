"""使用 Python 标准库从本地模板和词条生成所有语言的独立页面。"""
from pathlib import Path
import json
import re
from html import escape

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'tools/config.json').read_text())
LANGS = CONFIG['languages']
DEFAULT = CONFIG['default']
BASE = '/' + CONFIG['site'] + '/'
ORIGIN = 'https://tylergowork.github.io'
MAIL = '<a href="mailto:2018wpw@gmail.com">2018wpw@gmail.com</a>'
POLICY = 'https://developer.chrome.com/docs/webstore/program-policies/policies#limited-use'


def route(lang, page=''):
    """保留旧网址，包括简体中文的 /zh/ 路径。"""
    slug = {'zh-CN': 'zh', 'zh-TW': 'zh-tw', 'pt-BR': 'pt-br'}.get(lang, lang)
    return BASE + ('' if lang == DEFAULT else slug + '/') + (page + '/' if page else '')


def link(url, label, attrs=''):
    return f'<a href="{url}"{attrs}>{label}</a>'


def selector(lang, page, t):
    items = []
    for code, name in LANGS.items():
        current = ' aria-current="true"' if code == lang else ''
        items.append(link(route(code, page), name, f' lang="{code}" hreflang="{code}"{current}'))
    globe = '<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9.6"/><ellipse cx="12" cy="12" rx="4.3" ry="9.6"/><path d="M3 12h18"/></svg>'
    return f'''<details class="locale"><summary aria-label="{t['language']} · {LANGS[lang]}">{globe}<span>{LANGS[lang]}</span></summary>
<div>{''.join(items)}</div></details>'''


def metadata(lang, page):
    links = [f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{route(code,page)}">' for code in LANGS]
    links.append(f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{route(DEFAULT,page)}">')
    links.append(f'<link rel="stylesheet" href="{BASE}locale.css">')
    links.append(f'<script src="{BASE}locale.js" data-base="{BASE}" data-default="{DEFAULT}"></script>')
    return '\n'.join(links)


def cards(t, entries):
    return '<div class="tiles">' + ''.join(
        f'<article><span>0{i}</span><h2>{t[a]}</h2><p>{t[b]}</p></article>'
        for i, (a, b) in enumerate(entries, 1)) + '</div>'


def article(title, sections, extra=''):
    items = ''.join(f'<section id="{key}"><h2>{heading}</h2><p>{text}</p></section>'
                    for key, heading, text in sections)
    return f'<main class="reading"><h1>{title}</h1>{items}{extra}</main>'


def faq(t, questions):
    items = ''.join(f'<details><summary>{t[q]}</summary><p>{t[a]}</p></details>' for q, a in questions)
    return f'<section id="faq" class="questions-list"><h2>{t["faq"]}</h2>{items}</section>'


def layout(lang, page, t):
    home = route(lang)
    def url(p):
        return route(lang,p)
    selected = page or "home"
    nav = ''.join(link(url(p), t[labels[p]], ' aria-current="page"' if page == p else '') for p in menu)
    footer = ''.join(link(url(p),t[labels[p]]) for p in CONFIG['pages'] if p)
    brand = link(home, f'<img width="35" height="35" src="{BASE}assets/{icon}" alt="">{product}', ' class="wordmark"')
    title = product + ' · ' + t[labels[selected]]
    desc = t[intro] if not page else title + ' · ' + t[intro]
    body = content(lang,page,t,url)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{ORIGIN}{url(page)}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{ORIGIN}{BASE}assets/{image}">
<meta property="og:url" content="{ORIGIN}{url(page)}">
<link rel="icon" href="{BASE}assets/{icon}">
<link rel="stylesheet" href="{BASE}{css}">
{scripts}
</head>
<body class="translated" id="top">
<header class="topline wrap">{brand}<nav>{nav}</nav>@@switch@@</header>
{body}
<footer class="bottomline wrap">{brand}{footer}{MAIL}</footer>
</body>
</html>'''


def build():
    """检查词条并构建各语言页面及站点地图。"""
    sitemap = []
    reference = json.loads((ROOT/'locales/en.json').read_text())
    for lang in LANGS:
        path = ROOT/'locales'/(lang+'.json')
        data = json.loads(path.read_text())
        missing = [k for k in reference if not data.get(k, '').strip()]
        if missing:
            raise ValueError(f'{path.name} 缺少翻译，请补齐 {missing}')
        t = {k: escape(v) for k,v in data.items()}
        for page in CONFIG['pages']:
            if lang in CONFIG['native']:
                html = (ROOT/'templates'/f'{lang}-{page or "home"}.html.in').read_text()
            else:
                html = layout(lang,page,t)
            if html.count('@@switch@@') != 1:
                raise ValueError(f'{lang}/{page} 模板需保留一个语言菜单占位符')
            html = html.replace('@@switch@@',selector(lang,page,t)).replace('</head>',metadata(lang,page)+'\n</head>')
            dest = ROOT/route(lang,page)[len(BASE):]/'index.html'
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.write_text(html.rstrip()+'\n')
            sitemap.append(f'  <url><loc>{ORIGIN}{route(lang,page)}</loc></url>')
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(sitemap)+'\n</urlset>\n')
product, icon, image, css = 'Leaf','leaf.svg','reader-en.png','site.css'
scripts = ''
intro = 'leafIntro'
labels = {'home':'leafHero', '':'home', 'supporter':'templates','privacy':'privacy','refunds':'refunds','terms':'terms'}
menu = ['', 'supporter','privacy']
STORE = 'https://chromewebstore.google.com/detail/khibkdjnekdmolhjlgdlcdcmognjglfm'
GIST = 'https://gist.github.com/2018wpw/7bec3b8d50940b10a117b280a3c541db'


def content(lang,page,t,url):
    original = link(route('en',page),t['original']+' · English →')
    samples = ' · '.join(link(BASE+'samples/weekly-review-'+code+'.md',t['sample']+' · '+LANGS[code]+' ↓',' download') for code in ['en','zh-CN'])
    if page == 'privacy':
        return article(t['privacy'],[
            ('files',t['local'],t['documents']+' '+link(GIST,'Chrome · English ↗')),
            ('reading',t['resume'],t['resumeInfo']),
            ('payments','PayPal',t['paypal']+' '+link('https://www.paypal.com/us/legalhub/paypal/privacy-full',t['privacy']+' ↗')),
            ('site','GitHub Pages',t['web']),
            ('contact',t['contact'],t['email']+' '+MAIL),
        ],original)
    if page == 'refunds':
        return article(t['refunds'],[
            ('support',t['tip'],t['tipInfo']),
            ('refund',t['refunds'],t['refundInfo']+' '+MAIL),
            ('dispute','PayPal',t['dispute']),
        ],original)
    if page == 'terms':
        return article(t['terms'],[
            ('reader','Leaf',t['free']+'. '+t['documents']),
            ('support',t['tip'],t['tipInfo']+' '+link(url('refunds'),t['refunds'])),
            ('license',t['templates'],t['license']),
            ('contact',t['contact'],t['remove']+' '+MAIL),
        ],original)
    if page == 'supporter':
        return article(t['templates'],[
            ('pack','Leaf Supporter Pack',t['pack']),
            ('sample',t['review'],samples),
            ('terms',t['terms'],t['license']+' '+link(url('terms'),t['terms'])),
            ('support',t['tip'],t['tipInfo']+' '+link(url('refunds'),t['refunds'])),
        ],original)
    views = ''.join(f'<button aria-pressed="{str(name=="reader").lower()}" data-image="/leaf/assets/{name}-en.png" data-alt="{t[k]}">{t[k]}</button>' for name,k in [('reader','tree'),('diagrams','diagram'),('dark','dark')])
    tips = ''.join(link('https://paypal.me/tylergo0802/'+str(n)+'USD',f'US$ {n}', ' target="_blank" rel="noreferrer"') for n in (1,3,5))
    return f'''<main>
<div class="landscape" aria-hidden="true"></div>
<section class="intro"><h1>{t['leafHero']}</h1><p>{t['leafIntro']}</p>
<a class="cta" href="{STORE}">{t['store']} ↗</a><small>{t['free']}</small></section>
<section class="showcase"><div class="views">{views}</div>
<button class="screen" aria-haspopup="dialog" aria-label="{t['preview']}"><img id="preview" src="/leaf/assets/reader-en.png" alt="{t['tree']}" width="1280" height="800"></button></section>
<div class="wrap" id="features">{cards(t,[('tree','treeInfo'),('diagram','diagramInfo'),('settings','typeInfo')])}</div>
<div id="start">{faq(t,[('open','openInfo'),('resume','resumeInfo'),('privacy','documents')])}</div>
<div class="reading"><section id="supporter"><h2>{t['templates']}</h2><p>{t['pack']}</p><p>{link(url('supporter'),t['preview']+' →')}</p>{samples}</section>
<section id="support"><h2>{t['tip']}</h2><p>{t['tipInfo']}</p><div class="tip-options">{tips}</div>PayPal · {link(url('refunds'),t['refunds'])}</section></div>
</main>
<dialog aria-label="{t['preview']}"><form method="dialog"><button aria-label="{t['close']}">×</button></form><img alt=""></dialog>
<script defer src="/leaf/site.js"></script>'''


if __name__ == '__main__':
    build()
