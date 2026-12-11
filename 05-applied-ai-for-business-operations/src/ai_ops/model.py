"""Logistic regression in pure Python (no dependencies). Fit on the TRAIN split only."""
import math
from .dataset import FEATURES, INCIDENT_TYPES


def _raw(row):
    v = [float(row[f]) for f in FEATURES]
    v += [1.0 if row["incident_type"] == t else 0.0 for t in INCIDENT_TYPES]
    return v


class LogisticModel:
    def __init__(self, lr=0.1, epochs=300, l2=1e-3):
        self.lr, self.epochs, self.l2 = lr, epochs, l2
        self.mean = self.std = self.w = None
        self.b = 0.0
        self.threshold = 0.5

    def _scale(self, x):
        return [(a - m) / s for a, m, s in zip(x, self.mean, self.std)]

    def fit(self, train_rows):
        X = [_raw(r) for r in train_rows]
        y = [r["critical"] for r in train_rows]
        n, d = len(X), len(X[0])
        self.mean = [sum(c) / n for c in zip(*X)]  # statistics from train only
        self.std = [(sum((a - m) ** 2 for a in c) / n) ** 0.5 or 1.0
                    for c, m in zip(zip(*X), self.mean)]
        Xs = [self._scale(x) for x in X]
        self.w = [0.0] * d
        self.b = 0.0
        for _ in range(self.epochs):
            gw, gb = [0.0] * d, 0.0
            for x, t in zip(Xs, y):
                e = self._p(x) - t
                gb += e
                for j in range(d):
                    gw[j] += e * x[j]
            for j in range(d):
                self.w[j] -= self.lr * (gw[j] / n + self.l2 * self.w[j])
            self.b -= self.lr * gb / n
        return self

    def _p(self, xs):
        z = self.b + sum(w * a for w, a in zip(self.w, xs))
        return 1.0 / (1.0 + math.exp(-max(-35.0, min(35.0, z))))

    def predict_proba(self, rows):
        return [self._p(self._scale(_raw(r))) for r in rows]

    def tune_threshold(self, val_rows, beta=2.0):
        """Choose the threshold on VALIDATION maximising F-beta (recall-weighted)."""
        probs, y = self.predict_proba(val_rows), [r["critical"] for r in val_rows]
        best, best_t = -1.0, 0.5
        for k in range(2, 96, 2):
            t = k / 100.0
            tp = sum(1 for p, a in zip(probs, y) if p >= t and a)
            fp = sum(1 for p, a in zip(probs, y) if p >= t and not a)
            fn = sum(1 for p, a in zip(probs, y) if p < t and a)
            den = (1 + beta ** 2) * tp + beta ** 2 * fn + fp
            f = (1 + beta ** 2) * tp / den if den else 0.0
            if f > best:
                best, best_t = f, t
        self.threshold = best_t
        return best_t

    def predict(self, rows):
        return [int(p >= self.threshold) for p in self.predict_proba(rows)]
