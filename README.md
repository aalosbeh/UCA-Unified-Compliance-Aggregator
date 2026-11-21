# UCA - Unified Compliance Aggregator

Code for the paper "A Unified Compliance Aggregator Framework for Automated Multi-Tool
Hardening Assessment of Linux Systems" by Sheldon Paul, Izzat Alsmadi, and Anas AlSobeh
(manuscript under review at *Computers*, MDPI). The same code is submitted with the paper as
Supplementary Material S1.

## Contents

| Path | What it is |
|---|---|
| `notebooks/01_setup_slice.ipynb` | Creates the FABRIC slice and installs the tools. Cell 5 must say GATE PASSED. |
| `notebooks/02_uca_experiment.ipynb` | Main experiment: one node (`full`) goes from the reverted baseline to partial to full hardening; all six tools run at each level; repeated 5 times. |
| `notebooks/03_case_studies.ipynb` | Web server and DVWA case studies. Run Cells 1 to 5b of notebook 02 first in the same kernel. |
| `analysis/uca_analysis.py` | Reproduces every number in Sections 5-7 of the paper from the reported component scores (composite, sensitivity, leave-one-out, random weights, fresh-node bound, correlations, simulated file modification). Needs Python 3 and numpy. |
| `analysis/make_architecture.py` | Draws Figure 1. Needs matplotlib. |
| `config/99_uca_volatile_exclusions` | AIDE exclusion rules for volatile paths, for future runs. **Not used in the reported runs.** |

The notebooks are the versions used to collect the reported data and are unchanged.

## Composite reported in the paper

The notebooks run six tools and also compute a six-component score with the weights
Lynis 0.20, OpenSCAP Standard 0.15, AIDE 0.15, Tripwire 0.15, OpenSCAP CIS 0.20,
exposure 0.15 (key `uca` in the saved JSON files). The paper reports this score only for
comparison. The composite used in the paper excludes AIDE and Tripwire:

    UCA = (0.20 Lynis + 0.15 OpenSCAP Standard + 0.20 OpenSCAP CIS + 0.15 Exposure) / 0.70

AIDE and Tripwire findings are reported separately as an integrity channel.
`analysis/uca_analysis.py` computes the composite from the component scores.

Exposure score = max(0, min(100, 100 - 3 x open ports - 10 x NSE findings labelled VULNERABLE + 10 if ufw is active)).
The CVE inventory from `vulners` is recorded but not scored.

## Notes

- OpenSCAP profiles: `xccdf_org.ssgproject.content_profile_standard` and
  `xccdf_org.ssgproject.content_profile_cis_level1_server` from ComplianceAsCode v0.1.72
  (`ssg-ubuntu2204-ds.xml`). The Standard profile is not a DISA STIG profile.
- The slice has five nodes. The `partial` node is created but not used for any reported result.
- Cell 8 of notebook 02 still computes a paired t-test. The paper does not report it, because
  the five runs are repeated measurements of one host.

## Before running

- You need a FABRIC account with a project and a working fablib setup.
- Set `TW_PASS` (Tripwire passphrase) in Cell 1 of notebooks 01 and 02. Use the same value in both.
- Results are saved in `/home/fabric/work/uca_results`.

## Requirements

Python 3, fabrictestbed-extensions, numpy, scipy, matplotlib.
