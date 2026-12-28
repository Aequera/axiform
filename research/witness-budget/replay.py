import numpy as np
from scipy.optimize import linprog
# variables q0,q1,a0,a1,bA0,bA1,bB0,bB1,R
P0=((.9,.1),(.1,.9))
P1=((.1,.9),(.9,.1))
c=.02;B=.1
def run(mode):
    rows=[];rhs=[]
    def add(terms,r):
        v=np.zeros(9)
        for j,k in terms: v[j]+=k
        rows.append(v);rhs.append(r)
    for x in range(2):
        add([(x,1),(2+x,1)],1)
        for g in range(2):add([(4+2*g+x,1),(x,-1)],0)
    for g in range(2):
        add([(x,c*P0[g][x]) for x in range(2)]+[(2+x,P0[g][x]) for x in range(2)]+[(4+2*g+x,P0[g][x]) for x in range(2)],B)
        add([(8,1)]+[(2+x,-P1[g][x]) for x in range(2)]+[(4+2*g+x,-P1[g][x]) for x in range(2)],0)
    bounds=[(0,1)]*9
    if mode=="none": bounds[:2]=[(0,0)]*2
    if mode=="all": bounds[:2]=[(1,1)]*2
    obj=[0]*8+[-1]
    r=linprog(obj,A_ub=rows,b_ub=rhs,bounds=bounds,method="highs")
    assert r.success
    return r
for mode,expected in [("none",.1),("all",.72),("optional",.75)]:
    r=run(mode); assert abs(r.x[-1]-expected)<1e-9
    print(mode,r.x[-1], "query", list(r.x[:2]),"max slack violation",max(0,-min(r.slack)))
