"""Generate the public page and CV from exactly the same two data files."""
import base64, html, json, shutil
from pathlib import Path
from urllib.parse import quote_plus
from string import Template
from cv import generate

ROOT=Path(__file__).resolve().parent
def read(path): return (ROOT/path).read_text(encoding='utf-8-sig')
def e(value): return html.escape(str(value), quote=True)
p=json.loads(read('profile.json'))
papers=json.loads(read('publications.json'))
papers.sort(key=lambda a:-a['year'])
byid={a.get('scholar') or a['doi']:a for a in papers}
assert len(byid)==len(papers), 'Repeated publication key'
asset_dir=ROOT/'assets' if (ROOT/'assets').is_dir() else ROOT
for a in papers:
    assert p['name'] in a['authors'] and a['title'] and a['venue'], a
    if not isinstance(a.get('corresponding',False),bool):
        raise ValueError('Use true or false for corresponding: '+a['title'])
    a['source']=(p['scholar']+'&view_op=view_citation&citation_for_view='+p['scholar'].split('user=')[-1]+':'+a['scholar']
                 if a.get('scholar') else 'https://scholar.google.com/scholar?q='+quote_plus('"'+a['title']+'"'))
    a['link']='https://doi.org/'+a['doi'] if a.get('doi') else ('https://arxiv.org/abs/'+a['arxiv'] if a.get('arxiv') else a.get('record',a['source']))
    if a.get('figure'): assert (asset_dir/a['figure']).is_file()
dst=ROOT/'public'
dst.mkdir(exist_ok=True)
(dst/'assets').mkdir(exist_ok=True)
for asset in ['portrait.png']+[a['figure'] for a in papers if a.get('figure')]:
    assert Path(asset).name==asset
    shutil.copyfile(asset_dir/asset,dst/'assets'/asset)
generate(p,papers,dst/'CV.pdf')
def link(url,label,style=''):
    return f'<a href="{e(url)}" class="{style}" target="_blank" rel="noopener">{label}</a>'
def names(x):
    mark='<sup class="corr" title="Corresponding author" aria-label="Corresponding author">*</sup>' if x.get('corresponding') else ''
    authors=e(x['authors']).replace(e(p['name']),'<strong>'+e(p['name'])+mark+'</strong>')
    if authors.count(',')>11:
        a=authors.split(', ')
        return ', '.join(a[:3])+', …, '+next(i for i in a[3:] if '<strong>' in i)+', …' if '<strong>' not in ','.join(a[:3]) else ', '.join(a[:4])+', et al.'
    return authors
def pub(a):
    rank=a.get('rank',0)
    img=''
    if a.get('figure'):
        img=f'<button class="thumb" aria-label="Enlarge figure for {e(a["title"])}"><img loading="lazy" alt="{e(a["summary"])}" src="assets/{e(a["figure"])}"></button>'
    tag=('<span>'+('IEEE ' if a['venue'] in ('TIP','TCSVT','TPAMI','TMM','TIFS') else '')+e(a['venue'])+' '+str(a['year'])+'</span>')
    if 'online' in a: tag+=' <small>Online '+str(a['online'])+'</small>'
    if 'note' in a: tag+=' <small>'+e(a['note'])+'</small>'
    links=[]
    if a.get('arxiv'): links.append(link('https://arxiv.org/pdf/'+a['arxiv'],'PDF'))
    if a.get('doi'): links.append(link(a['link'],'DOI'))
    elif a.get('record') and a['venue']!='arXiv': links.append(link(a['record'],'DBLP'))
    for k,label in [('code','Code'),('dataset','Dataset'),('project','Project')]:
        if a.get(k): links.append(link(a[k],label,k))
    links.append(link(a['source'],'Scholar'+(' · '+str(a['citations'])+' citations' if a.get('citations') else '')))
    summary='<p class="summary">'+e(a['summary'])+'</p>' if a.get('summary') else ''
    return f'''<article data-year="{a['year']}" data-rank="{rank}" data-count="{a.get('citations',0)}" data-pre="{int(a['venue']=='arXiv')}" data-names="{e(a['authors'])}" data-alt="{e(a.get('alternate',''))}">
    {img}<div class="paper"><div class="venue">{tag}</div><h3>{link(a.get('title_url',a['link']),e(a['title']))}</h3>
    <div class="authors">{names(a)}</div><div class="links">{''.join(links)}</div>{summary}</div></article>'''
def rows(k):
    return ''.join('<li><time>'+e(x[0])+'</time><div><strong>'+e(x[1])+'</strong> <span>'+e(x[2])+'</span>'+('<small>Advisor · '+e(x[3])+'</small>' if len(x)>3 and x[3] else '')+'</div></li>' for x in p[k])
order=sorted(papers,key=lambda a:a.get('rank',999))
news=''.join('<li><time>'+e(t)+'</time>'+link(byid[k]['link'],e(label))+'</li>' for t,label,k in p['news'])
role,university=p['appointments'][0][1:]
page=Template(read('template.html')).substitute(**{k:e(v) for k,v in p.items() if isinstance(v,str)},role=e(role),university=e(university),newslist=news,pubs='\n'.join(map(pub,order)),years=''.join(f'<option>{y}</option>' for y in sorted({x['year'] for x in papers},reverse=True)),total=len(papers),positions=rows('appointments'),degrees=rows('education'),honors=rows('awards'),services=''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k,v in p['service']),styles=read('style.css'),script=read('main.js'))
(dst/'index.html').write_text(page,encoding='utf8')
print(f'Built {len(papers)} publications and CV in {dst}')
if __name__=='__main__':
    import sys
    if '--standalone' in sys.argv:
        for file in [*sorted((dst/'assets').glob('*')),dst/'CV.pdf']:
            mime={'.jpg':'image/jpeg','.png':'image/png','.svg':'image/svg+xml','.pdf':'application/pdf'}[file.suffix]
            page=page.replace('"'+file.relative_to(dst).as_posix()+'"','"data:'+mime+';base64,'+base64.b64encode(file.read_bytes()).decode()+'"')
        (ROOT/'Baoliang-Chen.html').write_text(page,encoding='utf8')

