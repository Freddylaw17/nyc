"""Fetch the NYC Department of City Planning Housing Database, project-level file (NYC Open Data br6q-ssj3): one row per Buildings job
that changes the number of homes. Kept: jobs completed in 2021 or later, and jobs with a permit that are not complete. Output: raw/housing/housing_db_projects.json"""
import json,urllib.request,urllib.parse
U='https://data.cityofnewyork.us/resource/br6q-ssj3.json?'
SEL='job_number,job_type,job_status,compltyear,permityear,classainit,classaprop,classanet,boro,bbl,addressnum,addressst,occ_prop,floorsprop,ownership,nta2020,latitude,longitude,hpdaffrdbl,version'
out=[];off=0
while True:
    q=urllib.parse.urlencode({'$select':SEL,'$where':"compltyear>='2021' OR job_status like '3.%' OR job_status like '4.%'",'$order':'job_number','$limit':50000,'$offset':off})
    d=json.load(urllib.request.urlopen(U+q,timeout=180));out+=d;off+=len(d)
    if len(d)<50000:break
json.dump(out,open('raw/housing/housing_db_projects.json','w'),separators=(',',':'))
print('rows',len(out),'version',{r.get('version') for r in out})
