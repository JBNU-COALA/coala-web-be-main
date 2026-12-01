"""Contract, differential and editorial regression checks for the 60 new tasks."""
import copy
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
import lzma

from judge_curriculum.foundation_catalog import SPECS
from judge_curriculum.foundation_cases import array
from judge_curriculum.foundation_contracts import validate
from judge_curriculum.foundation_oracles import oracle
from judge_curriculum.foundation_solvers import solve
from judge_curriculum.foundations import (
    apply_prose, build, compare_archive, migration, prose_document, rendered, verify_random,
)


class FoundationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.problems = build()

    def equal_answers(self, kind, text):
        validate(kind, text)
        self.assertEqual(rendered(solve(kind, text)).split(), rendered(oracle(kind, text)).split(), (kind, text))

    def test_every_pack_case_has_a_valid_input_and_independent_answer(self):
        self.assertEqual(len(self.problems), 60)
        self.assertEqual(sum(len(p.tests) for p in self.problems), 953)
        for problem, spec in zip(self.problems, SPECS):
            self.assertEqual(problem.id, "coala-foundation-" + spec.kind)
            for case in [*problem.samples, *problem.tests]:
                with self.subTest(problem=problem.id):
                    validate(spec.kind, case["input"])
                    self.assertEqual(case["output"].split(), rendered(oracle(spec.kind, case["input"])).split())
            self.assertGreater(len({c["output"] for c in [*problem.samples, *problem.tests]}), 1)

    def test_reproducible_random_cases_cover_every_task(self):
        self.assertEqual(verify_random(10), 600)

    def test_exhaustive_short_bracket_sequences(self):
        for size in range(1, 7):
            for letters in product("()[]", repeat=size):
                self.equal_answers("brackets", "".join(letters))

    def test_exhaustive_duplicate_and_zero_array_cases(self):
        for size in range(1, 6):
            for values in product((0, 1, 2), repeat=size):
                for kind in ("undo", "next-greater", "first-min", "rank", "lis", "nonadjacent"):
                    self.equal_answers(kind, array(values))
                for budget in (0, 1, 3):
                    self.equal_answers("budget-window", array(values, size, budget))
                for target in (0, 2, 4):
                    self.equal_answers("pair-sum", array(values, size, target))
                    self.equal_answers("subset-sum", array(values, size, target))

    def test_hand_calculated_extremes_and_counterexamples(self):
        examples = [
            ("add", "1000000000 1000000000", "2000000000"),
            ("array-sum", array([10**9] * 1000), "1000000000000"),
            ("subset-sum", array([0] * 18, 18, 0), "262144"),
            ("pair-sum", array([0] * 1000, 1000, 0), "499500"),
            ("nonadjacent", array([-1] * 200), "0"),
            ("lis", array(range(1000)), "1000"),
            ("coin-dp", "3 6\n1 3 4", "2"),
            ("window-max", "4 2\n-8 -2 -7 -2", "-9"),
            ("rank", "4\n9 9 2 2", "1 1 3 3"),
            ("grid-walk", "2 2 1 1\n.#\n##\nRDLU", "1 1 1"),
            ("topological", "3 3\n1 2\n2 3\n3 1", "0"),
            ("via", "2 2 1 2 1\n1 2 4\n2 1 3", "7"),
            ("tree-distance", "5 3\n0 1 2 3 4\n1 5\n3 3\n4 2", "4 0 2"),
            ("kth-on", "3 5\n0 0 0\n2 1\n1 3\n2 1\n1 3\n2 1", "-1 3 -1"),
            ("assign-sum", "2 4\n5 5\n1 1 8\n1 1 8\n2 1 2\n2 1 1", "13 8"),
            ("range-add", "2 4\n1 2\n1 1 2 -3\n1 2 2 5\n2 1\n2 2", "-2 4"),
        ]
        for kind, text, expected in examples:
            with self.subTest(kind=kind):
                validate(kind, text)
                self.assertEqual(rendered(solve(kind, text)).split(), expected.split())
                self.assertEqual(rendered(oracle(kind, text)).split(), expected.split())
        for n, expected in enumerate((1, 0, 0, 2, 10, 4, 40, 92, 352, 724), 1):
            self.assertEqual(solve("queens", str(n)), expected)
            self.assertEqual(oracle("queens", str(n)), expected)

    def test_output_lines_match_the_public_format(self):
        multiline = {"table", "membership", "range-count", "range-sum", "rectangle-sum",
                     "stream-top", "queue", "connectivity", "tree-distance", "assign-sum",
                     "range-add", "range-min", "kth-on"}
        for spec in SPECS:
            if spec.kind in multiline:
                result = str(solve(spec.kind, spec.sample)).strip()
                self.assertEqual(len(result.splitlines()), len(spec.answer.splitlines()), spec.kind)

    def test_invalid_input_is_rejected_before_a_case_is_published(self):
        invalid = [
            ("division", "1 0"), ("inside", "2 4 1"), ("array-sum", "2\n1"),
            ("word-winner", "2\na b"), ("queue", "1\nPUSH 2"),
            ("degrees", "2 2\n1 2\n2 1"), ("weighted", "2 1 1 2\n1 2 -1"),
            ("depths", "3\n0 1 3"), ("coin-dp", "2 4\n2 2"),
            ("range-sum", "2 1\n1 2\n2 1"), ("kth-on", "2 1\n1 2\n2 1"),
            ("grid-walk", "1 1 1 1\n#\nU"),
        ]
        for kind, text in invalid:
            with self.subTest(kind=kind), self.assertRaises((AssertionError, ValueError)):
                validate(kind, text)

    def test_prose_edits_cannot_replace_cases_ids_or_contract_numbers(self):
        document = prose_document(self.problems)
        revised = copy.deepcopy(document)
        revised["problems"][0]["hint"] = "두 값을 읽은 다음 합을 구해 출력하세요."
        result = apply_prose(self.problems, revised)
        self.assertNotEqual(result[0].hint, self.problems[0].hint)
        self.assertEqual(result[0].tests, self.problems[0].tests)
        self.assertEqual(result[0].samples, self.problems[0].samples)
        mutations = [
            lambda d: d["problems"][0].update(tests=[]),
            lambda d: d["problems"][0].update(id="coala-unrelated"),
            lambda d: d["problems"].append(d["problems"][0]),
            lambda d: d.update(sourceSha256="stale"),
            lambda d: d["problems"][0].update(hint="입력·출력을 확인하세요."),
            lambda d: d["problems"][0].update(statement=d["problems"][0]["statement"].replace("1,000,000,000", "100")),
            lambda d: d["problems"][0].update(statement=d["problems"][0]["statement"].replace("-1,000,000,000", "1,000,000,000")),
            lambda d: d["problems"][0].update(statement=d["problems"][0]["statement"].replace("≤", "<")),
            lambda d: d["problems"][5].update(statement=d["problems"][5]["statement"].replace("LESS", "SMALLER")),
        ]
        for mutation in mutations:
            invalid = copy.deepcopy(document)
            mutation(invalid)
            with self.assertRaises(ValueError):
                apply_prose(self.problems, invalid)

    def test_migration_is_additive_and_foundations_come_first(self):
        sql = migration(self.problems)
        self.assertIn("ADD COLUMN learning_order INTEGER NOT NULL DEFAULT 1000", sql)
        self.assertEqual(sql.count("INSERT INTO judge_problems\n"), 60)
        self.assertEqual(sql.count("UPDATE judge_problems SET learning_order ="), 60)
        self.assertIn("learning_order = 1 WHERE id = 'coala-foundation-add'", sql)
        self.assertNotIn("DELETE FROM", sql)
        self.assertNotIn("DROP TABLE", sql)
        self.assertNotIn("UPDATE judge_submissions", sql)

    def test_archive_comparison_exempts_only_the_common_arithmetic_title(self):
        with tempfile.TemporaryDirectory() as temporary:
            archive = Path(temporary) / "archive.zip"
            def write_source(title, statement="독립적으로 작성한 원문입니다."):
                with zipfile.ZipFile(archive, "w") as output:
                    output.writestr("original/problem_catalog.jsonl", json.dumps({"title": title}, ensure_ascii=False) + "\n")
                    raw = (json.dumps({"statement": statement}, ensure_ascii=False) + "\n").encode()
                    output.writestr("original/problems.jsonl.xz", lzma.compress(raw))
            write_source("A+B")
            self.assertEqual(compare_archive(self.problems, archive)["allowedArithmeticTitleMatches"], 1)
            write_source("세 정수의 곱")
            with self.assertRaisesRegex(ValueError, "title match"):
                compare_archive(self.problems, archive)
            long_problem = next(p for p in self.problems if p.id == "coala-foundation-grid-walk")
            write_source("A+B", long_problem.statement)
            with self.assertRaisesRegex(ValueError, "sentence match"):
                compare_archive(self.problems, archive)


if __name__ == "__main__":
    unittest.main()
