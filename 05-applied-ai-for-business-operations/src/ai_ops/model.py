"""Logistic regression in pure Python (no dependencies). Fit on the TRAIN split only.

Fines that share every feature value are fitted as one weighted row, which gives the
same result as fitting them one by one and keeps the run short.
"""
from __future__ import annotations

import math
from collections import Counter
from typing import Dict, List, Sequence, Tuple

from .dataset import CATEGORICAL, NUMERIC, Record

TOP_ARTICLES = 10
LOG_SCALED = ("amount", "expense")  # money is heavy-tailed: the model sees log(1 + euros)


class LogisticModel:
    def __init__(self, lr: float = 0.5, epochs: int = 600, l2: float = 1e-3) -> None:
        self.lr, self.epochs, self.l2 = lr, epochs, l2
        self.levels: Dict[str, List[str]] = {}
        self.mean: List[float] = []
        self.std: List[float] = []
        self.w: List[float] = []
        self.b = 0.0

    def _raw(self, row: Record) -> Tuple[float, ...]:
        values = []
        for name in NUMERIC:
            v = float(row[name])  # type: ignore[arg-type]
            values.append(math.log1p(max(v, 0.0)) if name in LOG_SCALED else v)
        for name in CATEGORICAL:
            values += [1.0 if str(row[name]) == level else 0.0 for level in self.levels[name]]
        return tuple(values)

    def _scale(self, x: Sequence[float]) -> List[float]:
        return [(a - m) / s for a, m, s in zip(x, self.mean, self.std)]

    def fit(self, train_rows: Sequence[Record]) -> "LogisticModel":
        self.levels = {
            "vehicle_class": sorted({str(r["vehicle_class"]) for r in train_rows}),
            "article": [a for a, _ in Counter(str(r["article"]) for r in train_rows)
                        .most_common(TOP_ARTICLES)],
        }
        groups: Counter = Counter((self._raw(r), int(r["collection"]))  # type: ignore[call-overload]
                                  for r in train_rows)
        n = sum(groups.values())
        d = len(next(iter(groups))[0])
        self.mean = [sum(x[j] * c for (x, _), c in groups.items()) / n for j in range(d)]
        self.std = [(sum((x[j] - self.mean[j]) ** 2 * c for (x, _), c in groups.items()) / n) ** 0.5
                    or 1.0 for j in range(d)]
        rows = [(self._scale(x), t, c) for (x, t), c in groups.items()]
        self.w, self.b = [0.0] * d, 0.0
        for _ in range(self.epochs):
            gw, gb = [0.0] * d, 0.0
            for xs, t, c in rows:
                e = (self._p(xs) - t) * c
                gb += e
                for j in range(d):
                    gw[j] += e * xs[j]
            for j in range(d):
                self.w[j] -= self.lr * (gw[j] / n + self.l2 * self.w[j])
            self.b -= self.lr * gb / n
        return self

    def _p(self, xs: Sequence[float]) -> float:
        z = self.b + sum(w * a for w, a in zip(self.w, xs))
        return 1.0 / (1.0 + math.exp(-max(-35.0, min(35.0, z))))

    def score(self, rows: Sequence[Record]) -> List[float]:
        """Estimated probability that each fine ends in credit collection."""
        return [self._p(self._scale(self._raw(r))) for r in rows]
