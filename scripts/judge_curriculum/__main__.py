"""Build the SQL resources or verify them with python -m judge_curriculum --check."""

import argparse
import hashlib
from importlib import import_module
import json
from pathlib import Path
import re
import zipfile

from .authoring import LEVELS
from .taxonomy import ALGORITHMS, STRUCTURES, STARTERS

PACKS = {
    "simulation": "simulation",
    "hash_string": "hash-string",
    "stack_queue": "stack-queue",
    "sort_search": "sort-search",
    "prefix_window": "prefix-window",
    "greedy_heap": "greedy-heap",
    "graph_traversal": "graph-traversal",
    "shortest_path": "shortest-path",
    "dynamic_programming": "dynamic-programming",
    "tree_connectivity": "tree-connectivity",
    "range_queries": "range-queries",
    "backtracking": "backtracking",
}
MIGRATIONS = Path(__file__).resolve().parents[2] / "src/main/resources/db/migration"
REPEATS = re.compile(r"(.{1,80}?)\1{9,}")


def literal(value):
    return "'" + value.replace("'", "''") + "'"


def cases(column, data):
    text = json.dumps({column: data}, ensure_ascii=False, separators=(",", ":"))
    if len(text) < 500:
        return literal(text)
    parts = []
    last = 0
    for m in REPEATS.finditer(text):
        if m.start() > last:
            parts.append(literal(text[last:m.start()]))
        unit = m.group(1)
        parts.append(f"REPEAT({literal(unit)}, {len(m.group(0)) // len(unit)})")
        last = m.end()
    if last < len(text):
        parts.append(literal(text[last:]))
    return "\n        || ".join(parts)


def concept_migration():
    schema = """-- Generated from scripts/judge_curriculum/taxonomy.py.
CREATE TABLE judge_concepts (
    id VARCHAR(40) PRIMARY KEY,
    title VARCHAR(80) NOT NULL,
    kind VARCHAR(16) NOT NULL CHECK (kind IN ('ALGORITHM', 'DATA_STRUCTURE'))
);

CREATE TABLE judge_problem_concepts (
    problem_id VARCHAR(80) NOT NULL REFERENCES judge_problems(id) ON DELETE CASCADE,
    concept_id VARCHAR(40) NOT NULL REFERENCES judge_concepts(id),
    PRIMARY KEY (problem_id, concept_id)
);

CREATE INDEX idx_judge_problem_concepts_concept ON judge_problem_concepts(concept_id, problem_id);

INSERT INTO judge_concepts (id, title, kind) VALUES
"""
    values = [
        f"    ({literal(id)}, {literal(title)}, '{kind}')"
        for catalog, kind in ((ALGORITHMS, "ALGORITHM"), (STRUCTURES, "DATA_STRUCTURE"))
        for id, title in catalog.items()
    ]
    statements = [schema + ",\n".join(values) + ";\n"]
    for slug, tags in STARTERS.items():
        pid = literal(f"coala-{slug}")
        statements.append(f"""INSERT INTO judge_problem_concepts (problem_id, concept_id)
SELECT p.id, c.id FROM judge_problems p CROSS JOIN judge_concepts c
WHERE p.id = {pid} AND p.track_id IS NOT NULL AND c.id IN ({", ".join(map(literal, tags.split()))});
""")
    return "\n".join(statements)


def problem_migration(problems):
    sql = ["-- Generated from the original problem packs in scripts/judge_curriculum.\n"]
    for p in problems:
        fields = (
            f"{literal(p.id)}, {literal(p.title)}", literal(p.statement),
            cases("samples", p.samples), cases("tests", p.tests),
            f"TRUE, 0, {literal(p.track)}, {p.level}",
            literal(p.goal), literal(p.hint), literal(p.explanation),
        )
        sql.append("""INSERT INTO judge_problems
    (id, title, statement, samples_json, tests_json, published, version, track_id, learning_level, learning_goal, hint, explanation)
VALUES (
    """ + ",\n    ".join(fields) + "\n);")
        values = [f"    ({literal(p.id)}, {literal(tag)})" for tag in p.tags]
        sql.append("INSERT INTO judge_problem_concepts (problem_id, concept_id) VALUES\n" + ",\n".join(values) + ";\n")
    return "\n".join(sql)


def verify_origins(problems, archive):
    with zipfile.ZipFile(archive) as z, z.open("original/problem_catalog.jsonl") as catalog:
        titles = {json.loads(row)["title"].casefold() for row in catalog}
    assert not {p.title.casefold() for p in problems} & titles
    # Compare significant opening sentences with the archived problem text.
    # Input-format boilerplate is intentionally outside this check.
    import lzma
    match = re.compile(r"\s+")
    paragraphs = {match.sub("", p.statement.split("\n\n")[0].split(". ")[0]) for p in problems}
    paragraphs = {p for p in paragraphs if len(p) >= 30}
    prefixes = {p[:16] for p in paragraphs}
    with zipfile.ZipFile(archive) as z, z.open("original/problems.jsonl.xz") as raw, lzma.open(raw) as entries:
        for row in entries:
            text = match.sub("", json.loads(row).get("statement") or "")
            for i in range(len(text) - 29):
                if text[i:i+16] in prefixes:
                    assert not any(text.startswith(p, i) for p in paragraphs), "Archived opening sentence reused"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    problems = []
    catalog = set(ALGORITHMS) | set(STRUCTURES)
    assert len(catalog) == len(ALGORITHMS) + len(STRUCTURES)
    for module, track in PACKS.items():
        pack = import_module(f".{module}", __package__).pack
        assert [p.level for p in pack.problems] == list(LEVELS), track
        assert all(p.track == track and set(p.tags) <= catalog for p in pack.problems), track
        problems.extend(pack.problems)
    assert len(problems) == len({p.id for p in problems}) == len({p.title for p in problems}) == 144
    assert not {p.id.removeprefix("coala-") for p in problems} & STARTERS.keys()
    fingerprints = [hashlib.sha256(p.statement.encode()).digest() for p in problems]
    assert len(fingerprints) == len(set(fingerprints))
    if args.archive:
        verify_origins(problems, args.archive)
    if args.check:
        from .verification import verify_randomized
        print(f"{verify_randomized()} randomized trials against independent reference calculations")
    for filename, content in (
        ("V20261201_1310__judge_concepts.sql", concept_migration()),
        ("V20261201_1320__complete_judge_curriculum.sql", problem_migration(problems)),
    ):
        destination = MIGRATIONS / filename
        if args.check:
            assert destination.read_text(encoding="utf-8") == content, f"Regenerate {filename}"
        else:
            destination.write_text(content, encoding="utf-8", newline="\n")
    print(f"{len(PACKS)} tracks, {len(problems)} new problems, {sum(len(p.tests) for p in problems)} new hidden cases")


if __name__ == "__main__":
    main()
