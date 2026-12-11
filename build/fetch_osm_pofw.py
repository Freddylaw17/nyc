"""Reads only the places-of-worship layers out of Geofabrik's New York shapefile zip, using HTTP range requests."""
import subprocess,zipfile,io,sys
URL='https://download.geofabrik.de/north-america/us/new-york-latest-free.shp.zip'
class R(io.RawIOBase):
    def __init__(s):
        h=subprocess.run(['curl','-sI','-m','60',URL],capture_output=True,text=True).stdout.lower()
        s.n=int([l for l in h.splitlines() if l.startswith('content-length')][-1].split(':')[1]); s.p=0
    def seekable(s):return True
    def readable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):
        s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def read(s,k=-1):
        if k<0:k=s.n-s.p
        if k==0:return b''
        b=subprocess.run(['curl','-s','-m','600','-r',f'{s.p}-{s.p+k-1}',URL],capture_output=True).stdout
        s.p+=len(b);return b
z=zipfile.ZipFile(io.BufferedReader(R(),buffer_size=1<<20))
for n in z.namelist():
    if 'pofw' in n:
        open('raw/'+n,'wb').write(z.read(n)); print(n,z.getinfo(n).file_size)
