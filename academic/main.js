const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const list=$('#papers'), papers=$$('article'), tabs=$$('.tabs button'), search=$('input'), year=$('#year'), sort=$('#sort');
let mode='selected';
$('#code-count').textContent=$$('article a.code').length;
function render(){
  $('#pubtitle').textContent=({selected:'Selected Publications',all:'All Publications',pre:'Preprints',code:'Papers with Code'})[mode];
  const q=search.value.trim().toLowerCase().split(/\s+/);
  tabs.forEach(t=>t.setAttribute('aria-pressed', t.dataset.mode===mode));
  list.classList.toggle('archive',mode!=='selected');
  const key=mode==='selected'?'rank':sort.value==='year'?'year':'count';
  const sorted=papers.slice().sort((a,b)=> (a.dataset[key]-b.dataset[key])*(mode==='selected'?1:-1));
  let n=0;
  for(const row of sorted){
    const data=row.dataset;
    const match=mode==='selected'?+data.rank>0:mode==='all'||(mode==='code'?!!row.querySelector('a.code'):data.pre==='1');
    const resources=Array.from(row.querySelectorAll('.code,.dataset,.project'),a=>a.href).join(' ');
    const haystack=[data.names,data.alt,resources,row.querySelector('h3').textContent,row.querySelector('.venue').textContent,row.querySelector('.summary')?.textContent].join(' ').toLowerCase();
    row.hidden=!(match&&(!year.value||year.value===data.year)&&q.every(k=>haystack.includes(k)));
    if(!row.hidden)n++;
    list.append(row);
  }
  $('#all').hidden=mode==='all';$('#empty').hidden=!!n;$('#results').textContent=n+(n===1?' publication':' publications');
}
function switchTo(view){mode=view;search.value=year.value='';sort.value='year';render()}
tabs.forEach(t=>t.onclick=()=>switchTo(t.dataset.mode));
[search,year,sort].forEach(control=>control.oninput=()=>{if(mode==='selected')mode='all';render()});
$('#reset').onclick=()=>switchTo('all');
$('#all').onclick=()=>{switchTo('all');$('#publications').scrollIntoView();tabs[1].focus({preventScroll:true})};
$$('.jump [data-view]').forEach(a=>a.onclick=()=>{switchTo(a.dataset.view);$('#publications').scrollIntoView()});
const dlg=$('dialog');
$$('.thumb').forEach(btn=>btn.onclick=()=>{
 const img=btn.querySelector('img');$('#figtitle').textContent=btn.parentElement.querySelector('h3').textContent;
 $('dialog img').src=img.src;$('dialog img').alt=img.alt;$('dialog p').textContent=img.alt;dlg.showModal();
});
$('#close').onclick=()=>dlg.close();dlg.onclick=e=>{if(e.target===dlg)dlg.close()};
function menu(on){$('nav').classList.toggle('open',on);$('#menu').setAttribute('aria-expanded',on);$('#menu').textContent=on?'×':'☰'}
$('#menu').onclick=()=>menu(!$('nav').classList.contains('open'));
document.addEventListener('click',e=>{if(!e.target.closest('#menu'))menu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu(false)});
const nav=$$('nav a'),sections=nav.map(l=>$(l.hash));
function highlight(){
 let pos=0;
 sections.forEach((el,i)=>{if(el.getBoundingClientRect().top<130)pos=i});
 if(innerHeight+scrollY>=document.documentElement.scrollHeight-6)pos=nav.length-1;
 nav.forEach((l,i)=>l.classList.toggle('active',i===pos));
}
addEventListener('scroll',highlight,{passive:true});render();highlight();
