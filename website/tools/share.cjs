// Pictures for shared links, one per language: node tools/share.cjs (needs Playwright)
// Drafts for a preview: node tools/share.cjs ar,he
// Writes public/<path>share.png with the headline of src/text/<lang>.json.
const {chromium}=require('playwright'),fs=require('fs');
const font=fs.readFileSync('public/HWMeter-Variable.woff2').toString('base64');
const partners=JSON.parse(fs.readFileSync('src/partner.json')),drafts=(process.argv[2]??'').split(',');
(async()=>{const b=await chromium.launch(),g=await b.newPage({viewport:{width:1200,height:630}});
for(const f of fs.readdirSync('src/text')){const t=JSON.parse(fs.readFileSync('src/text/'+f));const key=f.slice(0,-5),p=partners[key];if(t.draft&&!drafts.includes(key))continue;
  const face=p?p.face.replace(/url\((.*?)\)/,(_,u)=>`url(data:font/woff2;base64,${fs.readFileSync('public'+u).toString('base64')})`):'';
  await g.setContent(`<html lang="${t.lang}" dir="${t.dir??'ltr'}"><style>${face}@font-face{font-family:M;src:url(data:font/woff2;base64,${font});font-weight:100 900}
body{margin:0;width:1200px;height:630px;padding:64px 72px;box-sizing:border-box;background:#f2360d;color:#000;font-family:M,Partner;display:flex;flex-direction:column;justify-content:space-between}
h1{margin:0;font-size:124px;line-height:${p?"1.25;white-space:nowrap":1.05};font-weight:600;letter-spacing:0}p{margin:0;font-size:38px;font-weight:600;display:flex;justify-content:space-between}</style><h1><span>${t.h1}</span></h1><p><span>HW Meter</span><span>meter.sarl</span></p>`);
  await g.evaluate(async()=>{await document.fonts.ready;const h=document.querySelector('h1'),s=h.firstChild;let n=124;while((s.getBoundingClientRect().width>1056||h.offsetHeight>420)&&n>40)h.style.fontSize=--n+'px'});
  await g.screenshot({path:`public${t.path}share.png`})}
await b.close()})();
