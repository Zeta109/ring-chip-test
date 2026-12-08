import sys, numpy as np
sys.argv=['x','2023']
exec(open('auswertung_jahre.py').read().split("\nif __name__")[0])
T,G,Nn=lies(2023)
t0=T[0]; n=24*365; TT=t0+3600*np.arange(n)+1800
loc=EarthLocation.from_geodetic(8.32728*u.deg,48.32983*u.deg,589.4*u.m)
P=np.array([loc.x.to(u.km).value,loc.y.to(u.km).value,loc.z.to(u.km).value]); ph=P/np.linalg.norm(P)
ts=Time(TT,format='unix',scale='utc'); v=vec('moon',ts); vs=vec('sun',ts)
def tide(S,G_):
    d=S-P; a=G_*d/np.linalg.norm(d,axis=1)[:,None]**3 - G_*S/np.linalg.norm(S,axis=1)[:,None]**3
    return a@ph
hp=lambda f:f-median_filter(f,size=73,mode='nearest')
def pairf(S,G_,qq,sonne=False):
    r=np.linalg.norm(S,axis=1); u_=S/r[:,None]
    d=(r*qq/(1+qq)) if sonne else (r/(1+qq))
    N=u_*d[:,None]; return (tide(N,G_)+tide(-N,G_))*1e12
qsun=Gs/398600.4418
FM=tide(v,Gm)*1e12; FS=tide(vs,Gs)*1e12
FNm=pairf(v,Gm,q); FNs=pairf(vs,Gs,qsun,True)
rms=lambda f:np.sqrt(np.mean((f-f.mean())**2))
print('Abstand der Knoten vom Erdmittelpunkt (Mittel km): Mond %.0f ; Sonne %.3e (liegt %.0f km vom Sonnenmittelpunkt)'%(np.mean(np.linalg.norm(v,axis=1)/(1+q)),np.mean(np.linalg.norm(vs,axis=1)*qsun/(1+qsun)),np.mean(np.linalg.norm(vs,axis=1)/(1+qsun))))
X=np.c_[np.ones(len(FM)),FM,FS]
def orth(f): b=np.linalg.lstsq(X,f,rcond=None)[0]; return f-X@b
om=orth(FNm); osn=orth(FNs)
print('Mondknoten: RMS gesamt %.4g nm/s2, davon nicht von Mond und Sonne gedeckt %.4g'%(rms(FNm),rms(om)))
print('Sonnenknoten: RMS gesamt %.4g nm/s2, davon nicht von Mond und Sonne gedeckt %.4g'%(rms(FNs),rms(osn)))
print('Anteil Sonnenknoten zu Mondknoten, nur der nicht gedeckte Teil: %.2e'%(rms(osn)/rms(om)))
print('Mondknoten: Anteil nicht gedeckt %.4f ; Sonnenknoten: %.2e'%(rms(om)/rms(FNm),rms(osn)/rms(FNs)))
