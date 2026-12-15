"""Phase 4, step 3: two more ACS 2020-2024 tables, cut down to New York City tracts and its five counties.
B01001 sex by age, B25003 tenure. Same source and cut as step 1
(www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/). The national files are read as a stream and not kept."""
import subprocess,sys
B='https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-'
C=('36005','36047','36061','36081','36085')
for t in ('b01001','b25003'):
    p=subprocess.Popen(['curl','-s','-m','1500',B+t+'.dat'],stdout=subprocess.PIPE,text=True)
    tr=open('raw/acs2024/'+t+'.dat','w');co=open('raw/acs2024/county_'+t+'.dat','w');n=0
    for i,l in enumerate(p.stdout):
        g=l.split('|',1)[0]
        if i==0:tr.write(l)
        elif g.startswith('1400000US') and g[9:14] in C:tr.write(l);n+=1
        elif g.startswith('0500000US') and g[9:14] in C:co.write(l)
    tr.close();co.close();print(t,n,flush=True)
