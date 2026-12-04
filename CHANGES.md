# Changes

## v1.2 (written BEFORE the v1.2 run was executed)

Design changes, each answering a point of the second review:

1. Separate calibration sets. In v1.1 the upstream threshold and the joint threshold of the
   two joint baselines (frozen joint, oracle recalibration) were computed on the same 1,000
   calibration cases, so their joint score depended on the calibration set and the split-conformal
   argument did not apply exactly. In v1.2 every repeat draws three disjoint samples from the pool:
   1,000 calibration cases of Agent 1, 1,000 calibration cases of Agent 2, 5,000 test cases.
   The upstream threshold uses the first sample only; the joint thresholds use the second sample
   with the upstream threshold held fixed, so the split-conformal argument applies to the joint score;
   when more than a share alpha of the second sample are upstream misses, no finite joint threshold
   exists (this happens at U4). This is also the setting of the paper: every agent stores its own
   calibration scores.
2. Exact certificate of the stress-test agent U5. In v1.1 it missed with probability
   alpha_1/(1 - alpha_2) on the cases the downstream agent accepts, which gives a miss probability
   between alpha_1 and alpha_1 (1 + 1/((n+1)(1 - alpha_2))). In v1.2 the rate is alpha_1 divided by
   the acceptance probability computed on the pool without the calibration cases, so the miss
   probability of a test case is exactly alpha_1 given the calibration draw.
3. The BCC receiver is a module of its own (`bcc_protocol.py`: certificate message, JSON
   serialisation, epoch check, budget check, K agents) with unit tests (`test_bcc_protocol.py`);
   the simulation calls it instead of an inline formula.
4. The perceptron of U3 is trained to convergence.
5. Library versions are pinned; a second seed is run.

Claims of the paper that this run re-tests (reported as they come out):
 (a) the frozen joint chain falls below 0.90 whenever the upstream certificate changes;
 (b) BCC is at or above 0.90 within Monte Carlo error in every case it certifies;
 (c) the static split equals BCC at U0 and U3 and falls below 0.90 once the upstream budget is 0.06 or more;
 (d) the price of modularity against oracle recalibration (v1.1: 15% to 33%);
 (e) the triage trade-off at alpha_1 = 0.02 (v1.1: 43% fewer candidate cells, 18% larger sets).

### Outcome of the v1.2 run (seed 20261204; seed 7 in `results_seed7.json`)

 (a) holds: frozen joint chain 0.891 (U1), 0.879 (U2), 0.852 (U4), 0.850 (U5), 0.837 (U6); 0.900 and 0.899 when
     the certificate is unchanged (U0, U3).
 (b) holds: BCC 0.914, 0.919, 0.918, 0.912, 0.900, 0.900 (U0-U5); abstains at U6.
 (c) holds: static split equals BCC at U0 and U3; 0.903 at U1; 0.890, 0.861, 0.863, 0.845 at U2, U4, U5, U6.
 (d) changed: the price of modularity is 14% (U0), 25% (U1), 29% (U2); v1.1 reported 15%, 27%, 33%. The paper
     now says "up to 29%". U4 is no longer quoted, because there the oracle itself misses the target (see below).
 (e) holds: 43% fewer candidate cells, 18% larger sets at alpha_1 = 0.02.

New observation: with separate calibration sets oracle recalibration reaches 0.894 at U4 (v1.1: 0.899). Agent 1
alone spends the whole budget there, so a joint threshold at 0.10 does not exist in about half of the calibration
draws. BCC returns the full set of the kept clusters and has coverage 0.900.

The BCC guarantee is marginal over calibration draws: the share of repeats with coverage below 0.90 is 7.0%, 0.8%,
1.5%, 8.0%, 52.3%, 47.0% for U0-U5.

Seed 7 gives the same pattern: frozen 0.892-0.838 after a certificate change, BCC 0.914-0.920 and 0.900 / 0.901 at
U4 / U5, price of modularity up to 30%, 43% fewer candidates for 19% larger sets.

Check added after the second review (instrumented run, seed 20261204): the stress-test agent U5 misses
with rate 0.0599 (standard error 0.0002) over the 400 repeats, against its certificate 0.06.
