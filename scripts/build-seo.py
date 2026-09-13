"""Regenerate static EN/SR/DE pages: python scripts/build-seo.py [--node PATH].

Requires Python lxml and Node.js. Edit existing root HTML and translation JS,
then run this script; localized files are generated, not separate templates.
"""
import argparse
import html as escaping
import json
import re
import subprocess
from pathlib import Path
from lxml import html, etree

ROOT = Path(__file__).resolve().parent.parent
LANGS = ('en', 'sr', 'de')
DOMAIN = 'https://torlacsolutions.com/'
PAGES = ('index', 'alpenchalets-flachau', 'flachauer-gutshof',
         'farm-workforce-revenue', 'hospitality-operations', 'impressum', 'datenschutz')
HOME = {
 'en': ('Custom Web Development & Business Software | Torlac Solutions', 'Custom websites, e-commerce stores and business applications by Miloš Pantić. Explore software for hospitality, tourism and agriculture.'),
 'sr': ('Izrada sajtova i web aplikacija po meri | Torlac Solutions', 'Izrada web sajtova, internet prodavnica i poslovnih aplikacija po meri. Torlac Solutions razvija rešenja za turizam, ugostiteljstvo i poljoprivredu.'),
 'de': ('Webentwicklung & individuelle Software | Torlac Solutions', 'Individuelle Websites, Onlineshops und Geschäftsanwendungen von Miloš Pantić. Digitale Lösungen für Hotels, Tourismus und Landwirtschaft.')
}
CASES = {
 'alpenchalets-flachau': {
  'en': ('Alpenchalets: Tourism Website', 'Multilingual accommodation website for Alpenchalets Flachauer Gutshof, with responsive design and direct booking and inquiry paths.'),
  'sr': ('Alpenchalets: Sajt za turistički smeštaj', 'Višejezični sajt za Alpenchalets Flachauer Gutshof: predstavljanje smeštaja, prikaz na telefonu i direktni upiti za rezervacije.'),
  'de': ('Alpenchalets: Website für Ferienunterkünfte', 'Mehrsprachige Website für Alpenchalets Flachauer Gutshof: Unterkunftspräsentation, responsives Design und direkte Buchungsanfragen.')},
 'flachauer-gutshof': {
  'en': ('GroupOrder: Restaurant Ordering System', 'GroupOrder helps restaurant guests choose meals through personal QR links, with an order overview, kitchen lists and PDF reports.'),
  'sr': ('GroupOrder: Sistem za poručivanje u restoranu', 'GroupOrder omogućava gostima izbor jela preko ličnih QR linkova, uz pregled porudžbina, liste za kuhinju i PDF izveštaje.'),
  'de': ('GroupOrder: Bestellsystem für Restaurants', 'GroupOrder ermöglicht die Menüwahl über persönliche QR-Links, mit Bestellübersicht, Küchenlisten und PDF-Berichten für Restaurants.')},
 'farm-workforce-revenue': {
  'en': ('Farm Workforce & Revenue Software', 'A farm management application for workers, daily wages, tasks, expenses and revenue, with automatic calculations and seasonal reports.'),
  'sr': ('Softver za radnike i prihode gazdinstva', 'Aplikacija za radnike, dnevnice, zadatke, troškove i prihode poljoprivrednog gazdinstva, sa automatskim obračunima i sezonskim izveštajima.'),
  'de': ('Software für Mitarbeiter und Agrarerlöse', 'Agraranwendung für Mitarbeiter, Tageslöhne, Aufgaben, Kosten und Einnahmen mit automatischen Berechnungen und Saisonberichten.')},
 'hospitality-operations': {
  'en': ('Hotel Housekeeping & Maintenance Software', 'Hotel operations software for room cleaning, inspections, maintenance requests and staff tasks, with live status and management reports.'),
  'sr': ('Softver za čišćenje i održavanje hotela', 'Softver za čišćenje soba, kontrolu, prijavu kvarova i zadatke osoblja u hotelima i smeštaju, sa statusima uživo i izveštajima.'),
  'de': ('Software für Hotelreinigung und Wartung', 'Software für Zimmerreinigung, Kontrollen, Störungsmeldungen und Mitarbeiteraufgaben in Hotels, mit Live-Status und Berichten.')}
}
LEGAL = {
 'impressum': {
  'en': ('Legal notice', 'Information about Miloš Pantić, the Torlac Solutions portfolio, contact details and responsibility for website content.'),
  'sr': ('Podaci o vlasniku sajta', 'Podaci o Milošu Pantiću, portfoliju Torlac Solutions, kontaktu i odgovornosti za sadržaj sajta.'),
  'de': ('Impressum', 'Angaben zu Miloš Pantić, dem Portfolio Torlac Solutions, Kontaktmöglichkeiten und Verantwortung für Websiteinhalte.')},
 'datenschutz': {
  'en': ('Privacy policy', 'Privacy information for visitors to Torlac Solutions, including hosting, contact services and handling of visitor information.'),
  'sr': ('Politika privatnosti', 'Informacije o privatnosti posetilaca sajta Torlac Solutions, hostingu, kontaktiranju i obradi podataka.'),
  'de': ('Datenschutzerklärung', 'Datenschutzhinweise für Besucher von Torlac Solutions zu Hosting, Kontaktaufnahme und Verarbeitung von Besucherdaten.')}
}

