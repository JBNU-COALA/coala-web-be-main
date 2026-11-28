#!/usr/bin/env python3

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse


BOARD_TAGS = {
    "4927": "학과소식",
    "4928": "일반공지",
    "4929": "학사공지",
    "5849": "교류수학",
    "5289": "사업단공지",
    "4930": "취업정보",
}
SOURCE_URL = re.compile(
    r"https://csai\.jbnu\.ac\.kr/bbs/csai/"
    r"(4927|4928|4929|5849|5289|4930)/(\d+)/artclView\.do"
)
HEADINGS = ("[핵심 요약]", "[주요 내용]", "[대상 및 일정]", "[확인 사항]")
INTERNAL_PROCESS_TEXT = re.compile(
    r"SSL|timeout|타임아웃|접근.{0,12}실패|확인.{0,12}불가능|상세 정보 없음|"
    r"확인된.{0,12}없음|재접속|web_extract|thumbnail|imageUrl|본문 이미지로 사용|"
    r"HTTPS URL이 아니|추출.{0,8}실패",
    re.IGNORECASE,
)
IMAGE_ONLY_TEXT = re.compile(r"(포스터|공지 이미지|이미지).{0,12}(참조|확인)")


def load_json(path):
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def validate_content(content, image_url):
    if not isinstance(content, str) or len(content.strip()) < 120:
        raise ValueError("content is too sparse for publication")
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    heading_index = 0
    bullets_in_section = 0
    bullets = set()
    bullet_count = 0
    for line in lines:
        if heading_index < len(HEADINGS) and line == HEADINGS[heading_index]:
            if heading_index and not bullets_in_section:
                raise ValueError("every heading must have at least one bullet")
            heading_index += 1
            bullets_in_section = 0
            continue
        if line in HEADINGS or re.fullmatch(r"\[[^]]+]", line):
            raise ValueError("headings must appear exactly once in the required order")
        if not heading_index or not line.startswith("- ") or len(line) <= 2:
            raise ValueError("only bullet lines are allowed under headings")
        if len(line) > 700:
            raise ValueError("a bullet exceeds 700 characters")
        normalized = re.sub(r"\s+", " ", line[2:]).strip()
        if normalized in bullets:
            raise ValueError("duplicate bullet")
        bullets.add(normalized)
        bullets_in_section += 1
        bullet_count += 1
    if heading_index != len(HEADINGS) or not bullets_in_section:
        raise ValueError("all required headings need bullets")
    if bullet_count > 32:
        raise ValueError("content exceeds 32 bullets")
    if "![" in content or "[출처]" in content or re.search(r"</?[A-Za-z][^>]*>", content):
        raise ValueError("content must not contain images, source sections, or HTML")
    if INTERNAL_PROCESS_TEXT.search(content):
        raise ValueError("content contains extraction or internal process commentary")
    if any(line in {"- 첨부파일 없음", "- 원문 확인", "- 공식 원문 확인"} for line in lines):
        raise ValueError("content contains a non-substantive filler bullet")
    if IMAGE_ONLY_TEXT.search(content) and not image_url:
        raise ValueError("content refers to an image but imageUrl is empty")


def validate_image_url(image_url):
    if image_url is None:
        return
    if not isinstance(image_url, str) or len(image_url) > 500:
        raise ValueError("imageUrl is invalid")
    parsed = urlparse(image_url)
    if parsed.scheme != "https" or parsed.hostname != "csai.jbnu.ac.kr":
        raise ValueError("imageUrl must be official csai.jbnu.ac.kr HTTPS media")


def validate(batch_path, artifact_path):
    batch = load_json(batch_path)
    artifact = load_json(artifact_path)
    expected = {notice["sourceUrl"]: notice for notice in batch.get("notices", [])}
    articles = artifact.get("articles")
    if artifact.get("backfill") is not True or not isinstance(articles, list):
        raise ValueError("artifact must set backfill=true and contain an articles array")
    actual_urls = [article.get("sourceUrl") for article in articles if isinstance(article, dict)]
    if len(actual_urls) != len(articles) or len(set(actual_urls)) != len(actual_urls):
        raise ValueError("artifact contains a null or duplicate article")
    if set(actual_urls) != set(expected):
        raise ValueError(
            f"inventory mismatch: expected={len(expected)} actual={len(actual_urls)} "
            f"missing={len(set(expected) - set(actual_urls))} "
            f"unexpected={len(set(actual_urls) - set(expected))}"
        )
    for article in articles:
        target = expected[article["sourceUrl"]]
        match = SOURCE_URL.fullmatch(article["sourceUrl"])
        if not match:
            raise ValueError(f"noncanonical sourceUrl: {article['sourceUrl']}")
        required = {
            "filter": "news",
            "tag": target["tag"],
            "title": target["title"],
            "meta": f"전북대학교 컴퓨터인공지능학부 · {target['sourceDate']}",
            "sourceDate": target["sourceDate"],
            "sourceUrl": target["sourceUrl"],
            "deadline": None,
            "labName": None,
        }
        for field, value in required.items():
            if article.get(field) != value:
                raise ValueError(f"{article['sourceUrl']} has invalid {field}")
        if article["tag"] != BOARD_TAGS[match.group(1)]:
            raise ValueError(f"{article['sourceUrl']} tag does not match board")
        validate_image_url(article.get("imageUrl"))
        validate_content(article.get("content"), article.get("imageUrl"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", required=True, type=Path)
    parser.add_argument("--artifact", required=True, type=Path)
    args = parser.parse_args()
    validate(args.batch, args.artifact)
    print(f"Validated strict department notice artifact: {args.artifact}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exception:
        print(f"Department notice artifact rejected: {exception}", file=sys.stderr)
        raise SystemExit(1)
