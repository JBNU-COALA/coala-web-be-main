"""Build a private, create-only Coala education import from the supplied CTF source."""
import argparse
from collections import Counter
import json
from pathlib import Path
import yaml


def bundle(source):
    subjects = [
        {"id": "hacking", "name": "해킹", "topics": "암호학 · 웹 보안 · 포렌식 · 리버싱 · 시스템 보안", "sortOrder": 0, "published": True},
        {"id": "algorithms", "name": "알고리즘", "topics": "자료구조 · 알고리즘 · 문제 해결", "sortOrder": 1, "published": True},
    ]
    challenges = []
    for path in sorted((source / "challenges").glob("*/challenge.yml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        identifier = data["id"]
        if identifier != path.parent.name:
            raise ValueError("Challenge ID/directory mismatch")
        dynamic = data.get("type", "static") == "dynamic"
        instance = data.get("instance") or {}
        files = []
        for name in data.get("files") or []:
            target = (path.parent / name).resolve()
            if not target.is_relative_to(path.parent.resolve()) or not target.is_file():
                raise ValueError("Invalid declared attachment")
            files.append({"name": name, "size": target.stat().st_size, "url": f"/files/{identifier}/{name}"})
        challenge = {key: data[key] for key in ("id", "title", "category", "difficulty", "points")}
        challenge.update({"type": "dynamic" if dynamic else "static", "description": data.get("description", ""),
                          "author": data.get("author", "school-ctf"), "hints": data.get("hints") or [], "files": files,
                          "instance": {"required": dynamic, "port": instance.get("port") if dynamic else None,
                                       "kind": instance.get("kind", "http") if dynamic else None,
                                       "ttl_minutes": instance.get("ttl_minutes", 30) if dynamic else None}})
        for field in ("source", "license"):
            if value := data.get(field):
                challenge[field] = value
        challenges.append({"challenge": challenge, "answer": None if dynamic else data.get("flag"), "published": True})
    courses = []
    preferred = ["first-year", "second-year", "third-year", "fourth-year", "bob-prep", "advanced"]
    for path in sorted((source / "curriculum").glob("*.yml"), key=lambda item: (preferred.index(item.stem) if item.stem in preferred else 99, item.stem)):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        slug = data.get("slug", path.stem)
        document = source / "curriculum" / f"{slug}.md"
        weeks = [{"id": week["id"], "title": week["title"], "goals": week.get("goals") or [], "tools": week.get("tools") or [],
                  "challenges": week.get("challenges") or [], "homework": week.get("homework")} for week in data["weeks"]]
        courses.append({"id": "hacking-" + slug, "subjectId": "hacking", "slug": slug, "title": data["title"],
                        "description": str(data.get("description", "")), "content": document.read_text(encoding="utf-8") if document.exists() else "",
                        "level": str(data.get("level", "")) or "general", "kind": "TRACK", "weeks": weeks,
                        "sortOrder": len(courses), "published": True})
    courses.sort(key=lambda row: (preferred.index(row["slug"]) if row["slug"] in preferred else 99, row["slug"]))
    for index, course in enumerate(courses):
        course["sortOrder"] = index
    for name in ("programs", "grade-programs", "bob-tracks", "bob-research"):
        path = source / "curriculum" / f"{name}.md"
        if not path.is_file():
            continue
        content = path.read_text(encoding="utf-8")
        title = next((line.lstrip("# ") for line in content.splitlines() if line.startswith("# ")), name)
        courses.append({"id": "hacking-guide-" + name, "subjectId": "hacking", "slug": "guide-" + name, "title": title,
                        "description": "", "content": content, "level": "guide", "kind": "GUIDE", "weeks": [],
                        "sortOrder": len(courses), "published": True})
    return {"subjects": subjects, "challenges": challenges, "courses": courses}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = bundle(args.source.resolve())
    counts = Counter(row["challenge"]["category"] for row in data["challenges"])
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as target:
            json.dump(data, target, ensure_ascii=False)
    print(json.dumps({"subjects": len(data["subjects"]), "challenges": len(data["challenges"]), "categories": counts,
                      "tracks": [{"slug": row["slug"], "weeks": len(row["weeks"])} for row in data["courses"] if row["kind"] == "TRACK"],
                      "guides": sum(row["kind"] == "GUIDE" for row in data["courses"]), "fileWritten": bool(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