def filename(page, lang):
    return page + ('' if lang == 'en' else '-' + lang) + '.html'

def url(page, lang):
    return DOMAIN + ('' if (page, lang) == ('index', 'en') else filename(page, lang))

def select(node, selector):
    """Small selector subset used below, translated to lxml XPath."""
    path = '.'
    for token in re.split(r'(>)|\s+', selector):
        if not token: continue
        if token == '>':
            path += '/'
            continue
        axis = '' if path.endswith('/') else '//'
        tag = re.match(r'^[a-zA-Z][\w-]*', token)
        part = tag.group() if tag else '*'
        for kind, name in re.findall(r'([.#])([\w-]+)', token):
            part += (f'[@id="{name}"]' if kind == '#' else f'[contains(concat(" ",normalize-space(@class)," ")," {name} ")]')
        path += axis + part
    return node.xpath(path)

def set_text(node, selector, values):
    if isinstance(values, str): values = [values]
    for element, value in zip(select(node, selector), values):
        for child in list(element): element.remove(child)
        element.text = value

def set_inner(element, value):
    for child in list(element): element.remove(child)
    element.text = None
    fragment = html.fragment_fromstring(value, create_parent='div')
    element.text = fragment.text
    for child in fragment: element.append(child)

def translate_home(doc, c):
    mapping = {
      '#main-nav>a': c['nav'], '.clarity-hero-copy .eyebrow': c['hero'][0],
      '.clarity-hero-copy h1': c['hero'][1], '.clarity-lead': c['hero'][2],
      '.hero-actions>a': c['hero'][3:5], '.clarity-trust small': c['hero'][5:8],
      '.demo-label span': c['hero'][8], '.clarity-hero-demo>p': c['hero'][9],
      '.demo-label b': c['builder'][0], '.builder-brand small': c['builder'][1],
      '.builder-core small': c['builder'][2], '.builder-core strong': c['builder'][3],
      '.builder-core em': c['builder'][4], '.builder-modules b': c['builder'][5:11],
      '.builder-live span': c['builder'][11], '.builder-head>i': c['builder'][12],
      '#services .eyebrow': c['services'][0], '#services h2': c['services'][1],
      '#services .clarity-heading>p': c['services'][2],
      '#projects .eyebrow': c['projectHead'][0], '#projects h2': c['projectHead'][1],
      '#projects .clarity-heading>p': c['projectHead'][2],
      '.farm-focus .eyebrow': c['farmFocus'][0], '.farm-focus h2': c['farmFocus'][1],
      '.farm-focus-lead': c['farmFocus'][2], '.farm-focus-points span': c['farmFocus'][3:7],
      '.farm-focus .project-link': c['farmFocus'][7], '.focus-metric small': c['farmFocus'][8:10],
      '.focus-status span': c['farmFocus'][10], '.focus-top small': c['farmFocus'][11],
      '.focus-top b': c['farmFocus'][12], '#process .eyebrow': c['process'][0],
      '#process h2': c['process'][1], '#process .clarity-heading>p': c['process'][2],
      '#about .eyebrow': c['about'][0], '#about h2': c['about'][1],
      '#about .why-points small': c['about'][3:], '#contact .eyebrow': c['contact'][0],
      '#contact h2': c['contact'][1], '#contact .btn': c['contact'][3], '#contact>small': c['contact'][4],
      '.footer-brand-head span': c['footer'][0], '.footer-copyright': c['footer'][1],
      '.footer-legal a': c['footer'][2:], '.farm-head span': c['visual'][5], '.farm-total small': c['visual'][6]
    }
    for selector, values in mapping.items(): set_text(doc, selector, values)
    for selector, value in [('#about .why-copy', c['about'][2]), ('#contact', c['contact'][2])]:
        parent = select(doc, selector)[0]
        for el in parent.xpath('./p[not(contains(@class,"eyebrow"))]'): set_inner(el, escaping.escape(value))
    for card, values in zip(select(doc, '.capability-grid article'), c['cards']):
        set_text(card, 'h3', values[0]); set_text(card, 'p', values[1]); set_text(card, 'li', values[2:])
    for card, values in zip(select(doc, '.result-copy'), c['projects']):
        set_text(card, '.project-type', values[0])
        set_inner(card.xpath('./p[not(@class="project-type")]')[0], escaping.escape(values[1]))
        set_text(card, '.result-list span', values[2:5]); set_text(card, '.project-link', values[5])
    set_text(select(doc, '.result-copy')[2], 'h3', c['visual'][7])
    for i, card in enumerate(select(doc, '.process-grid article')):
        set_text(card, 'h3', c['process'][3+i*2]); set_text(card, 'p', c['process'][4+i*2])

