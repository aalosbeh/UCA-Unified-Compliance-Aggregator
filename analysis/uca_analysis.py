#!/usr/bin/env python3
"""Reproduces every number in Sections 5-7 of the revised manuscript (Round 2)
from the component scores reported in Tables 5 and 9.

Reference composite (Round 2): configuration-and-exposure components only,
    UCA = (0.20*Lynis + 0.15*SCAP_Std + 0.20*SCAP_CIS + 0.15*NE) / 0.70
AIDE and Tripwire are reported as a separate integrity channel and are not
part of the composite. The Round 1 six-component composite is computed for
comparison only.
"""
import itertools, math, random
import numpy as np

C4 = ["lynis", "std", "cis", "ne"]
C6 = ["lynis", "std", "aide", "tw", "cis", "ne"]

# Component scores as reported (Table 5: Target node, five-run mean; Table 9: case studies)
STATES = {
    "target_baseline": dict(lynis=64, std=68.2, aide=86.08, tw=100.0, cis=58.8, ne=97),
    "target_partial":  dict(lynis=65, std=70.5, aide=84.44, tw=100.0, cis=59.7, ne=100),
    "target_full":     dict(lynis=70, std=77.3, aide=80.72, tw=99.8,  cis=67.5, ne=100),
    "web_before":      dict(lynis=64, std=68.2, aide=86.6,  tw=100.0, cis=58.4, ne=94),
    "web_after":       dict(lynis=70, std=77.3, aide=79.8,  tw=99.8,  cis=67.1, ne=100),
    "dvwa_before":     dict(lynis=62, std=68.2, aide=85.7,  tw=100.0, cis=58.4, ne=94),
    "dvwa_after":      dict(lynis=70, std=77.3, aide=78.0,  tw=99.8,  cis=66.7, ne=100),
}
PAIRS = {"Target": ("target_baseline", "target_full"),
         "Case 1": ("web_before", "web_after"),
         "Case 2": ("dvwa_before", "dvwa_after")}

def norm(w):
    s = sum(w.values()); return {k: v / s for k, v in w.items()}

REF4 = norm(dict(lynis=0.20, std=0.15, cis=0.20, ne=0.15))
REF6 = dict(lynis=0.20, std=0.15, aide=0.15, tw=0.15, cis=0.20, ne=0.15)
SCHEMES = {
    "Reference (Round 2)":      REF4,
    "Uniform":                  norm(dict(lynis=1, std=1, cis=1, ne=1)),
    "OpenSCAP de-duplicated":   norm(dict(lynis=0.20, std=0.10, cis=0.10, ne=0.15)),
    "Family-balanced":          norm(dict(lynis=1/6, std=1/6, cis=1/6, ne=0.5)),
    "Compliance only (no NE)":  norm(dict(lynis=0.20, std=0.15, cis=0.20)),
}

def uca(state, w):
    return sum(w[k] * STATES[state][k] for k in w)

def gain(pair, w):
    b, a = PAIRS[pair]; return uca(a, w) - uca(b, w)

def r(x): return f"{x:+.2f}"

print("== Composite levels, reference weights (Round 2) ==")
for s in STATES: print(f"  {s:16s} {uca(s, REF4):6.2f}   (Round 1 six-component: {uca(s, REF6):6.2f})")
for p, (b, a) in PAIRS.items():
    g = gain(p, REF4); print(f"  {p}: {uca(b,REF4):.2f} -> {uca(a,REF4):.2f}  gain {r(g)} ({100*g/uca(b,REF4):+.2f}%)")

print("\n== Weights ==")
for n, w in SCHEMES.items(): print(f"  {n:26s}", ", ".join(f"{k}={w.get(k,0):.3f}" for k in C4))

print("\n== Gain under weighting schemes (Target / Case 1 / Case 2) ==")
for n, w in SCHEMES.items(): print(f"  {n:26s}", " / ".join(r(gain(p, w)) for p in PAIRS))
print(f"  {'Round 1 six-component':26s}", " / ".join(r(gain(p, REF6)) for p in PAIRS))

print("\n== Decomposition of the Target gain (reference weights) ==")
b, a = PAIRS["Target"]
for k in C4:
    print(f"  {k:6s} raw {STATES[a][k]-STATES[b][k]:+5.1f}  weighted {REF4[k]*(STATES[a][k]-STATES[b][k]):+.2f}")

print("\n== Leave-one-out (Target) ==")
loo = {}
for k in C4:
    w = norm({c: REF4[c] for c in C4 if c != k}); loo[k] = gain("Target", w); print(f"  without {k:6s} {r(loo[k])}")

print("\n== +/-25% on one weight, renormalized (Target) ==")
vals = []
for k in C4:
    for f in (0.75, 1.25):
        w = dict(REF4); w[k] *= f; w = norm(w); vals.append(gain("Target", w))
print(f"  range {r(min(vals))} to {r(max(vals))}")

print("\n== Random weights: 10,000 uniform Dirichlet draws over 4 weights, seed 2026 ==")
rng = np.random.default_rng(2026)
W = rng.dirichlet(np.ones(4), 10000)
for p in PAIRS:
    b, a = PAIRS[p]
    d = np.array([STATES[a][k] - STATES[b][k] for k in C4])
    g = W @ d
    print(f"  {p}: median {r(np.median(g))} [P5 {r(np.percentile(g,5))}, P95 {r(np.percentile(g,95))}], "
          f"min {r(g.min())}, share positive {100*np.mean(g>0):.1f}%")

print("\n== Fresh-node bound for the baseline (Section 4.3) ==")
# A freshly provisioned node scored Lynis 60 and CIS 58.2; Standard and NE assumed unchanged.
fresh = dict(STATES["target_baseline"]); fresh.update(lynis=60, cis=58.2)
fb = sum(REF4[k] * fresh[k] for k in C4)
print(f"  fresh baseline {fb:.2f}; gain to full {r(uca('target_full', REF4) - fb)} "
      f"(reverted baseline: {r(gain('Target', REF4))})")

print("\n== Correlation of component scores across the seven states ==")
X = {k: np.array([STATES[s][k] for s in STATES]) for k in C6}
for a_, b_ in itertools.combinations(["lynis", "std", "cis", "aide"], 2):
    print(f"  r({a_},{b_}) = {np.corrcoef(X[a_], X[b_])[0,1]:+.3f}")

print("\n== Simulated unauthorized modifications at full hardening ==")
V0, TW_V, TW_O = 86, 38, 22831
for k in (0, 1, 10, 30, 100, 1000):
    s_aide = max(0, 100 - 10 * math.log10(V0 + k))
    s_tw = max(0, 100 * (1 - (TW_V + k) / TW_O))
    st = dict(STATES["target_full"]); st.update(aide=s_aide, tw=s_tw)
    st0 = dict(STATES["target_full"]); st0.update(aide=max(0, 100 - 10*math.log10(V0)), tw=100*(1-TW_V/TW_O))
    d6 = sum(REF6[c]*st[c] for c in C6) - sum(REF6[c]*st0[c] for c in C6)
    print(f"  k={k:5d}  AIDE {s_aide:6.2f}  TW {s_tw:6.2f}  change in Round-1 composite {d6:+.2f}  change in Round-2 composite +0.00")
