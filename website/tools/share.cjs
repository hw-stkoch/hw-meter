// Pictures for shared links, one per language: node tools/share.cjs (needs Playwright)
// Writes public/<path>share.png with the headline of src/text/<lang>.json.
const {chromium}=require('playwright'),fs=require('fs');
const font=fs.readFileSync('public/HWMeter-Variable.woff2').toString('base64');
(async()=>{const b=await chromium.launch(),g=await b.newPage({viewport:{width:1200,height:630}});
for(const f of fs.readdirSync('src/text')){const t=JSON.parse(fs.readFileSync('src/text/'+f));if(t.draft)continue;
  const p=t.partner&&fs.readFileSync('public/partner/'+JSON.parse(fs.readFileSync('public/partner/fonts.json'))[t.lang].text.file).toString('base64');
  await g.setContent(`<html lang="${t.lang}" dir="${t.dir||'ltr'}"><style>${p?`@font-face{font-family:P;src:url(data:font/woff2;base64,${p});font-weight:100 900}`:''}@font-face{font-family:M;src:url(data:font/woff2;base64,${font});font-weight:100 900}
body{margin:0;width:1200px;height:630px;padding:64px 72px;box-sizing:border-box;background:#f2360d;color:#000;font-family:M,P;display:flex;flex-direction:column;justify-content:space-between}
h1{margin:0;font-size:124px;line-height:${t.partner?1.2:1.05};font-weight:600;letter-spacing:0}p{margin:0;font-size:38px;font-weight:600;display:flex;justify-content:space-between}</style><h1><span>${t.h1}</span></h1><p><span>HW Meter</span><span>meter.sarl</span></p>`);
  await g.evaluate(async()=>{await document.fonts.ready;const h=document.querySelector('h1'),s=h.firstChild;let n=124;while((s.getBoundingClientRect().width>1056||h.offsetHeight>400)&&n>40)h.style.fontSize=--n+'px'});
  await g.screenshot({path:`public${t.path}share.png`})}
await b.close()})();