def build(node):
    data = json.loads(subprocess.check_output([node, str(ROOT/'scripts/export-translations.cjs')], encoding='utf-8'))
    sources = {page: (ROOT/(page+'.html')).read_text(encoding='utf-8') for page in PAGES}
    for page, source in sources.items():
        for lang in LANGS:
            doc = html.document_fromstring(source)
            doc.set('lang', lang)
            if page == 'index': translate_home(doc, data['home'][lang])
            for el in doc.xpath('//*[@data-i18n]'):
                value = data['translations'][lang].get(el.get('data-i18n'))
                if value: set_inner(el, value)
            if page in LEGAL:
                set_inner(select(doc, '.legal-main')[0], data['legal'][lang]['imprint' if page == 'impressum' else 'privacy'])
                for key, value in zip(('tagline','copyright','legal','privacy','top'), data['home'][lang]['footer']):
                    for el in doc.xpath('//*[@data-footer="'+key+'"]'): set_inner(el, escaping.escape(value))
            set_text(doc, '.menu-toggle', {'en':'Menu','sr':'Meni','de':'Menü'}[lang])
            for el in select(doc, '.language-switch'): el.set('aria-label', {'en':'Language','sr':'Jezik','de':'Sprache'}[lang])
            title, desc = HOME[lang] if page == 'index' else (CASES if page in CASES else LEGAL)[page][lang]
            if page != 'index': title += ' | Torlac Solutions'
            doc.find('head/title').text = title
            for meta in doc.xpath('//meta'):
                key = meta.get('name') or meta.get('property')
                if key in ('description','og:description','twitter:description'): meta.set('content', desc)
                if key in ('og:title','twitter:title'): meta.set('content', title)
                if key == 'og:url': meta.set('content', url(page,lang))
            doc.xpath('//link[@rel="canonical"]')[0].set('href',url(page,lang))
            for link in doc.xpath('//link[@hreflang]'): link.getparent().remove(link)
            for alternate in (*LANGS, 'x-default'):
                etree.SubElement(doc.find('head'), 'link', rel='alternate', hreflang=alternate, href=url(page, 'en' if alternate=='x-default' else alternate))
            for script in doc.xpath('//script[@type="application/ld+json"]'):
                graph = json.loads(script.text)
                for entry in graph.get('@graph', []):
                    if entry.get('@type') in ('WebPage','CreativeWork'):
                        entry['name'] = title if entry['@type']=='WebPage' else title.split(' | ')[0]
                        entry['description'] = desc; entry['inLanguage'] = lang
                        for key in ('@id','url'):
                            if key in entry: entry[key] = entry[key].replace(url(page,'en'),url(page,lang))
                        for key in ('mainEntity','mainEntityOfPage'):
                            if key in entry: entry[key]['@id']=entry[key]['@id'].replace(url(page,'en'),url(page,lang))
                    if entry.get('@type') == 'WebSite': entry['inLanguage'] = list(LANGS)
                script.text = '\n'+json.dumps(graph,ensure_ascii=False,indent=2)+'\n'
            # Use crawlable links with the same classes and styling as the old controls.
            for el in doc.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," language-switch ")]/*'):
                target = el.get('data-lang') or el.get('data-legal-lang') or el.get('data-site-lang')
                if target not in LANGS: continue
                el.tag='a'; el.attrib.clear(); el.set('data-site-lang',target)
                el.set('href','./'+filename(page,target)); el.set('hreflang',target)
                if target == lang: el.set('class','is-active'); el.set('aria-current','page')
            for el in doc.xpath('//a[@href]'):
                if el.get('data-site-lang'): continue
                href=el.get('href')
                for name in PAGES:
                    href=re.sub(r'^(\./)?'+re.escape(name)+r'(?:-sr|-de)?\.html(?=[?#]|$)', './'+filename(name,lang), href)
                el.set('href',href)
            for el in doc.xpath('//script[@src] | //link[@rel="stylesheet"]'):
                key = 'src' if el.tag=='script' else 'href'
                el.set(key, re.sub(r'\?v=[^#]*', '?v=seo-20260912', el.get(key)))
            (ROOT/filename(page,lang)).write_text('<!doctype html>\n'+html.tostring(doc,encoding='unicode',method='html')+'\n',encoding='utf-8')
    sitemap=etree.Element('urlset',nsmap={None:'http://www.sitemaps.org/schemas/sitemap/0.9'})
    for page in PAGES:
        for lang in LANGS: etree.SubElement(etree.SubElement(sitemap,'url'),'loc').text=url(page,lang)
    (ROOT/'sitemap.xml').write_bytes(etree.tostring(sitemap,encoding='UTF-8',xml_declaration=True,pretty_print=True))
    print('Generated 21 static pages and sitemap; original sections and asset paths retained.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--node',default='node')
    build(parser.parse_args().node)
