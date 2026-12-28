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
