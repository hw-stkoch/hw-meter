// Fills src/page.html with the texts of every language: node build.mjs
// A new language needs only one more file in src/text/, with its own "path".
// Texts with "draft": true are left out until someone has read them.
// For a preview, node build.mjs --drafts=ar,he builds the drafts of these languages too. Never put that on main.
import {readFileSync as read,writeFileSync,mkdirSync,readdirSync} from 'node:fs';
const page=read('src/page.html','utf8');
const partners=JSON.parse(read('src/partner.json','utf8'));
const font=JSON.parse(read('src/font.json','utf8'));
const rare=font.rest.replace(/U\+(\w+)-(\w+)/g,'\\u{$1}-\\u{$2}').replace(/U\+(\w+)/g,'\\u{$1}').replaceAll(',','');
const meter={font_start:font.start,font_all:font.all,font_grid:font.grid,font_range:font.range,font_rest:font.rest,rare,version:font.version,count:font.count,word_size:font.word_size,adv:JSON.stringify(font.adv)};
const wanted=(process.argv.find(a=>a.startsWith('--drafts='))??'').slice(9).split(',');
const all=readdirSync('src/text').filter(f=>f.endsWith('.json')).map(f=>({...JSON.parse(read('src/text/'+f,'utf8')),key:f.slice(0,-5)})).filter(t=>!t.draft||wanted.includes(t.key)).sort((a,b)=>(a.path>b.path)-(a.path<b.path));
// Latin names from A to Z, then Greek and Cyrillic
const names=[...all].sort((a,b)=>a.name.localeCompare(b.name,'en'));
const attr=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;');
const alternates=[...all.map(t=>[t.lang,t.path]),['x-default','/']].map(([l,p])=>`<link rel="alternate" hreflang="${l}" href="https://meter.sarl${p}">`).join('\n');
// Languages whose letters come from a partner font, see tools/partner.py. The menu gets their names only.
const nameFaces=all.filter(t=>partners[t.key]).map(t=>partners[t.key].name+'\n').join('');
for(const t of all){
  const p=partners[t.key];
  const late=JSON.stringify(t).match(RegExp(`[${rare}]`,'gu'));
  if(late)throw Error(`${t.key}: ${[...new Set(late)].join(' ')} not in the first font file, run tools/webfont.py`);
  const keys={...t,...meter,dir:t.dir?` dir="${t.dir}"`:'',
    faces:nameFaces+(p?p.face+'\n':''),family:p?'Partner,':'',
    preload:p?`<link rel="preload" href="${p.url}" as="font" type="font/woff2" crossorigin>\n${p.css?`<link rel="stylesheet" href="${p.css}">\n`:''}`:'',
    style:p?`.feat span{text-align:start}[dir=rtl] .feat span{text-align:right}[dir=rtl] .row[dir=ltr]{justify-content:flex-end}[dir=rtl] footer div{margin:0}.weights span,.grow{line-height:1.35}[dir=rtl] .weights :is(small,span){text-align:right}${t.css??''}`:'',
partner_note:p?`<p class="note" style="margin-top:12px">${t.partner_note.replace(p.font,`<a href="${p.licence}"><bdi>${p.font}</bdi></a>`)}</p>`:'',alternates,js:JSON.stringify(t.js).replace(/</g,'\\u003c'),
    switch:`<details class="lng"><summary>${attr(t.name)}<svg viewBox="0 0 10 6" width="10" height="6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></summary><nav>${names.map(o=>`<a href="${o.path}" lang="${o.lang}" hreflang="${o.lang}"${o===t?' aria-current="page"':''}>${attr(o.name)}</a>`).join('')}</nav></details>`};
  const html=page.replace(/\{\{(\w+)\}\}/g,(_,k)=>{if(keys[k]===undefined)throw Error(`${t.lang}: "${k}" is missing`);return keys[k]});
  mkdirSync('public'+t.path,{recursive:true});writeFileSync(`public${t.path}index.html`,html);
  console.log(t.path,html.length)}

// Overview of all languages for search engines
const site='https://meter.sarl';
writeFileSync('public/sitemap.xml',`<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
${all.map(t=>`<url><loc>${site}${t.path}</loc>${all.map(o=>`<xhtml:link rel="alternate" hreflang="${o.lang}" href="${site}${o.path}"/>`).join('')}<xhtml:link rel="alternate" hreflang="x-default" href="${site}/"/></url>`).join('\n')}
</urlset>
`);
writeFileSync('public/robots.txt',`User-agent: *\nAllow: /\n\nSitemap: ${site}/sitemap.xml\n`);

// Page for unknown addresses. Cloudflare Pages serves 404.html with status 404.
writeFileSync('public/404.html',read('src/404.html','utf8').replace('{{font_start}}',font.start).replace('{{faces}}',()=>nameFaces).replace('{{links}}',names.map(o=>`<a href="${o.path}" lang="${o.lang}" hreflang="${o.lang}">${attr(o.name)}</a>`).join('')));
