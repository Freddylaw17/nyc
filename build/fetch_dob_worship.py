"""Phase 2, step 6 (fetch): Department of Buildings job filings that mention worship in the job description or in the
owner's organisation name. Sources: data.cityofnewyork.us ic3t-wcy2 (BIS job filings) and w9ak-ipjd (DOB NOW job filings).
Only organisation, address, lot, date, occupancy and description fields are requested: no individuals' names.
Output: raw/dob/jobs_worship_bis.json, raw/dob/jobs_worship_now.json."""
import json,urllib.request,urllib.parse,time
T=['CHURCH','IGLESIA','WORSHIP','CHAPEL','TABERNAC','MINISTRY','MINISTRIES','PARISH','CATHEDRAL','GOSPEL','PENTECOST','BAPTIST',
   'EGLISE','ADVENTIST','METHODIST','LUTHERAN','PRESBYTER','EPISCOPAL','ASSEMBLY OF GOD','ASSEMBLIES OF GOD','CHRISTIAN','EVANGEL','APOSTOLIC','SALVATION ARMY','KINGDOM HALL']
def where(cols):return ' OR '.join("upper(%s) like '%%%s%%'"%(c,t) for c in cols for t in T)
SETS={'bis':('ic3t-wcy2','job__,doc__,borough,house__,street_name,block,lot,bin__,job_type,job_status,latest_action_date,pre__filing_date,signoff_date,existing_occupancy,proposed_occupancy,owner_type,non_profit,owner_s_business_name,building_class,job_description,gis_latitude,gis_longitude,bbl',['job_description','owner_s_business_name'],'job__'),
      'now':('w9ak-ipjd','job_filing_number,filing_status,house_no,street_name,borough,block,lot,bin,job_type,filing_date,signoff_date,owner_type,owner_s_business_name,job_description,latitude,longitude,bbl',['job_description','owner_s_business_name'],'job_filing_number')}
for k,(ds,sel,cols,order) in SETS.items():   # one query per term and column (a single combined query times out)
    seen={}
    for col in cols:
        for t in T:
            off=0
            while True:
                q=urllib.parse.urlencode({'$select':sel,'$where':"upper(%s) like '%%%s%%'"%(col,t),'$order':order,'$limit':20000,'$offset':off})
                for a in range(4):
                    try:r=json.load(urllib.request.urlopen('https://data.cityofnewyork.us/resource/%s.json?%s'%(ds,q),timeout=120));break
                    except Exception as e:print('retry',col,t,e,flush=True);time.sleep(5*(a+1))
                else:raise SystemExit('failed '+col+' '+t)
                for x in r:seen[json.dumps(x,sort_keys=True)]=x
                off+=len(r)
                if len(r)<20000:break
            print(k,col,t,len(seen),flush=True)
    json.dump(list(seen.values()),open('raw/dob/jobs_worship_%s.json'%k,'w'))
