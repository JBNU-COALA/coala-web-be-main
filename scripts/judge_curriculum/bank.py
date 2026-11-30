"""Generate or check the additional 840 problems in the 1,020-problem catalog."""

import argparse
from collections import Counter, defaultdict
from importlib import import_module
import json
import lzma
from pathlib import Path
import re
import unicodedata
import zipfile

from .__main__ import MIGRATIONS, PACKS, problem_migration
from .taxonomy import ALGORITHMS, STARTERS, STRUCTURES


MIGRATION = MIGRATIONS / "V20261201_1330__expand_judge_problem_bank.sql"
BANK_MODULES = (
    "bank_simulation", "bank_windows", "bank_search",
    "bank_graphs", "bank_optimization", "bank_structures",
)


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalpha())


def narrative(problem):
    return problem.statement.split("\n\n## 입력", 1)[0]


def build():
    problems = [p for module in BANK_MODULES
                for p in import_module(f".{module}", __package__).build()]
    primary = [p for module in PACKS
               for p in import_module(f".{module}", __package__).pack.problems]
    baseline = (MIGRATIONS / "V20261201_1300__judge_curriculum.sql").read_text(encoding="utf-8")
    starter_titles = [s.replace("''", "'") for s in re.findall(
        r"SELECT\n    'coala-[a-z0-9-]+', '((?:[^']|'')+)',\n", baseline)]
    assert len(starter_titles) == len(STARTERS) == 36
    used_ids = {p.id for p in primary} | {f"coala-{s}" for s in STARTERS}
    used_titles = {normalize(t) for t in starter_titles} | {normalize(p.title) for p in primary}
    used_rules = {normalize(narrative(p)) for p in primary}
    behavior_on_shared_cases = {}
    concepts = ALGORITHMS.keys() | STRUCTURES.keys()
    levels = defaultdict(Counter)
    for p in problems:
        assert p.id not in used_ids, p.id
        title = normalize(p.title)
        assert title and title not in used_titles, p.title
        rule = normalize(narrative(p))
        assert len(rule) >= 35 and rule not in used_rules, p.id
        assert p.track in PACKS.values() and set(p.tags) <= concepts, p.id
        assert len({case["output"] for case in [*p.samples, *p.tests]}) > 1, p.id
        shared_behavior = (p.track, p.level, tuple(
            (case["input"], case["output"]) for case in [*p.samples, *p.tests]))
        assert shared_behavior not in behavior_on_shared_cases, (
            p.id, behavior_on_shared_cases.get(shared_behavior))
        behavior_on_shared_cases[shared_behavior] = p.id
        levels[p.track][p.level] += 1
        used_ids.add(p.id)
        used_titles.add(title)
        used_rules.add(rule)
    assert len(problems) == 840 and len(primary) + len(STARTERS) + len(problems) == 1020
    for track in PACKS.values():
        slots = levels[track]
        assert set(slots) == set(range(1,16)) and set(slots.values()) == {4,5}, (track, slots)
        assert sum(slots.values()) == 70, (track, slots)
    return sorted(problems, key=lambda p: (p.track, p.level, p.id))


def compare_archive(problems, archive):
    """Check normalized titles and substantial narrative sentences against the supplied archive."""
    by_prefix = defaultdict(set)
    for p in problems:
        for sentence in re.split(r"[.!?]\s+|\n+", narrative(p)):
            norm = normalize(sentence)
            if len(norm) >= 36:
                by_prefix[norm[:12]].add((norm, p.id))
    # Limit matching to the archive; its statements and solutions never reach the migration authoring path.
    titles = {normalize(p.title): p.id for p in problems}
    with zipfile.ZipFile(archive) as z:
        with z.open("original/problem_catalog.jsonl") as catalog:
            for row in catalog:
                comparable = normalize(json.loads(row)["title"])
                assert comparable not in titles, f"Archived title match: {titles.get(comparable)}"
        with z.open("original/problems.jsonl.xz") as raw, lzma.open(raw) as entries:
            for row in entries:
                text = normalize(json.loads(row).get("statement") or "")
                for i in range(len(text) - 35):
                    for sentence, problem_id in by_prefix.get(text[i:i+12], ()):
                        assert not text.startswith(sentence, i), f"Archived sentence match: {problem_id}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    problems = build()
    if args.archive:
        compare_archive(problems, args.archive)
    sql = problem_migration(problems).replace(
        "original problem packs", "original problem bank packs", 1)
    if args.check:
        assert MIGRATION.read_text(encoding="utf-8") == sql, f"Regenerate {MIGRATION.name}"
    else:
        MIGRATION.write_text(sql, encoding="utf-8", newline="\n")
    print(f"{len(problems)} new problems, {sum(len(p.tests) for p in problems)} hidden cases, 1020 total problems")


if __name__ == "__main__":
    main()
