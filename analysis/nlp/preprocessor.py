import pymorphy2
import json
import re
import inspect
import sys
from collections import namedtuple
from pathlib import Path

if not hasattr(inspect, 'getargspec'):
    ArgSpec = namedtuple('ArgSpec', 'args varargs keywords defaults')

    def _getargspec(func):
        spec = inspect.getfullargspec(func)
        return ArgSpec(spec.args, spec.varargs, spec.varkw, spec.defaults)

    inspect.getargspec = _getargspec

_nlp = None
_morph = None
_stops = None
_use_spacy = False


def _load():
    global _nlp, _morph, _stops, _use_spacy
    if _nlp is None:
        _morph = pymorphy2.MorphAnalyzer()
        p = Path(__file__).parent / 'stopwords_ru.json'
        _stops = set(json.loads(p.read_text(encoding='utf-8')))
        _nlp = False
        if not sys.platform.startswith('win'):
            try:
                import spacy
                _nlp = spacy.load('ru_core_news_sm', disable=['parser', 'ner'])
                _use_spacy = True
            except Exception:
                _use_spacy = False


def process(text: str) -> tuple[list[str], str]:
    """возвращает (леммы, предупреждение)"""
    _load()
    t = re.sub(r'\s+', ' ', text.lower().strip())
    lems = []
    if _use_spacy:
        doc = _nlp(t)
        for tok in doc:
            if tok.is_punct or tok.is_digit or tok.lemma_ in _stops:
                continue
            lem = tok.lemma_
            # резерв pymorphy2 для длинных нераспознанных форм
            if lem == tok.text and len(tok.text) > 4:
                p = _morph.parse(tok.text)
                if p and p[0].score >= 0.7:
                    lem = p[0].normal_form
            lems.append(lem)
    else:
        toks = re.findall(r"[а-яa-z0-9-]+", t)
        for tok in toks:
            if tok.isdigit() or tok in _stops:
                continue
            p = _morph.parse(tok)
            lem = p[0].normal_form if p else tok
            if lem not in _stops:
                lems.append(lem)
    warn = 'short_response' if len(lems) < 5 else ''
    return lems, warn
