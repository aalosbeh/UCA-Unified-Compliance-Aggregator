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

# Component scores as reported (Table 5: Target node, five-run mean; Table 11: case studies).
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
    "Reduced OpenSCAP":       norm(dict(lynis=0.20, std=0.10, cis=0.10)),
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

# Rule counts behind the reported OpenSCAP scores (passed rules; 44 Standard and 243 CIS rules evaluated)
UNION_RULES = 261                       # distinct evaluated rules, from the raw results of the traceability run
PASSED = {"Target": ((30, 34), (143, 164), 6), "Case 1": ((30, 34), (142, 163), 6), "Case 2": ((30, 34), (142, 162), 8)}
VM = {"baseline": (61, 76.7, 64.3), "partial": (63, 69.7, 60.7), "full": (68, 77.2, 68.3)}

def reviewer_analyses():
    w = norm({c: RAW[c] for c in C3}); wo = w["std"] + w["cis"]
    print("\n== Gain with shared OpenSCAP rules counted once (bounds) ==")
    for n, ((s0, s1), (c0, c1), dl) in PASSED.items():
        lo, hi = c1 - c0, c1 - c0 + s1 - s0
        g = [w["lynis"] * dl + wo * 100 * x / UNION_RULES for x in (lo, hi)]
        print(f"  {n}: {lo} to {hi} distinct rules gained; gain {g[0]:.2f} to {g[1]:.2f}")
    print("\n== Fresh-node gain for any fresh Standard score ==")
    for x in (68.2, 100):
        print(f"  fresh Standard {x}: {w['lynis']*10 + w['std']*(77.3-x) + w['cis']*(67.5-58.2):+.2f}")
    print("\n== Components moving in opposite directions ==")
    for t, d in (("Lynis +6.0, CIS -8.7", (6, 0, -8.7)), ("Lynis +6.0, Standard -9.1", (6, -9.1, 0))):
        print(f"  {t}: {sum(w[k]*x for k, x in zip(C3, d)):+.2f}")
    print("\n== Local virtual machine ==")
    u = {k: sum(w[c]*x for c, x in zip(C3, v)) for k, v in VM.items()}
    print("  " + " / ".join(f"{k} {x:.2f}" for k, x in u.items()), f"; partial step {u['partial']-u['baseline']:+.2f}")

def rule_overlap(d):
    print("\n== Rule overlap, final state of the traceability run ==")
    R = {}
    for prof in ("standard", "cis"):
        f = os.path.join(d, "raw", [x for x in os.listdir(os.path.join(d, "raw")) if x.endswith(f"openscap_{prof}.txt")][0])
        R[prof] = {i: v for i, v in re.findall(r'<rule-result[^>]*idref="([^"]+)".*?<result>(\w+)</result>',
                   open(f, errors="ignore").read(), re.S) if v in ("pass", "fail")}
    s, c = R["standard"], R["cis"]; both = set(s) & set(c); un = {**s, **c}
    print(f"  different result in the two profiles: {sum(s[k] != c[k] for k in both)} of {len(both)}")
    for n, x in (("Standard", s), ("CIS", c), ("both", {k: s[k] for k in both}), ("only Standard", {k: s[k] for k in s if k not in c}),
                 ("only CIS", {k: c[k] for k in c if k not in s}), ("merged", un)):
        p = sum(v == "pass" for v in x.values()); print(f"  {n:14s} {p}/{len(x)} = {100*p/len(x):.2f}")
    print("\n== Traceability run against Case Study 1 (same node) ==")
    t0, t1, c0, c1 = 66.4098, 67.3933, uca("web_before"), uca("web_after")
    print(f"  baseline {t0-c0:+.2f}, final state {t1-c1:+.2f}, difference in gain {(t1-t0)-(c1-c0):+.2f}")
    DOC = ["all_rp_filter", "default_rp_filter", "all_send_redirects", "default_send_redirects", "all_log_martians",
           "kernel_randomize_va_space", "fs_suid_dumpable"]
    hit = {k: v for k, v in c.items() for x in DOC if "sysctl_" in k and "ipv6" not in k and k.endswith(x)}
    print(f"  documented full-level kernel settings failing at the end: {sum(v == 'fail' for v in hit.values())} of {len(hit)} checked here")
    w = norm({k: RAW[k] for k in C3}); P = lambda x: 100*sum(v == "pass" for v in x.values())/len(x)
    print(f"  UCA reference {w['lynis']*67 + w['std']*P(s) + w['cis']*P(c):.2f}; rules counted once {w['lynis']*67 + (w['std']+w['cis'])*P(un):.2f}")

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
    reviewer_analyses()
    if a.run:
        traceability_run(a.run); rule_overlap(a.run)
