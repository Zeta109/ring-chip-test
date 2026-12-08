exec(open('sonne_mond.py').read().split("# Daten")[0].split("def pr(")[0]) if False else None
exec(open('mv_test.py').read().split("print('1)")[0])
GE=398600.4418; q=81.30057; Gm=GE/q; Gs=132712440018.0
ts=Time(T,format='unix',scale='utc'); s=get_body('sun',ts); its=s.transform_to(GCRS(obstime=ts)).transform_to(ITRS(obstime=ts))
vs=np.stack([its.cartesian.x.value,its.cartesian.y.value,its.cartesian.z.value],1)*149597870.7
ph=P/np.linalg.norm(P)
def tide_v(S,G):                 # senkrechter Anteil des Unterschieds zum Erdmittelpunkt, km/s^2
    d=S-P; a=G*d/np.linalg.norm(d,axis=1)[:,None]**3 - G*S/np.linalg.norm(S,axis=1)[:,None]**3
    return a@ph
FM=tide_v(v,Gm); FS=tide_v(vs,Gs)
nd=r/(1+q); N1=uh*nd[:,None]; N2=-N1
FN=tide_v(N1,Gm)+tide_v(N2,Gm)

from scipy.ndimage import median_filter
def _hp(x):
    y=x.copy().astype(float); y[~ok]=np.nan; i=np.arange(len(y)); b=np.isnan(y); y[b]=np.interp(i[b],i[~b],y[~b]); return y-median_filter(y,size=73,mode='nearest')
hh=_hp(hh); FM=_hp(FM); FS=_hp(FS); FN=_hp(FN)
idx=np.where(ok)[0]
def fit(cols,ii,sc=None):
    X=np.c_[np.ones(len(ii)),*[c[ii] for c in cols]]; s_=np.r_[1,[abs(c[ii]).std() for c in cols]]
    b=np.linalg.lstsq(X/s_,hh[ii],rcond=None)[0]/s_; pr=X@b
    R2=1-((hh[ii]-pr)**2).sum()/((hh[ii]-hh[ii].mean())**2).sum(); return R2,b
R2a,ba=fit([FM,FS],idx); R2b,bb=fit([FM,FS,FN],idx)
print('A klassisch exakt (Mond+Sonne):  R2=%.5f'%R2a)
print('B + Knoten (Quelle im Knoten, beide Seiten gleiches Vorzeichen): R2=%.5f'%R2b)
w=bb[3]/bb[1]; print('Knotenanteil w (Staerke relativ zur Mondstaerke): %.3e'%w)
blk=idx//72; ub=np.unique(blk); rng=np.random.default_rng(3); ws=[];dR=[]
for _ in range(300):
    pick=rng.choice(ub,len(ub)); ii=np.concatenate([idx[blk==b] for b in pick])
    a,_=fit([FM,FS],ii); b_,bb_=fit([FM,FS,FN],ii); ws.append(bb_[3]/bb_[1]); dR.append(b_-a)
ws=np.array(ws); print('Bootstrap w: 68%% %.2e..%.2e ; 95%% %.2e..%.2e ; Anteil w>0: %.2f'%(*np.percentile(ws,[16,84]),*np.percentile(ws,[2.5,97.5]),(ws>0).mean()))
print('Zuwachs R2 durch Knoten: Mittel %.5f (95%% %.5f..%.5f)'%(np.mean(dR),*np.percentile(dR,[2.5,97.5])))
# zwei Haelften (gerade/ungerade 3-Tage-Bloecke)
for nm,mk in (('gerade Bloecke',blk%2==0),('ungerade Bloecke',blk%2==1)):
    ii=idx[mk]; a,_=fit([FM,FS],ii); b_,bb_=fit([FM,FS,FN],ii); print(nm,'R2 A %.5f B %.5f  w=%.2e'%(a,b_,bb_[3]/bb_[1]))
print('--- Kontrolle: Knotenfeld zeitlich verschoben (falsche Zeit)')
dd=[]
for sh in list(range(50,2000,37)):
    f=np.roll(FN,sh); b_,_=fit([FM,FS,f],idx); dd.append(b_-R2a)
dd=np.array(dd); print('Verschiebungen %d: Zuwachs R2 Mittel %.5f, Maximum %.5f, Anteil >=%.5f: %.3f'%(len(dd),dd.mean(),dd.max(),R2b-R2a,(dd>=R2b-R2a).mean()))
for f_,lab in ((0.5,'Knoten bei 0,5-facher Lage'),(1.0,'Knoten Soll'),(1.5,'1,5-fach'),(3.0,'3-fach')):
    A=uh*(nd*f_)[:,None]; ff=_hp(tide_v(A,Gm)+tide_v(-A,Gm))
    b_,bb_=fit([FM,FS,ff],idx); print('%-28s R2=%.5f  w=%.2e'%(lab,b_,bb_[3]/bb_[1]))
f1=_hp(tide_v(N1,Gm)); b_,bb_=fit([FM,FS,f1],idx); print('nur ein Knoten (nah)        R2=%.5f w=%.2e'%(b_,bb_[3]/bb_[1]))
f2=_hp(tide_v(uh*(r*0.5)[:,None],Gm)); b_,bb_=fit([FM,FS,f2],idx); print('Kontrolle: Quelle bei halbem Mondabstand R2=%.5f w=%.2e'%(b_,bb_[3]/bb_[1]))
