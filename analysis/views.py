import csv
import math
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response as DRFResponse
from rest_framework.views import APIView

from .models import Question, Response, ResponseMetrics, ResponseVector, Session
from .nlp.metrics import Calc
from .nlp.preprocessor import process
from .nlp.profile_builder import build, label
from .nlp.vectorizer import encode, encode_batch
from .serializers import (
    MetricsSerializer,
    QuestionCreateSerializer,
    ResponseInputSerializer,
    SessionCreateSerializer,
    SessionSerializer,
)
from .tasks import recalc_group


# ── API views ─────────────────────────────────────────────────────────────────

class SessionListView(APIView):
    def get(self, request):
        sess = Session.objects.all().order_by('-created_at')
        return DRFResponse(SessionSerializer(sess, many=True).data)

    def post(self, request):
        s = SessionCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        sess = s.save()
        return DRFResponse(SessionSerializer(sess).data, status=status.HTTP_201_CREATED)


class SessionDetailView(APIView):
    def get(self, request, pk):
        sess = get_object_or_404(Session, pk=pk)
        return DRFResponse(SessionSerializer(sess).data)


class QuestionCreateView(APIView):
    def post(self, request, pk):
        sess = get_object_or_404(Session, pk=pk)
        s = QuestionCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        q = s.save(session=sess)
        return DRFResponse({'id': str(q.id), 'text': q.text}, status=status.HTTP_201_CREATED)


class ResponseView(APIView):
    authentication_classes = []   # без CSRF-проверки — публичный endpoint для испытуемых
    permission_classes = [AllowAny]

    def post(self, request):
        s = ResponseInputSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data

        lems, warn = process(d['text'])
        vec = encode(d['text'])

        resp = Response.objects.create(
            question_id=d['question_id'],
            respondent_id=d['respondent_id'],
            original_text=d['text'],
            lemmatized_text=lems,
            warning=warn,
        )
        ResponseVector.objects.create(response=resp, data=vec)

        grp_vecs = list(
            ResponseVector.objects
            .filter(response__question_id=d['question_id'])
            .exclude(response=resp)
            .values_list('data', flat=True)
        )

        f = Calc.fluency(lems)
        ld = Calc.mtld(lems)
        orig = Calc.originality(vec, grp_vecs)
        flex = Calc.flexibility(lems, grp_vecs, encode_batch)

        ResponseMetrics.objects.create(
            response=resp,
            fluency=f, lexical_diversity=ld,
            originality=orig, thematic_flexibility=flex,
        )

        recalc_group.delay(str(d['question_id']))

        return DRFResponse(
            {'id': str(resp.id), 'warning': warn},
            status=status.HTTP_201_CREATED
        )


class ProfileView(APIView):
    def get(self, request, respondent_id):
        session_id = request.query_params.get('session_id')
        if not session_id:
            return DRFResponse({'detail': 'session_id required'}, status=400)
        sess = get_object_or_404(Session, pk=session_id)
        qs = (Response.objects
              .filter(respondent_id=respondent_id, question__session=sess)
              .select_related('metrics', 'question')
              .order_by('question__order_num'))
        items = []
        for r in qs:
            m = MetricsSerializer(r.metrics).data if hasattr(r, 'metrics') else {}
            items.append({'question': r.question.text, 'text': r.original_text, 'metrics': m})
        return DRFResponse({'respondent_id': respondent_id, 'session_id': session_id, 'responses': items})


