"""Data, scorers, per-customer contributions and scorer metrics (PROTOCOL.md §2-5).

No feature name is written in this file: any CSV with a 0/1 target column runs the same way.
"""
import hashlib
import pathlib
import re

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data" / "iranian_churn.csv"
DATA_SHA256 = "90d5fb6bd1630cd4de4b4d28fcf8b4cb92a8f6ab7484605b0799d47386f7dbe1"


def load(path=DATA, target="Churn", sha256=DATA_SHA256):
    """Features (float) and 0/1 target, one row per unique feature vector (first occurrence kept)."""
    raw = pathlib.Path(path).read_bytes()
    if sha256 and hashlib.sha256(raw).hexdigest() != sha256:
        raise SystemExit(f"checksum mismatch for {path}")
    df = pd.read_csv(path)
    df.columns = [re.sub(r"\s+", " ", c).strip() for c in df.columns]
    feats = [c for c in df.columns if c != target]
    df = df.drop_duplicates(subset=feats, keep="first").reset_index(drop=True)
    y = df[target].astype(int).to_numpy()
    if set(np.unique(y)) - {0, 1}:
        raise SystemExit("the target column must be 0/1")
    return df[feats].astype(float), y


def split(y, seed):
    """Indices of a stratified 80/20 split."""
    tr, te = next(StratifiedShuffleSplit(n_splits=1, test_size=0.2, random_state=seed).split(np.zeros(len(y)), y))
    return tr, te


def fit(name, X, y, seed):
    if name == "ebm":
        from interpret.glassbox import ExplainableBoostingClassifier
        m = ExplainableBoostingClassifier(interactions=0, random_state=seed)
    elif name == "lgbm":
        from lightgbm import LGBMClassifier
        m = LGBMClassifier(random_state=seed, verbose=-1)
    elif name == "logreg":
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    else:
        raise ValueError(name)
    return m.fit(X, y)


def proba(m, X):
    return m.predict_proba(X)[:, 1]


def contributions(m, X):
    """Per-customer, per-feature contribution in log-odds: EBM term scores, or LightGBM TreeSHAP."""
    if hasattr(m, "eval_terms"):
        if list(m.term_names_) != list(X.columns):
            raise ValueError("EBM terms are not one per feature (interactions must be 0)")
        return np.asarray(m.eval_terms(X))
    return m.booster_.predict(X, pred_contrib=True)[:, :-1]        # last column is the base value


def ece(y, p, bins=15):
    idx = np.clip(np.digitize(p, np.linspace(0, 1, bins + 1)[1:-1]), 0, bins - 1)
    return float(sum(abs(p[idx == b].mean() - y[idx == b].mean()) * (idx == b).mean()
                     for b in range(bins) if (idx == b).any()))


def empc(y, p, clv=200.0, d=10.0, f=1.0, a=6.0, b=14.0, grid=1001):
    """Expected maximum profit per customer of a retention campaign (Verbraken et al., IEEE TKDE 2013).

    y = 1 is a churner. Cut points only between distinct scores, so tied customers are targeted together.
    """
    delta, phi = d / clv, f / clv
    pi0 = y.mean()
    order = np.argsort(-p, kind="stable")
    ps, ys = p[order], y[order]
    k = np.r_[0, np.flatnonzero(np.diff(ps) != 0) + 1, len(ps)]        # allowed numbers targeted
    tp = np.r_[0, np.cumsum(ys)][k]
    fp = np.r_[0, np.cumsum(1 - ys)][k]
    F0, F1 = tp / max(ys.sum(), 1), fp / max((1 - ys).sum(), 1)
    g = np.linspace(0, 1, grid)
    profit = clv * ((g[:, None] * (1 - delta) - phi) * pi0 * F0[None, :] - (delta + phi) * (1 - pi0) * F1[None, :])
    return float(np.trapezoid(profit.max(axis=1) * stats.beta.pdf(g, a, b), g))


def scorer_metrics(y, p):
    return {"roc_auc": roc_auc_score(y, p), "pr_auc": average_precision_score(y, p), "base_rate": float(y.mean()),
            "brier": brier_score_loss(y, p), "citl": float(p.mean() - y.mean()), "ece15": ece(y, p),
            "empc": empc(y, p)}


def corrected_interval(d, n_train, n_test):
    """Mean, sd and 95% interval of paired differences over resplits (Nadeau & Bengio 2003 corrected t)."""
    d = np.asarray(d, float)
    j = len(d)
    se = np.sqrt(d.var(ddof=1) * (1 / j + n_test / n_train))
    h = stats.t.ppf(0.975, j - 1) * se
    return {"mean": float(d.mean()), "sd": float(d.std(ddof=1)), "lo": float(d.mean() - h), "hi": float(d.mean() + h)}


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, float(c - h)), min(1.0, float(c + h)))


if __name__ == "__main__":
    # self-checks: EMPC against the closed form for a perfect classifier; EBM contributions add up to its logit
    from scipy import integrate
    rng = np.random.default_rng(0)
    y = (rng.random(500) < 0.2).astype(int)
    pi0, delta, phi = y.mean(), 10 / 200, 1 / 200
    closed = integrate.quad(lambda g: max(0.0, 200 * (g * (1 - delta) - phi) * pi0) * stats.beta.pdf(g, 6, 14), 0, 1)[0]
    assert abs(empc(y, y + 0.0) - closed) < 1e-3 * closed, (empc(y, y + 0.0), closed)
    # one tie group: the only choices are target nobody or everybody
    allp = lambda g: max(0.0, 200 * ((g * (1 - delta) - phi) * pi0 - (delta + phi) * (1 - pi0)))
    closed_all = integrate.quad(lambda g: allp(g) * stats.beta.pdf(g, 6, 14), 0, 1)[0]
    assert abs(empc(y, np.zeros(500)) - closed_all) < 1e-3 * closed_all, (empc(y, np.zeros(500)), closed_all)
    X, yy = load()
    assert len(X) == 2836, len(X)
    tr, te = split(yy, 0)
    m = fit("ebm", X.iloc[tr], yy[tr], 0)
    c = contributions(m, X.iloc[te])
    logit = m.intercept_[0] + c.sum(axis=1)
    assert np.allclose(1 / (1 + np.exp(-logit)), proba(m, X.iloc[te]), atol=1e-6)
    print(f"core self-check ok: rows {len(X)}, churn rate {yy.mean():.4f}, EMPC perfect {closed:.4f}")
