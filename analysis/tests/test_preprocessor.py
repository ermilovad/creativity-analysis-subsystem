from analysis.nlp.preprocessor import process


def test_basic():
    lems, warn = process('Кирпичи используются для строительства домов')
    assert 'кирпич' in lems
    assert warn == ''


def test_short():
    _, warn = process('да нет')
    assert warn == 'short_response'


def test_stops_removed():
    lems, _ = process('это очень хорошо и красиво')
    assert 'это' not in lems


def test_empty_text_short_response():
    lems, warn = process('   ')
    assert lems == []
    assert warn == 'short_response'
