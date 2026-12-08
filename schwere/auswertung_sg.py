import sys, csv, numpy as np
import sys; sys.argv_jahre=sys.argv[1:] or ['2015']; sys.argv=['x']
exec(open('/home/claude/nachrechnung/rechnung.py').read().split("if __name__")[0])
import os
STA=os.environ['STA']
SK=-1e11
KO={'MEMB':(6.0067,50.6092,250.0),'RCHS':(5.225627,50.155218,227.0),'ST':(7.6838,48.6217,180.0),'YS':(-3.0902,40.5238,917.7)}[STA]
def lies(jahr,von=None,bis=None):
    T=[];G=[];Nn=[]
    for r in csv.reader(open('/home/claude/ring-chip-test/schwere/%s_%d.csv'%(STA.lower(),jahr))):
        if r[0]=='stunde': continue
        k=r[0]
        if len(k)<13: continue
        t=dt.datetime(int(k[:4]),int(k[5:7]),int(k[8:10]),int(k[11:13]),tzinfo=dt.timezone.utc).timestamp()
        T.append(t);G.append(float(r[1])/SK*1e9);Nn.append(int(r[2]))
    return np.array(T),np.array(G),np.array(Nn)
def lauf(T,G,Nn,lon=8.32728,lat=48.32983,h=589.4,boot=200):
    t0=T[0]; n=int((T[-1]-t0)//3600)+1
    y=np.full(n,np.nan); k=((T-t0)//3600).astype(int); good=Nn>=3000
    y[k[good]]=G[good]; bad=np.isnan(y); idx=np.arange(n); y=np.interp(idx,idx[~bad],y[~bad])
    hh=y-median_filter(y,size=3*24+1,mode='nearest')
    TT=t0+3600*np.arange(n)+1800; ok=~bad
    s=1.4826*np.median(abs(hh[ok]-np.median(hh[ok]))); ok&=abs(hh)<4*s
    loc=EarthLocation.from_geodetic(lon*u.deg,lat*u.deg,h*u.m)
    P=np.array([loc.x.to(u.km).value,loc.y.to(u.km).value,loc.z.to(u.km).value]); ph=P/np.linalg.norm(P)
    ts=Time(TT,format='unix',scale='utc'); v=vec('moon',ts); vs=vec('sun',ts); r=np.linalg.norm(v,axis=1); uh=v/r[:,None]
    def tide(S,G_):
        d=S-P; a=G_*d/np.linalg.norm(d,axis=1)[:,None]**3 - G_*S/np.linalg.norm(S,axis=1)[:,None]**3
        return a@ph
    FM=tide(v,Gm)*1e12; FS=tide(vs,Gs)*1e12
    nd=r/(1+q); N1=uh*nd[:,None]; FN=(tide(N1,Gm)+tide(-N1,Gm))*1e12
    ii=np.where(ok)[0]
    def fit(cols,sel):
        X=np.c_[np.ones(len(sel)),*[c[sel] for c in cols]]; sc=np.r_[1,[abs(c[sel]).std() for c in cols]]
        b=np.linalg.lstsq(X/sc,hh[sel],rcond=None)[0]/sc; pr=X@b
        return 1-((hh[sel]-pr)**2).sum()/((hh[sel]-hh[sel].mean())**2).sum(), b
    RA,bA=fit([FM,FS],ii); RB,bB=fit([FM,FS,FN],ii)
    w=bB[3]/bB[1]*1e6
    rng=np.random.default_rng(1); blocks=[ii[(ii>=a)&(ii<a+72)] for a in range(0,n,72)]; blocks=[b for b in blocks if len(b)]
    ws=[]
    for _ in range(boot):
        sel=np.concatenate([blocks[j] for j in rng.integers(0,len(blocks),len(blocks))])
        _,bb=fit([FM,FS,FN],sel); ws.append(bb[3]/bb[1]*1e6)
    lo,hi=np.percentile(ws,[2.5,97.5])
    return dict(stunden=len(ii),zuwachs=RB-RA,w=w,ci=(lo,hi),winkel=float(np.degrees(np.arccos(abs(uh@ph).max()))))
if __name__=='__main__':
    import json; res={}
    import sys
    for y in [int(a) for a in sys.argv_jahre]:
        T,G,N=lies(y); d=lauf(T,G,N,*KO); res[y]=d
        print(y,{k:(round(v,4) if not isinstance(v,tuple) else tuple(round(x,3) for x in v)) for k,v in d.items()},flush=True)
        json.dump(res,open('sg_%s.json'%STA,'w'))
