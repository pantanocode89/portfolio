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
PAGES = ('index', 'torlacworks', 'torlacworks-app', 'alpenchalets-flachau', 'flachauer-gutshof',
         'farm-workforce-revenue', 'hospitality-operations', 'impressum', 'datenschutz')
HOME = {
 'en': ('Custom Web Development & Business Software | Torlac Solutions', 'Custom websites, e-commerce stores and business applications by Miloš Pantić. Explore software for hospitality, tourism and agriculture.'),
 'sr': ('Izrada sajtova i web aplikacija po meri | Torlac Solutions', 'Izrada web sajtova, internet prodavnica i poslovnih aplikacija po meri. Torlac Solutions razvija rešenja za turizam, ugostiteljstvo i poljoprivredu.'),
 'de': ('Webentwicklung & individuelle Software | Torlac Solutions', 'Individuelle Websites, Onlineshops und Geschäftsanwendungen von Miloš Pantić. Digitale Lösungen für Hotels, Tourismus und Landwirtschaft.')
}
CASES = {
 'torlacworks-app': {
  'en': ('TorlacWorks for Contractors: Free 14-Day Trial', 'Try TorlacWorks free for 14 days: measurements, prices, Viber offers, payments and schedule for contractors, on your phone and offline.'),
  'sr': ('TorlacWorks za majstore: 14 dana besplatno', 'Probajte TorlacWorks 14 dana besplatno: mere, cene, ponude na Viber, uplate i raspored radova za majstore, na telefonu i bez interneta.'),
  'de': ('TorlacWorks für Handwerker: 14 Tage kostenlos', 'TorlacWorks 14 Tage kostenlos testen: Aufmaß, Preise, Angebote per Viber, Zahlungen und Zeitplan für Handwerker, am Handy und offline.')},
 'torlacworks': {
  'en': ('TorlacWorks: App for Contractors', 'TorlacWorks is a mobile app for contractors: clients, measurements, prices, PDF offers, payments and schedule, working even offline.'),
  'sr': ('TorlacWorks: Aplikacija za majstore', 'TorlacWorks je mobilna aplikacija za majstore: mušterije, mere, cene, PDF ponude, uplate i raspored, radi i bez interneta.'),
  'de': ('TorlacWorks: App für Handwerker', 'TorlacWorks ist eine mobile App für Handwerker: Kunden, Aufmaß, Preise, PDF-Angebote, Zahlungen und Zeitplan, auch offline.')},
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

def apply_site_copy(doc, c):
    """Fill elements marked data-t / data-t-href / data-t-alt / data-t-aria from site-copy.js."""
    for el in doc.xpath('//*[@data-t]'):
        value = c.get(el.get('data-t'))
        if value is not None: set_inner(el, value)
    for attr, target in (('data-t-href', 'href'), ('data-t-alt', 'alt'), ('data-t-aria', 'aria-label')):
        for el in doc.xpath('//*[@' + attr + ']'):
            value = c.get(el.get(attr))
            if value is not None: el.set(target, value)

def build(node):
    data = json.loads(subprocess.check_output([node, str(ROOT/'scripts/export-translations.cjs')], encoding='utf-8'))
    sources = {page: (ROOT/(page+'.html')).read_text(encoding='utf-8') for page in PAGES}
    for page, source in sources.items():
        for lang in LANGS:
            doc = html.document_fromstring(source)
            doc.set('lang', lang)
            apply_site_copy(doc, data['site'][lang])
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
            # demo sites and their screenshots follow the page language
            for el in doc.xpath('//a[@href]'):
                m=re.match(r'^\./demos/([\w-]+)/index(?:-en|-de)?\.html(#.*)?$', el.get('href'))
                if m:
                    name=('index' if lang=='sr' else 'index-'+lang)+'.html'
                    if not (ROOT/'demos'/m.group(1)/name).exists(): name='index.html'
                    el.set('href','./demos/'+m.group(1)+'/'+name+(m.group(2) or ''))
            for el in doc.xpath('//img[@src]'):
                el.set('src', re.sub(r'-demo-(sr|en|de)\.webp$', '-demo-'+lang+'.webp', el.get('src')))
            for el in doc.xpath('//script[@src] | //link[@rel="stylesheet"]'):
                key = 'src' if el.tag=='script' else 'href'
                el.set(key, re.sub(r'\?v=[^#]*', '?v=seo-20260912', el.get(key)))
            (ROOT/filename(page,lang)).write_text('<!doctype html>\n'+html.tostring(doc,encoding='unicode',method='html')+'\n',encoding='utf-8')
    sitemap=etree.Element('urlset',nsmap={None:'http://www.sitemaps.org/schemas/sitemap/0.9'})
    for page in PAGES:
        for lang in LANGS: etree.SubElement(etree.SubElement(sitemap,'url'),'loc').text=url(page,lang)
    (ROOT/'sitemap.xml').write_bytes(etree.tostring(sitemap,encoding='UTF-8',xml_declaration=True,pretty_print=True))
    print(f'Generated {len(PAGES)*len(LANGS)} static pages and sitemap; original sections and asset paths retained.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--node',default='node')
    build(parser.parse_args().node)
