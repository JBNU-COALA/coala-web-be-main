#!/usr/bin/env python3
"""Verify primary-source title evidence and atomically promote a Hermes catalogue.

Run explicitly after reviewing the official lab root. Rejected rows remain in a report;
they never enter the backend import directory. No model call is made by this validator.
"""
import argparse
import hashlib
import html
import ipaddress
import json
import re
import socket
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener


def public_url(url):
    u = urlparse(url)
    if u.scheme != 'https' or not u.hostname or u.username or u.password or u.port not in (None, 443):
        raise ValueError('Expected public HTTPS URL')
    addresses = socket.getaddrinfo(u.hostname, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError('Non-public URL')
    return url


class PublicRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, public_url(newurl))


def normalized(value):
    return ''.join(c for c in unicodedata.normalize('NFKC', html.unescape(value)).casefold() if c.isalnum())


def identity(paper):
    authors = '|'.join(sorted(normalized(a) for a in (paper.get('authors') or [])))
    return normalized(paper['title']) + str(paper['year']) + '|' + authors


def fetch(url):
    request = Request(public_url(url), headers={'User-Agent': 'COALA-Research-Validator/1.0'})
    with build_opener(PublicRedirect()).open(request, timeout=40) as response:
        data = response.read(5_000_001)
    if len(data) > 5_000_000:
        raise ValueError('Evidence page too large')
    raw = data.decode('utf-8', errors='replace')
    text = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
    # Preserve an exact DOI/title association when a lab abbreviates a publication-status suffix.
    for url, anchor in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', raw, re.I | re.S):
        parsed = urlparse(html.unescape(url))
        if parsed.hostname == 'doi.org':
            label = html.unescape(re.sub(r'<[^>]+>', ' ', anchor))
            text += '\nDOI_TITLE:' + parsed.path.lstrip('/').lower() + ':' + normalized(label) + '\n'
    return text


def promote(artifact, destination, prefixes):
    doc = json.loads(artifact.read_text())
    if not isinstance(doc.get('papers'), list) or not doc.get('labName') or not isinstance(doc.get('sources'), list):
        raise ValueError('Invalid catalogue envelope')
    accepted, rejected, seen, cache = [], [], set(), {}
    for paper in doc['papers']:
        try:
            evidence = paper['affiliationEvidenceUrl']
            if not any(evidence == p.rstrip('/') or evidence.startswith(p.rstrip('/') + '/') for p in prefixes):
                raise ValueError('Evidence is outside the approved official lab root')
            title = paper['title']
            year = paper['year']
            if not isinstance(title, str) or not 5 <= len(title) <= 500 or not isinstance(year, int) or not 1900 <= year <= datetime.now().year + 1:
                raise ValueError('Invalid title or year')
            if evidence not in cache:
                cache[evidence] = fetch(evidence)
            if normalized(title) not in normalized(cache[evidence]):
                base_title = re.sub(r':\s*work-in-progress$', '', title, flags=re.I)
                doi_title = 'DOI_TITLE:' + (paper.get('doi') or '').lower() + ':' + normalized(base_title) + '\n'
                if base_title == title or not paper.get('doi') or doi_title not in cache[evidence]:
                    raise ValueError('Full title or exact DOI-linked abbreviated title not found on official evidence page')
            # Google Sites can split a year across adjacent styled spans ("202 3").
            year_pattern = r'(?<!\d)' + r'\s*'.join(str(year)) + r'(?!\d)'
            if not re.search(year_pattern, cache[evidence]):
                raise ValueError('Year not found on official evidence page')
            if not isinstance(paper.get('summary'), str) or not 20 <= len(paper['summary']) <= 5000:
                raise ValueError('Missing substantive summary')
            if paper.get('authors') is not None and (not isinstance(paper['authors'], list) or any(not isinstance(a,str) for a in paper['authors'])):
                raise ValueError('Invalid authors')
            public_url(paper['sourceUrl'])
            if paper.get('openAccessUrl'):
                public_url(paper['openAccessUrl'])
            doi = (paper.get('doi') or '').lower().strip()
            if doi and not re.fullmatch(r'10\.\d{4,9}/[^\s<>]+', doi):
                raise ValueError('Invalid DOI')
            paper_id = identity(paper)
            if paper_id in seen:
                continue
            seen.add(paper_id)
            accepted.append(paper)
        except Exception as error:
            rejected.append({'title': paper.get('title'), 'reason': str(error)})
    report = {'labName': doc['labName'], 'accepted': len(accepted), 'rejected': rejected,
              'coverage': doc.get('coverage'), 'verifiedAt': datetime.now(timezone.utc).isoformat(),
              'artifactSha256': hashlib.sha256(artifact.read_bytes()).hexdigest(),
              'policySha256': hashlib.sha256(json.dumps(prefixes, sort_keys=True).encode()).hexdigest(),
              'evidenceSha256': {url: hashlib.sha256(body.encode()).hexdigest() for url,body in cache.items()}}
    destination.parent.mkdir(parents=True, exist_ok=True)
    report_path = destination.parent.parent / 'research-validation' / (destination.stem + '.json')
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    if not accepted:
        raise ValueError('No verified papers; existing published catalogue preserved')
    # Keep previously verified records across partial retries; never erase good checkpoints.
    if destination.exists():
        old = json.loads(destination.read_text())
        if old.get('labName') != doc['labName']:
            raise ValueError('Destination belongs to a different lab')
        revisions = {(normalized(p['title']), p['sourceUrl'], tuple(sorted(normalized(a) for a in (p.get('authors') or [])))) for p in accepted if p.get('authors')}
        for paper in old.get('papers', []):
            revision = (normalized(paper['title']), paper['sourceUrl'], tuple(sorted(normalized(a) for a in (paper.get('authors') or []))))
            if revision in revisions:continue
            paper_id = identity(paper)
            if paper_id not in seen:
                accepted.append(paper)
                seen.add(paper_id)
    doc['papers'] = accepted
    doc['sources'] = sorted(set(doc['sources']) | {p['affiliationEvidenceUrl'] for p in accepted})
    temp = destination.with_suffix('.tmp')
    temp.write_text(json.dumps(doc, ensure_ascii=False, indent=2))
    temp.chmod(0o644)
    temp.replace(destination)
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--artifact', type=Path, required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--approved-prefix', action='append', required=True)
    args = parser.parse_args()
    print(json.dumps(promote(args.artifact, args.destination, args.approved_prefix), ensure_ascii=False))


if __name__ == '__main__':
    main()
