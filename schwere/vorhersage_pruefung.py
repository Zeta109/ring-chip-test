import sys, numpy as np
sys.argv=['x']
exec(open('/home/claude/bfo/bfo.py').read().split("if __name__=='__main__':")[0])
def bau(T,G,Nn,lon=8.32728,lat=48.32983,h=589.4):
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
    FM=tide(v,Gm)*1e12; FS=tide(vs,Gs)*1e12; nd=r/(1+q); N1=uh*nd[:,None]; FN=(tide(N1,Gm)+tide(-N1,Gm))*1e12
    return TT,hh,ok,FM,FS,FN
T,G,N=lies(2026); TT,hh,ok,FM,FS,FN=bau(T,G,N)
cut=np.searchsorted(TT,dt.datetime(2026,11,1,tzinfo=dt.timezone.utc).timestamp())
tr=np.where(ok&(np.arange(len(TT))<cut))[0]; te=np.where(ok&(np.arange(len(TT))>=cut)&(np.arange(len(TT))<len(TT)-80))[0]
def X(cols,sel): return np.c_[np.ones(len(sel)),*[c[sel] for c in cols]]
for nm,cols in [('Mond+Sonne',[FM,FS]),('Mond+Sonne+Knoten',[FM,FS,FN])]:
    b=np.linalg.lstsq(X(cols,tr),hh[tr],rcond=None)[0]; e=hh[te]-X(cols,te)@b
    print(nm,'RMS Fehler Vorhersage Nov-Dez: %.3f nm/s2'%np.sqrt((e**2).mean()), 'Koeff',np.round(b[1:],4))
# Knotenanteil, orthogonal zu Mond+Sonne
A=X([FM,FS],tr); b=np.linalg.lstsq(A,FN[tr],rcond=None)[0]; Nort=FN-np.c_[np.ones(len(FN)),FM,FS]@b
bb=np.linalg.lstsq(X([FM,FS,FN],tr),hh[tr],rcond=None)[0]
print('Knoten-Anteil (orthogonal) rms: %.3f nm/s2; Std Reihe %.1f; Std Rest %.2f'%(abs(bb[3])*Nort[te].std(),hh[te].std(),np.sqrt(((hh[te]-X([FM,FS,FN],te)@bb)**2).mean())))
