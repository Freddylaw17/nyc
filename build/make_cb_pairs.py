"""Community board lists of houses of worship (www.nyc.gov, pages of nine of the 59 boards): a fifth kind of record.
The boards' pages name clergy and give phone numbers; those are never kept. This script reads text copies of the pages
(kept outside the repository; give their folder as the argument) and keeps only pairs of (church name, street address).
Writes raw/community_boards/pairs_v0.json: [borough, board, church name, address]. Several of the lists are years old,
so a pair counts only as a second record for a place another list already shows, never as a church on its own."""
import re,glob,json,collections,sys,os
src=sys.argv[1]
CH=r"(?i)church|iglesia|eglise|église|temple|templo|tabernac|chapel|mission|minist|assembl|asamblea|cathedral|gospel|baptist|methodist|lutheran|presbyter|pentecost|adventist|christ|cristo|god\b|dios|saint|\bst\.? |holy|faith|orthodox|congregation|fellowship|worship|apostol|evangel|bible|parish|a\.?m\.?e\.?|zion|bethel|calvary|shiloh"
PERSON=r"(?i)^\s*(rev|pastor|bishop|elder|attn|mr|mrs|ms|dr|fr|father|msgr|rabbi|imam|minister|apostle|deacon|sister|brother|contact)\b\.?"
ADDR=r"(?i)^\s*(\d[\d-]*[A-Z]?)\s+((?:(?:east|west|north|south|e|w|n|s)\.? )?[A-Za-z0-9 .'’]+?\s(?:street|st|avenue|ave|boulevard|blvd|road|rd|place|pl|parkway|pkwy|drive|dr|lane|ln|court|ct|turnpike|tpke|terrace|highway|hwy|way|concourse|plaza|walk|expressway)\b\.?|broadway)"
BOARD={'assets_bronxcb4':('Bronx','4'),'html_bkncb4':('Brooklyn','4'),'bk3_':('Brooklyn','3'),'site_brooklyncb3':('Brooklyn','3'),'site_bronxcb11':('Bronx','11'),'site_brooklyncb16':('Brooklyn','16'),
       'site_queenscb11':('Queens','11'),'site_queenscb14':('Queens','14'),'site_queenscb2':('Queens','2'),'site_queenscb9':('Queens','9')}
res=[];st=collections.Counter()
for f in sorted(glob.glob(os.path.join(src,'*.txt'))):
    fn=os.path.basename(f);b=next(v for k,v in BOARD.items() if fn.startswith(k))
    L=[l.strip() for l in open(f,encoding='utf-8',errors='replace').read().split('\n')]
    for i,l in enumerate(L):
        m=re.match(ADDR,l)
        if not m:
            m2=re.search(r"(?i)[,–-]\s*(\d[\d-]*)\s+([A-Za-z0-9 .']+?\s(?:street|st|avenue|ave|boulevard|blvd|road|rd|place|pl|parkway)\b)",l)   # "Name, 123 Some Street" on one line
            if m2 and re.search(CH,l[:m2.start()]) and not re.match(PERSON,l):res.append((b[0],b[1],l[:m2.start()].strip(' ,–-'),m2.group(1)+' '+m2.group(2)));st[b]+=1
            continue
        for j in range(i-1,max(i-4,-1),-1):
            c=L[j]
            if not c or re.match(ADDR,c) or re.match(PERSON,c) or re.search(r'\(\d{3}\)|\d{3}-\d{4}|@|www\.|NY \d{5}|New York \d{5}',c):
                if not c and j<i-1:break
                continue
            if re.search(CH,c) and len(c)<90:res.append((b[0],b[1],c,m.group(1)+' '+m.group(2)));st[b]+=1
            break
res=sorted(set(res));os.makedirs('raw/community_boards',exist_ok=True)
json.dump(res,open('raw/community_boards/pairs_v0.json','w'),ensure_ascii=False,indent=0)
print('pairs',len(res),dict(st))
