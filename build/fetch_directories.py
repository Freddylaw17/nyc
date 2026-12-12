"""Fetch public denominational directories for the congregation table. Each site's robots.txt was read first and its crawl delay is kept.
Raw pages go to raw/directories/<body>/. Usage: python3 build/fetch_directories.py sbc|oca
  sbc  Southern Baptist Convention church search (churches.sbc.net): result pages within 25 miles of New York, then one page per church with an NYC ZIP.
  oca  Orthodox Church in America (www.oca.org): the New York State parish list is already saved; fetches one page per parish in an NYC place."""
import sys,os,re,json,time,subprocess,html
UA='Mozilla/5.0 (compatible; research-directory-reader)'
def get(url,out,data=None,delay=10):
    if os.path.exists(out) and os.path.getsize(out)>500:return
    cmd=['curl','-s','-m','60','-A',UA,'-o',out,url]
    if data:cmd+=['-H','Content-Type: application/json','--data',data]
    subprocess.run(cmd);time.sleep(delay)
NYCZIP=lambda z:re.match(r'^(10[0-4]\d\d|1100[45]|11[1-4]\d\d|116\d\d)',z or '') is not None
which=sys.argv[1]
if which=='sbc':
    d='raw/directories/sbc/';pages=1;p=1;urls=[]
    while p<=pages:
        body=json.dumps({"action":"facetwp_refresh","data":{"facets":{"search":["40.7128","-73.95","25","New York, NY"]},"frozen_facets":{},"http_params":{"get":[],"uri":"","url_vars":[]},"template":"all_churches","extras":{"sort":"default"},"soft_refresh":0,"is_bfcache":0,"first_load":0,"paged":p}})
        get('https://churches.sbc.net/wp-json/facetwp/v1/refresh',d+'results_%02d.json'%p,body)
        j=json.load(open(d+'results_%02d.json'%p));pages=j['settings']['pager']['total_pages']
        for m in re.finditer(r'<a href="(https://churches\.sbc\.net/church/[^"]+)">(.*?)</a>.*?el-rsu39">(.*?)</div>.*?el-gg1c1">(.*?)</div>.*?el-wcp5oo">(.*?)</div>',j['template'],flags=re.S):
            if m.group(4)=='NY' and NYCZIP(m.group(5)):urls.append(m.group(1))
        p+=1
    print('result pages',pages,'churches with an NYC ZIP',len(urls),flush=True)
    for u in urls:get(u,d+'church_'+u.rstrip('/').split('/')[-1]+'.html')
elif which=='oca':
    d='raw/directories/oca/';t=open(d+'state_NY.html',encoding='utf-8',errors='ignore').read()
    PL=set(x.strip().upper() for x in open('raw/directories/nyc_place_names.txt'))
    n=0
    for a in re.findall(r'<article class="category.*?</article>',t,flags=re.S):
        slug=re.search(r'href="/parishes/([^"]+)"',a).group(1);city=re.search(r'<p>\s*([^<]+?),\s*New York',a)
        if city and city.group(1).strip().upper() in PL:n+=1;get('https://www.oca.org/parishes/'+slug,d+'parish_'+slug+'.html')
    print('parishes in NYC places',n)
print('done',flush=True)
