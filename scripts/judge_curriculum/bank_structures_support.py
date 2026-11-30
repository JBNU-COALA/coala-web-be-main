"""Deterministic inputs and registration for the structure problem bank."""

from random import Random


def emit(pack, level, slug, title, tags, goal, rule, fmt, out, hint,
         explanation, solve, oracle, make_input, *, edges=(), stress=None):
    """Every public sample and all small cases are checked by a second model."""
    rng = Random(slug)
    candidates = list(dict.fromkeys(edges))
    generated = []
    while len(generated) < 7:
        case = make_input(rng).strip()
        if case not in generated and case not in candidates:
            generated.append(case)
    sample = generated.pop(0)
    tests = [*candidates, *generated]
    if stress is not None and stress.strip() not in tests:
        tests.append(stress.strip())
    pack.add(level, slug, title, tags, goal, rule, fmt, out, hint, explanation,
             solve, sample, None, tests, oracle=oracle)
