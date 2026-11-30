"""Utilities shared by the original Coala problem packs."""

from dataclasses import dataclass
import json
import re

# Each pack contributes stages 2–5. The stage 1 problems live in the original migration.
LEVELS = (2, 3, 4, 5, 7, 8, 9, 10, 12, 13, 14, 15)


def line(items):
    return " ".join(map(str, items))


def rows(items, *header):
    return line(header or (len(items),)) + "\n" + "\n".join(
        item if isinstance(item, str) else line(item) for item in items
    )


def array(items, *header):
    return line(header or (len(items),)) + "\n" + line(items)


def ints(text):
    return list(map(int, text.split()))


def matrix(text):
    return [ints(row) for row in text.splitlines()]


def grid(items):
    return rows(items, len(items), len(items[0]))


@dataclass(frozen=True)
class Problem:
    id: str
    title: str
    track: str
    level: int
    tags: tuple[str, ...]
    goal: str
    statement: str
    hint: str
    explanation: str
    samples: list[dict[str, str]]
    tests: list[dict[str, str]]


class Pack:
    def __init__(self, track):
        self.track = track
        self.problems = []

    def add(self, slug, title, tags, goal, rule, input_format, output_format,
            hint, explanation, solve, example, answer, tests, *, oracle=None):
        """Register a level in curricular order and compare the sample with its hand-written answer."""
        self._add(LEVELS[len(self.problems)], slug, title, tags, goal, rule, input_format, output_format,
                  hint, explanation, solve, example, answer, tests, oracle)

    def _add(self, level, slug, title, tags, goal, rule, input_format, output_format,
             hint, explanation, solve, example, answer, tests, oracle):
        def rendered(output):
            if isinstance(output, (tuple, list)):
                output = line(output)
            return str(output).strip() + "\n"

        def case(text):
            inp = text.strip() + "\n"
            out = rendered(solve(inp))
            assert inp.strip() and out.strip(), slug
            assert max(len(inp.encode()), len(out.encode())) <= 32768, slug
            if oracle is not None:
                expected = oracle(inp)
                if expected is not None:
                    assert out.split() == rendered(expected).split(), (slug, inp, out, expected)
            return {"input": inp, "output": out}

        sample = case(example)
        if answer is not None:
            assert sample["output"].split() == rendered(answer).split(), (slug, sample, answer)
        private = [case(text) for text in tests]
        assert 3 <= len(private) <= 20, slug
        assert len({c['input'] for c in [sample, *private]}) == len(private) + 1, slug
        assert len(json.dumps(private).encode()) <= 500_000, slug

        text = f"{rule}\n\n## 입력\n\n{input_format}\n\n## 출력\n\n{output_format}"
        problem = Problem(f"coala-{slug}", title, self.track, level,
                          tuple(tags.split()), goal, text, hint, explanation, [sample], private)
        limits = (80, 150, 40, 250, 40000, 2000, 8000)
        values = (problem.id, title, self.track, goal, text, hint, explanation)
        assert all(x.strip() and len(x) <= n for x, n in zip(values, limits)), slug
        assert re.fullmatch("[a-z0-9][a-z0-9-]*", problem.id), slug
        assert problem.tags and len(set(problem.tags)) == len(problem.tags), slug
        self.problems.append(problem)


class BankPack(Pack):
    def add(self, level, slug, title, tags, goal, rule, input_format, output_format,
            hint, explanation, solve, example, answer, tests, *, oracle):
        """Register a bank problem with a separately implemented sample oracle."""
        assert 1 <= level <= 15 and len(tests) >= 4, slug
        sample = example.strip() + "\n"
        expected_sample = oracle(sample)
        assert expected_sample is not None, slug
        cross_checks = 0

        def check(text):
            nonlocal cross_checks
            result = expected_sample if text == sample else oracle(text)
            if result is not None:
                cross_checks += 1
            return result

        self._add(level, slug, title, tags, goal, rule, input_format, output_format,
                  hint, explanation, solve, example, answer, tests, check)
        assert cross_checks >= 3, f"Expected an independent sample and two private checks: {slug}"
