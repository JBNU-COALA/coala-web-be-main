"""Reproducible similarity triage, not a legal clearance or an internet-wide search.

The supplied third-party archive stays local. Reports contain identifiers and
metrics, never source statements, solutions, or images.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from difflib import SequenceMatcher
import hashlib
import html
from importlib import import_module
import json
import lzma
from pathlib import Path
import re
import unicodedata
import zipfile

from .__main__ import MIGRATIONS, PACKS
from .bank import build


def normalize(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalpha())


def catalog():
    result = []
    baseline = MIGRATIONS / "V20261201_1300__judge_curriculum.sql"
    # Read immutable starter SQL, including escaped SQL string literals.
    for block in re.findall(r"INSERT INTO judge_problems\b(.*?)WHERE NOT EXISTS", baseline.read_text(encoding="utf-8"), re.S):
        values = [s.replace("''", "'") for s in re.findall(r"'((?:[^']|'')*)'", block)]
        assert len(values) >= 9
        result.append(dict(zip(("id", "title", "statement", "track", "goal", "hint", "explanation"), values[:3] + values[-4:])))
    assert len(result) == 36
    result.extend(asdict(p) for name in PACKS for p in import_module(f".{name}", __package__).pack.problems)
    result.extend(asdict(p) for p in build())
    assert len(result) == len({p['id'] for p in result}) == 1020
    return result


def grams(text, size=12):
    return {text[i:i+size] for i in range(len(text)-size+1)}


def scan(problems, archive):
    index = defaultdict(set)
    texts, gram_sets = {}, {}
    for p in problems:
        # Whole public statement, including formats, plus independently visible learning prose.
        for field in ('statement', 'hint', 'explanation'):
            key = (p['id'], field)
            texts[key] = normalize(p[field])
            gram_sets[key] = grams(texts[key])
            for gram in gram_sets[key]:
                index[gram].add(key)
    titles = defaultdict(list)
    for p in problems:
        titles[normalize(p['title'])].append(p['id'])
    best, title_matches, exact_matches = {}, [], []
    source_count = 0
    with zipfile.ZipFile(archive) as z, z.open('original/problems.jsonl.xz') as raw, lzma.open(raw) as entries:
        for row in entries:
            source = json.loads(row)
            source_count += 1
            sid = str(source['problem_id'])
            if normalize(source['title']) in titles:
                title_matches.append({'source_id': sid, 'problem_ids': titles[normalize(source['title'])]})
            text = normalize(source.get('statement') or '')
            counts = Counter()
            for gram in grams(text):
                counts.update(index.get(gram, ()))
            for key, overlap in counts.items():
                ratio = overlap / max(1, len(gram_sets[key]))
                if texts[key] and texts[key] in text:
                    exact_matches.append({'problem_id': key[0], 'field': key[1], 'source_id': sid})
                # Retain candidates with >= 12 consecutive normalized letters;
                # review largest overlap, not a purported legal threshold.
                previous = best.get(key)
                if previous is None or overlap > previous['shared_12grams']:
                    match = SequenceMatcher(None, texts[key], text, autojunk=False).find_longest_match()
                    best[key] = {'problem_id': key[0], 'field': key[1], 'source_id': sid,
                                 'shared_12grams': overlap, 'coverage': round(ratio, 4),
                                 'longest_normalized_match': match.size}
    candidates = sorted(best.values(), key=lambda x: (-x['longest_normalized_match'], -x['coverage'], x['problem_id']))
    flagged = [c for c in candidates if c['longest_normalized_match'] >= 30 or c['coverage'] >= .25]
    payload = json.dumps(problems, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    return {'method': 'NFKC/casefold/letters-only, HTML stripped, 12-character shingle candidate search; longest exact fragment; no semantic clearance',
            'problem_count': len(problems), 'source_count': source_count,
            'catalog_sha256': hashlib.sha256(payload).hexdigest(),
            'title_matches': title_matches, 'exact_public_field_matches': exact_matches,
            'triage_candidates': flagged, 'nearest_fragment_per_field': candidates,
            'limitations': ['Archive coverage only; not every existing problem is in the archive.',
                           'Numerical examples and non-text images are not judged by this text comparison.',
                           'Paraphrase, distinctive rule combinations and narrative sequence require qualitative review.',
                           'A similarity metric is not a determination of copyright infringement.']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--copyedited', action='store_true')
    args = parser.parse_args()
    if args.copyedited:
        from .copyedit import catalog as edited_catalog
        problems = edited_catalog()
    else:
        problems = catalog()
    result = scan(problems, args.archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k not in ('nearest_fragment_per_field', 'triage_candidates')}, ensure_ascii=False))
    print(f"Review candidates: {len(result['triage_candidates'])}; report: {args.output}")


if __name__ == '__main__':
    main()
