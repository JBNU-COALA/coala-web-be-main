"""Build and review the separate 60-problem foundation expansion.

Run from scripts: python -m judge_curriculum.foundations --export-prose PATH
Only --write creates the new migration. Frozen historical generators are untouched.
"""
import argparse
from collections import Counter
from dataclasses import replace
import hashlib
import json
import lzma
from pathlib import Path
import re
from random import Random
import unicodedata
import zipfile

from .authoring import BankPack
from .foundation_catalog import SPECS
from .foundation_cases import private_inputs, random_case
from .foundation_contracts import validate
from .foundation_oracles import oracle
from .foundation_solvers import solve
from .taxonomy import ALGORITHMS, STRUCTURES

PROSE_FIELDS = ("title", "goal", "statement", "hint", "explanation")
PROSE_LIMITS = dict(zip(PROSE_FIELDS, (150, 250, 40000, 2000, 8000)))
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MIGRATION = ROOT / "src/main/resources/db/migration/V20261201_2300__add_foundation_problem_pack.sql"


def rendered(value):
    return " ".join(map(str, value)) if isinstance(value, (list, tuple)) else str(value)


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def build():
    problems = []
    for spec in SPECS:
        pack = BankPack(spec.track)
        private = private_inputs(spec.kind, spec.sample)
        for text in [spec.sample, *private]:
            validate(spec.kind, text)
        pack.add(spec.level, "foundation-" + spec.kind, spec.title, spec.tags, spec.goal,
                 spec.rule, spec.input_format, spec.output_format, spec.hint, spec.explanation,
                 lambda text, kind=spec.kind: solve(kind, text), spec.sample, spec.answer,
                 private,
                 oracle=lambda text, kind=spec.kind: oracle(kind, text))
        problems.extend(pack.problems)
    assert len(problems) == 60
    assert len({p.id for p in problems}) == 60
    assert len({p.title for p in problems}) == 60
    expected = {"simulation": 16, **{t: 4 for t in (
        "hash-string", "stack-queue", "sort-search", "prefix-window", "greedy-heap",
        "graph-traversal", "shortest-path", "dynamic-programming", "tree-connectivity",
        "range-queries", "backtracking")}}
    assert Counter(p.track for p in problems) == expected
    for problem in problems:
        assert all(tag in ALGORITHMS or tag in STRUCTURES for tag in problem.tags), problem.id
    return problems


def prose_document(problems):
    return {
        "schemaVersion": 1,
        "sourceSha256": digest([{field: getattr(p, field) for field in ("id", *PROSE_FIELDS)} for p in problems]),
        "problems": [{field: getattr(p, field) for field in ("id", *PROSE_FIELDS)} for p in problems],
    }


def apply_prose(problems, document):
    """Allow prose-only edits while rejecting stale, missing or altered contracts."""
    original = prose_document(problems)
    if not isinstance(document, dict) or set(document) != set(original):
        raise ValueError("Expected schemaVersion, sourceSha256 and problems only")
    if document["schemaVersion"] != 1 or document["sourceSha256"] != original["sourceSha256"]:
        raise ValueError("The editorial file does not match the current source prose")
    rows = document["problems"]
    if not isinstance(rows, list) or len(rows) != len(problems):
        raise ValueError("The editorial file must contain every problem exactly once")
    edits = {}
    for item in rows:
        if not isinstance(item, dict) or set(item) != {"id", *PROSE_FIELDS}:
            raise ValueError("Only id and the five prose fields may appear in a problem")
        if not isinstance(item["id"], str) or item["id"] in edits:
            raise ValueError("Invalid or duplicate problem id")
        for field, limit in PROSE_LIMITS.items():
            value = item[field]
            if not isinstance(value, str) or not value.strip() or len(value) > limit:
                raise ValueError(f"Invalid {field}: {item['id']}")
            if any(char in value for char in "·ㆍ‧"):
                raise ValueError(f"Middle dots are not permitted: {item['id']} {field}")
        edits[item["id"]] = item
    if set(edits) != {p.id for p in problems}:
        raise ValueError("The editorial file changed the problem id set")
    results = []
    for problem in problems:
        item = edits[problem.id]
        # Editorial changes must retain all numerical literals and the two IO sections.
        # This is a mechanical guard, not a substitute for a human semantic review.
        for field in PROSE_FIELDS:
            numeric = lambda value: Counter(re.findall(r"[-+]?\d[\d,]*(?:\.\d+)?", value.replace("−", "-")))
            if numeric(item[field]) != numeric(getattr(problem, field)):
                raise ValueError(f"Numerical contract changed: {problem.id} {field}")
        if item["statement"].count("## 입력") != 1 or item["statement"].count("## 출력") != 1:
            raise ValueError(f"Input/output sections changed: {problem.id}")
        for label, pattern in (("comparison symbols", r"[≤≥<>=]"), ("input/output tokens", r"\b[A-Z][A-Z0-9]*\b")):
            if Counter(re.findall(pattern, item["statement"])) != Counter(re.findall(pattern, problem.statement)):
                raise ValueError(f"Changed {label}: {problem.id}")
        results.append(replace(problem, **{field: item[field] for field in PROSE_FIELDS}))
    if len({p.title for p in results}) != len(results):
        raise ValueError("Editorial titles must remain distinct")
    return results


