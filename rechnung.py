#!/usr/bin/env python3
# THE SPACE - Nachrechnung Gravimeter-Reihe. Aufruf:
#   python3 rechnung.py "<Dateimuster>" LAENGE BREITE HOEHE_m   (Dateien: IGETS Level 2, Endung 32)
# Beispiel Schiltach 2025: python3 rechnung.py "/pfad/*CORMIN-bf056-2-2025??32.ggp" 8.32728 48.32983 589.4
# Ausgabe: w (x1e-6), Zuwachs, k1, kleinster Winkel Mondachse-Lot. Braucht numpy, scipy, astropy.
import sys, glob, datetime as dt, numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.ndimage import median_filter
from astropy.time import Time
from astropy.coordinates import get_body, EarthLocation, solar_system_ephemeris, GCRS, ITRS
import astropy.units as u
solar_system_ephemeris.set('builtin')                       # eingebaute Ephemeride von astropy
GE=398600.4418; q=81.30057; Gm=GE/q; Gs=132712440018.0      # GM Erde, Masse Erde/Mond, GM Mond, GM Sonne (km^3/s^2)
AU=149597870.7
def T0(d,s): return dt.datetime(d//10000,(d//100)%100,d%100,s//10000,(s//100)%100,s%100,tzinfo=dt.timezone.utc).timestamp()
def lade(pat):                                              # Level 2: Spalte 5 = g_nofil (nm/s^2), Kopfende "77777777", Ende "99999999"
    rows=[]
    for f in sorted(glob.glob(pat)):
        on=False
        for L in open(f,encoding='latin-1'):
            if L.startswith('77777777'): on=True; continue
            if L.startswith('99999999'): break
            if not on: continue
            p=L.split()
            if len(p)<8: continue
            g=float(p[4])
            if g>9e4: continue                              # 99999.999 = fehlt
            rows.append((T0(int(p[0]),int(p[1])),g))
    return np.array(sorted(rows))
def vec(name,ts):
    b=get_body(name,ts); it=b.transform_to(GCRS(obstime=ts)).transform_to(ITRS(obstime=ts))
    return np.stack([it.cartesian.x.value,it.cartesian.y.value,it.cartesian.z.value],1)*AU
def rechne(A,lon,lat,h):
    t=A[:,0]; g=A[:,1]; t0=t[0]; N=int((t[-1]-t0)//60)+1       # Minutenraster
    y=np.full(N,np.nan); k=((t-t0)//60).astype(int); y[k]=g
    bad=np.isnan(y); idx=np.arange(N); y=np.interp(idx,idx[~bad],y[~bad])  # Luecken linear fuellen
    hp=y-median_filter(y,size=3*1440+1,mode='nearest')          # Hochpass: 3-Tage-Median abziehen
    H=N//60; hh=hp[:H*60].reshape(H,60).mean(1); bb=bad[:H*60].reshape(H,60).mean(1)>0.3  # Stundenmittel; Stunde verwerfen wenn >30 % Luecke
    T=t0+3600*np.arange(H)+1800; ok=~bb
    s=1.4826*np.median(abs(hh[ok]-np.median(hh[ok]))); ok&=abs(hh)<4*s   # Ausreisser: >4 Sigma (MAD)
    loc=EarthLocation.from_geodetic(lon*u.deg,lat*u.deg,h*u.m)
    P=np.array([loc.x.to(u.km).value,loc.y.to(u.km).value,loc.z.to(u.km).value]); ph=P/np.linalg.norm(P)   # Lot = Richtung zum Erdmittelpunkt (geozentrisch)
    ts=Time(T,format='unix',scale='utc'); v=vec('moon',ts); vs=vec('sun',ts); r=np.linalg.norm(v,axis=1); uh=v/r[:,None]
    def tide(S,G):                                          # Gezeitenbeschleunigung entlang Lot (Quelle S, GM G), Newton, direkter Term minus Erdmittelpunkt
        d=S-P; a=G*d/np.linalg.norm(d,axis=1)[:,None]**3 - G*S/np.linalg.norm(S,axis=1)[:,None]**3
        return a@ph
    FM=tide(v,Gm)*1e12; FS=tide(vs,Gs)*1e12                 # nm/s^2
    nd=r/(1+q); N1=uh*nd[:,None]; FN=(tide(N1,Gm)+tide(-N1,Gm))*1e12   # Knotenterm: Quelle bei +N und -N, N = Einheitsvektor zum Mond * Abstand/(1+q), Masse GM Mond
    ii=np.where(ok)[0]
    def fit(cols):
        X=np.c_[np.ones(len(ii)),*[c[ii] for c in cols]]; sc=np.r_[1,[abs(c[ii]).std() for c in cols]]
        b=np.linalg.lstsq(X/sc,hh[ii],rcond=None)[0]/sc; pr=X@b
        return 1-((hh[ii]-pr)**2).sum()/((hh[ii]-hh[ii].mean())**2).sum(), b
    RA,bA=fit([FM,FS]); RB,bB=fit([FM,FS,FN])               # A: Mond+Sonne. B: Mond+Sonne+Knoten
    return dict(stunden=len(ii),k1=abs(bA[1]),R_A=RA,R_B=RB,zuwachs=RB-RA,w_e6=bB[3]/bB[1]*1e6,
                kleinster_winkel_grad=float(np.degrees(np.arccos(abs(uh@ph).max()))))
if __name__=='__main__':
    pat,lon,lat,h=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
    for k,v in rechne(lade(pat),lon,lat,h).items(): print(k,v)
