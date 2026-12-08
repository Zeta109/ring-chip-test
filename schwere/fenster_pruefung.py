import sys, numpy as np
sys.argv=['x']
exec(open('/home/claude/bfo/prog.py').read().split("T,G,N=lies(2026)")[0])
D={}
for y in (2023,2024,2025,2026):
    T,G,N=lies(y); D[y]=bau(T,G,N)
def X(cols,sel): return np.c_[np.ones(len(sel)),*[c[sel] for c in cols]]
tr={y:np.where(D[y][2])[0][ (np.where(D[y][2])[0]>80) & (np.where(D[y][2])[0]<len(D[y][0])-80)] for y in (2023,2024,2025)}
def pool(cols_idx):
    A=[];B=[]
    for y in (2023,2024,2025):
        TT,hh,ok,FM,FS,FN=D[y]; s=tr[y]; cols=[ [FM,FS,FN][i] for i in cols_idx]
        A.append(X(cols,s)); B.append(hh[s])
    return np.vstack(A),np.concatenate(B)
A3,B3=pool([0,1,2]); A2,B2=pool([0,1])
b3=np.linalg.lstsq(A3,B3,rcond=None)[0]; b2=np.linalg.lstsq(A2,B2,rcond=None)[0]
print('Training 2023-2025: w=%.3f'%(b3[3]/b3[1]*1e6))
TT,hh,ok,FM,FS,FN=D[2026]
p3=b3[0]+b3[1]*FM+b3[2]*FS+b3[3]*FN; p2=b2[0]+b2[1]*FM+b2[2]*FS
e3=hh-p3; e2=hh-p2
n=len(hh); valid=ok.copy(); valid[:80]=False; valid[-80:]=False
print('Gesamt 2026 RMS: ohne %.2f  mit %.2f'%(np.sqrt((e2[valid]**2).mean()),np.sqrt((e3[valid]**2).mean())))
rng=np.random.default_rng(2)
print('Fenster | Anzahl | Anteil, in dem Knoten-Vorhersage kleineren Fehler hat | mittlere Verbesserung RMS (nm/s2) | Verbesserung in % | 95%-Bereich Verbesserung%')
for L in (12,24,36,48,72,168,336,720):
    w=[]
    for a in range(80,n-80-L,L):
        s=np.arange(a,a+L); s=s[valid[s]]
        if len(s)<0.9*L: continue
        w.append(((e2[s]**2).mean(),(e3[s]**2).mean()))
    w=np.array(w); win=(w[:,1]<w[:,0]).mean(); imp=100*(1-np.sqrt(w[:,1]/w[:,0]))
    bs=[np.mean(imp[rng.integers(0,len(imp),len(imp))]) for _ in range(500)]
    print('%4d h | %4d | %.1f %% | %.2f | %.2f %% | %.2f bis %.2f'%(L,len(w),100*win,np.mean(np.sqrt(w[:,0])-np.sqrt(w[:,1])),imp.mean(),*np.percentile(bs,[2.5,97.5])))
