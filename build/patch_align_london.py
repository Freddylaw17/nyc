# Version 1.1 (15 December 2026): bring the page closer to churchmaps.org/london, using New York's own data. Run by build/patch_preview_v2.py (uses its rep()).
# London has: more area measures, a second measure to compare, an index with robust wards outlined, transport and housing layers, image export,
# a text summary for readers without scripts, data downloads and a citation. New York gets the same functions where its data can carry them.
rep('''<link rel="canonical" href="https://churchmaps.org/nyc/">''','''<link rel="canonical" href="https://churchmaps.org/nyc/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">''')
rep('''<title>New York Churches and New York Data | Church Maps</title>''','''<title>Map of 2,500 New York churches, by borough and neighbourhood | Church Maps</title>''')
rep('''content="A sourced directory of Christian churches in New York City: official denominational lists plus places confirmed by two independent public records, with stated gaps."''',
    '''content="Free map of {{NT}} New York City churches across 5 boroughs and 197 neighbourhoods, with census, language, housing and subway data. A sourced directory with stated gaps. Open data for churches and researchers."''')
rep('''<span class="pv">Version 1</span>''','''<span class="pv">Version 1.1</span>''')
rep('''a sourced directory with stated gaps · 12 December 2026''','''a sourced directory with stated gaps · 15 December 2026''')
rep('''<body>
''','''<body>
<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif">
<h1>New York Churches and New York Data</h1>
<p>A free, open map of {{NT}} churches across New York City's 5 boroughs and 197 residential neighbourhoods: {{ND}} from the churches' own denominational directories and one Chinese community directory, and {{NS}} confirmed by two independent public records. Each church shows its family, address, neighbourhood, language or community where known, and the evidence for it. Neighbourhood colours show census, language, housing and church-count figures.</p>
<p>It is a sourced directory with stated gaps, not a census: the 2020 U.S. Religion Census counted at least 3,144 congregations in the city. The interactive map needs JavaScript.</p>
<p>Download the data (ODbL licence): <a href="data/nyc_churches.csv">churches (CSV)</a> · <a href="data/nyc_churches.geojson">church points (GeoJSON)</a> · <a href="data/nyc_neighbourhoods.csv">neighbourhood indicators (CSV)</a> · <a href="https://github.com/Freddylaw17/nyc">source code and method on GitHub</a>.</p>
<p><a href="borough/">Churches in each of the 5 boroughs</a> · <a href="facts/">Key facts and figures</a></p>
<p>Also: <a href="/london/">London church map</a> · <a href="/hk/">Hong Kong church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p>
</div></noscript>
''')
# ---- Areas tab: second measure, outline for the two church counts
rep('''<select id="wm"></select><div class="hint" id="wmnote"></div></div>''','''<select id="wm"></select><div class="hint" id="wmnote"></div></div>
      <div class="fld"><label class="lbl" for="wm2">Compare with a second measure (optional)</label><select id="wm2"></select><div class="hint">Outlines the neighbourhoods in the highest quarter on both measures, and shows how closely the two go together.</div></div>''')
rep('''<div class="hint">Point at a neighbourhood to see its name. Tap it for its numbers. The Church Presence Gap Index used for London is not built for New York: with an incomplete list it would measure gaps in the data, not gaps in church presence. <a href="#" data-go="about">How the data is built</a></div>''',
    '''<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> neighbourhoods with few churches on both counts</span></label>
      <div class="hint">Point at a neighbourhood to see its name. Tap it for its numbers. London's Church Presence Gap Index is not copied here: the U.S. census asks no question on religion and this list is incomplete. New York instead gets two church counts per 10,000 residents, a lower one (churches shown) and an upper one (adding places seen in one record only). A neighbourhood is outlined only when it is in the lowest quarter on both. <a href="#" data-go="about">How the data is built</a></div>''')
