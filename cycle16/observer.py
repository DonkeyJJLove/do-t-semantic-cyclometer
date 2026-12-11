"""Class-conditioned cycle reconstructions and a bounded optional measurement."""
from dataclasses import dataclass
from itertools import permutations
import numpy as np
from scipy.special import expit
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

PATHS = ("ABC", "ACB", "ABD", "BCD", "ABCD")
BASE_SCALE = 1000


@dataclass(frozen=True)
class Spec:
    name: str
    keys: str = "ABC"
    mode: str = "direct"
    cycles: bool = False
    past: bool = False
    scalar: bool = False
    forest: bool = False
    cap: int = 1700
    gate: bool = False
    offset: int = 0
    paths: tuple = PATHS
    fixed_context: bool = False
    duplicate_A: bool = False


def combine(*blocks):
    return np.column_stack(blocks)


def model(x, y, forest=False):
    if np.unique(y).size < 2:
        return Constant(float(y[0]))
    if forest:
        clf = ExtraTreesClassifier(n_estimators=48, min_samples_leaf=2, max_features=1.,
                                   random_state=919, n_jobs=1)
    else:
        clf = make_pipeline(StandardScaler(), LogisticRegression(C=1., max_iter=500))
    return clf.fit(x, y)


class Constant:
    def __init__(self, value):
        self.value = value

    def predict_proba(self, x):
        p = np.full(len(x), self.value)
        return combine(1-p, p)


def prob(clf, x):
    return np.clip(clf.predict_proba(x)[:, 1], 1e-7, 1-1e-7)


def logit(p):
    return np.log(p) - np.log1p(-p)


class Relations:
    """All fits, including units of distance, use exclusively TRAIN-map."""
    def fit(self, views, y):
        self.scales = {k: StandardScaler().fit(views[k]) for k in "ABCD"}
        z = self.standard(views)
        self.map_lenses = {k: model(views[k], y) for k in "ABCD"}
        self.maps = {}
        for h in (0, 1):
            for a, b in permutations("ABCD", 2):
                reg = Ridge(alpha=4.).fit(z[a][y == h], z[b][y == h])
                self.maps[h, a, b] = (reg.coef_.T, reg.intercept_)
        return self

    def standard(self, v):
        return {k: (v[k] - s.mean_) / s.scale_ for k, s in self.scales.items() if k in v}

    def encode(self, z, keys, paths):
        output = []
        for h in (0, 1):
            for path in paths:
                if not set(path) <= set(keys):
                    continue
                edge_errors, closures = [], []
                for i, a in enumerate(path):
                    b = path[(i+1) % len(path)]
                    w, bias = self.maps[h, a, b]
                    err = z[b] - (z[a] @ w + bias)
                    edge_errors.append(np.mean(err**2, axis=1))
                    u = z[a]
                    for j in range(len(path)):
                        src, dst = path[(i+j) % len(path)], path[(i+j+1) % len(path)]
                        w, bias = self.maps[h, src, dst]
                        u = u @ w + bias
                    residual = z[a] - u
                    closures.append(np.mean(residual**2, axis=1))
                    # Signed residuals preserve direction and time-bin geometry.
                    output.extend([residual[:, :6], err[:, :6]])
                output.extend([np.log1p(combine(*closures)), np.log1p(combine(*edge_errors))])
        return output


