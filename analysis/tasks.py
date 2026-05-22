from celery import shared_task
from .models import ResponseMetrics, ResponseVector
from .nlp.metrics import Calc


@shared_task
def recalc_group(question_id: str):
    rvecs = list(
        ResponseVector.objects
        .filter(response__question_id=question_id)
        .values('response_id', 'data')
    )
    if len(rvecs) < 2:
        return
    all_vecs = [r['data'] for r in rvecs]
    orig_vals = [
        Calc.originality(r['data'], [v for v in all_vecs if v != r['data']])
        for r in rvecs
    ]
    norm_orig = Calc.normalize(orig_vals)
    for i, r in enumerate(rvecs):
        ResponseMetrics.objects.filter(response_id=r['response_id']).update(
            originality=orig_vals[i],
            originality_norm=norm_orig[i],
        )
