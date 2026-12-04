# bcc-oran-agents

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24837836.svg)](https://doi.org/10.5281/zenodo.24837836)

Code and results for the paper **Budget-Carrying Certificates for Conformal Guarantees in O-RAN Agent Chains** (N. Saydirasulov and Y. I. Cho, ICAROB 2027).

Budget-Carrying Certificates (BCC) let a downstream agent set its own conformal level from the miscoverage budgets declared by upstream agents, so that a chain of independently updated agents keeps an end-to-end coverage guarantee.

**Result in one sentence.** In a synthetic O-RAN cell-outage simulation with target coverage 0.90, replacing the upstream agent lowers the coverage of a once-calibrated joint chain to 0.837-0.891, while BCC meets the target in every certifiable case; the price is final sets up to 29% larger than with oracle joint recalibration. A static Bonferroni split fixed at design time (0.02 + 0.08) falls to 0.845-0.890 once the upstream budget exceeds 0.04.

## Quick start

```
pip install -r requirements.txt
python test_bcc_protocol.py   # 9 unit tests of the receiver (epoch check, budget check, K agents)
python bcc_sim.py          # seed 20261204, 400 repeats, about 30 s on a CPU -> results.json
python bcc_sim.py 7        # robustness run with another seed -> results_seed7.json
python make_figs.py        # figures and numbers.json
```

## Files

- `bcc_protocol.py`: the protocol itself: certificate message with JSON serialisation, and the receiver (budget sum, epoch check, remaining budget, threshold, abstention) for any number of upstream agents.
- `test_bcc_protocol.py`: unit tests, including unknown epoch, over-budget, exhausted budget and a three-agent check of Theorem 1.
- `CHANGES.md`: what changed between versions and why, written before the run, with the outcome added after it.
- `bcc_sim.py`: synthetic cell-outage generator (20 cells, 4 clusters, 4 KPIs), the two agents, the BCC receiver, the frozen and recalibrated joint baselines, the static Bonferroni split, the oracle-assisted stress-test upstream (U5).
- `make_figs.py`: Figures 1-3 of the paper (vector SVG and PDF, and 600 dpi PNG) and the numbers quoted in the text.
- `results.json`, `numbers.json`: outputs of the reported run; `results_seed7.json`: second seed; `results_v1_1.json`: the earlier design, kept for comparison.

## Notes

- "Candidate cells passed to Agent 2" (Figure 3) is a workload proxy: Agent 2 evaluates its full model on every case, and no runtime is measured.
- Models are trained once on 20,000 cases; every repeat draws three disjoint samples from a separate pool of 60,000: 1,000 calibration cases for Agent 1, 1,000 for Agent 2 and 5,000 test cases. Joint thresholds use Agent 2's sample with the upstream threshold held fixed. When more than a share alpha of that sample are upstream misses, no finite joint threshold exists and the joint chain cannot reach the target (U4). Standard errors are over the 400 repeats, for the fixed models and pool.
- The evaluation is a proof of concept: no RIC, A1 or E2 interface is implemented.

## Citation

Code archive (v1.2.0): https://doi.org/10.5281/zenodo.24837836 (all versions: https://doi.org/10.5281/zenodo.24837835).


```
@misc{saydirasulov2027bcc,
  title  = {Budget-Carrying Certificates for Conformal Guarantees in O-RAN Agent Chains},
  author = {Saydirasulov, Norkobil and Cho, Young Im},
  year   = {2027},
  note   = {ICAROB 2027. Code: https://github.com/saydirasulov-alt/bcc-oran-agents, doi:10.5281/zenodo.24837836}
}
```
