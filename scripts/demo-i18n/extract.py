import re,sys,json
# candidate human-text segments bounded by > ' " ` } on the left and < ' " ` $ on the right
SEG=re.compile(r"(?<=[>'\"`}])([^<>'\"`{}$\n]*?[A-Za-zČĆŽŠĐčćžšđÄÖÜäöüß][^<>'\"`{}$\n]*?)(?=[<'\"`$])")
def regions(s):
    # skip <style> blocks and embedded qrcode library
    skip=[(m.start(),m.end()) for m in re.finditer(r'<style.*?</style>',s,re.S)]
    q=s.find('qrcode-generator 1.4.4')
    if q>=0:
        e=s.find('</script>',q); skip.append((q,e))
    return skip
def segments(s):
    skip=regions(s); out=[]
    for m in SEG.finditer(s):
        if any(a<=m.start()<b for a,b in skip): continue
        t=m.group(1).strip()
        if len(t)<2: continue
        if not re.search(r'[A-Za-zČĆŽŠĐčćžšđäöüß]{2}',t): continue
        if re.fullmatch(r'[a-z0-9_.#:\-\[\]=()/ ]+',t) and ' ' not in t.strip(): continue   # identifiers/classes/selectors
        if re.fullmatch(r'[a-z][a-zA-Z0-9]*(\.[a-zA-Z0-9]+)+',t): continue
        if re.search(r'(^|\s)(function|return|const|let|var|=>|===|\.querySelector|document\.|window\.)',t): continue
        if re.fullmatch(r'[\w-]+(\s+[\w-]+)*',t) and t==t.lower() and not re.search('[čćžšđäöüß]',t) and len(t.split())<=3 and '-' in t: continue
        out.append(t)
    seen=[];[seen.append(x) for x in out if x not in seen]
    return seen
if __name__=='__main__':
    s=open(sys.argv[1],encoding='utf-8').read()
    segs=segments(s)
    json.dump(segs,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print(sys.argv[1],len(segs),sum(map(len,segs)))