# ---- Layers tab
rep('''<div class="hint">Transport, housing and school layers shown on the London map are not collected for New York yet.</div>''',
    '''<h2 style="margin-top:16px">Transport</h2>
      <label class="chk"><input type="checkbox" id="xsub"> Subway and Staten Island Railway lines</label>
      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All <span id="nst"></span> stations</option><option value="ada">Step-free stations only</option></select></div>
      <h2 style="margin-top:16px">Housing</h2>
      <label class="chk"><input type="checkbox" id="xny"> Public housing: NYCHA developments</label>
      <div class="hint">Point at a station or development for its name. Neighbourhood figures for new homes, homes with a permit and renting are in "Colour the neighbourhoods by" on the Areas tab. Sources: Metropolitan Transportation Authority; New York City Housing Authority; NYC Department of City Planning. Christian schools, colleges and a walking-distance layer, shown for London, are not collected for New York.</div>''')
rep('''<button class="pill" id="bpts"></button></div>''','''<button class="pill" id="bpts"></button><button class="pill" id="bexp" title="Download the map as it is shown now, as a PNG image. The satellite photo is not included.">Export image</button></div>''')
# ---- measures
a=t.index("const MEAS={none:");b=t.index("const S={view:")
t=t[:a]+'''const MEAS={none:['No colour (plain map)'],
 fb:['Born outside the United States','%','ACS 2020–2024','People'],hisp:['Hispanic or Latino','%','Census 2020, full count','People'],blk:['Black, not Hispanic','%','Census 2020, full count','People'],
 asn:['Asian, not Hispanic','%','Census 2020, full count','People'],wht:['White, not Hispanic','%','Census 2020, full count','People'],
 u18:['Aged under 18','%','ACS 2020–2024','People'],o65:['Aged 65 or over','%','ACS 2020–2024','People'],pop:['Residents (2020 census)','','Census 2020','People'],
 pov:['Below the poverty line','%','ACS 2020–2024','Need'],svi:['Social Vulnerability Index (0–1)','','CDC/ATSDR 2022; mean of tract ranks, 1 is most vulnerable','Need'],
 inc:['Mean household income','$','ACS 2020–2024; a mean, pulled up by very high incomes','Need'],lep:['Speak English less than "very well"','%','ACS 2020–2024','Need'],
 sp:['Spanish spoken at home','%','ACS 2020–2024','Languages at home'],zh:['Chinese spoken at home','%','ACS 2020–2024; Mandarin and Cantonese together','Languages at home'],ru:['Russian, Polish or other Slavic at home','%','ACS 2020–2024','Languages at home'],
 ko:['Korean spoken at home','%','ACS 2020–2024','Languages at home'],ht:['French or Haitian Creole at home','%','ACS 2020–2024','Languages at home'],ar:['Arabic spoken at home','%','ACS 2020–2024','Languages at home'],
 rent:['Households that rent','%','ACS 2020–2024','Housing and growth'],
 nh:['New homes 2021–2025, per 100 homes in 2020','','NYC Department of City Planning Housing Database: homes completed less homes demolished','Housing and growth'],
 pipe:['Homes with a permit, not yet complete, per 100 homes','','NYC Department of City Planning Housing Database','Housing and growth'],
 ch:['Churches shown per 10,000 residents (lower count)','','Churches on this map. The list is incomplete: read it with the upper count','Churches in the records'],
 chu:['Churches and one-record places per 10,000 (upper count)','','Adds places of worship seen in one record only, which are counted but not shown as points','Churches in the records'],
 lots:['Church buildings per 10,000 residents','','Tax lots classed as house of worship with a Christian-style owner name. Buildings, not congregations.','Churches in the records']};
const PCT=new Set(['fb','pov','lep','sp','zh','ru','ko','ht','ar','hisp','blk','asn','wht','u18','o65','rent']),SURVEY=new Set(['fb','pov','lep','sp','zh','ru','ko','ht','ar','inc','u18','o65','rent']);
'''+t[b:]
rep('''m:'fb',sch:'cb',unit:'nta',''','''m:'fb',m2:'',cc:false,sch:'cb',unit:'nta',''')
rep('''k=='pop'?Math.round(v).toLocaleString():k=='lots'?v.toFixed(1):v.toFixed(1)+'%';''','''k=='pop'?Math.round(v).toLocaleString():PCT.has(k)?v.toFixed(1)+'%':v.toFixed(1);''')
rep('''+(S.m!='svi'&&S.m!='lots'&&S.m!='pop'?'. Survey estimates: tap an area for the margin of error.':'')}''','''+(SURVEY.has(S.m)?'. Survey estimates: tap an area for the margin of error.':'')}''')
rep('''['psat','pnta','pbor','ppts'].forEach((p,i)=>{map.createPane(p).style.zIndex=300+i*20});''','''['psat','pnta','pbor','ppts'].forEach((p,i)=>{map.createPane(p).style.zIndex=300+i*20});map.createPane('plyr').style.zIndex=350;''')
# ---- outlines: second measure (highest quarter on both) and the two church counts (lowest quarter on both)
rep('''  return {pane:'pnta',fillColor:fill,fillOpacity:op,color:'#fff',weight:.7,opacity:.9}}''','''  const o=outlined(n);return {pane:'pnta',fillColor:fill,fillOpacity:op,color:o?'#17192a':'#fff',weight:o?2.6:.7,opacity:o?1:.9}}''')
rep('''function ntaStyle(f){''','''let Q2=null;
function nv(n,k){const a=n.m[k];return n.res&&a&&a[2]&&a[0]!=null?a[0]:null}
function both(){Q2=null;if(!S.m2||S.m=='none'||S.m2==S.m||S.unit!='nta')return;const P=NT.map(n=>[nv(n,S.m),nv(n,S.m2),n]).filter(p=>p[0]!=null&&p[1]!=null);if(P.length<20)return;
  const q=i=>{const s=P.map(p=>p[i]).sort((a,b)=>a-b);return s[Math.floor(s.length*.75)]},qa=q(0),qb=q(1);
  const rk=i=>{const o=P.map((p,j)=>[p[i],j]).sort((a,b)=>a[0]-b[0]),r=[];for(let a=0;a<o.length;){let b=a;while(b+1<o.length&&o[b+1][0]==o[a][0])b++;for(let c=a;c<=b;c++)r[o[c][1]]=(a+b)/2;a=b+1}return r},ra=rk(0),rb=rk(1);
  const mean=x=>x.reduce((s,v)=>s+v,0)/x.length,ma=mean(ra),mb=mean(rb);let sab=0,saa=0,sbb=0;ra.forEach((v,i)=>{sab+=(v-ma)*(rb[i]-mb);saa+=(v-ma)**2;sbb+=(rb[i]-mb)**2});
  Q2={P,qa,qb,rs:sab/Math.sqrt(saa*sbb),hi:new Set(P.filter(p=>p[0]>=qa&&p[1]>=qb).map(p=>p[2].id))}}
function outlined(n){return (Q2&&Q2.hi.has(n.id))||(S.cc&&n.cc=='l'&&S.unit=='nta')}
function front(){NT.forEach(n=>{if(outlined(n)&&n._l)n._l.bringToFront()})}
function scatter(){const W=250,H=120,p=6,a=Q2.P.map(x=>x[0]),b=Q2.P.map(x=>x[1]),a0=Math.min(...a),a1=Math.max(...a),b0=Math.min(...b),b1=Math.max(...b);
  const X=v=>p+(W-2*p)*(v-a0)/((a1-a0)||1),Y=v=>H-p-(H-2*p)*(v-b0)/((b1-b0)||1);
  return '<svg viewBox="0 0 '+W+' '+H+'" width="100%" role="img" aria-label="Each dot is a neighbourhood: first measure left to right, second measure bottom to top" style="background:#f6f7fa;border:1px solid var(--line);border-radius:4px;margin-top:6px">'+
   '<line x1="'+X(Q2.qa)+'" y1="0" x2="'+X(Q2.qa)+'" y2="'+H+'" stroke="#c3c7d3" stroke-dasharray="3 3"/><line x1="0" y1="'+Y(Q2.qb)+'" x2="'+W+'" y2="'+Y(Q2.qb)+'" stroke="#c3c7d3" stroke-dasharray="3 3"/>'+
   Q2.P.map(x=>'<circle cx="'+X(x[0]).toFixed(1)+'" cy="'+Y(x[1]).toFixed(1)+'" r="2.4" fill="'+(Q2.hi.has(x[2].id)?'#17192a':'#8a8fa3')+'"/>').join('')+'</svg>'}
function ntaStyle(f){''')
rep('''  ntaLayer.setStyle(ntaStyle);legend();drawPts();
  $('#wmnote')''','''  both();ntaLayer.setStyle(ntaStyle);front();legend();drawPts();
  $('#wmnote')''')
