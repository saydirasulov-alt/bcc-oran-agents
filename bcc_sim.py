"""Budget-Carrying Certificates (BCC) for O-RAN agent chains: simulation.
Synthetic O-RAN-style cell-outage KPI generator, two-agent chain
(A1: cluster triage -> A2: cell localisation), split-conformal certificates.
"""
import json, sys, math
import numpy as np
from bcc_protocol import Certificate, BCCReceiver
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 20261204
OUT = 'results.json' if SEED == 20261204 else f'results_seed{SEED}.json'
C, CL, K = 20, 4, 4            # cells, clusters, KPIs per cell
CELLS_PER = C // CL
ALPHA = 0.10                   # end-to-end budget
N_CAL, N_TEST, R = 1000, 5000, 400   # N_CAL calibration cases for EACH agent, disjoint
EPOCH = "E0"                          # calibration epoch of this data regime

rng0 = np.random.default_rng(SEED)
MU = np.stack([rng0.normal(50, 8, C), rng0.normal(0.5, 0.08, C),
               rng0.normal(30, 4, C), rng0.normal(0.02, 0.004, C)], 1)  # C x K
# neighbour weights
W = np.zeros((C, C))
for c in range(C):
    b = (c // CELLS_PER) * CELLS_PER
    for d in (1, -1):
        W[c, b + ((c - b + d) % CELLS_PER)] = 1.0
    W[c, (c + CELLS_PER) % C] = 0.5

def gen(n, rng):
    y = rng.integers(0, C, n)
    s = rng.uniform(0.1, 0.8, n)
    load = np.exp(rng.normal(0, 0.25, (n, 1, 1)))
    x = MU[None] * load * np.exp(rng.normal(0, 0.5, (n, C, K)))
    idx = np.arange(n)
    x[idx, y, 0] *= (1 - 0.9 * s)
    x[idx, y, 1] *= (1 - 0.8 * s)
    x[idx, y, 2] *= (1 - 0.9 * s)
    x[idx, y, 3] *= (1 + 4 * s)
    w = W[y]                                   # n x C
    x[:, :, 1] *= (1 + 0.3 * s[:, None] * w)
    x[:, :, 2] *= (1 + 0.4 * s[:, None] * w)
    x[:, :, 3] *= (1 + 2.0 * s[:, None] * w)
    return x.reshape(n, C * K), y

def cluster_feats(X):
    return X.reshape(-1, CL, CELLS_PER, K).mean(2).reshape(-1, CL * K)

def qhat(scores, alpha):
    n = len(scores); k = math.ceil((n + 1) * (1 - alpha))
    return np.inf if k > n else np.sort(scores)[k - 1]

def main():
    rng = np.random.default_rng(SEED + 1)
    Xtr, ytr = gen(20000, rng)
    Xp, yp = gen(60000, rng)
    mu_, sd_ = Xtr.mean(0), Xtr.std(0)
    z = lambda X: (X - mu_) / sd_
    A2 = LogisticRegression(max_iter=300, C=0.5).fit(z(Xtr), ytr)
    cm, cs = cluster_feats(Xtr).mean(0), cluster_feats(Xtr).std(0)
    zc = lambda X: (cluster_feats(X) - cm) / cs
    A1 = LogisticRegression(max_iter=300, C=0.5).fit(zc(Xtr), ytr // CELLS_PER)
    A1m = MLPClassifier((32,), max_iter=2000, random_state=0).fit(z(Xtr), ytr // CELLS_PER)
    p2 = A2.predict_proba(z(Xp)); p1 = A1.predict_proba(zc(Xp)); p1m = A1m.predict_proba(z(Xp))
    acc2 = (p2.argmax(1) == yp).mean(); acc1 = (p1.argmax(1) == yp // CELLS_PER).mean()
    acc1m = (p1m.argmax(1) == yp // CELLS_PER).mean()
    S2 = 1 - p2                       # N x C
    S1 = {"lin": 1 - p1, "mlp": 1 - p1m}
    cl = yp // CELLS_PER
    s2y = S2[np.arange(len(yp)), yp]
    memb = np.repeat(np.eye(CL, dtype=bool), CELLS_PER, axis=1)   # CL x C : cluster->cells
    print(f"acc A2 cell top1 {acc2:.3f}; A1 lin cluster top1 {acc1:.3f}; A1 mlp {acc1m:.3f}", flush=True)

    # upstream scenarios: (name, model, alpha1, kind)
    UP = [("U0 reference", "lin", 0.02, "std"),
          ("U1 looser point", "lin", 0.04, "std"),
          ("U2 looser point", "lin", 0.06, "std"),
          ("U3 MLP swap", "mlp", 0.02, "std"),
          ("U4 at budget", "lin", 0.10, "std"),
          ("U5 adversarial", "lin", 0.06, "adv"),
          ("U6 over budget", "lin", 0.12, "std")]
    res = {u[0]: {m: {"cov": [], "size": [], "n": []} for m in ("BCC", "frozen", "recal", "static")} for u in UP}
    alloc = {}
    rng = np.random.default_rng(SEED + 2)
    N = len(yp)

    def evaluate(S1u_set_true, S1u_sets, q2):
        """S1u_set_true: bool (n,) true cluster in S1; S1u_sets: bool (n,CL); q2 scalar"""
        passed = S2_t <= q2
        cov = S1u_set_true & (s2y_t <= q2)
        allowed = S1u_sets @ memb          # n x C bool: cells whose cluster is in S1
        size = (passed & allowed).sum(1)
        return cov, size, S1u_sets.sum(1)

    for r in range(R):
        perm = rng.permutation(N)[: 2 * N_CAL + N_TEST]
        c1, c2, ti = perm[:N_CAL], perm[N_CAL:2 * N_CAL], perm[2 * N_CAL:]   # Agent 1 cal, Agent 2 cal, test
        rest = np.ones(N, bool); rest[c1] = False; rest[c2] = False            # population of a test case
        S2_t, s2y_c, s2y_t = S2[ti], s2y[c2], s2y[ti]
        cl_1, cl_2, cl_t = cl[c1], cl[c2], cl[ti]
        receiver = BCCReceiver(ALPHA, s2y_c, accepted_epochs={EPOCH})          # Agent 2 with its stored scores
        def bcc_threshold(a1):
            return receiver.decide([Certificate("A1", a1, N_CAL, EPOCH)])
        # frozen joint threshold: U0's threshold from Agent 1's sample, joint score on Agent 2's sample
        q10 = qhat(S1["lin"][c1, cl_1], UP[0][2])
        q_frozen = qhat(np.where(S1["lin"][c2, cl_2] <= q10, s2y_c, np.inf), ALPHA)
        # static Bonferroni split fixed at design time with U0: alpha_1 = 0.02, alpha_2 = ALPHA - 0.02
        q_static = qhat(s2y_c, ALPHA - UP[0][2])
        for name, mdl, a1, kind in UP:
            Sm = S1[mdl]
            q1 = qhat(Sm[c1, cl_1], a1)
            sets_t = Sm[ti] <= q1
            tru_t = sets_t[np.arange(N_TEST), cl_t]
            in_c = Sm[c2, cl_2] <= q1                      # true cluster kept, on Agent 2's sample
            if kind == "adv":
                # oracle-assisted stress test with certificate P(miss) = a1 exactly: it misses only
                # on cases the BCC downstream threshold accepts, at rate a1 / P(accept), where
                # P(accept) is taken over the population of a test case (pool without calibration)
                q2b = qhat(s2y_c, ALPHA - a1)
                rate = min(1.0, a1 / (s2y[rest] <= q2b).mean())
                miss = (s2y_t <= q2b) & (rng.random(N_TEST) < rate)
                sets_t = sets_t.copy()
                sets_t[np.arange(N_TEST), cl_t] = ~miss
                tru_t = ~miss
                in_c = ~((s2y_c <= q2b) & (rng.random(N_CAL) < rate))
            # BCC: the receiver decides from the certificate alone
            d = bcc_threshold(a1)
            if d.status == "abstain":
                res[name]["BCC"]["n"].append(0)
            else:
                cov, size, sz1 = evaluate(tru_t, sets_t, d.threshold)
                res[name]["BCC"]["cov"].append(cov.mean()); res[name]["BCC"]["size"].append(size.mean()); res[name]["BCC"].setdefault("s1", []).append(sz1.mean())
                res[name]["BCC"]["n"].append(1)
            for m, q in (("frozen", q_frozen), ("static", q_static), ("recal", qhat(np.where(in_c, s2y_c, np.inf), ALPHA))):
                cov, size, sz1 = evaluate(tru_t, sets_t, q)
                res[name][m]["cov"].append(cov.mean()); res[name][m]["size"].append(size.mean()); res[name][m]["n"].append(1)
        # allocation sweep (reference model)
        for a1 in (0.0, 0.005, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09):
            q1 = qhat(S1["lin"][c1, cl_1], a1); sets_t = S1["lin"][ti] <= q1
            tru_t = sets_t[np.arange(N_TEST), cl_t]
            cov, size, sz1 = evaluate(tru_t, sets_t, bcc_threshold(a1).threshold)
            d = alloc.setdefault(a1, {"cov": [], "size": []})
            d["cov"].append(cov.mean()); d["size"].append(size.mean()); d.setdefault("s1", []).append(sz1.mean())
        if (r + 1) % 50 == 0: print("rep", r + 1, flush=True)

    def summ(v):
        v = np.array(v); return dict(mean=float(v.mean()), se=float(v.std(ddof=1) / np.sqrt(len(v))),
                                      min=float(v.min()), frac_below=float((v < 1 - ALPHA).mean()))
    out = {"alpha": ALPHA, "n_cal": N_CAL, "n_test": N_TEST, "reps": R,
           "acc_cell_top1": float(acc2), "acc_cluster_lin": float(acc1), "acc_cluster_mlp": float(acc1m),
           "scen": {}, "alloc": {}}
    for name, mdl, a1, kind in UP:
        out["scen"][name] = {"alpha1": a1}
        for m in ("BCC", "frozen", "recal", "static"):
            d = res[name][m]
            if len(d["cov"]) == 0:
                out["scen"][name][m] = None
            else:
                out["scen"][name][m] = {"cov": summ(d["cov"]), "size": summ(d["size"])}
                if "s1" in d: out["scen"][name][m]["clusters"] = float(np.mean(d["s1"]))
    for a1, d in alloc.items():
        out["alloc"][str(a1)] = {"cov": summ(d["cov"]), "size": summ(d["size"]), "clusters": float(np.mean(d["s1"]))}
    json.dump(out, open(OUT, "w"), indent=1)
    print("done")

if __name__ == "__main__":
    main()
