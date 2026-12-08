import sys, numpy as np
sys.argv=['x','2015']
exec(open('auswertung_jahre.py').read().split("\nif __name__")[0])
def lauf2(jahr,lon=8.32728,lat=48.32983,h=589.4):
    T,G,Nn=lies(jahr)
    t0=T[0]; n=int((T[-1]-t0)//3600)+1
    y=np.full(n,np.nan); k=((T-t0)//3600).astype(int); good=Nn>=3000
    y[k[good]]=G[good]; bad=np.isnan(y); idx=np.arange(n); y=np.interp(idx,idx[~bad],y[~bad])
    hh=y-median_filter(y,size=3*24+1,mode='nearest'); TT=t0+3600*np.arange(n)+1800; ok=~bad
    s=1.4826*np.median(abs(hh[ok]-np.median(hh[ok]))); ok&=abs(hh)<4*s
    loc=EarthLocation.from_geodetic(lon*u.deg,lat*u.deg,h*u.m)
    P=np.array([loc.x.to(u.km).value,loc.y.to(u.km).value,loc.z.to(u.km).value]); ph=P/np.linalg.norm(P)
    ts=Time(TT,format='unix',scale='utc'); v=vec('moon',ts); vs=vec('sun',ts); r=np.linalg.norm(v,axis=1); uh=v/r[:,None]
    def tide(S,G_):
        d=S-P; a=G_*d/np.linalg.norm(d,axis=1)[:,None]**3 - G_*S/np.linalg.norm(S,axis=1)[:,None]**3
        return a@ph
    FM=tide(v,Gm)*1e12; FS=tide(vs,Gs)*1e12; nd=r/(1+q)
    def pair(axis,scale=1.0): 
        N1=axis*(nd*scale)[:,None]; return (tide(N1,Gm)+tide(-N1,Gm))*1e12
    hp=lambda f:f-median_filter(f,size=73,mode='nearest')
    FN=pair(uh)
    ii=np.where(ok)[0]
    # 1) Koeffizienten von Mond und Sonne aus den echten Daten (gleich gefiltert)
    X=np.c_[np.ones(len(ii)),hp(FM)[ii],hp(FS)[ii]]; c=np.linalg.lstsq(X,hh[ii],rcond=None)[0]
    # 2) synthetische Daten: nur Mond+Sonne, dann wie die Messreihe hochpassgefiltert
    y=c[1]*FM+c[2]*FS; hs=hp(y)
    # 3) bisheriges Verfahren: Modelle ungefiltert, Daten gefiltert
    def fit(cols,d):
        X=np.c_[np.ones(len(ii)),*[q_[ii] for q_ in cols]]; sc=np.r_[1,[abs(q_[ii]).std() for q_ in cols]]
        b=np.linalg.lstsq(X/sc,d[ii],rcond=None)[0]/sc; e=d[ii]-X@b; return 1-e.var()/d[ii].var(),b
    R0,_=fit([FM,FS],hs); R1,b=fit([FM,FS,FN],hs); w_syn=b[3]/b[1]*1e6
    R0r,_=fit([FM,FS],hh); R1r,br=fit([FM,FS,FN],hh); w_real=br[3]/br[1]*1e6
    return w_real,R1r-R0r,w_syn,R1-R0

for jahr in (2012,2015,2017,2020,2023,2025):
    wr,gr,ws,gs=lauf2(jahr); print(jahr,'echte Daten: w %.2f Zuwachs %.5f | nur Mond+Sonne synthetisch: w %.2f Zuwachs %.5f'%(wr,gr,ws,gs),flush=True)