class Observer:
    def __init__(self, spec, relations):
        self.spec = spec
        self.rel = relations

    def matrix(self, v, keys):
        s = self.spec
        z = self.rel.standard({k: v[k] for k in keys})
        if s.scalar:
            blocks = [prob(self.rel.map_lenses[k], v[k]) for k in keys]
        else:
            blocks = [z[k] for k in keys]
        if s.duplicate_A:
            blocks.append(z["A"])
        if s.cycles:
            blocks.extend(self.rel.encode(z, keys, s.paths))
        if s.past:
            prev, ok = v["K"][:, :-1], v["K"][:, -1]
            scale = self.rel.scales["A"]
            gap = np.abs((v["A"]-prev) / scale.scale_).mean(axis=1)
            weight = ok if s.fixed_context else ok / (1 + gap)
            blocks.extend([weight, weight[:, None]*(prev-scale.mean_)/scale.scale_])
        return combine(*blocks)

    def fit(self, head, yh, meta, ym):
        s = self.spec
        self.earlykeys = s.keys.replace("D", "")
        self.lenses = {k: model(head[k], yh) for k in s.keys}
        self.base = model(self.matrix(head, self.earlykeys or s.keys), yh, s.forest)
        if s.mode == "bound":
            self.full = model(self.matrix(head, s.keys), yh, s.forest)
        elif s.mode == "direct" and "D" in s.keys and self.earlykeys:
            self.base = model(self.matrix(head, s.keys), yh, s.forest)
        m = self.meta_features(meta)
        p0 = expit(self.early_score(meta) / BASE_SCALE)
        self.error_model = model(m, (p0 >= .5) != ym)
        if s.mode == "bound":
            q = self.early_score(meta)
            late = self.late_score(meta, q)
            self.change_model = model(m, (q >= 0) != (late >= 0))
        return self

    def early_prob(self, v):
        s = self.spec
        if s.mode == "vote":
            return np.mean([prob(self.lenses[k], v[k]) for k in s.keys], axis=0)
        keys = self.earlykeys if s.mode == "bound" else s.keys
        return prob(self.base, self.matrix(v, keys))

    def meta_features(self, v):
        keys = self.earlykeys or self.spec.keys
        votes = combine(*(prob(self.lenses[k], v[k]) for k in keys))
        p = expit(self.early_score(v) / BASE_SCALE)
        return combine(np.abs(p-.5), p, votes, np.std(votes, axis=1))

    def early_score(self, v):
        return np.rint(BASE_SCALE * logit(self.early_prob(v))).astype(np.int64) + self.spec.offset

    def late_score(self, v, q):
        s = self.spec
        target = np.rint(BASE_SCALE*logit(prob(self.full, self.matrix(v, s.keys)))).astype(np.int64)
        adjustment = np.clip(target + s.offset - q, -s.cap, s.cap)
        if s.gate:
            # Trust an amendment only when the error adjudicator warrants review.
            adjustment = np.where(prob(self.error_model, self.meta_features(v)) >= .05, adjustment, 0)
        return q + adjustment

    def evaluate(self, v, lazy=False):
        s = self.spec
        q = self.early_score(v)
        if s.mode != "bound":
            need = np.full(q.shape, "D" in s.keys, dtype=bool)
            return expit(q / BASE_SCALE), need
        need = (q - s.cap < 0) & (q + s.cap >= 0)
        select = need if lazy else np.ones(q.shape, bool)
        out = q.copy()
        if np.any(select):
            sub = {k: x[select] for k, x in v.items()}
            out[select] = self.late_score(sub, q[select])
        return expit(out / BASE_SCALE), need

    def decide(self, prefix, read_flow, previous_pressure=None):
        """Raw A/B/C windows, optional callback for D. Never reads D on a certified skip."""
        from data_io import features, context
        s = self.spec
        v = {k: features(prefix[k]) for k in self.earlykeys}
        if s.past:
            prev = np.zeros_like(v["A"]) if previous_pressure is None else features(previous_pressure)
            v["K"] = context(prev, np.array([previous_pressure is not None]))
        if s.mode == "bound":
            q = self.early_score(v)
            if q[0] - s.cap >= 0 or q[0] + s.cap < 0:
                return int(q[0] >= 0), False
            v["D"] = features(read_flow())
            return int(self.late_score(v, q)[0] >= 0), True
        if "D" in s.keys:
            v["D"] = features(read_flow())
        return int(self.early_score(v)[0] >= 0), "D" in s.keys


def auc(y, p):
    return float(roc_auc_score(y, p)) if np.unique(y).size == 2 else None
