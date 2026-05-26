import hashlib

from shared.models import ScoredKeyword


def cluster_keywords(keywords: list[ScoredKeyword]) -> list[ScoredKeyword]:
    try:
        from sentence_transformers import SentenceTransformer
        from sklearn.cluster import AgglomerativeClustering
        import numpy as np

        if len(keywords) < 3:
            for kw in keywords:
                kw.cluster_id = _hash_cluster(kw.keyword)
            return keywords

        model = SentenceTransformer("all-MiniLM-L6-v2")
        texts = [k.keyword for k in keywords]
        embeddings = model.encode(texts)
        n_clusters = min(10, max(2, len(keywords) // 5))
        clustering = AgglomerativeClustering(n_clusters=n_clusters)
        labels = clustering.fit_predict(embeddings)

        for kw, label in zip(keywords, labels):
            kw.cluster_id = f"cluster_{label}"
        return keywords
    except Exception:
        for kw in keywords:
            kw.cluster_id = _hash_cluster(kw.keyword)
        return keywords


def _hash_cluster(keyword: str) -> str:
    h = hashlib.md5(keyword.encode()).hexdigest()[:6]
    return f"cluster_{h}"