rep('''l.on('mouseout',()=>ntaLayer.resetStyle(l));''','''l.on('mouseout',()=>{ntaLayer.resetStyle(l);front()});''')
rep('''   '<div class="hint">Click a colour to highlight areas. '+(S.unit=='nta'?'Eight equal groups of neighbourhoods.':'Borough figures are residents-weighted means.')+'</div>'+keys}''',
    '''   '<div class="hint">Click a colour to highlight areas. '+(S.unit=='nta'?'Eight equal groups of neighbourhoods.':'Borough figures are residents-weighted means.')+'</div>'+
   (Q2?'<div class="hint" style="color:var(--ink)"><b>Compared with:</b> '+esc(MEAS[S.m2][0])+'. Dark outline: the '+Q2.hi.size+' neighbourhoods in the highest quarter on both. Across '+Q2.P.length+' neighbourhoods the two '+(Math.abs(Q2.rs)<.2?'show little link':Q2.rs>0?'rise together':'move in opposite directions')+' (rank correlation '+(Q2.rs>0?'+':'−')+Math.abs(Q2.rs).toFixed(2)+').</div>'+scatter()+'<div class="hint">Left to right: the first measure. Bottom to top: the second. This compares areas, not people.</div>':'')+
   (S.cc&&S.unit=='nta'?'<div class="hint" style="color:var(--ink)"><b>Dark outline:</b> few churches on both counts. A fact about the records and the neighbourhood together, not proof of a gap.</div>':'')+keys}''')
