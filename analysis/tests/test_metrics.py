from analysis.nlp.metrics import Calc
import numpy as np


def test_fluency():
    assert Calc.fluency(['кот', 'кот', 'дом']) == 2


def test_originality_null_small_group():
    assert Calc.originality([1, 0], [[0, 1]]) is None


def test_originality_value():
    v = [1.0, 0.0]
    g = [[0.0, 1.0], [0.707, 0.707], [0.0, 1.0]]
    o = Calc.originality(v, g)
    assert o is not None and 0 < o <= 1


def test_normalize():
    res = Calc.normalize([0.2, 0.4, 0.6, None])
    assert res[3] is None
    assert res[0] == 0.0
    assert res[2] == 1.0


def test_normalize_same_values():
    res = Calc.normalize([3.0, 3.0, None])
    assert res == [0.5, 0.5, None]


def test_mtld_short_input():
    v = Calc.mtld(['a', 'a', 'b'])
    assert 0 <= v <= 1
