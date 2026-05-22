def build(metrics: dict, warn: str) -> dict:
    return {
        'fluency': metrics.get('fluency'),
        'lexical_diversity': metrics.get('lexical_diversity'),
        'originality': metrics.get('originality'),
        'thematic_flexibility': metrics.get('thematic_flexibility'),
        'fluency_norm': metrics.get('fluency_norm'),
        'lexical_diversity_norm': metrics.get('lexical_diversity_norm'),
        'originality_norm': metrics.get('originality_norm'),
        'thematic_flexibility_norm': metrics.get('thematic_flexibility_norm'),
        'warning': warn,
    }


def label(norm_val: float | None) -> str:
    if norm_val is None:
        return 'нет данных'
    if norm_val < 0.33:
        return 'ниже среднего'
    if norm_val < 0.66:
        return 'около среднего'
    return 'выше среднего'
