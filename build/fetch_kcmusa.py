"""Korean church directory (kcmusa.org "Find Church", kept by the Korean Christian Mission foundation in Los Angeles; churches register themselves).
robots.txt (read 15 December 2026) allows /bbs/board.php, disallows the search and filter links (&sfl=, &stx=, &sca=) and asks for 10 s between requests.
So the whole national list is read page by page, 10 s apart, and New York State rows are kept afterwards.
Kept: church name and address only. The pastor's name and the telephone number (often a personal mobile) are never written out.
Output: raw/directories/kcmusa/ny.json"""
import re,html,json,subprocess,time,os,sys
UA='Mozilla/5.0 (compatible; research-directory-reader)';U='https://kcmusa.org/bbs/board.php?bo_table=mn08_01&page=%d'
P='raw/directories/kcmusa/ny.json';S='raw/directories/kcmusa/progress.json'
st=json.load(open(S)) if os.path.exists(S) else {'page':0,'rows':[],'last':None}
p=st['page']+1
while st['last'] is None or p<=st['last']:
    s=subprocess.run(['curl','-sS','-m','40','-A',UA,U%p],capture_output=True).stdout.decode('utf-8','ignore')
    if st['last'] is None:
        m=re.findall(r'mn08_01&amp;page=(\d+)',s);st['last']=max(map(int,m)) if m else p
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',s,re.S):
        td=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',c))).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)]
        if len(td)>=5 and td[0].isdigit():st['rows'].append([td[0],td[1],td[3]])      # number, name, address (pastor and phone columns dropped)
    st['page']=p;json.dump(st,open(S,'w'),ensure_ascii=False);p+=1;time.sleep(10)
ny=[r for r in st['rows'] if re.search(r',\s*(NY|New York)\s*,?\s*\d{5}',r[2],re.I)]
json.dump(ny,open(P,'w'),ensure_ascii=False,indent=0);print('pages',st['page'],'rows',len(st['rows']),'New York State',len(ny))
