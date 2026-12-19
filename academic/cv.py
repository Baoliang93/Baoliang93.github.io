"""Typeset the CV with measured rows and balanced, unbroken publication entries."""
from xml.sax.saxutils import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from functools import lru_cache
W,H=A4
L=43;R=W-L;B=50
ink='#173753'; burgundy='#86263d'; muted='#43596b'; pale='#b8d3eb'
def generate(p,works,path):
    c=Canvas(str(path),pagesize=A4,invariant=True)
    c.setTitle(p['name']+' | Curriculum Vitae');c.setAuthor(p['name'])
    def text(x,y,s,size=10,font='Helvetica',color=ink,right=False,url=None):
        c.setFont(font,size);c.setFillColor(HexColor(color))
        (c.drawRightString if right else c.drawString)(x,y,s)
        if url:
            width=c.stringWidth(s,font,size); x-=width if right else 0
            c.linkURL(url,(x,y-3,x+width,y+size),relative=0,thickness=0)
    def line(y):
        c.setStrokeColor(HexColor(pale));c.setLineWidth(.65);c.line(L,y,R,y)
    def block(x,y,s,size=10,leading=13,color=muted,font='Helvetica',draw=True):
        par=Paragraph(s,ParagraphStyle('cv',fontName=font,fontSize=size,leading=leading,textColor=HexColor(color)))
        h=par.wrap(R-x,H)[1]
        if draw:par.drawOn(c,x,y-h)
        return y-h
    def header(title):
        text(L,H-40,p['name'],11,'Helvetica-Bold')
        text(R,H-40,title.upper(),9,'Helvetica-Bold',burgundy,True);line(H-50)
        return H-67
    def end():
        line(40);text(L,25,'Curriculum Vitae    /    '+p['name'],8.7,color=muted)
        text(R,25,p['updated']+'      /      '+str(c.getPageNumber()).zfill(2),8.7,color=muted,right=True)
        c.showPage()
    def section(y,label):
        text(L,y-15,label,17,'Times-Bold');line(y-21);return y-31
    def ensure(y,h,title):
        if y-h<B:
            end();return section(header('Curriculum Vitae'),title+' (continued)')
        return y
    text(L,H-61,p['name'],31,'Times-Bold')
    text(R,H-55,'CURRICULUM VITAE',10,'Helvetica-Bold',burgundy,True)
    _,role,place=p['appointments'][0]
    text(L,H-83,role+'  |  '+p['department']+'  |  '+place,10.6)
    x=L
    for title,url in [(p['email'],'mailto:'+p['email']),('Google Scholar',p['scholar']),('DBLP',p['dblp']),('ORCID',p['orcid']),('GitHub',p['github']),('CityUHK',p['cityu'])]:
        text(x,H-102,title,9.6,'Helvetica-Bold',burgundy,url=url)
        x+=c.stringWidth(title,'Helvetica-Bold',9.6)+18
    y=section(H-119,'Research Interests')
    y=block(L,y,escape(p['research']),10.2,13.2)-8
    for key,title in [('appointments','Academic Appointments'),('education','Education'),('awards','Honors and Awards')]:
        award=key=='awards'
        y=section(ensure(y,75,title),title)
        for j,(date,a,b,*rest) in enumerate(p[key]):
            desc='<b>'+escape(a)+'</b>  ·  '+escape(b)
            if rest and rest[0]:desc+='<br/>Advisor: '+escape(rest[0])
            if key=='education' and j==0:desc+='<br/>Dissertation: <i>'+escape(p['thesis'])+'</i>'
            x=L+(55 if award else 108)
            size=9.35 if award else 9.65
            h=-block(x,0,desc,size,11.6,draw=False)
            y=ensure(y,h+2,title)
            text(L,y-10,date,9.1,'Helvetica-Bold',burgundy)
            y=block(x,y,desc,size,11.6,ink)-(5.4 if award else 6.5)
        y-=6
    for key,title in [('service','Professional Service')]:
        heights=[-block(L+147,0,escape(b),9.5,12,draw=False)+4 for a,b in p[key]]
        if y-31-sum(heights)<B and sum(heights)<H-160:
            # Reserve service for the last page if it cannot fit on the first.
            reserve=sum(heights)+45
        else:reserve=0
    def service(y):
        y=section(ensure(y,70,'Professional Service'),'Professional Service')
        for (a,b),h in zip(p['service'],heights):
            y=ensure(y,h,'Professional Service')
            text(L,y-9,a,9.3,'Helvetica-Bold',burgundy)
            y=block(L+147,y,escape(b),9.5,12)-4
        return y
    if not reserve:y=service(y)
    end()
    def paper(y,num,a,draw):
        x=L+31
        if draw:text(L,y-10,f'{num:02d}',9.5,'Helvetica-Bold',burgundy)
        url=escape(a['link'],{'"':'&quot;'})
        y=block(x,y,'<a href="'+url+'">'+escape(a['title'])+'</a>',10.6,12.7,ink,'Helvetica-Bold',draw)-2
        mark=f'<font color="{burgundy}"><super rise="2" size="9">*</super></font>' if a.get('corresponding') else ''
        aut=escape(a['authors']).replace(escape(p['name']),'<b>'+escape(p['name']).replace(' ','&#160;')+mark+'</b>')
        y=block(x,y,aut,9.55,11.7,muted,draw=draw)-2
        label=a['venue'] if a['venue']!='arXiv' else 'arXiv:'+a['arxiv']
        if label in ('TPAMI','TIP','TCSVT','TMM','TIFS','TBC','TIM','MultiMedia'):label='IEEE '+label
        label+='   /   '+str(a['year'])
        if a.get('details'):label+='    ·    '+a['details']
        if a.get('note'):label+='   ·   '+a['note']
        if draw:
            text(x,y-9,label,9.2,'Helvetica-Bold',burgundy,url=a['link'])
            text(R,y-9,'Scholar',9.1,color=muted,right=True,url=a['source'])
            right=R-46
            for k,caption in [('dataset','Dataset'),('project','Project')]:
                if a.get(k):
                    text(right,y-9,caption,9.1,color=burgundy,right=True,url=a[k])
                    right-=43
        return y-12
    for pre,title in [(False,'Publications'),(True,'Preprints')]:
        items=[a for a in works if (a['venue']=='arXiv')==pre]
        if not items:continue
        sizes=[-paper(0,i,a,False) for i,a in enumerate(items)]
        n=len(items)
        space=H-67-58-B
        # Minimize page count, then spread remaining space across pages.
        @lru_cache(None)
        def split(i):
            if i==n:return 0,0,[]
            choices=[]
            for j in range(i+1,n+1):
                left=space-sum(sizes[i:j])-7*(j-i-1)-(reserve if pre and j==n else 0)
                if left<0:break
                np,cost,ranges=split(j)
                choices.append((np+1,cost+left**2,[(i,j)]+ranges))
            if not choices:raise ValueError('Entry too long for a page')
            return min(choices)
        for i,j in split(0)[2]:
            y=section(header('Curriculum Vitae'),title+(' (continued)' if i else ''))
            if any(a.get('corresponding') for a in items[i:j]):
                text(L,y-7,'* Corresponding author',9,'Helvetica-Bold',burgundy)
                text(R,y-7,'Titles link to the paper or bibliographic record.',9,color=muted,right=True)
            else:
                text(L,y-7,'Titles link to the paper or bibliographic record.',9,color=muted)
            y-=27
            available=space-(reserve if pre and j==n else 0)
            gap=min(22,(available-sum(sizes[i:j]))/max(1,j-i-1))
            for k in range(i,j):
                if k>i:y-=gap
                y=paper(y,k+1,items[k],True)
            if pre and j==n and reserve:y=service(y-14)
            assert y>=B-1,(title,y)
            end()
    if reserve and not any(a['venue']=='arXiv' for a in works):
        service(header('Curriculum Vitae'));end()
    c.save()

