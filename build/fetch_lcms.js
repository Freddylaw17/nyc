// Lutheran Church—Missouri Synod church locator (locator.lcms.org; robots.txt allows all paths).
// The locator is used as a visitor would: the page is opened in a browser and the "city" search is run once per NYC postal place name,
// one search every five seconds. Each response is saved to raw/directories/lcms/<place>.json.  Run: node build/fetch_lcms.js
const {chromium}=require('playwright');const fs=require('fs');
const skip=/^(BKLYN|NYC|NEW YORK CITY|MANHATTAN|QUEENS|.* (HTS|VLG|GDNS|BCH|HL)|LONG IS CITY|S OZONE PARK|ST ALBANS)$/;
const places=fs.readFileSync('raw/directories/nyc_place_names.txt','utf8').split('\n').map(s=>s.trim()).filter(s=>s&&!skip.test(s));
(async()=>{const b=await chromium.launch();const p=await b.newPage();let cur=null;
p.on('response',async r=>{if(r.url().includes('/api/congregations')&&r.request().method()==='POST'&&cur){try{fs.writeFileSync('raw/directories/lcms/'+cur.replace(/ /g,'_')+'.json',await r.text());}catch(e){}}});
for(const pl of places){const f='raw/directories/lcms/'+pl.replace(/ /g,'_')+'.json';if(fs.existsSync(f))continue;
 await p.goto('https://locator.lcms.org/church',{waitUntil:'load',timeout:60000});await p.waitForTimeout(2500);cur=pl;
 await p.locator('input#city:visible').first().fill(pl);
 for(const x of await p.$$('button')){if((await x.innerText()).trim()==='Search'&&await x.isVisible()){await x.click();break;}}
 await p.waitForTimeout(5000);console.log(pl,fs.existsSync(f)?fs.statSync(f).size:'no response');}
await b.close();})();
