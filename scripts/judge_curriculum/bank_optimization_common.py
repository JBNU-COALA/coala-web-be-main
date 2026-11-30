"""Shared case and publication helpers for the original optimization exercises."""
from hashlib import sha256
from random import Random

from .authoring import line, rows


def vocabulary_count(level):
    return 5 if level in (1, 2, 4, 5, 6, 8, 10, 12, 14, 15) else 4


def output(value):
    return line(value) if isinstance(value, (list, tuple)) else str(value)


def publish(pack, level, slug, title, tags, goal, rule, input_format, output_format,
            hint, explanation, solver, oracle, case_factory, large_case=None):
    stress = None

    def from_text(text):
        header, *data = text.splitlines()
        return tuple(map(int, header.split())), [tuple(map(int, row.split())) for row in data]

    def solve(text):
        return solver(*from_text(text))

    def check(text):
        if text.strip() == stress:
            return None
        header, data = from_text(text)
        return output(oracle(header, data))

    rng = Random(int.from_bytes(sha256(slug.encode()).digest()[:8], "big"))
    inputs = {}
    for n in (5, 1, 3, 6, 7, 8, 9, 10, 8, 6, 4, 5):
        header, data = case_factory(rng, n)
        inputs.setdefault(rows(data, *header), None)
    assert len(inputs) >= 5, slug
    example, *tests = list(inputs)[:7]
    if large_case is not None:
        header, data = large_case(rng)
        large = rows(data, *header)
        if large not in tests and large != example:
            tests.append(large)
            stress = large.strip()
    pack.add(level, slug, title, tags, goal, rule, input_format, output_format,
             hint, explanation, solve, example, None, tests, oracle=check)
