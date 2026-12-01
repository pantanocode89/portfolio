"""Validate static SEO, language destinations and stable generation."""
import json
from pathlib import Path
from urllib.parse import urlsplit
from lxml import html, etree
from importlib.util import spec_from_file_location, module_from_spec

ROOT=Path(__file__).resolve().parent.parent
spec=spec_from_file_location('build_seo',ROOT/'scripts/build-seo.py')
config=module_from_spec(spec); spec.loader.exec_module(config)
titles=set()
for page in config.PAGES:
    for lang in config.LANGS:
        file=ROOT/config.filename(page,lang)
        doc=html.parse(str(file))
        assert doc.getroot().get('lang')==lang, file
        assert len(doc.xpath('//h1'))==1, file
        assert len(doc.xpath('//title'))==1, file
        title=doc.xpath('string(//title)')
        assert title not in titles, title
        titles.add(title)
        assert len(doc.xpath('//meta[@name="description"]'))==1, file
        desc=doc.xpath('//meta[@name="description"]')[0].get('content')
        assert 60<=len(desc)<=180, (file,len(desc))
        assert doc.xpath('//link[@rel="canonical"]')[0].get('href')==config.url(page,lang), file
        for key,value in [('title',title),('description',desc)]:
            assert doc.xpath('//meta[@property="og:'+key+'"]')[0].get('content')==value, file
            assert doc.xpath('//meta[@name="twitter:'+key+'"]')[0].get('content')==value, file
        alternates={x.get('hreflang'):x.get('href') for x in doc.xpath('//link[@hreflang]')}
        assert alternates=={l:config.url(page,'en' if l=='x-default' else l) for l in (*config.LANGS,'x-default')}, file
        assert len(doc.xpath('//a[@data-site-lang]'))==3, file
        for el in doc.xpath('//a[@href]'):
            href=urlsplit(el.get('href'))
            if not href.scheme and href.path.endswith('.html'):
                assert (ROOT/href.path.removeprefix('./')).exists(), (file,href.path)
                if not el.get('data-site-lang') and not href.path.startswith('./demos/'):
                    assert href.path.endswith(('-'+lang if lang!='en' else '')+'.html'), (file,href.path)
        for el in doc.xpath('//script[@type="application/ld+json"]'):
            graph=json.loads(el.text)
            for node in graph['@graph']:
                if node['@type']=='WebPage':
                    assert node['url']==config.url(page,lang), file
                    assert node['name']==title and node['description']==desc and node['inLanguage']==lang, file
        if page=='index':
            assert len(doc.xpath('//section'))==7, file
            assert len(doc.xpath('//*[contains(@class,"x-svc-grid")]/article'))==6, file
        assert not doc.xpath('//meta[@name="keywords"]'), file
sitemap=etree.parse(str(ROOT/'sitemap.xml'))
locations=sitemap.xpath('//*[local-name()="loc"]/text()')
assert set(locations)=={config.url(p,l) for p in config.PAGES for l in config.LANGS}
print(f'PASS: {len(config.PAGES)*len(config.LANGS)} pages; unique metadata, JSON-LD, reciprocal hreflang, internal links, language controls and sitemap.')