# ---- cards
rep('''function ntaRows(n){return ['fb','pov','lep','svi','inc'].map(''','''function ntaRows(n,ks){return (ks||['fb','pov','lep','svi','inc']).map(''')
rep('''+ntaRows(n)+'<dt>Church buildings per 10,000</dt><dd>'+fmt('lots',n.m.lots[0])+'</dd></dl>'+''',
    '''+ntaRows(n,['fb','hisp','blk','asn','wht','u18','o65','pov','lep','svi','inc','rent','nh','pipe'])+'</dl>'+
   '<h3>Church counts per 10,000 residents</h3><dl><dt>Churches shown (lower count)</dt><dd>'+fmt('ch',n.m.ch[0])+'</dd><dt>With one-record places (upper count)</dt><dd>'+fmt('chu',n.m.chu[0])+'</dd><dt>Church buildings on the tax roll</dt><dd>'+fmt('lots',n.m.lots[0])+'</dd>'+
   (n.cc?'<dt>Reading</dt><dd>'+(n.cc=='l'?'In the lowest quarter of neighbourhoods on both counts':'In the highest quarter of neighbourhoods on both counts')+'</dd>':'')+'</dl>'+''')
# ---- layers and image export
rep('''const SMALL=matchMedia''','''const LY=D.lay;
const subLayer=L.layerGroup(LY.lines.map(x=>L.polyline(x.g.map(q=>q.map(p=>[p[1],p[0]])),{pane:'plyr',color:x.c,weight:2.6,opacity:.95,interactive:false})));
const stLayer=L.layerGroup();
function drawSt(){stLayer.clearLayers();const v=$('#xst').value;if(v=='none'){map.removeLayer(stLayer);return}const z=map.getZoom();
  LY.st.forEach(s=>{if(v=='ada'&&!s[4])return;L.circleMarker([s[0],s[1]],{pane:'plyr',radius:z>=13?4.5:z>=11.5?3:2,color:'#17192a',weight:1,fillColor:'#fff',fillOpacity:1}).bindTooltip('<b>'+esc(s[2])+'</b><br>'+esc(s[3])+(s[4]?' · step-free':''),{direction:'top'}).addTo(stLayer)});stLayer.addTo(map)}
const nyLayer=L.geoJSON({type:'FeatureCollection',features:LY.nycha.map(d=>({type:'Feature',properties:{n:d.n},geometry:{type:'MultiPolygon',coordinates:d.g}}))},{pane:'plyr',style:{color:'#0b5d66',weight:1.2,fillColor:'#0f7c86',fillOpacity:.5},onEachFeature:(f,l)=>l.bindTooltip('<b>'+esc(f.properties.n)+'</b><br>NYCHA public housing',{sticky:true,direction:'top'})});
function exportPng(){const sz=map.getSize(),sc=2,cv=document.createElement('canvas');cv.width=sz.x*sc;cv.height=sz.y*sc;const g=cv.getContext('2d');g.scale(sc,sc);g.fillStyle='#c9d6e6';g.fillRect(0,0,sz.x,sz.y);g.lineJoin='round';
  const P=c=>{const p=map.latLngToContainerPoint([c[1],c[0]]);return [p.x,p.y]};
  const poly=gm=>{g.beginPath();(gm.type=='Polygon'?[gm.coordinates]:gm.coordinates).forEach(pg=>pg.forEach(r=>{r.forEach((c,i)=>{const p=P(c);i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])});g.closePath()}))};
  const late=[];D.nta.features.forEach(f=>{const s=ntaStyle(f);poly(f.geometry);g.globalAlpha=1;g.fillStyle='#fff';g.fill('evenodd');g.globalAlpha=$('#xbase').value=='sat'?1:s.fillOpacity;g.fillStyle=s.fillColor;g.fill('evenodd');g.globalAlpha=1;if(s.weight>1)late.push(f);else{g.strokeStyle=s.color;g.lineWidth=s.weight;g.stroke()}});
  if($('#xny').checked){g.fillStyle='rgba(15,124,134,.55)';g.strokeStyle='#0b5d66';g.lineWidth=1;LY.nycha.forEach(d=>{poly({type:'MultiPolygon',coordinates:d.g});g.fill('evenodd');g.stroke()})}
  if($('#xbor').checked){g.strokeStyle='#17192a';g.lineWidth=1.6;D.boro.forEach(f=>{poly(f.geometry);g.stroke()})}
  late.forEach(f=>{poly(f.geometry);g.strokeStyle='#17192a';g.lineWidth=2.6;g.stroke()});
  if($('#xsub').checked)LY.lines.forEach(x=>{g.strokeStyle=x.c;g.lineWidth=2.6;x.g.forEach(q=>{g.beginPath();q.forEach((c,i)=>{const p=P(c);i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])});g.stroke()})});
  if($('#xst').value!='none')LY.st.forEach(s=>{if($('#xst').value=='ada'&&!s[4])return;const p=P([s[1],s[0]]),z=map.getZoom();g.beginPath();g.arc(p[0],p[1],z>=13?4.5:z>=11.5?3:2,0,7);g.fillStyle='#fff';g.fill();g.strokeStyle='#17192a';g.lineWidth=1;g.stroke()});
  if(ptsVisible()){const dark=S.dot=='dark'||(S.dot=='auto'&&S.m!='none'),z=map.getZoom(),r=dark?(z>=13?4.5:3):(z>=13?6:4.5);F.forEach(c=>{if(c.la==null)return;const p=P([c.lo,c.la]);g.beginPath();g.arc(p[0],p[1],r,0,7);g.fillStyle=dark?'#17192a':DEN[c.g][1];g.fill();g.strokeStyle='#fff';g.lineWidth=1;g.stroke()})}
  if($('#xlab').checked){g.font='700 13px "Public Sans",system-ui,sans-serif';g.textAlign='center';g.lineWidth=4;g.strokeStyle='#fff';g.fillStyle='#17192a';Object.entries({Manhattan:[-73.966,40.783],Bronx:[-73.866,40.85],Brooklyn:[-73.95,40.645],Queens:[-73.80,40.71],'Staten Island':[-74.15,40.58]}).forEach(([n,c])=>{const p=P(c);g.strokeText(n,p[0],p[1]);g.fillText(n,p[0],p[1])})}
  const any=S.den||S.tier||S.bor||S.lang||S.prec||S.q,cl=S.m=='none'?[]:cols(),ml=S.m=='none'?'':(S.unit=='bor'?'Boroughs: ':'Neighbourhoods: ')+MEAS[S.m][0];g.font='12px "Public Sans",system-ui,sans-serif';const bw=Math.min(sz.x-24,Math.max(330,g.measureText(ml).width+24)),bh=S.m=='none'?62:104,x0=12,y0=sz.y-bh-12;g.textAlign='left';
  g.fillStyle='rgba(255,255,255,.95)';g.fillRect(x0,y0,bw,bh);g.strokeStyle='#d9dce6';g.lineWidth=1;g.strokeRect(x0,y0,bw,bh);g.fillStyle='#17192a';g.font='700 14px "Public Sans",system-ui,sans-serif';
  g.fillText('New York Churches and New York Data',x0+10,y0+20);g.font='12px "Public Sans",system-ui,sans-serif';let y=y0+38;
  if(S.m!='none'){g.fillText(ml,x0+10,y,bw-20);y+=8;const w=(bw-20)/cl.length;cl.forEach((c,i)=>{g.fillStyle=c;g.fillRect(x0+10+i*w,y,w,12)});g.strokeStyle='#d9dce6';g.strokeRect(x0+10,y,bw-20,12);y+=26;g.fillStyle='#5d6278';g.fillText('Lowest: under '+fmt(S.m,breaks[0]??vals[0]),x0+10,y);g.textAlign='right';g.fillText(fmt(S.m,breaks[breaks.length-1]??vals[vals.length-1])+' or more',x0+bw-10,y);g.textAlign='left';y+=16}
  g.fillStyle='#5d6278';g.fillText((ptsVisible()?(any?F.length.toLocaleString()+' of ':'')+D.cong.length.toLocaleString()+' churches with a source · ':'')+'churchmaps.org/nyc · '+new Date().toISOString().slice(0,10),x0+10,y);
  cv.toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='nyc_church_map.png';a.click()},'image/png')}
const SMALL=matchMedia''')
rep('''$('#shownow').onclick=''','''$('#xsub').onchange=e=>{e.target.checked?subLayer.addTo(map):map.removeLayer(subLayer);hash()};$('#xst').onchange=()=>{drawSt();legend();hash()};$('#xny').onchange=e=>{e.target.checked?nyLayer.addTo(map):map.removeLayer(nyLayer);legend();hash()};
$('#xst').options[1].textContent='All '+LY.st.length+' stations';$('#xst').options[2].textContent='Step-free stations only ('+LY.st.filter(s=>s[4]).length+')';
$('#bexp').onclick=exportPng;$('#ncc').textContent=NT.filter(n=>n.cc=='l').length;
$('#wcc').onchange=e=>{S.cc=e.target.checked;ntaLayer.setStyle(ntaStyle);front();legend();hash()};
$('#shownow').onclick=''')
rep('''map.on('zoomend',drawPts);''','''map.on('zoomend',()=>{drawPts();if($('#xst').value!='none')drawSt()});''')
# ---- measure pickers, grouped as on the London page
rep('''$('#wm').innerHTML=Object.keys(MEAS).map(k=>'<option value="'+k+'">'+esc(MEAS[k][0])+'</option>').join('')+'<option disabled>Church Presence Gap Index (not built: list incomplete)</option>';''',
    '''const GRP=[...new Set(Object.values(MEAS).map(m=>m[3]).filter(Boolean))],opts=GRP.map(g=>'<optgroup label="'+esc(g)+'">'+Object.keys(MEAS).filter(k=>MEAS[k][3]==g).map(k=>'<option value="'+k+'">'+esc(MEAS[k][0])+'</option>').join('')+'</optgroup>').join('');
$('#wm').innerHTML='<option value="none">'+esc(MEAS.none[0])+'</option>'+opts;$('#wm2').innerHTML='<option value="">None</option>'+opts;''')
rep('''bind('#wm','m',()=>{S.cls=null;recolour();hash()});''','''bind('#wm','m',()=>{S.cls=null;recolour();hash()});bind('#wm2','m2',()=>{recolour();hash()});''')
rep('''if(S.unit!='nta')p.set('u',S.unit);''','''if(S.unit!='nta')p.set('u',S.unit);if(S.m2)p.set('m2',S.m2);if(S.cc)p.set('cc','1');{const ly=($('#xsub').checked?'s':'')+({all:'t',ada:'a'}[$('#xst').value]||'')+($('#xny').checked?'h':'');if(ly)p.set('ly',ly)}''')
rep('''if(p.get('u')=='bor')S.unit='bor';''','''if(p.get('u')=='bor')S.unit='bor';if(MEAS[p.get('m2')]&&p.get('m2')!='none')S.m2=p.get('m2');S.cc=p.get('cc')=='1';$('#wm2').value=S.m2;$('#wcc').checked=S.cc;
  {const ly=p.get('ly')||'';if(ly.includes('s')){$('#xsub').checked=true;subLayer.addTo(map)}if(ly.includes('h')){$('#xny').checked=true;nyLayer.addTo(map)}if(ly.includes('t')||ly.includes('a')){$('#xst').value=ly.includes('a')?'ada':'all';drawSt()}}''')
