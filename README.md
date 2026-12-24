# UCA - Unified Compliance Aggregator

Code for the paper "A Unified Compliance Aggregator Framework for Automated Multi-Tool
Hardening Assessment of Linux Systems" by Sheldon Paul, Izzat Alsmadi, and Anas AlSobeh
(manuscript under review at *Computers*, MDPI). The same code is submitted with the paper as
Supplementary Material S1. This repository holds code only. The data of the traceability run
(run manifest, score summaries, independent checks, and raw tool outputs) are submitted with the
paper as Supplementary Material S2.

## What UCA scores

UCA runs six tools on an Ubuntu 22.04 host but scores only the three configuration-compliance tools:

    UCA = (0.20 Lynis + 0.15 OpenSCAP Standard + 0.20 OpenSCAP CIS Level 1 Server) / 0.55

OpenSCAP scores are the share of evaluated rules that passed, pass / (pass + fail).
Network exposure (nmap) and file integrity (AIDE, Tripwire) are reported as separate observations:
open ports, firewall state, and NSE findings for each state, and integrity findings to be reviewed
one by one. The paper explains why: a bounded exposure score saturated after one configuration
step, and integrity change counts cannot reveal tampering through a composite.

The data-collection notebooks also compute an older six-component score (key `uca` in their JSON
output, weights Lynis 0.20, OpenSCAP Standard 0.15, AIDE 0.15, Tripwire 0.15, OpenSCAP CIS 0.20,
exposure 0.15). The paper reports it, and a four-component variant with the exposure score, only
for comparison. `analysis/uca_analysis.py` computes all three.

## Contents

| Path | What it is |
|---|---|
| `notebooks/01_setup_slice.ipynb` | Creates the FABRIC slice and installs the tools. Cell 5 must say GATE PASSED. |
| `notebooks/02_uca_experiment.ipynb` | Five-run experiment: one node (`full`) goes from the reverted baseline to partial to full hardening; all six tools run at each level. |
| `notebooks/03_case_studies.ipynb` | Web server and DVWA case studies. Run Cells 1 to 5b of notebook 02 first in the same kernel. |
| `analysis/uca_analysis.py` | Reproduces every calculated number in Sections 4-7 of the paper from the reported component scores, computes the rule overlap between the two OpenSCAP profiles, and checks the traceability-run summaries against the raw outputs (`--run <folder of Supplementary S2>`). Needs Python 3 and numpy. |
| `analysis/make_figures.py` | Draws Figures 1-3 of the paper (`python3 analysis/make_figures.py OUTDIR`). Needs matplotlib. |
| `config/99_uca_volatile_exclusions` | AIDE exclusion rules for volatile paths, for future runs. **Not used in the reported runs.** |

The notebooks are the versions used to collect the data of the five-run experiment and the case
studies, and they are unchanged.

## Notes on the data (not included here)

- **Traceability run.** The node had been hardened for Case Study 1 and only its configuration files
  had been reverted, so the SSH hardening was already present at the baseline. In this run the AIDE
  check failed (no configuration file was passed), and the Tripwire policy was not the scoped policy
  of the main experiment (86,167 objects). Raw outputs exist for the final state only; the summaries
  cover all three levels. The script that collected this run is not yet in this repository.
- **Redaction.** In the raw OpenSCAP and nmap files of the traceability run (Supplementary S2), globally routable and
  link-local IPv6 addresses and MAC addresses were replaced with `REDACTED-...`. Nothing else was changed.
- **Port scope.** In the five-run experiment and the case studies, nmap probed six TCP ports
  (22, 80, 443, 8080, 3306, 5432). The traceability run scanned the 1000 most common TCP ports.
- **OpenSCAP profiles.** `xccdf_org.ssgproject.content_profile_standard` and
  `xccdf_org.ssgproject.content_profile_cis_level1_server` from ComplianceAsCode v0.1.72
  (`ssg-ubuntu2204-ds.xml`). The Standard profile is not a DISA STIG profile.
- The slice has five nodes. The `partial` node is created but not used for any reported result.
- Cell 8 of notebook 02 still computes a paired t-test. The paper does not report it, because the
  five runs are repeated measurements of one host.
- The raw outputs of the five-run experiment and the case studies are available from the
  corresponding author on request.

## Before running the notebooks

- You need a FABRIC account with a project and a working fablib setup.
- Set `TW_PASS` (Tripwire passphrase) in Cell 1 of notebooks 01 and 02. Use the same value in both.
- Results are saved in `/home/fabric/work/uca_results`.

## Requirements

Python 3, fabrictestbed-extensions, numpy, scipy, matplotlib.

## Licence

MIT. See `LICENSE`.
