#!/usr/bin/env python3

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen


BOARDS = (
    ("학과소식", 4927),
    ("일반공지", 4928),
    ("학사공지", 4929),
    ("교류수학", 5849),
    ("사업단공지", 5289),
    ("취업정보", 4930),
)
DETAIL_PATH = re.compile(r"^/bbs/csai/\d+/\d+/artclView\.do$")


class BoardParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self._row = None
        self._capture_title = False
        self._capture_date = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "tr":
            self._row = {
                "headline": "headline" in attributes.get("class", "").split(),
                "sourceUrl": None,
                "titleParts": [],
                "sourceDate": None,
            }
        elif self._row is not None and tag == "a":
            href = attributes.get("href", "")
            if DETAIL_PATH.match(href):
                self._row["sourceUrl"] = "https://csai.jbnu.ac.kr" + href
                self._capture_title = True
        elif self._row is not None and tag == "td":
            classes = attributes.get("class", "").split()
            if "_artclTdRdate" in classes:
                self._capture_date = True

    def handle_endtag(self, tag):
        if tag == "a":
            self._capture_title = False
        elif tag == "td":
            self._capture_date = False
        elif tag == "tr" and self._row is not None:
            if self._row["sourceUrl"] and self._row["sourceDate"]:
                title = " ".join("".join(self._row["titleParts"]).split())
                self._row["title"] = title
                self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._row is None:
            return
        if self._capture_title:
            self._row["titleParts"].append(data)
        if self._capture_date:
            value = data.strip().replace(".", "-")
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                self._row["sourceDate"] = value


class DetailParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts = []
        self.source_date = None
        self._capture_title = False
        self._capture_date_label = False
        self._capture_date_value = False
        self._date_label_parts = []
        self._date_value_parts = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "h2" and "artclViewTitle" in attributes.get("class", "").split():
            self._capture_title = True
        elif tag == "dt":
            self._capture_date_label = True
            self._date_label_parts = []
        elif tag == "dd" and "".join(self._date_label_parts).strip() == "작성일":
            self._capture_date_value = True
            self._date_value_parts = []

    def handle_endtag(self, tag):
        if tag == "h2":
            self._capture_title = False
        elif tag == "dt":
            self._capture_date_label = False
        elif tag == "dd" and self._capture_date_value:
            value = "".join(self._date_value_parts).strip().replace(".", "-")
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                self.source_date = value
            self._capture_date_value = False

    def handle_data(self, data):
        if self._capture_title:
            self.title_parts.append(data)
        if self._capture_date_label:
            self._date_label_parts.append(data)
        if self._capture_date_value:
            self._date_value_parts.append(data)

    @property
    def title(self):
        return " ".join("".join(self.title_parts).split())


def fetch(url):
    request = Request(url, headers={"User-Agent": "COALA-Kora/1.0 (+official notice backfill)"})
    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", errors="replace")


def collect_board(tag, board_id, start_date, end_date):
    collected = []
    for page in range(1, 201):
        url = f"https://csai.jbnu.ac.kr/bbs/csai/{board_id}/artclList.do?page={page}"
        parser = BoardParser()
        parser.feed(fetch(url))
        normal_rows = [row for row in parser.rows if not row["headline"]]
        if not normal_rows:
            break
        for row in normal_rows:
            published = date.fromisoformat(row["sourceDate"])
            if start_date <= published <= end_date:
                collected.append({
                    "tag": tag,
                    "title": row["title"],
                    "sourceDate": row["sourceDate"],
                    "sourceUrl": row["sourceUrl"],
                })
        if max(date.fromisoformat(row["sourceDate"]) for row in normal_rows) < start_date:
            break
    return collected


def verify_notice_detail(notice):
    parser = DetailParser()
    parser.feed(fetch(notice["sourceUrl"]))
    if not parser.title:
        raise ValueError(f"official detail title is missing: {notice['sourceUrl']}")
    if parser.source_date != notice["sourceDate"]:
        raise ValueError(
            f"official detail date mismatch: {notice['sourceUrl']} "
            f"list={notice['sourceDate']} detail={parser.source_date}"
        )
    return {**notice, "title": parser.title}


def verify_notice_details(notices):
    verified = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(verify_notice_detail, notice): notice for notice in notices}
        for future in as_completed(futures):
            verified.append(future.result())
    return verified


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True, type=date.fromisoformat)
    parser.add_argument("--end", required=True, type=date.fromisoformat)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--batch-directory", type=Path)
    parser.add_argument("--batch-days", type=int, default=3)
    args = parser.parse_args()
    if args.start > args.end:
        parser.error("--start must not be after --end")

    notices = []
    for tag, board_id in BOARDS:
        notices.extend(collect_board(tag, board_id, args.start, args.end))
    unique = {notice["sourceUrl"]: notice for notice in notices}
    verified_notices = verify_notice_details(list(unique.values()))
    document = {
        "generatedAt": date.today().isoformat(),
        "startDate": args.start.isoformat(),
        "endDate": args.end.isoformat(),
        "notices": sorted(
            verified_notices,
            key=lambda notice: (notice["sourceDate"], notice["tag"], notice["sourceUrl"]),
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix(args.output.suffix + ".tmp")
    temporary.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(args.output)
    print(f"Wrote {len(document['notices'])} official notices to {args.output}")

    if args.batch_directory:
        if args.batch_days < 1:
            parser.error("--batch-days must be positive")
        args.batch_directory.mkdir(parents=True, exist_ok=True)
        batch_start = args.start
        while batch_start <= args.end:
            batch_end = min(batch_start + timedelta(days=args.batch_days - 1), args.end)
            batch_notices = [
                notice for notice in document["notices"]
                if batch_start <= date.fromisoformat(notice["sourceDate"]) <= batch_end
            ]
            batch = {
                "startDate": batch_start.isoformat(),
                "endDate": batch_end.isoformat(),
                "notices": batch_notices,
            }
            batch_path = args.batch_directory / f"{batch_start}-{batch_end}.json"
            batch_temporary = batch_path.with_suffix(".json.tmp")
            batch_temporary.write_text(
                json.dumps(batch, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            batch_temporary.replace(batch_path)
            batch_start = batch_end + timedelta(days=1)


if __name__ == "__main__":
    try:
        main()
    except Exception as exception:
        print(f"Failed to build department notice inventory: {exception}", file=sys.stderr)
        raise
