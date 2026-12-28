# Research log 035 — Cost-constrained control under unknown task mixtures: exact abstract information-value example

## Prior art and preregistered question
Hua et al. (v4) https://arxiv.org/html/2507.15886v4, conclusion, explicitly propose rigorous study of distribution shift, adaptive monitor strategies and informative multi-monitor structures. Their evaluation uses fixed benign score distributions; the appendix spot-checks OOD results. General minimax robust detection is established: https://arxiv.org/abs/2105.09836, https://arxiv.org/abs/1811.04286, https://arxiv.org/abs/1502.00647. Risk control with linear conditional selection constraints https://proceedings.mlr.press/v306/wang26a.html. Therefore test an abstract conditional information-acquisition example and kill novelty if conventional exact robust optimization matches.

Question: how much can an independently verified task-group label at a real observation cost improve minimum per-group recall under a per-group benign audit-cost constraint, when the pooled binary monitor signal is uninformative? Compare no witness, always witness, and optional witness against the full randomized policy LP. Fixed known group-conditional distributions; arbitrary group mixture. No real model or harm data, no operational examples.

## Model
Two abstract group types A,B and one binary observation x. Benign distributions P0_A=(9/10,1/10), P0_B=(1/10,9/10); positive distributions P1_A=(1/10,9/10), P1_B=(9/10,1/10). The independent witness reveals the true group with certainty and costs 1/50 of one audit. One audit costs 1; budget is 1/10 per benign sample in *each* group. A positive audited case counts as detected; audit is idealized perfect. Under a 50/50 class-conditional group mixture the pooled score is uninformative. These are constructed probabilities only, not estimates or recommendations.

For each x, policy may query with probability q_x, immediately audit without group with probability a_x, or do neither. q_x+a_x≤1. Let b_gx be unconditional post-query audit probability conditional on x,g; 0≤b_gx≤q_x. Group-specific benign cost C_g=Σ_x P0_g(x)(c q_x+a_x+b_gx)≤B. Group recall D_g=Σ_x P1_g(x)(a_x+b_gx). Maximize min_g D_g over full randomized LP; by linearity budget/recall bounds hold under arbitrary class-conditional mixtures of fixed group distributions. No assertion under within-group drift or dishonest witness.

## Exact proof
By symmetry under simultaneously swapping groups and scores, average any feasible policy with its swapped version. Cost constraints are convex, min recall concave; symmetric policy achieves at least original worst-case recall. Write q=q0=q1, a=a0=a1, b_rare the post-witness audit mass on rare benign score, b_common on common benign score. Each b≤q, q+a≤1.

C=.02q+a+.1b_rare+.9b_common and D=a+.9b_rare+.1b_common.

Optional witness: since q≥b_rare, C≥.12b_rare+a+.9b_common. Therefore D≤7.5C≤.75. Equality is achieved at q=b_rare=5/6 and a=b_common=0. Always-query case q=1 forces a=0, C-.02≤.08; D≤9(C-.02)≤.72, attained with b_rare=.8. No witness q=0 implies both b=0 and D=C=a≤.10, attained at a=.1.

Results: no witness guaranteed recall 0.10; all-query 0.72; optional randomized 0.75. Full LP independently solved with SciPy 1.17.0 HiGHS and replayed a second time by the coordinating research process, values .09999999999999995, .72, .7499999999999998, all max reported constraint violations zero. Numbers are properties of the illustrative world only.

This is an application of standard robust statistical decision/linear optimization, not a new theorem, and exact full LP is the strongest baseline. No differential versus established method. Real group labels can be noisy, stale or unavailable; group conditional scores are uncertain and review quality imperfect. Novelty gate failed. Only pursue if lawful matched benign/positive score+trusted independent source observations, audit cost and coverage are available. No further toy optimization recommended absent such evidence.

## Replay (offline)

Replay SHA-256 `a54faaec4c5c28d5c7266e9468d11e44f9ed2c3bbb5864f0915c3a96e05a6e24`. Run `python3 -B replay.py` with SciPy and NumPy installed.
```python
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

```
