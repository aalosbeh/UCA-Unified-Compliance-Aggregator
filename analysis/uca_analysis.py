#!/usr/bin/env python3
"""Reproduces every number in Sections 5-7 of the revised manuscript.

Primary indicator (UCA): configuration-compliance components only,
    UCA = (0.20*Lynis + 0.15*SCAP_Std + 0.20*SCAP_CIS) / 0.55
Network exposure and file integrity (AIDE, Tripwire) are reported as separate
observations. The four-component variant (with the network exposure score) and the
six-component variant (with AIDE and Tripwire) are computed for comparison only.

Usage:
    python3 uca_analysis.py                      # five-run experiment and case studies
    python3 uca_analysis.py --run DIR            # also check a traceability run (scores/ raw/ manifests/)
"""
import argparse, itertools, json, math, os, re
from collections import Counter
import numpy as np

C3 = ["lynis", "std", "cis"]
C4 = C3 + ["ne"]
C6 = ["lynis", "std", "aide", "tw", "cis", "ne"]

# Component scores as reported (Table 5: Target node, five-run mean; Table 9: case studies).
# The data-collection notebooks round the OpenSCAP percentages to one decimal.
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

RAW = dict(lynis=0.20, std=0.15, cis=0.20)
REF = norm(RAW)
REF4 = norm(dict(RAW, ne=0.15))
REF6 = dict(lynis=0.20, std=0.15, aide=0.15, tw=0.15, cis=0.20, ne=0.15)
SCHEMES = {
    "Reference":              REF,
    "Uniform":                norm(dict(lynis=1, std=1, cis=1)),
    "OpenSCAP de-duplicated": norm(dict(lynis=0.20, std=0.10, cis=0.10)),
    "Four-component (with network exposure)": REF4,
    "Six-component (with AIDE, Tripwire)":    REF6,
}

def score(st, w): return sum(w[k] * st[k] for k in w)
def uca(s, w=REF): return score(STATES[s], w)
def gain(p, w=REF):
    b, a = PAIRS[p]; return uca(a, w) - uca(b, w)
def r(x): return f"{x:+.2f}"

def main_experiment():
    print("== Indicator levels (reference weights) ==")
    for s in STATES:
        print(f"  {s:16s} UCA {uca(s):6.2f}   four-component {uca(s, REF4):6.2f}   six-component {uca(s, REF6):6.2f}")
    for p, (b, a) in PAIRS.items():
        g = gain(p); print(f"  {p}: {uca(b):.2f} -> {uca(a):.2f}  gain {r(g)} ({100*g/uca(b):+.2f}%)")

    print("\n== Weights ==")
    for n, w in SCHEMES.items(): print(f"  {n:42s}", ", ".join(f"{k}={v:.3f}" for k, v in w.items()))

    print("\n== Gain under weighting schemes (Target / Case 1 / Case 2) ==")
    for n, w in SCHEMES.items(): print(f"  {n:42s}", " / ".join(r(gain(p, w)) for p in PAIRS))

    print("\n== Decomposition of the Target gain (reference weights) ==")
    b, a = PAIRS["Target"]
    for k in C3:
        d = STATES[a][k] - STATES[b][k]; print(f"  {k:6s} raw {d:+5.1f}  weighted {REF[k]*d:+.2f}")

    print("\n== Leave-one-out (Target / Case 1 / Case 2) ==")
    for k in C3:
        w = norm({c: RAW[c] for c in C3 if c != k}); print(f"  without {k:6s}", " / ".join(r(gain(p, w)) for p in PAIRS))

    print("\n== +/-25% on one weight, renormalized ==")
    for p in PAIRS:
        vals = []
        for k in C3:
            for f in (0.75, 1.25):
                w = dict(RAW); w[k] *= f; vals.append(gain(p, norm(w)))
        print(f"  {p}: {r(min(vals))} to {r(max(vals))}")

    print("\n== Random weights: 10,000 uniform Dirichlet draws over 3 weights, seed 2026 ==")
    rng = np.random.default_rng(2026); W = rng.dirichlet(np.ones(3), 10000)
    for p in PAIRS:
        b, a = PAIRS[p]; d = np.array([STATES[a][k] - STATES[b][k] for k in C3]); g = W @ d
        print(f"  {p}: median {r(np.median(g))} [P5 {r(np.percentile(g,5))}, P95 {r(np.percentile(g,95))}], "
              f"min {r(g.min())}, max {r(g.max())}, share positive {100*np.mean(g>0):.1f}%")

    print("\n== Fresh-node bound (fresh Lynis 60 and CIS 58.2; Standard assumed unchanged) ==")
    fresh = dict(STATES["target_baseline"], lynis=60, cis=58.2)
    fb = score(fresh, REF); print(f"  fresh baseline {fb:.2f}; gain {r(uca('target_full') - fb)} (reverted: {r(gain('Target'))})")

    print("\n== Correlation of component scores across the seven states ==")
    X = {k: np.array([STATES[s][k] for s in STATES]) for k in C6}
    for a_, b_ in itertools.combinations(["lynis", "std", "cis", "aide"], 2):
        print(f"  r({a_},{b_}) = {np.corrcoef(X[a_], X[b_])[0,1]:+.3f}")

    print("\n== Simulated unauthorized modifications at full hardening (six-component variant) ==")
    V0, TW_V, TW_O = 86, 38, 22831
    base = dict(STATES["target_full"], aide=100 - 10*math.log10(V0), tw=100*(1 - TW_V/TW_O))
    for k in (0, 1, 10, 30, 100, 1000):
        st = dict(base, aide=max(0, 100 - 10*math.log10(V0 + k)), tw=max(0, 100*(1 - (TW_V + k)/TW_O)))
        print(f"  k={k:5d}  AIDE {st['aide']:6.2f}  TW {st['tw']:6.2f}  "
              f"change six-component {score(st, REF6)-score(base, REF6):+.2f}  change UCA +0.00")

