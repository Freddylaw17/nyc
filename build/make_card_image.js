// Home page card image (churchmaps.org/nyc.jpg): a plain 1200x630 map in the style of the other cities' cards. Run: node build/make_card_image.js (needs Playwright); writes nyc_card.jpg in the current directory.
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});await p.goto('file://'+require('path').resolve(__dirname,'..','index.html')+'');await p.waitForTimeout(1500);
const info=await p.evaluate(()=>{
 const f0=D.nta.features[0];const info={props:Object.keys(f0.properties).filter(k=>k[0]!='_'),cong:Object.keys(D.cong[0]),boroType:Array.isArray(D.boro)?'arr':Object.keys(D.boro).join(',')};
 const W=1200,H=630,pad=22;
 const feats=D.nta.features.map(f=>({g:f.geometry,v:(f.properties.res&&f.properties.m&&f.properties.m.fb?f.properties.m.fb[0]:null)}));
 const bf=D.boro.map(f=>f.geometry);
 let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;const my=l=>Math.log(Math.tan(Math.PI/4+l*Math.PI/360));
 const each=(g,fn)=>{(g.type=='Polygon'?[g.coordinates]:g.coordinates).forEach(P=>P.forEach(r=>fn(r)))};
 feats.forEach(f=>each(f.g,r=>r.forEach(c=>{const x=c[0]*Math.PI/180,y=my(c[1]);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)})));
 const s=Math.min((W-2*pad)/(x1-x0),(H-2*pad)/(y1-y0));const ox=(W-s*(x1-x0))/2,oy=(H-s*(y1-y0))/2;
 const X=lo=>ox+(lo*Math.PI/180-x0)*s,Y=la=>oy+(y1-my(la))*s;
 const path=g=>{let d='';each(g,r=>{d+='M'+r.map(c=>X(c[0]).toFixed(1)+' '+Y(c[1]).toFixed(1)).join('L')+'Z'});return d};
 const vals=feats.map(f=>f.v).filter(v=>v!=null&&!isNaN(v)).sort((a,b)=>a-b);
 const pal=['#fff4d2','#fde4a5','#fbc16e','#f6914f','#e35d3a','#c13a3b','#8b1f41'];
 const br=pal.slice(1).map((_,i)=>vals[Math.floor(vals.length*(i+1)/pal.length)]);
 const col=v=>{if(v==null||isNaN(v))return '#e9edf2';let i=0;while(i<br.length&&v>=br[i])i++;return pal[i]};
 let svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'"><rect width="100%" height="100%" fill="#c8d5e6"/>';
 feats.forEach(f=>{svg+='<path d="'+path(f.g)+'" fill="'+col(f.v)+'" stroke="rgba(255,255,255,.55)" stroke-width=".6" fill-rule="evenodd"/>'});
 bf.forEach(g=>{svg+='<path d="'+path(g)+'" fill="none" stroke="#3a3348" stroke-width="1.1" stroke-linejoin="round"/>'});
 let n=0;const la=['la','lat','y'].find(k=>k in D.cong[0]),lo=['lo','lon','lng','x'].find(k=>k in D.cong[0]);
 D.cong.forEach(c=>{if(c[la]==null||c[lo]==null)return;n++;svg+='<circle cx="'+X(c[lo]).toFixed(1)+'" cy="'+Y(c[la]).toFixed(1)+'" r="1.5" fill="#1b1b2b"/>'});
 svg+='</svg>';info.n=n;info.nv=vals.length;info.bf=bf.length;info.br=br;document.open();document.write('<body style="margin:0">'+svg+'</body>');document.close();return info});
console.log(JSON.stringify(info));await p.screenshot({path:'nyc_card.jpg',type:'jpeg',quality:88});await b.close()})()
