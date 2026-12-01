"""Build translated copies of the demo sites.

python scripts/demo-i18n/build.py
Each <demo>.json holds {"src": source language, "seg": {index: [lang1, lang2]}, "raw": [[find, lang1, lang2]]}.
Indexes refer to the text segments that extract.py finds in the source file, so edit
translations together with the source and re-check with --list <demo>.
"""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from extract import SEG,regions,segments
ROOT=Path(__file__).resolve().parents[2]
CASES={'kod-zore':None,'ognjiste':None,'salon-stil':None,'agro':None,'planinska-apoteka':None,'orbit-coffee':None,
 'obsidian-detailing':None,'forma-fitness':None,'slotly':None,'hospitality':None,'grouporder':None}
SUFFIX={'sr':'','en':'-en','de':'-de'}
def out_name(lang): return 'index'+SUFFIX[lang]+'.html'
def build(name):
    cfg=json.loads((Path(__file__).parent/(name+'.json')).read_text(encoding='utf-8'))
    src=cfg.get('src','sr'); targets=[l for l in ('en','de','sr') if l!=src][:2] if src!='sr' else ['en','de']
    if src=='de': targets=['sr','en']
    srcfile=ROOT/'demos'/name/out_name(src)
    s=srcfile.read_text(encoding='utf-8')
    segs=segments(s)
    for ti,lang in enumerate(targets):
        table={segs[int(i)]:v[ti] for i,v in cfg['seg'].items()}
        skip=regions(s)
        def rep(m):
            if any(a<=m.start()<b for a,b in skip): return m.group(0)
            raw=m.group(1); t=raw.strip()
            if t in table:
                lead=raw[:len(raw)-len(raw.lstrip())]; trail=raw[len(raw.rstrip()):]
                return lead+table[t]+trail
            return raw
        o=SEG.sub(rep,s)
        for r in cfg.get('raw',[]):
            if r[0] not in o: print('  raw not found:',name,lang,r[0][:50])
            o=o.replace(r[0],r[1+ti])
        o=re.sub(r'<html lang="[a-z]+"','<html lang="%s"'%lang,o,count=1)
        # per-language storage so saved demo data never mixes languages
        for k in cfg.get('storage',[]):
            q=k[0] if k[0] in '\'"' else ''
            o=o.replace(k,(k[:-1]+'-'+lang+q) if q else k+'-'+lang)
        # links back to the portfolio follow the language
        def back(m): return '../../'+m.group(1)+('' if lang=='en' else '-'+lang)+'.html'
        o=re.sub(r'\.\./\.\./(index|torlacworks|alpenchalets-flachau|flachauer-gutshof|farm-workforce-revenue|hospitality-operations)(?:-sr|-de)?\.html',back,o)
        (ROOT/'demos'/name/out_name(lang)).write_text(o,encoding='utf-8')
    # source file's own back links stay as they are
    print(name,'->',', '.join(out_name(l) for l in targets))
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[1]=='--list':
        s=(ROOT/'demos'/sys.argv[2]/'index.html').read_text(encoding='utf-8') if (ROOT/'demos'/sys.argv[2]/'index.html').exists() else (ROOT/'demos'/sys.argv[2]/'index-de.html').read_text(encoding='utf-8')
        for i,t in enumerate(segments(s)): print(f'{i}|{t}')
    else:
        for n in (sys.argv[1:] or [p.stem for p in Path(__file__).parent.glob('*.json')]): build(n)
