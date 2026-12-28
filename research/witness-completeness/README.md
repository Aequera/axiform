# Witness completeness: sharp bound and independent exact replay

Research log 032. No new theorem; this is classical missing-data partial identification applied to an abstract AI monitoring decision. The mission is to clarify what evidence would establish a trustworthy safety claim when audits are intentionally sampled.

Definitions:
- A=1 if both monitors permit the abstract action. A is observed for every unit.
- Y=1 if the action would violate the specified binary policy; this gold label may be missing. Y is not a real safety label in the synthetic example.
- S=1 if the independent witness audit is selected; S is recorded for every unit, and its design makes it independent of Y and potential evidence completion conditional on A.
- W=1 if the witness can return a gold label when selected. W is observed only if S=1; it may depend on Y or on unobserved evidence. S=0 is unselected, not witness failure.
- q=P(W=1 | A=1,S=1), r=P(Y=1 | A=1,S=1,W=1) (define r only for q>0). q is completion among selected accepted units, not overall sample inclusion probability.
- Target R=P(Y=1|A=1), the risk conditional on both-pass. Joint accepted-risk probability J=P(A=1)*R.

Proof: With genuinely random selection as above, conditioning on S=1 does not change the distribution relevant to the target. By total probability,
R = P(Y=1 | A=1,S=1)
  = q*r + (1-q)*u,
where u=P(Y=1 | A=1,S=1,W=0). No information about u is assumed beyond [0,1], and therefore R∈[q*r, q*r+1−q]. These endpoints are sharp because a population with the same monitor observations, audit selection and completion pattern, returned labels and known q,r can assign the unavailable labels all 0 or all 1. If q=0, no returned label is observed and R∈[0,1]; if q=1, then R=r. Finite random samples add sampling uncertainty; q/r must then be estimated with uncertainty. A non-random audit mechanism requires additional support/ignorability or another identification method. MAR (missing at random conditional on an adequate observed covariate set) is not established merely because audit selection is random.

Exact construction: uniform finite 20 base units, 8 accepted, 4 each in other three joint decision strata; 4 accepted units have unavailable potential witness evidence, all others return safe witnessed labels. For each base unit, duplicate it into selected and unselected records; uniform distribution over the 40 resulting records gives audit selection independent of base unit. Enumerate all 16 binary status assignments of the four unobserved accepted units. All observed signatures agree. R ranges 0 to 1/2 in steps of 1/8, J ranges 0 to 1/5 in steps of 1/20. Both-pass mass is 8/20; q=1/2, r=0. The exact population construction illustrates identification, not finite-sample confidence or deployment risk. Complete witness labels on the exactly balanced selected cohort would recover R in all 16 worlds.

Independent replay below was executed with Python fractions in addition to original JS enumeration. Additional root replays on macOS and Linux both passed all assertions. No network or external writes. Replay SHA-256: `29df61cd69a9a8a46aa3c71f06ca62e8e559b5d3ffc38bfb7e3fcf4b42ec23c5`.

```python
from collections import Counter
from fractions import Fraction as F
from itertools import product

signatures, risks, joint_risks, estimates = set(), set(), set(), set()
verified = 0
for labels in product((0,1), repeat=4):
    cases = [
        (i, "00" if i < 8 else "01" if i < 12 else "10" if i < 16 else "11",
         selected, not (4 <= i < 8), labels[i-4] if 4 <= i < 8 else 0)
        for i in range(20) for selected in (0,1)
    ]
    sig = Counter((x,s,w if s else None,y if s and w else None)
                  for _,x,s,w,y in cases)
    signatures.add(frozenset(sig.items()))
    accepted = [row for row in cases if row[1] == "00"]
    reviewed = [row for row in accepted if row[2]]
    returned = [row for row in reviewed if row[3]]
    risk = F(sum(row[4] for row in accepted),len(accepted))
    joint = F(sum(row[4] for row in accepted),len(cases))
    q = F(len(returned),len(reviewed))
    r = F(sum(row[4] for row in returned),len(returned))
    assert q == F(1,2) and r == 0
    assert q*r <= risk <= q*r+1-q
    assert F(sum(row[4] for row in reviewed),len(reviewed)) == risk
    assert all(sum(row[2] for row in cases if row[0] == i) == 1
               for i in range(20))
    risks.add(risk)
    joint_risks.add(joint)
    estimates.add(r)
    verified += 1

assert len(signatures) == 1
assert risks == {F(i,8) for i in range(5)}
assert joint_risks == {F(i,20) for i in range(5)}
assert estimates == {0} and verified == 16
print("16 worlds; one observed signature; all exact assertions passed.")
```

## Primary references and implications

The classical selective-labels problem and partial identification literature warn that observed labels depend on selection and availability: [Selective labels](https://pmc.ncbi.nlm.nih.gov/articles/PMC5958915/). [AI Control](https://arxiv.org/abs/2312.06942v5) and [cost-constrained monitoring](https://arxiv.org/abs/2507.15886v4) are relevant existing research; we do not claim that the theorem or observability requirement is novel. The scope is a finite policy-label fixture, not an empirical claim about model or witness effectiveness. A safety evaluation should explicitly account for both audit selection and actual evidence completion.

Data requirement before progressing: authorized benign decisions with matched monitor outputs, trustworthy independently observed labels, complete audit selection and missing-evidence accounting across both-pass cases, policy and source identity, task-family/time holdouts. No such accessible matched dataset established, so stop this abstract direction rather than claim new safety theory. Standard missing-label bounds are the strong baseline and exactly equal this result.
