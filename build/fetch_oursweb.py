"""Chinese church directory (church.oursweb.net, kept by the Chinese Christian Network Development Association), New York State list.
robots.txt (read 13 December 2026) disallows only /html/. Reads the 13 list pages, then each entry's page, 2.5 s apart.
Keeps only facts about the congregation: names (Chinese, English), category, meeting address, languages used, coordinates, office phone,
record status. The representative's name and the e-mail address are never written out.
Output: raw/directories/oursweb/ny.json"""
import re,html,json,subprocess,time,os,sys
UA='Mozilla/5.0 (compatible; research-directory-reader)';B='https://church.oursweb.net/'
def get(u):
    for i in range(3):
        s=subprocess.run(['curl','-sS','-m','40','-A',UA,B+u],capture_output=True).stdout.decode('utf-8','ignore')
        if len(s)>2000:return s
        time.sleep(5)
    return ''
P='raw/directories/oursweb/ny.json';os.makedirs(os.path.dirname(P),exist_ok=True)
out=json.load(open(P)) if os.path.exists(P) else {}
keys=[];p=1
while True:
    s=get('slocation.php?w=5&c=US&a=NY&t=&p=%d'%p);k=re.findall(r'church\.php\?pkey=(\d+)',s);keys+=k
    m=re.search(r'頁次\s*(\d+)\s*/\s*(\d+)',s)
    if not m or p>=int(m.group(2)):break
    p+=1;time.sleep(2.5)
keys=list(dict.fromkeys(keys));print('entries listed',len(keys),file=sys.stderr)
def f(t,k):
    m=re.search(r'\|'+k+r'[:：]\s*\|?\s*([^|]*)\|',t);return m.group(1).strip() if m else ''
for n,k in enumerate(keys):
    if k in out:continue
    s=get('church.php?pkey='+k)
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S);t=re.sub(r'<[^>]+>','|',t);t=re.sub(r'\s+',' ',html.unescape(t));t=re.sub(r'(\| ?)+','|',t)
    q=re.search(r'q=(-?\d+\.\d+),(-?\d+\.\d+)',s);lg=re.search(r'\|使用語言\|([^|]*)\|',t);st=re.search(r'org-st-tip[^>]*>([^<]*)<',s)
    out[k]=dict(name_zh=f(t,'中文名稱'),name_en=f(t,'英文名稱'),category=f(t,'分類'),address=f(t,'會址'),phone=f(t,'電話'),founded=f(t,'設立時間'),
        languages=lg.group(1).strip() if lg else '',lat=q.group(1) if q else '',lon=q.group(2) if q else '',status=st.group(1).strip() if st else '')
    if n%20==0:json.dump(out,open(P,'w'),ensure_ascii=False,indent=0)
    time.sleep(2.5)
json.dump(out,open(P,'w'),ensure_ascii=False,indent=0);print('saved',len(out))
