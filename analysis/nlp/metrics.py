import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


class Calc:

    @staticmethod
    def fluency(lems: list[str]) -> int:
        return len(set(lems))

    @staticmethod
    def mtld(lems: list[str], thr: float = 0.72) -> float:
        if len(lems) < 5:
            return len(set(lems)) / max(len(lems), 1)

        def _pass(seq):
            types, tokens, segs, cur = set(), 0, 0, 0
            for w in seq:
                types.add(w); tokens += 1; cur += 1
                if len(types) / tokens <= thr:
                    segs += cur; cur = 0; types = set(); tokens = 0
            if tokens > 0:
                segs += cur * (1 - len(types) / tokens) / (1 - thr)
            return segs

        fwd = _pass(lems)
        bwd = _pass(lems[::-1])
        return (fwd + bwd) / 2 if (fwd + bwd) > 0 else 0.0

    @staticmethod
    def originality(v: list[float], group: list[list[float]]) -> float | None:
        if len(group) < 3:
            return None
        vi = np.array(v)
        G = np.array(group)
        # косинусное расстояние = 1 - dot (векторы нормализованы)
        sims = G @ vi
        return float(np.mean(1 - sims))

    @staticmethod
    def flexibility(lems: list[str], group_vecs: list[list[float]],
                    enc_fn) -> int | None:
        if len(group_vecs) < 4:
            return None
        G = np.array(group_vecs)
        # оптимальное k по силуэту
        best_k, best_s = 2, -1
        for k in range(2, min(8, len(G))):
            km = KMeans(n_clusters=k, n_init=5, random_state=0).fit(G)
            s = silhouette_score(G, km.labels_)
            if s > best_s:
                best_k, best_s = k, s
        km = KMeans(n_clusters=best_k, n_init=5, random_state=0).fit(G)
        centers = km.cluster_centers_
        lem_vecs = enc_fn(lems) if lems else np.zeros((0, G.shape[1]))
        labels = set()
        for lv in lem_vecs:
            dists = np.linalg.norm(centers - lv, axis=1)
            labels.add(int(np.argmin(dists)))
        return len(labels)

    @staticmethod
    def normalize(vals: list[float | None]) -> list[float | None]:
        clean = [v for v in vals if v is not None]
        if not clean:
            return [None] * len(vals)
        mn, mx = min(clean), max(clean)
        if mx == mn:
            return [0.5 if v is not None else None for v in vals]
        return [round((v - mn) / (mx - mn), 4) if v is not None else None
                for v in vals]