def verify_random(trials=20):
    checks = 0
    for spec in SPECS:
        rng = Random("coala-foundations-independent-review:" + spec.kind)
        for _ in range(trials):
            text = random_case(spec.kind, rng)
            validate(spec.kind, text)
            actual, expected = solve(spec.kind, text), oracle(spec.kind, text)
            assert rendered(actual).split() == rendered(expected).split(), (spec.kind, text, actual, expected)
            checks += 1
    return checks


def compare_archive(problems, archive):
    """Check exact normalized titles and substantial narrative sentences.

    The sole allowed title match is the elementary expression A+B. All of that
    problem's narrative remains subject to the same sentence comparison.
    This mechanical check is not a legal determination or semantic plagiarism test.
    """
    from .bank import narrative, normalize
    def title_key(value):
        return "".join(char for char in unicodedata.normalize("NFKC", value).casefold()
                       if char.isalnum() or char in "+-*/=")
    titles = {title_key(p.title): p.id for p in problems}
    sentences = {}
    for problem in problems:
        rule = normalize(narrative(problem))
        if len(rule) >= 16:
            sentences[rule] = problem.id
        for field in (narrative(problem), problem.goal, problem.hint, problem.explanation):
            for sentence in re.split(r"[.!?]\s+|\n+", field):
                normalized = normalize(sentence)
                if len(normalized) >= 24:
                    sentences[normalized] = problem.id
    pattern = re.compile("|".join(map(re.escape, sorted(sentences, key=len, reverse=True))))
    title_count = statement_count = allowed = 0
    with zipfile.ZipFile(archive) as source:
        with source.open("original/problem_catalog.jsonl") as catalog:
            for raw in catalog:
                key = title_key(json.loads(raw)["title"])
                title_count += 1
                if key not in titles:
                    continue
                if key == "a+b" and titles[key] == "coala-foundation-add":
                    allowed += 1
                    continue
                raise ValueError(f"Archived title match: {titles[key]}")
        with source.open("original/problems.jsonl.xz") as compressed, lzma.open(compressed) as statements:
            for raw in statements:
                statement_count += 1
                text = normalize(json.loads(raw).get("statement") or "")
                match = pattern.search(text)
                if match:
                    raise ValueError(f"Archived substantial sentence match: {sentences[match.group()]}")
    return {"archiveTitlesCompared": title_count, "archiveStatementsCompared": statement_count,
            "proseFragmentsCompared": len(sentences), "allowedArithmeticTitleMatches": allowed}


def migration(problems):
    from .__main__ import literal, problem_migration
    sql = problem_migration(problems)
    sql = sql.replace("-- Generated from the original problem packs in scripts/judge_curriculum.",
                       "-- Generated by python -m judge_curriculum.foundations from 60 newly authored tasks.\n"
                       "-- Existing problem IDs, cases and learner progress are not modified.\n"
                       "ALTER TABLE judge_problems ADD COLUMN learning_order INTEGER NOT NULL DEFAULT 1000;", 1)
    return sql + "\n-- Present foundational tasks before older tasks at the same stage.\n" + "\n".join(
        f"UPDATE judge_problems SET learning_order = {index} WHERE id = {literal(problem.id)};"
        for index, problem in enumerate(problems, 1)
    ) + "\n"


def report(problems, random_checks):
    return {
        "problemCount": len(problems),
        "topicCounts": dict(sorted(Counter(p.track for p in problems).items())),
        "basicStageCounts": dict(sorted(Counter(p.level for p in problems).items())),
        "sampleCount": sum(len(p.samples) for p in problems),
        "privateCaseCount": sum(len(p.tests) for p in problems),
        "additionalDifferentialChecks": random_checks,
        "caseSha256": digest([{ "id": p.id, "samples": p.samples, "tests": p.tests } for p in problems]),
        "proseSha256": prose_document(problems)["sourceSha256"],
    }


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-prose", type=Path)
    parser.add_argument("--prose", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--verify-trials", type=int, default=20)
    parser.add_argument("--migration", type=Path, default=DEFAULT_MIGRATION)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--write", action="store_true")
    actions.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.verify_trials < 0:
        parser.error("--verify-trials must be nonnegative")
    problems = build()
    if args.export_prose:
        write_json(args.export_prose, prose_document(problems))
    if args.prose:
        problems = apply_prose(problems, json.loads(args.prose.read_text(encoding="utf-8-sig")))
    checks = verify_random(args.verify_trials)
    archive_report = compare_archive(problems, args.archive) if args.archive else {}
    if args.write or args.check:
        if not args.prose:
            parser.error("--write and --check require the reviewed --prose file")
        sql = migration(problems)
        if args.write:
            args.migration.write_text(sql, encoding="utf-8", newline="\n")
        elif not args.migration.exists() or args.migration.read_text(encoding="utf-8") != sql:
            raise SystemExit("Foundation migration does not match the reviewed problem pack")
    result = report(problems, checks)
    result.update(archive_report)
    if args.report:
        write_json(args.report, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
