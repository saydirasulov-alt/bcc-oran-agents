"""Unit tests of the BCC receiver.  Run:  python test_bcc_protocol.py   (or pytest)."""
import math
import numpy as np
from bcc_protocol import Certificate, BCCReceiver, conformal_quantile

RNG = np.random.default_rng(0)
SCORES = RNG.random(1000)


def rx(alpha=0.10):
    return BCCReceiver(alpha, SCORES, accepted_epochs={"E0"})


def test_json_round_trip():
    c = Certificate("A1", 0.02, 1000, "E0", (1, 3))
    assert Certificate.from_json(c.to_json()) == c


def test_remaining_budget_two_agents():
    d = rx().decide([Certificate("A1", 0.02, 1000, "E0")])
    assert d.status == "certified" and abs(d.level - 0.08) < 1e-12
    assert d.threshold == conformal_quantile(SCORES, 0.10 - 0.02) and not d.full_set


def test_three_agents_budgets_add():
    d = rx().decide([Certificate("A1", 0.02, 1000, "E0"), Certificate("A2", 0.03, 500, "E0")])
    assert d.status == "certified" and abs(d.carried - 0.05) < 1e-12 and abs(d.level - 0.05) < 1e-12


def test_over_budget_abstains():
    d = rx().decide([Certificate("A1", 0.12, 1000, "E0")])
    assert d.status == "abstain" and d.reason == "over_budget" and d.threshold is None


def test_unknown_epoch_abstains():
    d = rx().decide([Certificate("A1", 0.02, 1000, "E7")])
    assert d.status == "abstain" and d.reason == "unknown_epoch"


def test_malformed_abstains():
    assert rx().decide([Certificate("A1", -0.01, 1000, "E0")]).reason == "malformed"
    assert rx().decide([Certificate("A1", 0.02, 0, "E0")]).reason == "malformed"


def test_exhausted_budget_returns_full_set():
    d = rx().decide([Certificate("A1", 0.10, 1000, "E0")])
    assert d.status == "certified" and d.level == 0.0 and math.isinf(d.threshold) and d.full_set


def test_below_resolution_returns_full_set():
    d = rx().decide([Certificate("A1", 0.0995, 1000, "E0")])      # remaining 0.0005 < 1/1001
    assert d.status == "certified" and d.full_set


def test_theorem1_three_agents_monte_carlo():
    """Three conformal agents with independent scores: chain miscoverage <= sum of budgets."""
    rng = np.random.default_rng(1); budgets = (0.02, 0.03); alpha = 0.10; miss = []
    for _ in range(300):
        thr = [conformal_quantile(rng.random(500), a) for a in budgets]
        d = BCCReceiver(alpha, rng.random(500), {"E0"}).decide([Certificate(f"A{i}", a, 500, "E0") for i, a in enumerate(budgets)])
        s = rng.random((4000, 3))
        miss.append(((s[:, 0] > thr[0]) | (s[:, 1] > thr[1]) | (s[:, 2] > d.threshold)).mean())
    m, se = float(np.mean(miss)), float(np.std(miss, ddof=1) / np.sqrt(len(miss)))
    assert m <= alpha + 3 * se, (m, se)


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t(); print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
