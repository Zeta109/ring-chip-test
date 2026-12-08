# Holt die Minutenreihe LG2 (Supraleitgravimeter, Station BFO/Schiltach, Netz II) bei EarthScope
# und schreibt je Kalenderjahr Stundenmittel (Zaehlwerte) mit Anzahl der Sekundenwerte.
import sys, os, csv, time, datetime as dt, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import os
CFG=dict(net=os.environ["NET"],sta=os.environ["STA"],loc=os.environ.get("LOC","--"),cha=os.environ["CHA"])
URL=("https://service.earthscope.org/fdsnws/dataselect/1/query?net=%(net)s&sta=%(sta)s&loc=%(loc)s&cha=%(cha)s"%CFG+
     "&starttime=%sT00:00:00&endtime=%sT00:00:00&format=geocsv&nodata=204")
def tag(d):
    for versuch in range(6):
        try:
            u=URL%(d.isoformat(),(d+dt.timedelta(days=1)).isoformat())
            with urllib.request.urlopen(u,timeout=120) as r:
                if r.status==204: return d,{}
                txt=r.read().decode('latin-1')
            S={}
            for l in txt.splitlines():
                if l[:2]!='20' or len(l)<28: continue
                try: v=int(l[l.rfind(',')+1:])
                except ValueError: continue
                k=l[:13]; a=S.get(k)
                if a is None: S[k]=[v,1]
                else: a[0]+=v; a[1]+=1
            return d,S
        except urllib.error.HTTPError as e:
            if e.code==404: return d,{}
            time.sleep(5*(versuch+1))
        except Exception:
            time.sleep(5*(versuch+1))
    return d,None
def lies(jahr):
    f='schwere/%s_%d.csv'%(CFG['sta'].lower(),jahr); D={}
    if os.path.exists(f):
        for r in csv.reader(open(f)):
            if r and r[0]!='stunde': D[r[0]]=(float(r[1]),int(r[2]))
    return f,D
def main(von,bis):
    d=von; tage=[]
    while d<=bis: tage.append(d); d+=dt.timedelta(days=1)
    jahre={}
    for d in tage:
        if d.year not in jahre: jahre[d.year]=lies(d.year)
    todo=[d for d in tage if not any(k.startswith(d.isoformat()) for k in jahre[d.year][1])]
    print(len(todo),'Tage zu holen',flush=True)
    with ThreadPoolExecutor(4) as ex:
        for i,(d,S) in enumerate(ex.map(tag,todo)):
            if S is None: print('Fehler',d,flush=True); continue
            f,D=jahre[d.year]
            for k,(s,n) in S.items(): D[k]=(s/n,n)
            if not S: D[d.isoformat()+'T00']=(0.0,0)   # Marke: Tag leer
            if i%20==19 or i==len(todo)-1:
                for y,(f,D) in jahre.items():
                    with open(f,'w',newline='') as o:
                        w=csv.writer(o); w.writerow(['stunde','mittel_counts','n'])
                        for k in sorted(D): w.writerow([k,'%.3f'%D[k][0],D[k][1]])
                print(i+1,'von',len(todo),d,flush=True)
if __name__=='__main__':
    v=dt.date.fromisoformat(sys.argv[1]); b=dt.date.fromisoformat(sys.argv[2]) if len(sys.argv)>2 else dt.date.today()-dt.timedelta(days=1)
    main(v,b)