# ---- findings: the two counts, and where homes are being added
rep('''  '<h3>Languages of worship named in the directories</h3>\'''','''  (function(){const lo=NT.filter(n=>n.cc=='l'),hi=NT.filter(n=>n.cc=='h'),by=a=>BORO.map(b=>{const x=a.filter(n=>n.b==b).map(n=>n.n);return x.length?'<li><b>'+b+' ('+x.length+'):</b> '+x.map(esc).join('; ')+'</li>':''}).join('');
   const g=NT.filter(n=>n.res&&n.m.nh[0]!=null).sort((a,b)=>b.m.nh[0]-a.m.nh[0]).slice(0,10);
   return '<h3>Few or many churches, whichever way they are counted</h3><p>London\\'s map has a Church Presence Gap Index. New York cannot copy it: the census asks no question on religion, and this list is incomplete. So each neighbourhood gets two counts per 10,000 residents: a lower one (churches shown) and an upper one (adding places seen in one record only). Only neighbourhoods in the lowest or highest quarter on <b>both</b> counts are named.</p>'+
   '<p><b>Lowest quarter on both ('+lo.length+' neighbourhoods)</b></p><ul>'+by(lo)+'</ul><p><b>Highest quarter on both ('+hi.length+' neighbourhoods)</b></p><ul>'+by(hi)+'</ul>'+
   '<p class="hint">A low count is not a "gap". Several of these neighbourhoods are well known as centres of Jewish life, which the census cannot confirm; others are high-rent districts with few church buildings. Both counts also miss churches that rent or share space and appear in no public record. The high group is mostly long-established Black and Caribbean neighbourhoods and immigrant districts of Queens and the Bronx.</p>'+
   '<h3>Where homes are being added fastest</h3><div class="tscroll"><table><thead><tr><th>Neighbourhood</th><th>Borough</th><th>New homes 2021–2025 per 100 homes</th><th>Churches shown</th><th>Shown per 10,000 residents</th></tr></thead><tbody>'+g.map(n=>'<tr><td>'+esc(n.n)+'</td><td>'+esc(n.b)+'</td><td>'+n.m.nh[0].toFixed(1)+'</td><td>'+D.cong.filter(c=>c.nt==n.n).length+'</td><td>'+fmt('ch',n.m.ch[0])+'</td></tr>').join('')+'</tbody></table></div><p class="hint">Homes completed less homes demolished, from the Department of City Planning Housing Database. Residents are counted in 2020, before most of these homes were occupied, so the rate per 10,000 is too high in fast-growing areas.</p>'})()+
  '<h3>Languages of worship named in the directories</h3>\'''')
