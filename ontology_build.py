"""Build-time public terminology imports. No patient data. Python is only used on CI."""
import csv, io, json, re, sys, hashlib, urllib.request, datetime, xml.etree.ElementTree as ET
from pathlib import Path
HPO='https://github.com/obophenotype/human-phenotype-ontology/releases/latest/download/'
IT='https://raw.githubusercontent.com/obophenotype/hpo-translations/main/babelon/'
ORPHA='https://www.orphadata.com/data/xml/'

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ClinicalDataStudio/0.2 terminology build'}),timeout=120) as r:
        raw=r.read(150_000_001)
        if len(raw)>150_000_000: raise ValueError('Dataset exceeds limit')
        return raw, r.geturl(), hashlib.sha256(raw).hexdigest()

def unique(xs): return list(dict.fromkeys(x.strip() for x in xs if x and x.strip()))

def hpo_parse(raw):
    text=raw.decode('utf-8-sig'); terms={}
    version=re.search(r'^data-version:\s*(.+)$',text,re.M)
    for block in re.split(r'^\[Term\]\s*$',text,flags=re.M)[1:]:
        block=block.split('\n[Typedef]')[0]
        fields={}
        for line in block.splitlines():
            if ': ' in line:
                k,v=line.split(': ',1); fields.setdefault(k,[]).append(v)
        code=fields.get('id',[''])[0]
        if not re.fullmatch(r'HP:\d+',code) or fields.get('is_obsolete')==['true'] or not fields.get('name'): continue
        label=fields['name'][0]
        synonyms=[]
        for s in fields.get('synonym',[]):
            m=re.match(r'^"((?:\\.|[^"\\])*)"\s+EXACT\b',s)
            if m: synonyms.append(m[1].replace('\\"','"').replace('\\\\','\\'))
        terms[code]={'label':label,'aliases':unique([label,*synonyms]),'parents':[x.split()[0] for x in fields.get('is_a',[])], 'alt_ids':fields.get('alt_id',[])}
    children={}
    for code,d in terms.items():
        for p in d['parents']:children.setdefault(p,[]).append(code)
    descendants=set(); todo=['HP:0000118']
    while todo:
        code=todo.pop()
        if code in descendants:continue
        descendants.add(code);todo.extend(children.get(code,[]))
    for c,d in terms.items():d['auto']=c in descendants and c!='HP:0000118'
    return terms,version.group(1).strip() if version else 'unknown'

def translations(raw,terms):
    count=0
    for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'):
        code=row.get('subject_id','').replace('http://purl.obolibrary.org/obo/HP_','HP:')
        pred=row.get('predicate_id',''); value=row.get('translation_value','').strip()
        if code in terms and value and (pred.endswith('label') or pred.endswith('exactSynonym') or pred.endswith('hasExactSynonym')):
            if pred.endswith('label'):terms[code]['labelIt']=value
            if value not in terms[code]['aliases']:terms[code]['aliases'].append(value);count+=1
    return count

def orphan_parse(raw):
    root=ET.fromstring(raw);out={}
    # Strip namespaces, retain only the nomenclature (no ICD mapping or clinical data).
    for e in root.iter(): e.tag=e.tag.rsplit('}',1)[-1]
    for d in root.iter('Disorder'):
        code=d.findtext('OrphaCode') or d.findtext('ORPHAcode')
        label=d.findtext('Name') or d.findtext('PreferredTerm')
        if not code or not code.strip().isdigit() or not label:continue
        synonyms=[s.text for s in d.findall('./SynonymList/Synonym')]
        status=d.findtext('./DisorderStatus/Name') or ''
        if any(x in status.lower() for x in ['obsolete','deprecated','inactive','obsolète','obsoleto']):continue
        out['ORPHA:'+code.strip()]={'label':label.strip(),'aliases':unique([label,*synonyms])}
    version=root.get('date') or root.get('version') or root.findtext('Date') or root.findtext('Version') or 'see source hash'
    return out,version

def annotations(raw):
    text=raw.decode('utf-8-sig'); result={}
    for line in text.splitlines():
        if not line.startswith('ORPHA:'):continue
        p=line.split('\t')
        if len(p)<8 or not re.fullmatch(r'HP:\d+',p[3]):continue
        result.setdefault(p[0],[]).append({'code':p[3],'negated':p[2]=='NOT','frequency':p[7],'reference':p[4],'onset':p[6]})
    return result

def build(dest):
    out={'entries':[],'associations':{},'sources':{},'built':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    def run(name,url,parser,min_count):
        try:
            raw,actual,sha=get(url); data,version=parser(raw); count=len(data)
            if count<min_count:raise ValueError(f'Unexpected record count {count}')
            out['sources'][name]={'status':'ok','url':url,'resolved':actual,'sha256':sha,'version':version,'count':count}
            print(name,count,version,flush=True);return data
        except Exception as e:
            out['sources'][name]={'status':'failed','url':url,'error':str(e)[:300]};print('::warning::'+name+': '+str(e),flush=True);return {}
    hp=run('HPO',HPO+'hp.obo',hpo_parse,10000)
    for f in ['hp-it.babelon.tsv','hp-it.synonyms.tsv']:
        if not hp:break
        try:
            raw,actual,sha=get(IT+f); n=translations(raw,hp)
            if n==0:raise ValueError('No translations matched current terms')
            out['sources'][f]={'status':'ok','url':IT+f,'sha256':sha,'version':'main snapshot','count':n}
        except Exception as e:out['sources'][f]={'status':'failed','url':IT+f,'error':str(e)[:300]};print('::warning::'+f+': '+str(e),flush=True)
    for c,d in hp.items():out['entries'].append(dict(category='Fenotipo',system='HPO',code=c,label=d['label'],labelIt=d.get('labelIt',''),aliases=d['aliases'],auto=d['auto'],parents=d['parents'],alt_ids=d['alt_ids']))
    en=run('ORPHA EN',ORPHA+'en_product1.xml',orphan_parse,8000)
    it=run('ORPHA IT',ORPHA+'it_product1.xml',orphan_parse,8000)
    for c in sorted(en.keys()|it.keys()):
        a=en.get(c,{});b=it.get(c,{})
        out['entries'].append(dict(category='Diagnosi',system='ORPHA',code=c,label=b.get('label') or a['label'],aliases=unique(a.get('aliases',[])+b.get('aliases',[])),auto=True))
    assoc=run('HPOA ORPHA',HPO+'phenotype.hpoa',lambda r:(annotations(r),'HPO release; ORPHA rows only'),1000)
    out['associations']=assoc
    # JSON as same-origin script avoids network API connections at clinical runtime.
    dest=Path(dest);dest.write_text('window.CDS_ONTOLOGIES='+json.dumps(out,ensure_ascii=True,separators=(',',':'))+';\n',encoding='utf-8')
    print('Terminology bundle:',len(out['entries']),'entries;',len(assoc),'disease associations',flush=True)

if __name__=='__main__':build(sys.argv[1])