class AnalyticsView(APIView):
    def get(self, request, session_id):
        sess = get_object_or_404(Session, pk=session_id)
        question_id = request.query_params.get('question_id')
        qs = ResponseMetrics.objects.filter(response__question__session=sess)
        if question_id:
            qs = qs.filter(response__question_id=question_id)
        qs = qs.select_related('response')

        def _stats(vals):
            clean = [v for v in vals if v is not None]
            if not clean:
                return {'mean': None, 'outliers': []}
            mean = sum(clean) / len(clean)
            q1 = _percentile(clean, 25)
            q3 = _percentile(clean, 75)
            iqr = q3 - q1
            thr = q3 + 1.5 * iqr
            return {'mean': round(mean, 3), 'q1': q1, 'q3': q3, 'iqr': iqr, 'threshold': thr}

        rows = list(qs)
        orig_vals = [r.originality for r in rows]
        fl_vals = [r.fluency for r in rows]
        ld_vals = [r.lexical_diversity for r in rows]
        tf_vals = [r.thematic_flexibility for r in rows]

        orig_stats = _stats(orig_vals)
        outliers = []
        if orig_stats['mean'] is not None:
            thr = orig_stats.get('threshold', 0)
            for r in rows:
                if r.originality is not None and r.originality > thr:
                    outliers.append({
                        'respondent_id': r.response.respondent_id,
                        'originality': r.originality,
                    })

        table = []
        for r in rows:
            table.append({
                'respondent_id': r.response.respondent_id,
                'fluency': r.fluency,
                'lexical_diversity': r.lexical_diversity,
                'originality': r.originality,
                'thematic_flexibility': r.thematic_flexibility,
            })

        return DRFResponse({
            'session_id': str(session_id),
            'stats': {
                'originality': orig_stats,
                'fluency': _stats(fl_vals),
                'lexical_diversity': _stats(ld_vals),
                'thematic_flexibility': _stats(tf_vals),
            },
            'outliers': outliers,
            'table': table,
        })


class AnalyticsExportView(APIView):
    def get(self, request, session_id):
        sess = get_object_or_404(Session, pk=session_id)
        question_id = request.query_params.get('question_id')
        qs = (ResponseMetrics.objects
              .filter(response__question__session=sess)
              .select_related('response', 'response__question'))
        if question_id:
            qs = qs.filter(response__question_id=question_id)

        resp = HttpResponse(content_type='text/csv; charset=utf-8')
        resp['Content-Disposition'] = f'attachment; filename="analytics_{session_id}.csv"'
        resp.write('\ufeff')
        w = csv.writer(resp)
        w.writerow(['respondent_id', 'question', 'fluency', 'lexical_diversity',
                    'originality', 'thematic_flexibility',
                    'fluency_norm', 'lexical_diversity_norm',
                    'originality_norm', 'thematic_flexibility_norm'])
        for m in qs:
            w.writerow([
                m.response.respondent_id,
                m.response.question.text[:80],
                m.fluency, m.lexical_diversity, m.originality, m.thematic_flexibility,
                m.fluency_norm, m.lexical_diversity_norm,
                m.originality_norm, m.thematic_flexibility_norm,
            ])
        return resp


def _percentile(data, pct):
    sd = sorted(data)
    idx = (len(sd) - 1) * pct / 100
    lo, hi = int(idx), min(int(idx) + 1, len(sd) - 1)
    return sd[lo] + (sd[hi] - sd[lo]) * (idx - lo)


# ── Template views ─────────────────────────────────────────────────────────────

def login_view(request):
    if request.method == 'POST':
        u = authenticate(request, username=request.POST.get('username'),
                         password=request.POST.get('password'))
        if u:
            login(request, u)
            return HttpResponseRedirect('/')
        return render(request, 'login.html', {'error': 'неверный логин или пароль'})
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return HttpResponseRedirect('/login/')


@login_required
def dashboard(request):
    q = request.GET.get('q', '')
    sessions = Session.objects.order_by('-created_at')
    if q:
        sessions = sessions.filter(title__icontains=q)
    return render(request, 'dashboard.html', {'sessions': sessions, 'q': q})


@login_required
@ensure_csrf_cookie
def session_form(request):
    return render(request, 'session_form.html')


@login_required
@ensure_csrf_cookie
def session_detail(request, pk):
    sess = get_object_or_404(Session, pk=pk)
    return render(request, 'session_detail.html', {'session': sess})