# ---- method
rep('''<li>CDC/ATSDR Social Vulnerability Index 2022: mean of tract ranks within New York State.</li></ul>'+''',
    '''<li>CDC/ATSDR Social Vulnerability Index 2022: mean of tract ranks within New York State.</li><li>Race and Hispanic origin: 2020 census, full count. Age and renting: American Community Survey 2020–2024, with margins of error.</li><li>New homes and homes with a permit: NYC Department of City Planning Housing Database by neighbourhood, per 100 homes counted in 2020.</li><li>Church counts: churches shown (lower) and churches plus one-record places (upper), per 10,000 residents in 2020. Both miss churches with no public record, and coverage differs by borough (see Findings).</li><li>Subway lines and stations: Metropolitan Transportation Authority open data. A station is marked step-free only when the whole station is. Public housing: New York City Housing Authority development outlines.</li></ul>'+
  '<h3>Summary pages</h3><p><a href="facts/">Key facts and figures</a> · <a href="borough/">Churches in each of the 5 boroughs</a>, with a table of every neighbourhood.</p><h3>Download the data</h3><p><a href="data/nyc_churches.csv">Churches (CSV)</a> · <a href="data/nyc_churches.geojson">church points (GeoJSON)</a> · <a href="data/nyc_neighbourhoods.csv">neighbourhood indicators (CSV)</a> · <a href="https://github.com/Freddylaw17/nyc">source code and method on GitHub</a>. Open Database Licence (ODbL): part of the list comes from OpenStreetMap. The files hold the same rows as this page, under the same rules.</p>'+
  '<h3>Cite this map</h3><p><a href="https://churchmaps.org/research/#nyc" target="_blank" rel="noopener">Citation, fixed source version and corrections</a> are on the research page. Version 1.1, 15 December 2026. Please quote the number of churches as "churches with a public source", not as the number of churches in New York.</p>'+''')
