"""Budget-Carrying Certificates (BCC): the protocol itself.

A certificate is the message m_k = (S_k, alpha_k, n_k, e_k) of the paper.  The receiver adds the
carried budgets, checks them and the calibration epochs, and recomputes its own split-conformal
threshold at the remaining budget.  Nothing here depends on the simulation.
"""
import json, math
from dataclasses import dataclass, asdict, field
from typing import Iterable, Optional, Sequence, Tuple
import numpy as np


def conformal_quantile(scores: Sequence[float], alpha: float) -> float:
    """ceil((n+1)(1-alpha))-th smallest stored score; infinity if that index exceeds n."""
    n = len(scores); k = math.ceil((n + 1) * (1 - alpha))
    return math.inf if k > n else float(np.sort(np.asarray(scores))[k - 1])


@dataclass(frozen=True)
class Certificate:
    agent: str                      # sender
    alpha: float                    # declared miscoverage budget alpha_k
    n: int                          # size of the sender's calibration set n_k
    epoch: str                      # calibration epoch e_k
    pset: Tuple[int, ...] = ()      # prediction set S_k (hypothesis indices)

    def to_json(self) -> str:
        return json.dumps(asdict(self), sort_keys=True)

    @staticmethod
    def from_json(s: str) -> "Certificate":
        d = json.loads(s); d["pset"] = tuple(d.get("pset", ()))
        return Certificate(**d)


@dataclass(frozen=True)
class Decision:
    status: str                     # "certified" or "abstain"
    reason: str = ""                # "over_budget", "unknown_epoch", "malformed" when abstaining
    carried: float = 0.0            # A = sum of the carried budgets
    level: Optional[float] = None   # alpha_K = alpha - A
    threshold: Optional[float] = None
    full_set: bool = False          # threshold infinite: the receiver returns its whole space


class BCCReceiver:
    """The last agent of a chain.  `scores` are its stored calibration scores of the true label."""

    def __init__(self, alpha: float, scores: Sequence[float], accepted_epochs: Iterable[str], tol: float = 1e-12):
        self.alpha, self.scores, self.accepted, self.tol = float(alpha), np.asarray(scores), set(accepted_epochs), tol

    def decide(self, certs: Sequence[Certificate]) -> Decision:
        A = sum(c.alpha for c in certs)
        if any((not 0.0 <= c.alpha <= 1.0) or c.n < 1 for c in certs):
            return Decision("abstain", "malformed", A)
        if any(c.epoch not in self.accepted for c in certs):
            return Decision("abstain", "unknown_epoch", A)
        if A > self.alpha + self.tol:
            return Decision("abstain", "over_budget", A)
        level = max(self.alpha - A, 0.0)
        q = conformal_quantile(self.scores, level)
        return Decision("certified", "", A, level, q, math.isinf(q))
