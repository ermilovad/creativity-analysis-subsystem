import numpy as np
import os
import hashlib
import sys

_model = None
_use_stub = False


def _stub_vec(text: str, dim: int = 768) -> list[float]:
    b = hashlib.sha256(text.encode('utf-8')).digest()
    vals = [((b[i % len(b)] / 255.0) * 2.0 - 1.0) for i in range(dim)]
    n = sum(v * v for v in vals) ** 0.5
    if n == 0:
        return [0.0] * dim
    return [v / n for v in vals]


def _load():
    global _model, _use_stub
    if _model is None:
        if sys.platform.startswith('win') or os.getenv('DISABLE_ST', '0') == '1':
            _use_stub = True
            _model = False
            return
        try:
            from sentence_transformers import SentenceTransformer
            name = os.getenv('ST_MODEL', 'paraphrase-multilingual-mpnet-base-v2')
            _model = SentenceTransformer(name)
        except Exception:
            _use_stub = True
            _model = False


def encode(text: str) -> list[float]:
    _load()
    if _use_stub:
        return _stub_vec(text)
    vec = _model.encode(text, normalize_embeddings=True)
    return vec.tolist()


def encode_batch(texts: list[str]) -> np.ndarray:
    _load()
    if _use_stub:
        return np.array([_stub_vec(t) for t in texts], dtype=float)
    return _model.encode(texts, normalize_embeddings=True)