rep('''<li>No Church Presence Gap Index: the list is incomplete in ways that differ by family and by neighbourhood.</li>''','''<li>No Church Presence Gap Index: the list is incomplete in ways that differ by family and by neighbourhood, and there is no religion figure to weigh it against. Two church counts per neighbourhood are given instead.</li><li>No Christian schools, colleges or walking-distance layer yet.</li>''')
rep('''Survey data: U.S. Census Bureau. Vulnerability index: CDC/ATSDR.''','''Survey data: U.S. Census Bureau. Vulnerability index: CDC/ATSDR. Housing: NYC Department of City Planning. Subway: Metropolitan Transportation Authority. Public housing: New York City Housing Authority.''')
rep('''Boundaries: NYC Dept of City Planning · Data: U.S. Census Bureau, CDC/ATSDR, church directories, NYC Finance and Buildings, IRS, © OpenStreetMap contributors (ODbL)''','''Data: U.S. Census Bureau, CDC/ATSDR, NYC agencies, MTA, IRS, church directories, © OpenStreetMap contributors (ODbL)''')
rep('''.mapbtns{position:absolute;left:14px;bottom:14px;''','''.leaflet-bottom.leaflet-right{max-width:calc(100% - 480px)}.leaflet-control-attribution{text-align:right}
.mapbtns{position:absolute;left:14px;bottom:14px;''')
rep('''.sidetog{display:none}.wlegend{bottom:86px;left:8px}''','''.leaflet-bottom.leaflet-right{max-width:none}.sidetog{display:none}.wlegend{bottom:86px;left:8px}''')
rep("""'<span><i class="sq" style="background:#d4d7de"></i>park, airport, cemetery</span>'+""","""'<span><i class="sq" style="background:#d4d7de"></i>park, airport, cemetery</span>'+($('#xst').value!='none'?'<span><i style="background:#fff;border-color:#17192a"></i>subway station</span>':'')+($('#xny').checked?'<span><i class="sq" style="background:#0f7c86"></i>public housing</span>':'')+""")