@login_required
def analytics_view(request, pk):
    sess = get_object_or_404(Session, pk=pk)
    question_id = request.GET.get('question_id', '')
    questions = sess.questions.all()

    qs = ResponseMetrics.objects.filter(response__question__session=sess)
    if question_id:
        qs = qs.filter(response__question_id=question_id)
    qs = qs.select_related('response', 'response__question')

    rows = list(qs)

    def _avg(vals):
        cl = [v for v in vals if v is not None]
        return round(sum(cl) / len(cl), 2) if cl else None

    def _outliers(rows, attr):
        vals = [getattr(r, attr) for r in rows if getattr(r, attr) is not None]
        if len(vals) < 4:
            return []
        q1 = _percentile(vals, 25)
        q3 = _percentile(vals, 75)
        thr = q3 + 1.5 * (q3 - q1)
        return [r for r in rows if getattr(r, attr) is not None and getattr(r, attr) > thr]

    def _bar(vals, w=10):
        cl = [v for v in vals if v is not None]
        if not cl:
            return 0
        mn, mx = min(cl), max(cl)
        avg = sum(cl) / len(cl)
        return round((avg - mn) / (mx - mn) * w) if mx != mn else w // 2

    orig_vals = [r.originality for r in rows]
    fl_vals = [r.fluency for r in rows]
    ld_vals = [r.lexical_diversity for r in rows]
    tf_vals = [r.thematic_flexibility for r in rows]

    stats = {
        'originality': {'mean': _avg(orig_vals), 'bar': _bar(orig_vals)},
        'fluency': {'mean': _avg(fl_vals), 'bar': _bar(fl_vals)},
        'lexical_diversity': {'mean': _avg(ld_vals), 'bar': _bar(ld_vals)},
        'thematic_flexibility': {'mean': _avg(tf_vals), 'bar': _bar(tf_vals)},
    }
    outliers = _outliers(rows, 'originality')
    table = rows

    return render(request, 'analytics.html', {
        'session': sess,
        'questions': questions,
        'selected_q': question_id,
        'stats': stats,
        'outliers': outliers,
        'table': table,
    })


@login_required
def profile_view(request, pk, respondent_id):
    sess = get_object_or_404(Session, pk=pk)
    responses = (Response.objects
                 .filter(respondent_id=respondent_id, question__session=sess)
                 .select_related('metrics', 'question')
                 .order_by('question__order_num'))

    def _radar_svg(m) -> str:
        """строка точек для SVG polygon — точки как разделитель (locale-safe)"""
        if not m:
            return ''
        vals = [m.fluency_norm or 0, m.originality_norm or 0,
                m.lexical_diversity_norm or 0, m.thematic_flexibility_norm or 0]
        cx, cy, r = 100, 100, 80
        parts = []
        for i, v in enumerate(vals):
            a = math.radians(i * 90 - 90)
            x = cx + r * v * math.cos(a)
            y = cy + r * v * math.sin(a)
            parts.append(f"{x:.2f},{y:.2f}")
        return ' '.join(parts)

    items = []
    for resp in responses:
        m = getattr(resp, 'metrics', None)
        items.append({
            'question': resp.question.text,
            'text': resp.original_text,
            'lems': resp.lemmatized_text,
            'warning': resp.warning,
            'metrics': m,
            'labels': {
                'fluency': label(m.fluency_norm if m else None),
                'originality': label(m.originality_norm if m else None),
                'lexical_diversity': label(m.lexical_diversity_norm if m else None),
                'thematic_flexibility': label(m.thematic_flexibility_norm if m else None),
            },
        })

    first_m = items[0]['metrics'] if items else None
    radar_svg = _radar_svg(first_m)

    return render(request, 'profile.html', {
        'session': sess,
        'respondent_id': respondent_id,
        'items': items,
        'radar_svg': radar_svg,
    })


def survey_view(request, session_id):  # no login required — public for respondents
    import json
    sess = get_object_or_404(Session, pk=session_id)
    qs = [{'id': str(q.id), 'text': q.text, 'order_num': q.order_num}
          for q in sess.questions.order_by('order_num')]
    return render(request, 'survey.html', {
        'session': sess,
        'questions_json': json.dumps(qs, ensure_ascii=False),
    })


@login_required
def profile_export_csv(request, pk, respondent_id):
    sess = get_object_or_404(Session, pk=pk)
    responses = (Response.objects
                 .filter(respondent_id=respondent_id, question__session=sess)
                 .select_related('metrics', 'question')
                 .order_by('question__order_num'))

    resp = HttpResponse(content_type='text/csv; charset=utf-8')
    resp['Content-Disposition'] = f'attachment; filename="profile_{respondent_id}.csv"'
    resp.write('\ufeff')
    w = csv.writer(resp)
    w.writerow(['question', 'text', 'fluency', 'lexical_diversity',
                'originality', 'thematic_flexibility'])
    for r in responses:
        m = r.metrics if hasattr(r, 'metrics') else None
        w.writerow([
            r.question.text[:80], r.original_text[:200],
            m.fluency if m else '', m.lexical_diversity if m else '',
            m.originality if m else '', m.thematic_flexibility if m else '',
        ])
    return resp
