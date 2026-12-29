// Fills src/page.html with the texts of every language: node build.mjs
// A new language needs only one more file in src/text/, with its own "path".
// Texts with "draft": true are left out until someone has read them.
import {readFileSync as read,writeFileSync,mkdirSync,readdirSync} from 'node:fs';
const page=read('src/page.html','utf8');
const all=readdirSync('src/text').filter(f=>f.endsWith('.json')).map(f=>JSON.parse(read('src/text/'+f,'utf8'))).filter(t=>!t.draft).sort((a,b)=>(a.path>b.path)-(a.path<b.path));
// Latin names from A to Z, then Greek and Cyrillic
const names=[...all].sort((a,b)=>a.name.localeCompare(b.name,'en'));
const attr=s=>s.replace(/&/g,'&amp;').replace(/"/g,'&quot;');
const alternates=[...all.map(t=>[t.lang,t.path]),['x-default','/']].map(([l,p])=>`<link rel="alternate" hreflang="${l}" href="https://meter.sarl${p}">`).join('\n');
// Languages that HW Meter cannot write yet get a partner font, written by tools/partners.py
const partners=JSON.parse(read('public/partner/fonts.json','utf8'));
const face=(name,o,weight)=>`@font-face{font-family:"${name}";src:url(/partner/${o.file}) format("woff2");font-weight:${weight};font-display:block${o.range?`;unicode-range:${o.range}`:''}}\n`;
const written=all.filter(t=>t.partner);
// Names of these languages in the menu: tiny files, loaded only when the menu opens
const nameFaces=t=>written.filter(o=>o!==t).map(o=>face('Names',partners[o.lang].name,'400 600')).join('')+(written.length?'.lng nav{font-family:"HW Meter",Partner,Names,sans-serif}\n':'');
for(const t of all){
  const keys={...t,alternates,dir:t.dir?` dir="${t.dir}"`:'',names:nameFaces(t),
    preload:t.partner?`<link rel="preload" href="/partner/${partners[t.lang].text.file}" as="font" type="font/woff2" crossorigin>\n`:'',
    partner:t.partner?face('Partner',partners[t.lang].text,'100 900')+'body{font-family:"HW Meter",Partner,"Meter Fallback",sans-serif}\n'+(t.css||''):'',
    partner_note:t.partner_note?`<p class="note" style="margin-top:12px">${t.partner_note}</p>`:'',js:JSON.stringify(t.js).replace(/</g,'\\u003c'),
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
writeFileSync('public/404.html',read('src/404.html','utf8').replace('{{names}}',nameFaces().replace('.lng nav','nav')).replace('{{links}}',names.map(o=>`<a href="${o.path}" lang="${o.lang}" hreflang="${o.lang}">${attr(o.name)}</a>`).join('')));