def traceability_run(d):
    print(f"\n== Traceability run: {d} ==")
    comp = json.load(open(os.path.join(d, "scores", next(f for f in os.listdir(os.path.join(d, "scores")) if f.endswith("_complete.json")))))
    for stage, v in comp["stages"].items():
        st = dict(lynis=v["lynis"], std=v["openscap_standard"], cis=v["openscap_cis"])
        print(f"  {stage:8s} Lynis {st['lynis']:5.1f}  Std {st['std']:6.2f}  CIS {st['cis']:6.2f}  "
              f"UCA {score(st, REF):6.2f} (JSON uca_ce {v['uca_ce']})  ports {v['network_observations']['open_tcp_ports']}  "
              f"ufw {v['independent_checks']['TEST_UFW']}  auditd {v['independent_checks']['TEST_AUDITD']}  "
              f"Tripwire violations {v['tripwire']['violations']}  AIDE {v['aide']['parse_status']}")
    # raw OpenSCAP results exist for the final state only
    for prof in ("standard", "cis"):
        f = os.path.join(d, "raw", [x for x in os.listdir(os.path.join(d, "raw")) if x.endswith(f"openscap_{prof}.txt")][0])
        t = open(f, errors="ignore").read()
        c = Counter(re.findall(r'<rule-result[^>]*>.*?<result>(\w+)</result>', t, re.S))
        P, F = c["pass"], c["fail"]
        print(f"  raw OpenSCAP {prof:8s} (final state): pass {P}, fail {F}, notapplicable {c['notapplicable']}, "
              f"notchecked {c['notchecked']} -> {100*P/(P+F):.2f}%")
    tw = open(os.path.join(d, "raw", [x for x in os.listdir(os.path.join(d, "raw")) if x.endswith("tripwire.txt")][0]), errors="ignore").read()
    print("  raw Tripwire (final state): objects", re.search(r"Total objects scanned:\s*(\d+)", tw).group(1),
          "violations", re.search(r"Total violations found:\s*(\d+)", tw).group(1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--run"); a = ap.parse_args()
    main_experiment()
    if a.run: traceability_run(a.run)
