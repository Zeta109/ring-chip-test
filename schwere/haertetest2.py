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
    FM=hp(FM);FS=hp(FS)
    _pair=pair
    pair=lambda a,sc=1.0:hp(_pair(a,sc))
    ii=np.where(ok)[0]
    def R2(cols):
        X=np.c_[np.ones(len(ii)),*[c[ii] for c in cols]]; b=np.linalg.lstsq(X,hh[ii],rcond=None)[0]; e=hh[ii]-X@b
        return 1-e.var()/hh[ii].var(),b
    R0,_=R2([FM,FS]); res={}
    z=np.array([0,0,1.0]); perp=np.cross(uh,z); perp/=np.linalg.norm(perp,axis=1)[:,None]
    sunax=vs/np.linalg.norm(vs,axis=1)[:,None]
    mirror=uh*np.array([1,1,-1.0])
    V={'echt (Knoten auf der Mondachse)':pair(uh),
       'nur +N (ein Knoten)':hp((lambda N1:(tide(N1,Gm))*1e12)(uh*nd[:,None])),
       'nur -N (ein Knoten, umgedreht)':hp((lambda N1:(tide(N1,Gm))*1e12)(-uh*nd[:,None])),
       'Achse 90 Grad verdreht (senkrecht zur Mondachse)':pair(perp),
       'Achse an der Sonne':pair(sunax),
       'Achse an der Erdachse (fest)':pair(np.tile(z,(len(uh),1))),
       'Achse gespiegelt (z umgedreht)':pair(mirror),
       'Abstand 0,5 N':pair(uh,0.5),'Abstand 2 N':pair(uh,2.0),'Abstand 5 N':pair(uh,5.0),
       'zeitlich umgekehrt':pair(uh)[::-1].copy(),
       'zeitlich um 7 Tage verschoben':np.roll(pair(uh),7*24)}
    out=[]
    for k_,F in V.items():
        R,b=R2([FM,FS,F]); out.append((k_,R-R0,b[3]/b[1]*1e6))
    return R0,out
for jahr,nm in ((2015,'Schiltach 2015 (Winkel 29,5 Grad)'),(2023,'Schiltach 2023 (Winkel 19,9 Grad)')):
    R0,out=lauf2(jahr); print(nm,'R2 ohne Knoten %.5f'%R0)
    for k_,g,w in out: print('  %-52s Zuwachs R2 %.5f   w %.2f'%(k_,g,w))
