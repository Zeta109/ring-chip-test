import numpy as np
from scipy.optimize import least_squares
# gemessene Punkte (Winkel Grad, w)
P=[("S2006",19.8,-0.45),("S2012",26.3,-1.43),("S2018",26.9,-1.43),("S2017",28.4,-1.86),("S2015",30.0,-2.25),
   ("B2023",19.9,-0.657),("B2024",19.5,-0.664),("B2025",19.4,-0.487),("B2025c",19.4,-0.44),("B2026",19.8,-0.495),("B2017",28.4,-1.54)]
a=np.array([p[1] for p in P]);w=np.array([p[2] for p in P]);s=np.sin(np.radians(a))
def fitk(k,idx):
    f=s[idx]**k; c=(f@w[idx])/(f@f); return c
print("Fest k, ein Parameter c, alle 11 Punkte: RMS")
for k in (1,2,3,4,5,6):
    c=fitk(k,np.arange(len(w))); r=w-c*s**k
    # leave-one-out
    loo=[]
    for i in range(len(w)):
        idx=np.array([j for j in range(len(w)) if j!=i]); loo.append(w[i]-fitk(k,idx)*s[i]**k)
    print(k,"c=%.2f"%c,"RMS=%.3f"%np.sqrt(np.mean(r**2)),"LOO-RMS=%.3f"%np.sqrt(np.mean(np.array(loo)**2)))
# freies k
def res(p): return w-p[0]*s**p[1]
r=least_squares(res,[-10,3]); print("frei: c=%.3f k=%.2f RMS=%.3f"%(r.x[0],r.x[1],np.sqrt(np.mean(r.fun**2))))
# Baseline: konstant, linear in Winkel
for name,X in (("konstant",np.ones((len(w),1))),("linear",np.c_[np.ones(len(w)),a])):
    b=np.linalg.lstsq(X,w,rcond=None)[0]; print(name,"RMS=%.3f"%np.sqrt(np.mean((w-X@b)**2)))
# Ein-Ankerpunkt-Vorhersage: Anker S2015 (30 Grad)
print("\nAnker S2015 -> Vorhersage der uebrigen, k=4 und k=3 und k=2:")
for k in (2,3,4):
    c=w[4]/s[4]**k
    print("k=%d"%k,[(P[i][0],round(c*s[i]**k,2),P[i][2]) for i in range(len(P)) if i!=4])
